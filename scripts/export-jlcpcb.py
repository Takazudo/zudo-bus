#!/usr/bin/env python3
"""Export a dated prototype order from the working tree without editing the board.

Run with KiCad's Python (pcbnew), then run verify-jlcpcb.py with Gerbonara.
Expected population comes from manufacturing/population.json ('current').
"""
import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

import pcbnew as pcb

from components import natural, footprint_id
from jlcpcb_sexpr import nodes, only, sexpr

ROOT = Path(__file__).resolve().parents[1]
LAYERS = 'F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts,F.Paste,B.Paste'
ZIP_TIMESTAMP = (1980, 1, 1, 0, 0, 0)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(path, fields, rows, **kwargs):
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, **kwargs)
        writer.writeheader()
        writer.writerows(rows)


def write_zip(path, members):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, source in members:
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, source.read_bytes())


def check_stackup(path):
    board = sexpr(path)
    layers = nodes(only(only(board, 'setup'), 'stackup'), 'layer')
    copper = [(layer[1], float(only(layer, 'thickness')[1]))
              for layer in layers if only(layer, 'type')[1] == 'copper']
    require(copper == [('F.Cu', .07), ('B.Cu', .07)], 'Expected 70 µm outer copper on both faces')
    require(float(only(only(board, 'general'), 'thickness')[1]) == 1.6, 'Expected 1.6 mm PCB')


