#!/usr/bin/env python3
"""Independently verify and package an export.

Dependencies: manufacturing/requirements.txt (gerbonara, resvg-py, trimesh with networkx).
Without --archived, sources must still match the working tree. With --archived, a released
package is checked against its own SHA256SUMS and source snapshot instead. Released packages
listed in manufacturing/population.json are never rewritten in place: verify a copy.
"""
import argparse
import collections
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import warnings
import xml.etree.ElementTree as ET
import zipfile

from gerbonara import LayerStack
import resvg_py
import trimesh

from jlcpcb_sexpr import nodes, only, sexpr
from package_paths import live_path

ROOT = Path(__file__).resolve().parents[1]
POPULATION = ROOT / 'manufacturing/population.json'
ZIP_TIMESTAMP = (1980, 1, 1, 0, 0, 0)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def cutout_points(ref, fp, ox, oy):
    """End points of every Edge.Cuts line and arc of a footprint, in plot coordinates."""
    at = only(fp, 'at')
    turn = math.radians(float(at[3]) if len(at) > 3 else 0)
    points = []
    for shape in [s for s in fp[1:] if isinstance(s, list) and s[0].startswith('fp_')]:
        layer = nodes(shape, 'layer')
        if not layer or layer[0][1] != 'Edge.Cuts':
            continue
        require(shape[0] in ('fp_line', 'fp_arc'), 'Unexpected cutout geometry: ' + ref)
        for end in ('start', 'end'):
            x, y = map(float, only(shape, end)[1:3])
            # KiCad turns counterclockwise on a Y-down sheet.
            points.append((float(at[1]) + x * math.cos(turn) + y * math.sin(turn) - ox,
                           oy - float(at[2]) - y * math.cos(turn) + x * math.sin(turn)))
    return points


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(newline='', encoding='utf-8') as stream:
        return list(csv.DictReader(stream))


def write_zip(path, members):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, source in members:
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, source.read_bytes())


def expected_population(release, config_path):
    config = json.loads(config_path.read_text())
    return config['archived'].get(release.name, config['current'])


def guard_archive(release):
    config = json.loads(POPULATION.read_text())
    for name in config['archived']:
        archived = (ROOT / 'manufacturing/jlcpcb' / name).resolve()
        require(release != archived, 'Refusing to rewrite archived package ' + name + '; verify a copy')


def check_checksums(release):
    sums = release / 'SHA256SUMS'
    require(sums.is_file(), 'Archived package has no SHA256SUMS')
    listed = {}
    for line in sums.read_text().splitlines():
        sha, name = line.split('  ', 1)
        listed[name] = sha
    present = {str(p.relative_to(release)) for p in release.rglob('*') if p.is_file() and p.name not in ('SHA256SUMS', '.DS_Store')
               and not p.name.endswith(('.kicad_prl', '.lck'))}
    require(set(listed) == present, 'Archived package files differ from SHA256SUMS')
    for name, sha in listed.items():
        require(digest(release / name) == sha, 'Archived package checksum mismatch: ' + name)


def neutral_warning(message):
    # Gerbonara reports the temporary extraction path; keep only the member name.
    return re.sub(r'^.*[/\\]', '', message.split(':', 1)[0]) + ':' + message.split(':', 1)[1] if ':' in message else message


def normalized(value):
    if isinstance(value, list):
        return [normalized(v) for v in value]
    if re.fullmatch(r'-?\d+(?:\.\d+)?', value):
        return float(value)
    return value


def check_order(release, manifest):
    notes = (release / 'ORDER-NOTES.md').read_text()
    require(re.findall(r'[\d.]+ oz \([\d.]+ µm\) finished outer copper', notes) ==
            ['2 oz (70 µm) finished outer copper'], 'Missing or inconsistent copper order')
    overview = 'doc/src/content/docs/overview/'
    for name in ['integration.md', 'power-budget.md', 'bench-acceptance.md']:
        path = overview + name
        require(path in manifest['source_hashes'] and (release / 'source' / path).is_file(),
                'Missing handoff document: ' + name)
    require('manufacturing/ORDER-NOTES.md' in manifest['source_hashes'], 'Untracked order specification')
    for path in release.rglob('*.md'):
        if path == release / 'source/manufacturing/ORDER-NOTES.md':
            continue  # Verbatim snapshot of the top-level instructions.
        content = path.read_text()
        targets = re.findall(r'\]\(([^)\s]+)\)', content)
        if path == release / 'ORDER-NOTES.md':
            targets += re.findall(r'`([^`\s]+/[^`\s]+\.[A-Za-z0-9_-]+)`', content)
        for target in targets:
            if target.startswith(('https://', 'http://', '#')):
                continue
            file = (path.parent / target.split('#')[0]).resolve()
            require(file.is_relative_to(release) and file.is_file(), 'Broken bundle reference: ' + target)
    require(notes == (release / 'source/manufacturing/ORDER-NOTES.md').read_text(), 'Order notes differ from source')
    data = json.loads((release / 'checks/power-budget.json').read_text())
    require(data['profile'] == 'revised' and '2oz' in data['copper'], 'Wrong power budget')


