#!/usr/bin/env python3
"""Check the board, parts, plugs and terminal wires against the zudo-case envelope.

Run with KiCad's Python (pcbnew 10.x):

    /usr/bin/python3 scripts/check-case-fit.py [BOARD.kicad_pcb] [--json OUT]

Case data and assumed plug, wire and lead allowances are in mechanical/case-fit.json. Every
volume is an axis-aligned box. Two boards are placed in each case, flat across the width, and
every board is also tried turned by 180 degrees. Volumes that point straight up are not modelled.
The exit status is 1 when any two volumes touch or a volume leaves the case.
"""
import argparse
import csv
import itertools
import json
import math
from pathlib import Path
import sys

import pcbnew as pcb

ROOT = Path(__file__).resolve().parents[1]
FAR = 1000.0


def bounds(points):
    xs, ys = zip(*points)
    return min(xs), max(xs), min(ys), max(ys)


def part_points(fp):
    """Corners of the body drawing and the pads, in board millimetres.

    Silkscreen counts too: the C8465 footprint draws its body only there.
    """
    points = []
    for item in fp.GraphicalItems():
        if item.GetLayer() in (pcb.F_Fab, pcb.B_Fab, pcb.F_SilkS, pcb.B_SilkS) and item.GetClass() == 'PCB_SHAPE':
            box = item.GetBoundingBox()
            points += [(box.GetLeft(), box.GetTop()), (box.GetRight(), box.GetBottom())]
    for pad in fp.Pads():
        box = pad.GetBoundingBox()
        points += [(box.GetLeft(), box.GetTop()), (box.GetRight(), box.GetBottom())]
    return [(pcb.ToMM(x), pcb.ToMM(y)) for x, y in points]


def board_volumes(board, codes, spec):
    """Boxes (x0, x1, y0, y1, z0, z1) with the board centre at x = y = 0 and the PCB underside at z = 0."""
    edge = board.GetBoardEdgesBoundingBox()
    stroke = max(d.GetWidth() for d in board.GetDrawings() if d.GetLayer() == pcb.Edge_Cuts)
    width, height = pcb.ToMM(edge.GetWidth() - stroke), pcb.ToMM(edge.GetHeight() - stroke)
    cx, cy = pcb.ToMM(edge.GetCenter().x), pcb.ToMM(edge.GetCenter().y)
    top = pcb.ToMM(board.GetDesignSettings().GetBoardThickness())
    volumes = {'PCB': (-width / 2, width / 2, -height / 2, height / 2, 0, top)}
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref not in codes:
            continue
        # KiCad Y points down; case Y points up.
        x0, x1, y0, y1 = bounds([(x - cx, cy - y) for x, y in part_points(fp)])
        tall = spec['part_height_mm'].get(codes[ref], spec['default_height_mm'])
        volumes[ref] = (x0, x1, y0, y1, top, top + tall)
        if codes[ref] not in ('C4749189', 'C8465'):
            continue
        volumes[ref + ' leads'] = (x0, x1, y0, y1, -spec['lead_below_mm'], 0)
        reach = spec['plug_mm']['reach'] if codes[ref] == 'C4749189' else spec['wire_reach_mm']
        if codes[ref] == 'C4749189':
            mid = (x0 + x1) / 2
            x0, x1 = mid - spec['plug_mm']['width'] / 2, mid + spec['plug_mm']['width'] / 2
        outward = (y1, y1 + reach) if y0 + y1 > 0 else (y0 - reach, y0)
        name = ref + (' plug' if codes[ref] == 'C4749189' else ' wires')
        volumes[name] = (x0, x1, *outward, top, top + tall)
    return (width, height), volumes


def place(volumes, y, z, turned):
    s = -1 if turned else 1
    return {name: (*sorted((s * v[0], s * v[1])), *(y + e for e in sorted((s * v[2], s * v[3]))), v[4] + z, v[5] + z)
            for name, v in volumes.items()}


def case_boxes(case):
    half = case['inner_width'] / 2
    boxes = {'floor': (-FAR, FAR, -FAR, FAR, -FAR, case['floor_top_z']),
             # The side frame is treated as a ceiling over the whole width.
             'side frame': (-FAR, FAR, -FAR, FAR, case['side_frame_bottom_z'], FAR),
             'left wall': (-FAR, -half, -FAR, FAR, -FAR, FAR), 'right wall': (half, FAR, -FAR, FAR, -FAR, FAR)}
    for item in case['obstacles']:
        low, high = item['abs_y']
        for sx, sy in itertools.product((-1, 1), repeat=2):
            x = sorted((sx * item['min_abs_x'], sx * FAR))
            y = sorted((sy * low, sy * high))
            boxes[f"{item['name']} ({sx:+d}x, {sy:+d}y)"] = (*x, *y, *item.get('z', (-FAR, FAR)))
    return boxes


def gap(a, b):
    """Distance between two boxes; zero when they touch or overlap."""
    return math.sqrt(sum(max(a[i] - b[i + 1], b[i] - a[i + 1], 0) ** 2 for i in (0, 2, 4)))


def nearest(volumes, others):
    return min((round(gap(v, o), 3), name, other) for name, v in volumes.items() for other, o in others.items())


def check(board, codes, spec):
    size, volumes = board_volumes(board, codes, spec)
    result = {'board_mm': size, 'volumes': len(volumes), 'cases': {}}
    for case_name, case in spec['cases'].items():
        fixed = case_boxes(case)
        z = case['floor_top_z'] + spec['standoff_mm']
        rows = {}
        for turned in (False, True):
            placed = [place(volumes, y, z, turned) for y in case['board_centres_y']]
            for y, boxes in zip(case['board_centres_y'], placed):
                key = f"y={y:+d}{' turned' if turned else ''}"
                tall = {n: b for n, b in boxes.items() if not n.endswith('leads')}
                sides = {n: o for n, o in fixed.items() if n not in ('floor', 'side frame')}
                rows[key] = {'side_parts': nearest(boxes, sides),
                             'floor': nearest(boxes, {'floor': fixed['floor']}),
                             'side_frame': nearest(tall, {'side frame': fixed['side frame']})}
            rows['between boards' + (' turned' if turned else '')] = {'other_board': nearest(*placed)}
        result['cases'][case_name] = rows
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('board', nargs='?', type=Path, default=ROOT / 'zudo-bus.kicad_pcb')
    parser.add_argument('--json', type=Path)
    args = parser.parse_args()
    spec = json.loads((ROOT / 'mechanical/case-fit.json').read_text())
    with (ROOT / 'components/bom.csv').open(newline='') as stream:
        codes = {ref.strip(): row['LCSC Part'] for row in csv.DictReader(stream) for ref in row['Designators'].split(',')}
    result = check(pcb.LoadBoard(str(args.board)), codes, spec)
    if args.json:
        args.json.write_text(json.dumps(result, indent=2) + '\n')
    failures = 0
    for name, rows in result['cases'].items():
        for position, screens in rows.items():
            for screen, (distance, item, other) in screens.items():
                failures += distance <= 0
                print(f"{'PASS' if distance > 0 else 'FAIL'} {name} {position} {screen}: {distance:.2f} mm, {item} to {other}")
    width, height = result['board_mm']
    print(f'Board {width:g} x {height:g} mm, {result["volumes"]} volumes, {failures} collision(s)')
    sys.exit(1 if failures else 0)


if __name__ == '__main__':
    main()
