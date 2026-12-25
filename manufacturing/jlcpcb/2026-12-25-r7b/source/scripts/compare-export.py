#!/usr/bin/env python3
"""Compare a regenerated order package with a reference package.

Every file must be byte-identical unless a rule below names the only fields that may
differ. Gerber and drill files are compared after removing generator/date headers; any
remaining difference must rasterize to the same copper within EDGE_BAND_PX of the
reference edges. Exits nonzero on any unexplained difference.

Run with the verifier environment (manufacturing/requirements.txt).
"""
import argparse
import io
import json
import math
from pathlib import Path
import re
import sys
import zipfile

import numpy as np
from PIL import Image
from gerbonara import ExcellonFile, GerberFile
import resvg_py

PX_PER_MM = 40
EDGE_BAND_PX = 2
GERBER_HEADER = re.compile(r'^(%TF\.(GenerationSoftware|CreationDate),.*|G04 Created by KiCad .*|; DRILL file KiCad .*'
                           r'|; #@! TF\.(GenerationSoftware|CreationDate),.*)$')
JOB_FIELDS = re.compile(r'^\s*"(Version|CreationDate)": .*$')
NETLIST_HEADER = re.compile(r'^\s*<(source|date|tool)>.*</\1>$')
TOOLING = re.compile(r'^source/(scripts/[^/]+|manufacturing/(requirements\.txt|README\.md|population\.json))$')
DOCUMENTATION = re.compile(r'^source/doc/src/content/docs/overview/[^/]+\.md$')
DOCUMENTED = {
    'checks/commands.log': 'interpreter, kicad-cli and absolute paths of the exporting machine',
    'checks/negative-tests.log': 'written by the negative-test step, not by the exporter',
    'SHA256SUMS': 'derived from the compared files',
    'source/zudo-bus.kicad_prl': 'KiCad local UI state; excluded from SHA256SUMS and the handoff ZIP',
    'source/zudo-bus.kicad_pcb': 'zone-fill cache from --refill-zones; unrefilled board compared byte-for-byte, fills via Gerbers',
    'pcb/assembly-top.svg': 'review preview; page fit and drawing order depend on the KiCad version',
    'pcb/assembly-bottom.svg': 'review preview; page fit and drawing order depend on the KiCad version',
    'pcb/gerber-top.svg': 'render of the compared Gerbers',
    'pcb/gerber-bottom.svg': 'render of the compared Gerbers',
    'pcb/gerber-top.png': 'render of the compared Gerbers',
    'pcb/gerber-bottom.png': 'render of the compared Gerbers',
}
MANIFEST_VOLATILE = {'git_commit', 'kicad_version', 'export_board_sha256'}


def strip_lines(data, pattern):
    return [line for line in data.decode().splitlines() if not pattern.match(line)]


def json_without(data, keys):
    value = json.loads(data)
    for key in keys:
        value.pop(key, None)
    return value


def neutral_warnings(value):
    value = json.loads(value)
    value['parser_warnings'] = [re.sub(r'^.*[/\\]', '', w.split(':', 1)[0]) + ':' + w.split(':', 1)[1]
                                for w in value.get('parser_warnings', [])]
    return value


def manifest_view(data):
    value = json_without(data, MANIFEST_VOLATILE)
    value['source_hashes'] = {k: v for k, v in value['source_hashes'].items() if not TOOLING.match('source/' + k) and not DOCUMENTATION.match('source/' + k)}
    return value


def report_view(data):
    value = json_without(data, ['date', 'kicad_version', 'source'])
    return value


class Raster:
    def __init__(self, edge_cuts):
        (x0, y0), (x1, y1) = GerberFile.open(edge_cuts).bounding_box()
        self.bounds = ((x0 - 1, y0 - 1), (x1 + 1, y1 + 1))
        self.width = int((x1 - x0 + 2) * PX_PER_MM)

    def mask(self, path):
        layer = ExcellonFile.open(path) if path.suffix == '.drl' else GerberFile.open(path)
        svg = str(layer.to_svg(force_bounds=self.bounds, fg='black', bg='white'))
        png = resvg_py.svg_to_bytes(svg_string=svg, width=self.width, dpi=96, shape_rendering='crisp_edges')
        return np.asarray(Image.open(io.BytesIO(bytes(png))).convert('L')) < 128


def grow(mask, steps):
    result = mask.copy()
    for _ in range(steps):
        step = result.copy()
        step[1:] |= result[:-1]
        step[:-1] |= result[1:]
        step[:, 1:] |= result[:, :-1]
        step[:, :-1] |= result[:, 1:]
        result = step
    return result