def check_stackup(manifest, before, board, archive):
    expected = {'F.Cu': .07, 'B.Cu': .07}
    spec = manifest['board']
    require(spec.get('finished_copper_mm') == expected, 'Missing or inconsistent manifest copper')
    require(spec['layers'] == 2 and spec['thickness_mm'] == 1.6, 'Manifest board dimensions differ')
    for source in (before, board):
        layers = nodes(only(only(source, 'setup'), 'stackup'), 'layer')
        copper = [item for item in layers if only(item, 'type')[1] == 'copper']
        require(len(copper) == 2 and {item[1]: float(only(item, 'thickness')[1]) for item in copper} == expected,
                'Missing or inconsistent PCB copper')
        total = sum(float(t[1]) for item in layers for t in nodes(item, 'thickness'))
        require(float(only(only(source, 'general'), 'thickness')[1]) == 1.6 and math.isclose(total, 1.6),
                'PCB thickness differs')
    jobs = [name for name in archive.namelist() if name.endswith('.gbrjob')]
    require(jobs == ['zudo-bus-job.gbrjob'], 'Expected one Gerber job')
    job = json.loads(archive.read(jobs[0]))
    stack = job['MaterialStackup']
    copper = [item for item in stack if item['Type'] == 'Copper']
    require(len(copper) == 2 and {item['Name']: item.get('Thickness') for item in copper} == expected,
            'Missing or inconsistent Gerber job copper')
    specs = job['GeneralSpecs']
    require(specs['LayerNumber'] == 2 and specs['BoardThickness'] == 1.6
            and math.isclose(sum(item.get('Thickness', 0) for item in stack), 1.6),
            'Gerber job board dimensions differ')


def user_confirmed(correction):
    # Records made before 'basis' existed were all confirmed by the user in the vendor preview.
    return correction.get('basis', 'user-confirmed') == 'user-confirmed'


def correction_report(corrections):
    confirmed = {ref: c for ref, c in corrections.items() if user_confirmed(c)}
    report = {'user_confirmed_rotation_corrections': confirmed}
    if confirmed != corrections:
        report['vendor_table_rotation_corrections'] = {ref: c for ref, c in corrections.items() if ref not in confirmed}
    return report