def check_job(path):
    with zipfile.ZipFile(path) as archive:
        job = json.loads(archive.read('zudo-bus-job.gbrjob'))
    specs = job['GeneralSpecs']
    require(specs['LayerNumber'] == 2 and specs['BoardThickness'] == 1.6, 'Gerber job board dimensions differ')
    copper = [(item['Name'], item['Thickness']) for item in job['MaterialStackup'] if item['Type'] == 'Copper']
    require(copper == [('F.Cu', .07), ('B.Cu', .07)], 'Gerber job copper differs from 2 oz order')
    return dict(copper)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    dest = args.output.resolve()
    require(not dest.exists(), 'Refusing to overwrite an existing order snapshot')
    population = json.loads((ROOT / 'manufacturing/population.json').read_text())['current']
    cli = shutil.which('kicad-cli')
    require(cli, 'kicad-cli must be on PATH')
    for sub in ['source', 'raw', 'checks', 'pcb/gerbers', 'jlc3dp']:
        (dest / sub).mkdir(parents=True, exist_ok=True)
    log = dest / 'checks/commands.log'

    def run(command):
        command = [str(a) for a in command]
        result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
        with log.open('a') as stream:
            stream.write('$ ' + ' '.join(command).replace(str(ROOT), '<project>') + '\n' + result.stdout + result.stderr + '\n')
        require(result.returncode == 0, 'Command failed; see checks/commands.log')
        return result.stdout.strip()

    run([sys.executable, ROOT / 'scripts/components.py', '--check'])
    original_hashes = {}

    def snapshot(relative):
        path = ROOT / relative
        original_hashes[str(relative)] = digest(path)
        target = dest / 'source' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)

    for name in ['zudo-bus.kicad_pcb', 'zudo-bus.kicad_sch', 'rail.kicad_sch', 'in-out.kicad_sch', 'zudo-bus.kicad_pro', 'fp-lib-table', 'sym-lib-table',
                 'components/bom.csv', 'components/placements.json', 'components/sources.json', 'components/review-notes.json',
                 'doc/src/content/docs/overview/integration.md', 'doc/src/content/docs/overview/power-budget.md',
                 'doc/src/content/docs/overview/bench-acceptance.md', 'manufacturing/ORDER-NOTES.md',
                 'manufacturing/r4-review.md', 'manufacturing/r4-via-sharing.tsv', 'scripts/jlcpcb_sexpr.py', 'scripts/check-mechanical.py',
                 'scripts/power-budget.py', 'scripts/test-power-budget.py', 'scripts/components.py', 'scripts/check-alternate-population.py',
                 'mechanical/faston-cover/build.py', 'mechanical/faston-cover/parameters.json',
                 'mechanical/faston-cover/requirements.txt', 'scripts/export-jlcpcb.py', 'scripts/verify-jlcpcb.py',
                 'scripts/test-jlcpcb.py', 'manufacturing/requirements.txt', 'manufacturing/README.md',
                 'manufacturing/jlcpcb-rotation-corrections.json', 'manufacturing/population.json',
                 'scripts/compare-export.py', 'scripts/test-archived-packages.py']:
        snapshot(Path(name))
    for folder, pattern in [('symbols', '*.kicad_sym'), ('footprints/kicad', '*.kicad_mod'), ('components/sources', '*.pdf')]:
        for path in sorted((ROOT / folder).rglob(pattern)):
            snapshot(path.relative_to(ROOT))
    board_path = dest / 'source/zudo-bus.kicad_pcb'
    schematic = dest / 'source/zudo-bus.kicad_sch'
    check_stackup(board_path)
    run([sys.executable, ROOT / 'scripts/power-budget.py', '--profile', 'revised', '--json', dest / 'checks/power-budget.json'])
    shutil.copyfile(board_path, dest / 'raw/zudo-bus-before-refill.kicad_pcb')
    run([cli, 'pcb', 'drc', '--refill-zones', '--save-board', '--schematic-parity', '--format', 'json',
         '-o', dest / 'checks/drc.json', board_path])
    drc = json.loads((dest / 'checks/drc.json').read_text())
    require(not any(drc.get(k) for k in ['violations', 'unconnected_items', 'schematic_parity']), 'DRC/parity findings; review before releasing')
    run([cli, 'sch', 'erc', '--format', 'json', '-o', dest / 'checks/erc.json', schematic])
    erc = json.loads((dest / 'checks/erc.json').read_text())
    require(not any(s['violations'] for s in erc['sheets']), 'ERC findings; review before releasing')
    run([cli, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', dest / 'raw/netlist.xml', schematic])

    check_stackup(board_path)
    board = pcb.LoadBoard(str(board_path))
    origin = board.GetDesignSettings().GetAuxOrigin()
    ox, oy = pcb.ToMM(origin.x), pcb.ToMM(origin.y)
    groups = list(csv.DictReader((ROOT / 'components/bom.csv').open()))
    wanted = {}
    raw_bom = []
    for row in groups:
        refs = sorted([r.strip() for r in row['Designators'].split(',')], key=natural)
        require(len(refs) == int(row['Quantity']), 'BOM quantity mismatch')
        for ref in refs:
            require(ref not in wanted, 'Duplicate purchasing reference')
            wanted[ref] = row
        raw_bom.append({'Designator': ','.join(refs), 'Designation': row['MPN'], 'Footprint': row['Footprint'], 'Quantity': len(refs)})
    require(len(wanted) == population['fitted_parts'] and len(groups) == population['bom_lines'],
            'Purchasing population differs from manufacturing/population.json')
    fps = {f.GetReference(): f for f in board.GetFootprints()}
    require(len(fps) == len(list(board.GetFootprints())), 'Duplicate board reference')
    require(set(wanted) <= set(fps), 'Missing assembly footprint')
    excluded, metadata = [], {}
    board_features = {p['reference'] for p in json.loads((ROOT / 'components/placements.json').read_text())['board-features']}
    for ref, fp in sorted(fps.items(), key=lambda item: natural(item[0])):
        if ref not in wanted:
            require(ref in board_features, 'Unregistered exclusion: ' + ref)
            excluded.append({'Designator': ref, 'Reason': 'Fabricated PCB feature, not a purchased component'})
            continue
        require(not fp.IsDNP() and not fp.IsExcludedFromBOM() and not fp.IsExcludedFromPosFiles(), 'Fitted part excluded: ' + ref)
        require(footprint_id(fp) == wanted[ref]['Footprint'], 'Footprint mismatch: ' + ref)
        pos = fp.GetPosition()
        metadata[ref] = {'x_mm': pcb.ToMM(pos.x), 'y_mm': pcb.ToMM(pos.y),
                         'rotation': fp.GetOrientationDegrees() % 360,
                         'side': 'Bottom' if fp.IsFlipped() else 'Top',
                         'technology': 'THT' if any(p.GetDrillSize().x for p in fp.Pads()) else 'SMD',
                         'lcsc': wanted[ref]['LCSC Part']}
    require([e['Designator'] for e in excluded] == population['excluded_pcb_features'],
            'Board-only population differs from manufacturing/population.json')
    write_csv(dest / 'raw/bom.csv', ['Designator', 'Designation', 'Footprint', 'Quantity'], raw_bom, delimiter=';')
    bom = [{'Comment': row['Designation'], 'Designator': row['Designator'], 'Footprint': row['Footprint'],
            'JLCPCB Part #': wanted[row['Designator'].split(',')[0]]['LCSC Part']} for row in raw_bom]
    write_csv(dest / 'pcb/bom.csv', ['Comment', 'Designator', 'Footprint', 'JLCPCB Part #'], bom)
    run([cli, 'pcb', 'export', 'pos', '--format', 'csv', '--units', 'mm', '--use-drill-file-origin', '--exclude-dnp',
         '-o', dest / 'raw/positions.csv', board_path])
    placements = list(csv.DictReader((dest / 'raw/positions.csv').open()))
    corrections = json.loads((ROOT / 'manufacturing/jlcpcb-rotation-corrections.json').read_text())
    require(set(corrections) <= set(wanted), 'Rotation correction targets an unfitted component')
    cpl = []
    for row in placements:
        ref = row['Ref']
        if ref not in wanted:
            continue
        expected = metadata[ref]
        x, y = float(row['PosX']), float(row['PosY'])
        require(abs(x - (expected['x_mm'] - ox)) < 0.0001 and abs(y - (oy - expected['y_mm'])) < 0.0001, 'CPL origin mismatch: ' + ref)
        rotation = float(row['Rot']) % 360
        correction = corrections.get(ref)
        if correction:
            require(correction['lcsc'] == wanted[ref]['LCSC Part'] and correction['footprint'] == wanted[ref]['Footprint']
                    and correction['side'] == row['Side'].capitalize()
                    and abs(rotation - correction['expected_native_degrees']) < .0001,
                    'Rotation correction needs revalidation: ' + ref)
            rotation = (rotation + correction['offset_degrees']) % 360
        # JLCPCB's KiCad 10 guide preserves exported Cartesian PosY; do not reflect it again.
        cpl.append({'Designator': ref, 'Mid X': f'{x:.4f}mm', 'Mid Y': f'{y:.4f}mm',
                    'Layer': row['Side'].capitalize(), 'Rotation': f'{rotation:g}'})
    require(len(cpl) == len(wanted) and {r['Designator'] for r in cpl} == set(wanted), 'BOM/CPL mismatch')
    write_csv(dest / 'pcb/cpl.csv', ['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'], sorted(cpl, key=lambda r: natural(r['Designator'])))
    write_csv(dest / 'pcb/excluded.csv', ['Designator', 'Reason'], excluded)
    write_csv(dest / 'pcb/through-hole-review.csv', ['Designator', 'LCSC Part', 'Process'],
              [{'Designator': ref, 'LCSC Part': item['lcsc'], 'Process': 'Confirm vendor THT assembly and solder profile'}
               for ref, item in metadata.items() if item['technology'] == 'THT'])

    run([sys.executable, ROOT / 'scripts/check-alternate-population.py', dest])
    gerbers = dest / 'pcb/gerbers'
    run([cli, 'pcb', 'export', 'gerbers', '-l', LAYERS, '--use-drill-file-origin', '--subtract-soldermask', '--disable-aperture-macros', '-o', gerbers, board_path])
    run([cli, 'pcb', 'export', 'drill', '--format', 'excellon', '--drill-origin', 'plot', '--excellon-units', 'mm',
         '--excellon-separate-th', '--excellon-oval-format', 'route', '-o', gerbers, board_path])
    require({'.gtl', '.gbl', '.gts', '.gbs', '.gto', '.gbo', '.gm1', '.gtp', '.gbp', '.drl'} <= {p.suffix for p in gerbers.iterdir()}, 'Missing Gerber layer')
    write_zip(dest / 'pcb/zudo-bus-gerbers.zip', [(path.name, path) for path in sorted(gerbers.iterdir())])
    copper_mm = check_job(dest / 'pcb/zudo-bus-gerbers.zip')
    for side, layer in [('top', 'F'), ('bottom', 'B')]:
        run([cli, 'pcb', 'export', 'svg', '--mode-single', '--fit-page-to-board', '--exclude-drawing-sheet',
             '--sketch-pads-on-fab-layers', '-l', f'{layer}.Cu,{layer}.Fab,{layer}.Silkscreen,Edge.Cuts',
             '-o', dest / f'pcb/assembly-{side}.svg', *(['--mirror'] if side == 'bottom' else []), board_path])

    cover_dir = ROOT / 'doc/public/models/faston-cover'
    cover_report = json.loads((cover_dir / 'fit-report.json').read_text())
    require(cover_report['pcb_sha256'] == original_hashes['zudo-bus.kicad_pcb'], 'Cover check is stale for this PCB')
    require(digest(cover_dir / 'faston-cover-v2.stl') == cover_report['meshes']['cover']['sha256'], 'Cover mesh hash mismatch')
    for name in ['faston-cover-v2.stl', 'faston-cover-v2.step', 'faston-cover-fit-assembly.step',
                 'fit-report.json', 'exploded.png', 'underside.png', 'rails.png', 'fitted.png']:
        shutil.copyfile(cover_dir / name, dest / 'jlc3dp' / name)
    shutil.copyfile(ROOT / 'mechanical/faston-cover/README.md', dest / 'jlc3dp/DESIGN-NOTES.md')
    shutil.copyfile(ROOT / 'manufacturing/ORDER-NOTES.md', dest / 'ORDER-NOTES.md')
    require('2 oz (70 µm) finished outer copper' in (dest / 'ORDER-NOTES.md').read_text(), 'Missing 2 oz order specification')
    bounds = board.GetBoardEdgesBoundingBox()
    manifest = {'status': 'prototype quotation and placement review; not production-qualified',
                'created_from': 'current working tree, including uncommitted changes',
                'git_commit': run(['git', 'rev-parse', 'HEAD']), 'kicad_version': run([cli, '--version']),
                'source_hashes': original_hashes, 'export_board_sha256': digest(board_path),
                'source_snapshot_changes': 'KiCad zone refill/save only; raw pre-refill PCB retained; 3D model files omitted',
                'population': {'parts': len(wanted), 'bom_lines': len(bom), 'excluded_pcb_features': len(excluded),
                               'sides': dict(collections.Counter(m['side'] for m in metadata.values())),
                               'technology': dict(collections.Counter(m['technology'] for m in metadata.values()))},
                'board': {'finished_copper_mm': copper_mm, 'layers': board.GetCopperLayerCount(), 'thickness_mm': pcb.ToMM(board.GetDesignSettings().GetBoardThickness()),
                          'outline_mm': [pcb.ToMM(bounds.GetWidth()), pcb.ToMM(bounds.GetHeight())], 'origin_mm': [ox, oy]},
                'placements': metadata, 'coordinate_convention': 'KiCad CSV X-right/Y-up, same plot origin for Gerbers/drills/CPL; no second reflection',
                'rotation_corrections': corrections, 'rotation_review': 'Native KiCad rotations plus the vendor corrections recorded in manufacturing/jlcpcb-rotation-corrections.json. Review every placement in the vendor preview; never apply a recorded correction twice.',
                'erc_findings': 0, 'drc_findings': 0, 'unconnected': 0, 'schematic_parity': 0,
                'stock_checked': False, 'physical_hardware_tested': False, 'order_submitted': False}
    (dest / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    for relative, expected in original_hashes.items():
        require(digest(ROOT / relative) == expected, 'Working source changed during export: ' + relative)
    print(json.dumps(manifest['population'], indent=2))
    print('Export complete. Run verify-jlcpcb.py before using this package.')


if __name__ == '__main__':
    main()