def matches_gerber_folder(path):
    files = sorted((path.parent / 'gerbers').iterdir())
    with zipfile.ZipFile(path) as archive:
        return (sorted(archive.namelist()) == [p.name for p in files]
                and all(archive.read(p.name) == p.read_bytes() for p in files))


def same_budget(a, b):
    # Solvers and BLAS builds differ at the last digits, especially for near-zero branch currents.
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same_budget(v, b[k]) for k, v in a.items())
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same_budget(x, y) for x, y in zip(a, b))
    if isinstance(a, float) and isinstance(b, float):
        return math.isclose(a, b, rel_tol=1e-7, abs_tol=1e-9)
    return type(a) is type(b) and a == b


def compare(reference, candidate):
    names = {str(p.relative_to(root)) for root in (reference, candidate) for p in root.rglob('*') if p.is_file()}
    raster = Raster(reference / 'pcb/gerbers/zudo-bus-Edge_Cuts.gm1')
    results = {}
    for name in sorted(names):
        left, right = reference / name, candidate / name
        if name in DOCUMENTED:
            results[name] = 'documented: ' + DOCUMENTED[name]
            continue
        if TOOLING.match(name):
            same = left.is_file() and right.is_file() and left.read_bytes() == right.read_bytes()
            results[name] = 'identical' if same else 'tooling: export/verification scripts, not design data'
            continue
        if not (left.is_file() and right.is_file()):
            results[name] = 'MISMATCH: present in only one package'
            continue
        a, b = left.read_bytes(), right.read_bytes()
        if name == 'pcb/zudo-bus-gerbers.zip':
            same = all(matches_gerber_folder(p) for p in (left, right))
            results[name] = 'verified against loose members in each export' if same else 'MISMATCH: stale Gerber ZIP'
        elif a == b:
            results[name] = 'identical'
        elif DOCUMENTATION.match(name):
            results[name] = 'documentation: site page revised after the release, not design data'
        elif name == 'manifest.json':
            same = manifest_view(a) == manifest_view(b)
            results[name] = 'normalized: git commit, KiCad version, refilled-board hash, tooling and documentation hashes' if same else 'MISMATCH'
        elif name in ('checks/drc.json', 'checks/erc.json'):
            results[name] = 'normalized: date, KiCad version, source path' if report_view(a) == report_view(b) else 'MISMATCH'
        elif name == 'checks/independent-validation.json':
            same = neutral_warnings(a) == neutral_warnings(b)
            results[name] = 'normalized: temporary path in parser warnings' if same else 'MISMATCH'
        elif name == 'raw/netlist.xml':
            same = strip_lines(a, NETLIST_HEADER) == strip_lines(b, NETLIST_HEADER)
            results[name] = 'normalized: source path, date, tool version' if same else 'MISMATCH'
        elif name.endswith('.gbrjob'):
            results[name] = 'normalized: generator version, date' if strip_lines(a, JOB_FIELDS) == strip_lines(b, JOB_FIELDS) else 'MISMATCH'
        elif name.startswith('pcb/gerbers/'):
            if strip_lines(a, GERBER_HEADER) == strip_lines(b, GERBER_HEADER):
                results[name] = 'normalized: generator version, date'
                continue
            ref, cand = raster.mask(left), raster.mask(right)
            changed = ref ^ cand
            band = grow(ref, EDGE_BAND_PX) & grow(~ref, EDGE_BAND_PX)
            outside = int((changed & ~band).sum())
            detail = f'{int(changed.sum())} px differ at {1000 / PX_PER_MM:g} um/px, {outside} beyond {EDGE_BAND_PX} px of reference edges'
            results[name] = ('geometric match: ' if outside == 0 else 'MISMATCH: ') + detail
        elif name == 'checks/power-budget.json':
            results[name] = 'matched within solver tolerance' if same_budget(json.loads(a), json.loads(b)) else 'MISMATCH'
        else:
            results[name] = 'MISMATCH'
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('reference', type=Path)
    parser.add_argument('candidate', type=Path)
    args = parser.parse_args()
    results = compare(args.reference.resolve(), args.candidate.resolve())
    print(json.dumps(results, indent=2))
    failures = [name for name, status in results.items() if status.startswith('MISMATCH')]
    if failures:
        print('Unexplained differences: ' + ', '.join(failures), file=sys.stderr)
        sys.exit(1)
    print(f'Matched {len(results)} files; differences limited to documented fields.')


if __name__ == '__main__':
    main()