def verify(release, archived=False, config_path=POPULATION):
    population = expected_population(release, config_path)
    if archived:
        check_checksums(release)
    manifest = json.loads((release / 'manifest.json').read_text())
    legacy = not population['handoff_checks']
    if 'board_sha256' in population:
        require(archived and manifest['source_hashes']['zudo-bus.kicad_pcb'] == population['board_sha256'], 'Unknown historical PCB')
    if not legacy:
        check_order(release, manifest)
    for path, sha in manifest['source_hashes'].items():
        if not archived:
            require(digest(ROOT / live_path(path)) == sha, 'Working source changed since export: ' + path)
        if path != 'zudo-bus.kicad_pcb':
            require(digest(release / 'source' / path) == sha, 'Source snapshot changed: ' + path)
    require(digest(release / 'raw/zudo-bus-before-refill.kicad_pcb') == manifest['source_hashes']['zudo-bus.kicad_pcb'], 'Pre-refill PCB mismatch')
    require(digest(release / 'source/zudo-bus.kicad_pcb') == manifest['export_board_sha256'], 'Export PCB changed')
    expected = {}
    for row in rows(release / 'source/components/bom.csv'):
        refs = [r.strip() for r in row['Designators'].split(',')]
        require(len(refs) == int(row['Quantity']), 'Quantity mismatch')
        for ref in refs:
            require(ref not in expected, 'Duplicate source designator')
            expected[ref] = row
    bom = {}
    for row in rows(release / 'pcb/bom.csv'):
        require(re.fullmatch(r'C\d+', row['JLCPCB Part #']), 'Invalid purchasing ID')
        for ref in row['Designator'].split(','):
            require(ref not in bom and ref in expected, 'Unexpected or duplicate BOM ref: ' + ref)
            require(row['Comment'] == expected[ref]['MPN'] and row['Footprint'] == expected[ref]['Footprint'], 'Wrong part identity: ' + ref)
            bom[ref] = row['JLCPCB Part #']
    require(bom == {r: e['LCSC Part'] for r, e in expected.items()}, 'BOM purchasing IDs differ')
    require(len(bom) == population['fitted_parts'] and len(rows(release / 'pcb/bom.csv')) == population['bom_lines'],
            'Population differs from manufacturing/population.json')

    board = sexpr(release / 'source/zudo-bus.kicad_pcb')
    before = sexpr(release / 'raw/zudo-bus-before-refill.kicad_pcb')
    # Refill may update cached polygons, but must not move/change manufactured features.
    for key in ['footprint', 'segment', 'arc', 'via', 'gr_poly', 'gr_line', 'gr_arc', 'gr_text', 'net']:
        left = sorted(json.dumps(normalized(n)) for n in nodes(before, key))
        right = sorted(json.dumps(normalized(n)) for n in nodes(board, key))
        require(left == right, 'Refill changed source geometry: ' + key)
    footprints = {}
    for fp in nodes(board, 'footprint'):
        properties = {n[1]: n[2] for n in nodes(fp, 'property')}
        ref = properties['Reference']
        require(ref not in footprints, 'Duplicate footprint')
        footprints[ref] = fp
    placement_rows = rows(release / 'pcb/cpl.csv')
    cpl = {r['Designator']: r for r in placement_rows}
    require(len(cpl) == len(placement_rows) and set(cpl) == set(bom), 'CPL population mismatch')
    setup = only(board, 'setup')
    origin = nodes(setup, 'aux_axis_origin')
    ox, oy = map(float, origin[0][1:]) if origin else (0.0, 0.0)
    require([ox, oy] == manifest['board']['origin_mm'], 'Origin manifest mismatch')
    raw = {r['Ref']: r for r in rows(release / 'raw/positions.csv')}
    corrections_path = release / 'source/manufacturing/jlcpcb-rotation-corrections.json'
    # The superseded 2026-09-20 package predates the correction record.
    corrections = json.loads(corrections_path.read_text()) if corrections_path.exists() else {}
    require(corrections == manifest.get('rotation_corrections', {}) and set(corrections) <= set(bom), 'Rotation correction manifest mismatch')
    netlist = ET.parse(release / 'raw/netlist.xml')
    schematic = {c.get('ref'): c for c in netlist.findall('.//components/comp')}
    expected_nets = collections.defaultdict(dict)
    for net in netlist.findall('.//nets/net'):
        for node in net.findall('node'):
            expected_nets[node.get('ref')][node.get('pin')] = net.get('name')
    net_names = {n[1]: n[2] for n in nodes(board, 'net')}
    expected_rotations = population.get('cpl_rotations', {})
    require(set(expected_rotations) == set(corrections) or 'cpl_rotations' not in population,
            'Rotation corrections differ from manufacturing/population.json')
    for ref, angle in expected_rotations.items():
        require(math.isclose(float(cpl[ref]['Rotation']), angle, abs_tol=.0001), 'Wrong rotation: ' + ref)
    tht = {}
    technology = collections.Counter()
    for ref, row in cpl.items():
        fp = footprints[ref]
        require(fp[1] == expected[ref]['Footprint'], 'Snapshot footprint mismatch')
        attrs = nodes(fp, 'attr')
        require(not attrs or not {'dnp', 'exclude_from_bom', 'exclude_from_pos_files'} & set(attrs[0][1:]), 'Excluded fitted component')
        comp = schematic[ref]
        fields = {f.get('name'): f.text for f in comp.findall('./fields/field')}
        require(fields.get('LCSC Part') == bom[ref], 'Schematic identity differs: ' + ref)
        require(comp.findtext('footprint') == fp[1], 'Schematic footprint differs')
        at = only(fp, 'at')
        require(abs(float(row['Mid X'].removesuffix('mm')) - (float(at[1]) - ox)) < .0001, 'Wrong X: ' + ref)
        require(abs(float(row['Mid Y'].removesuffix('mm')) - (oy - float(at[2]))) < .0001, 'Wrong Y: ' + ref)
        rotation = float(at[3]) % 360 if len(at) > 3 else 0
        require(math.isclose(float(raw[ref]['Rot']) % 360, rotation, abs_tol=.0001), 'Raw rotation mismatch')
        side = 'Top' if only(fp, 'layer')[1] == 'F.Cu' else 'Bottom'
        correction = corrections.get(ref)
        if correction:
            require(correction['lcsc'] == bom[ref] and correction['footprint'] == fp[1] and correction['side'] == side
                    and math.isclose(rotation, correction['expected_native_degrees'], abs_tol=.0001),
                    'Stale rotation correction: ' + ref)
            rotation = (rotation + correction['offset_degrees']) % 360
        require(math.isclose(float(row['Rotation']), rotation, abs_tol=.0001), 'Wrong rotation: ' + ref)
        require(row['Layer'] == side, 'Wrong side: ' + ref)
        mounting = 'THT' if any(p[2] == 'thru_hole' for p in nodes(fp, 'pad')) else 'SMD'
        technology[mounting] += 1
        if mounting == 'THT':
            tht[ref] = bom[ref]
        for pad in nodes(fp, 'pad'):
            net = nodes(pad, 'net')
            if net:
                name = net[0][2] if len(net[0]) > 2 else net_names.get(net[0][1], net[0][1])
                require(name == expected_nets[ref].get(pad[1]), 'Snapshot pad net mismatch: ' + ref)
    if not legacy:
        review = rows(release / 'pcb/through-hole-review.csv')
        require(len(review) == len(tht) and {r['Designator']: r['LCSC Part'] for r in review} == tht,
                'Through-hole review differs from BOM')
    require(dict(technology) == manifest['population']['technology'], 'Technology count differs')
    excluded = [r['Designator'] for r in rows(release / 'pcb/excluded.csv')]
    require(set(excluded) == set(footprints) - set(bom), 'Exclusion list differs')
    require(excluded == population['excluded_pcb_features'], 'Exclusions differ from manufacturing/population.json')
    for name in ['drc', 'erc']:
        report = json.loads((release / f'checks/{name}.json').read_text())
        findings = [v for s in report['sheets'] for v in s['violations']] if name == 'erc' else sum((report[k] for k in ['violations', 'unconnected_items', 'schematic_parity']), [])
        require(not findings, 'Nonzero ' + name)

    gerber_zip = release / 'pcb/zudo-bus-gerbers.zip'
    files = list((release / 'pcb/gerbers').iterdir())
    with zipfile.ZipFile(gerber_zip) as archive:
        require(archive.testzip() is None, 'Corrupt Gerber archive')
        require(sorted(archive.namelist()) == sorted(p.name for p in files), 'Archive member mismatch')
        for path in files:
            require(archive.read(path.name) == path.read_bytes(), 'Stale archived layer')
            if path.suffix != '.gbrjob':
                require(('M30' if path.suffix == '.drl' else 'M02*') in path.read_text(), 'Incomplete fabrication file')
        if not legacy:
            check_stackup(manifest, before, board, archive)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        stack = LayerStack.open(gerber_zip)
    parser_warnings = [neutral_warning(str(w.message)) for w in caught if not issubclass(w.category, ResourceWarning)]
    require(all('G90 header statement found after end of header' in w for w in parser_warnings), 'Unexpected Gerber parser warning: ' + str(parser_warnings))
    require(len(stack.copper_layers) == 2, 'Expected two copper layers')
    require(stack.drill_pth is not None and stack.drill_npth is not None, 'Missing separate drill files')
    inventory = json.loads((release / 'source/components/placements.json').read_text())
    expected_pth = []
    for group in inventory.values():
        for part in group:
            for pad in part['pads']:
                if pad['drill_mm']:
                    x, y = pad['xy_mm']
                    expected_pth.append((x - ox, oy - y, pad['drill_mm']))
    for via in nodes(board, 'via'):
        at = only(via, 'at')
        expected_pth.append((float(at[1]) - ox, oy - float(at[2]), float(only(via, 'drill')[1])))
    expected_npth, cutouts = [], {}
    for ref, fp in footprints.items():
        at = only(fp, 'at')
        if not ref.startswith('H'):
            require(all(pad[2] != 'np_thru_hole' for pad in nodes(fp, 'pad')), 'Unexpected non-plated hole: ' + ref)
            if points := cutout_points(ref, fp, ox, oy):
                cutouts[ref] = points
            continue
        for pad in nodes(fp, 'pad'):
            require(pad[2] == 'np_thru_hole' and list(map(float, only(pad, 'at')[1:3])) == [0, 0], 'Unexpected mounting-hole geometry')
            expected_npth.append((float(at[1]) - ox, oy - float(at[2]), float(only(pad, 'drill')[1])))
    for drill, expected_hits in [(stack.drill_pth, expected_pth), (stack.drill_npth, expected_npth)]:
        actual_hits = [(o.x, o.y, o.aperture.diameter) for o in drill.objects]
        require(len(actual_hits) == len(expected_hits), 'Drill count differs from PCB')
        # KiCad's metric Excellon export quantizes positions and tools to 0.001 mm.
        require(all(abs(a - e) <= tolerance for actual, expected_hit in zip(sorted(actual_hits), sorted(expected_hits))
                    for a, e, tolerance in zip(actual, expected_hit, [.000501, .000501, .000501])),
                'Drill locations or diameters differ from PCB')
    width, height = stack.outline.size('mm')
    require(all(abs(a - b) < .11 for a, b in zip((width, height), population['outline_mm'])), 'Wrong outline size')
    slotted = population['slotted_edge_and_cover']
    endpoints = {(round(getattr(o, x), 4), round(getattr(o, y), 4))
                 for o in stack.outline.objects for x, y in [('x1', 'y1'), ('x2', 'y2')] if hasattr(o, x)}
    if slotted:
        for x, y in [(190, 2), (200, 2), (190, 4), (200, 4), (190, 35), (200, 35), (190, 37), (200, 37)]:
            require((round(x - ox, 4), round(oy - y, 4)) in endpoints, 'Missing slot vertex in exported outline')
    else:
        board_w, board_h = population['outline_mm']
        left, top = population.get('outline_origin_mm', [0, 0])
        corners = [(x - ox, oy - y) for x in (left, left + board_w) for y in (top, top + board_h)]
        wanted = corners * 2 + [p for points in cutouts.values() for p in points]
        actual = [(getattr(o, x), getattr(o, y)) for o in stack.outline.objects for x, y in [('x1', 'y1'), ('x2', 'y2')]]
        require(len(actual) == len(wanted), 'Outline is not a rectangle with the LED cutouts')
        for point in wanted:
            nearest = min(actual, key=lambda p: math.dist(p, point))
            require(math.dist(nearest, point) <= .001, 'Outline or cutout differs from PCB')
            actual.remove(nearest)
    for side in ['top', 'bottom']:
        svg = str(stack.to_pretty_svg(side=side))
        (release / f'pcb/gerber-{side}.svg').write_text(svg)
        (release / f'pcb/gerber-{side}.png').write_bytes(resvg_py.svg_to_bytes(svg_string=svg, width=2600, dpi=96))

    if slotted:
        cover = release / 'jlc3dp/faston-cover-v2.stl'
        fit = json.loads((release / 'jlc3dp/fit-report.json').read_text())
        require(fit['pcb_sha256'] == manifest['source_hashes']['zudo-bus.kicad_pcb'], 'Stale cover fit report')
        require(digest(cover) == fit['meshes']['cover']['sha256'], 'Cover hash differs')
        mesh = trimesh.load_mesh(cover)
        require(mesh.is_watertight and mesh.is_winding_consistent and len(mesh.split()) == 1 and mesh.volume > 0, 'Invalid cover STL')
        require(all(abs(a - b) < .001 for a, b in zip(mesh.extents, [24.5, 34.2, 15])), 'Cover scale differs')
    else:
        require(not (release / 'jlc3dp').exists(), 'Unexpected cover files')
    result = {'bom_cpl_identity': 'PASS', 'source_and_snapshot_hashes': 'PASS', 'snapshot_geometry_preserved': 'PASS',
              'coordinates_sides_rotations': 'PASS', 'pad_net_mapping': 'PASS', 'gerber_zip_parse': 'PASS',
              **({'edge_slots': 'PASS', 'cover_mesh': 'PASS'} if slotted else {'rectangular_outline': 'PASS'}),
              'separate_plated_nonplated_drills': 'PASS',
              'drill_positions_and_diameters': 'PASS', 'drill_counts': {'PTH': len(expected_pth), 'NPTH': len(expected_npth)}, **({'milled_cutouts': sorted(cutouts)} if cutouts else {}),
              'excellon_position_comparison_tolerance_mm': .000501,
              'excellon_tool_comparison_tolerance_mm': .000501,
              'outline_bounds_mm_including_stroke': [width, height], 'population': manifest['population'],
              'erc_findings': 0, 'drc_findings': 0, 'schematic_parity': 0, 'unconnected': 0,
              'parser_warnings': parser_warnings, 'vendor_placement_preview_reviewed': False,
              **correction_report(corrections),
              'physical_hardware_tested': False}
    if not legacy:
        result.update(finished_copper_mm=manifest['board']['finished_copper_mm'], bundle_references='PASS')
    (release / 'checks/independent-validation.json').write_text(json.dumps(result, indent=2) + '\n')
    return result


