#!/usr/bin/env python3
"""Read-only r4 release checks, independent of the fresh export and archived tests."""
import ast
import csv
import hashlib
import json
import math
from pathlib import Path
import sys
import zipfile

from jlcpcb_sexpr import nodes, only, sexpr

ROOT = Path(__file__).resolve().parents[1]
RAILS = {'+12V', '-12V', '+5V'}
HEADERS = {f'J{i}' for i in range(101, 109)}
MODES = {'M1': 2.5, 'M2': 3.6, 'M2-T': 4.3}
TRIP = 'PD15 per-rail PTC (3 A trip)'
FAULTS = {TRIP: 3.0, 'PD20 latched trip (~2.1 A)': 2.1,
          '4 A screen (sources outside M1/M2, or a bus PTC trip at 25 C)': 4.0}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_bundle(release, handoff):
    files = {p.relative_to(release).as_posix(): p for p in release.rglob('*') if p.is_file() and p.suffix != '.kicad_prl'}
    sums = files['SHA256SUMS']
    entries = [line.split('  ', 1) for line in sums.read_text().splitlines()]
    hashes = {name: sha for sha, name in entries}
    require(len(hashes) == len(entries) and set(hashes) == set(files) - {'SHA256SUMS'},
            'Incomplete or duplicate checksum entries')
    with zipfile.ZipFile(handoff) as archive:
        require(sorted(archive.namelist()) == sorted(files), 'Handoff members differ')
        for name, path in files.items():
            if path != sums:
                require(digest(path) == hashes[name], f'Checksum mismatch for {name}')
            require(archive.read(name) == path.read_bytes(), f'Stale handoff member {name}')


def check_downloads(release, handoff, public):
    orders = public / 'orders' / release.name
    pairs = [(handoff, orders / handoff.name), (release / 'ORDER-NOTES.md', orders / 'ORDER-NOTES.txt')]
    for name in ['zudo-bus-gerbers.zip', 'bom.csv', 'cpl.csv', 'gerber-top.png', 'gerber-bottom.png']:
        pairs.append((release / 'pcb' / name, orders / name))
    for name in ['faston-cover-v2.stl', 'faston-cover-v2.step', 'faston-cover-fit-assembly.step',
                 'fit-report.json', 'exploded.png', 'fitted.png', 'rails.png', 'underside.png']:
        pairs.append((release / 'jlc3dp' / name, public / 'models/faston-cover' / name))
    for original, download in pairs:
        require(original.read_bytes() == download.read_bytes(), f'Stale public download {download}')


def board_vias(path):
    result = {'GND': set(), '-12V in': set(), **{rail + ' rail': set() for rail in RAILS}}
    for via in nodes(sexpr(path), 'via'):
        net = only(via, 'net')[1]
        if net in result:
            result[net].add(tuple(map(float, only(via, 'at')[1:3])))
    return result


def check_losses(losses, case, limit):
    require(set(losses) == RAILS, f'Missing rail at {case}')
    for rail, row in losses.items():
        require(row['header'] in (HEADERS if case == 'equal' else {case}), f'Wrong header at {case}')
        total = row['copper_v'] + row['parts_v'] + row['return_v']
        require(math.isfinite(total) and math.isclose(total, row['total_v']), f'Loss mismatch on {rail}')
        if limit:
            require(0 <= total <= .2, f'PD15 exceeds bus allowance on {rail} at {case}')


def check_budget(data, geometry):
    require(data['profile'] == 'revised' and data['board'] == 'zudo-bus.kicad_pcb', 'Wrong budget source')
    for weight, thickness in [('2oz', 63.0), ('1oz', 31.5)]:
        copper = data['copper'][weight]
        require(copper['thickness_um'] == thickness, f'Wrong model thickness for {weight}')
        for mode, current in {**MODES, **FAULTS}.items():
            for kind in ['screw', 'faston']:
                screens = copper['screens'][mode][kind]
                require(set(screens) == HEADERS | {'equal'}, f'Incomplete {mode} {kind} screens')
                for case, screen in screens.items():
                    require(math.isclose(screen['return_a'], current), f'Wrong return current for {mode}')
                    if mode in MODES:
                        for sign in ['magnitude', 'signed']:
                            losses = copper['modes'][mode][kind][sign][case]
                            check_losses(losses, case, weight == '2oz' and mode == 'M1')
                    else:
                        check_losses(screen['single_rail_losses'], case, False)
                    vias = [row for row in screen['elements'] if row['kind'] == 'via']
                    require(len(vias) == len(geometry) and {row['net'] for row in vias} == set(geometry),
                            f'Wrong via nets for {mode} {case}')
                    for row in vias:
                        positions = geometry[row['net']]
                        branches = row['branches']
                        require(len(branches) == len(positions) and {tuple(b['at']) for b in branches} == positions,
                                f'Via coordinates differ for {mode} {case} {row["net"]}')
                        peak = max(b['rise_k'] for b in branches)
                        worst = next(b for b in branches if b['rise_k'] >= peak - 1e-9)
                        require(all(worst[k] == row[k] for k in ['at', 'current_a', 'rise_k']),
                                f'Worst via mismatch for {mode} {case} {row["net"]}')


def check_sharing(data, pairs):
    screens = data['copper']['2oz']['screens'][TRIP]
    counts = {'+12V rail': 5, '-12V rail': 3, '+5V rail': 5, '-12V in': 1}
    seen = set()
    for pair in pairs:
        net = pair['net']
        rows = screens[pair['input']][pair['header']]['elements']
        via, = [row for row in rows if row['net'] == net and row['kind'] == 'via']
        currents = {tuple(b['at']): b['current_a'] for b in via['branches']}
        total = 0
        for index in (1, 2):
            point = ast.literal_eval(pair[f'via_{index}_mm'])
            require(point in currents and point not in seen, f'Unknown or repeated via at {point}')
            seen.add(point)
            current = currents[point]
            require(0 < current < 3 and abs(current - float(pair[f'via_{index}_A'])) <= .000501,
                    f'Via sharing mismatch at {point}')
            total += current
        require(math.isclose(total, 3.0, abs_tol=1e-6) and float(pair['total_A']) == 3.0,
                f'Pair does not carry full 3 A on {net}')
        counts[net] -= 1
    require(not any(counts.values()), 'Incomplete r4 via evidence')


def main():
    mfg = ROOT / 'manufacturing'
    name = json.loads((mfg / 'population.json').read_text())['current']['reference_package']
    require(name, 'No current manufacturing reference')
    release = mfg / 'jlcpcb' / name
    handoff = release.parent / f'zudo-bus-order-{name}.zip'
    check_bundle(release, handoff)
    check_downloads(release, handoff, ROOT / 'doc/public')
    board = release / 'raw/zudo-bus-before-refill.kicad_pcb'
    require(digest(board) == digest(ROOT / 'zudo-bus.kicad_pcb'), 'Reference PCB is stale')
    data = json.loads((release / 'checks/power-budget.json').read_text())
    check_budget(data, board_vias(board))
    evidence = release / 'source/manufacturing/r4-via-sharing.tsv'
    require(digest(evidence) == digest(mfg / evidence.name), 'Reference sharing evidence is stale')
    with evidence.open(newline='') as stream:
        check_sharing(data, csv.DictReader(stream, delimiter='\t'))
    print(f'PASS {name} handoff, checksums, public downloads, budget coverage and 14 via pairs')


if __name__ == '__main__':
    try:
        main()
    except (KeyError, OSError, ValueError, zipfile.BadZipFile) as exc:
        sys.exit(f'FAIL {exc}')