def package(release):
    manifest = json.loads((release / 'manifest.json').read_text())
    counts = manifest['population']
    corrections = ''.join(
        f'''{ref} includes the {'user-confirmed' if user_confirmed(c) else 'vendor-table'} +{c['offset_degrees']:g}-degree JLCPCB correction (native {c['expected_native_degrees']:g} to
CPL {(c['expected_native_degrees'] + c['offset_degrees']) % 360:g} degrees). Do not rotate {ref} another {c['offset_degrees']:g} degrees after uploading this CPL.

''' for ref, c in sorted(manifest.get('rotation_corrections', {}).items()))
    # September packages carry JP1 and keep their released README wording byte-for-byte.
    caveats = ('Review connector soldering, existing\nland-pattern caveats, all vendor placements and the missing JP1 mating shunt.'
               if 'JP1' in manifest.get('placements', {}) else
               'Review connector soldering, land-pattern\ncaveats and every vendor placement preview.')
    cover = ('''Upload separately to JLC3DP:
- One-piece resin cover: jlc3dp/faston-cover-v2.stl (millimetres, 100% scale)

''' if (release / 'jlc3dp').exists() else '')
    claim = 'physical cover fit test' if cover else 'physical case-fit test'
    # Packages before r6 keep their released README wording byte-for-byte.
    readiness = ('Ready for a prototype order with the options in ORDER-NOTES.md. No order has been placed.'
                 if manifest.get('order_ready') else
                 'Stock, order quantities, final material choices and checkout remain unconfirmed.')
    (release / 'README.md').write_text(f'''# zudo-bus prototype order files

Read ORDER-NOTES.md before checkout. This is an untested prototype package.

Upload to JLCPCB:
- PCB: pcb/zudo-bus-gerbers.zip
- Assembly BOM: pcb/bom.csv
- Assembly placements: pcb/cpl.csv

{cover}The outer ZIP is a handoff bundle, not a Gerber upload. Assembly includes all
{counts['parts']} fitted parts ({counts['bom_lines']} purchasing lines). {caveats}
{readiness}

{corrections}Checks and previews are included. No electrical/thermal qualification or
{claim} is claimed. SHA256SUMS covers every packaged file.
''')
    files = [p for p in sorted(release.rglob('*')) if p.is_file() and p.name != 'SHA256SUMS' and p.name != '.DS_Store'
             and not p.name.endswith(('.kicad_prl', '.lck'))]
    sums = release / 'SHA256SUMS'
    sums.write_text(''.join(digest(p) + '  ' + str(p.relative_to(release)) + '\n' for p in files))
    bundle = release.parent / f'zudo-bus-order-{release.name}.zip'
    write_zip(bundle, [(str(path.relative_to(release)), path) for path in files + [sums]])
    with zipfile.ZipFile(bundle) as archive:
        require(archive.testzip() is None, 'Corrupted handoff ZIP')
        for path in files + [sums]:
            require(archive.read(str(path.relative_to(release))) == path.read_bytes(), 'Handoff content differs')
    return bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release', type=Path)
    parser.add_argument('--package', action='store_true')
    parser.add_argument('--archived', action='store_true', help='verify a released package against its own SHA256SUMS and snapshot')
    parser.add_argument('--population', type=Path, default=POPULATION, help='reviewed population config (tests only)')
    args = parser.parse_args()
    release = args.release.resolve()
    guard_archive(release)
    result = verify(release, args.archived, args.population.resolve())
    print(json.dumps(result, indent=2))
    if args.package:
        print('Packaged:', package(release))


if __name__ == '__main__':
    main()
