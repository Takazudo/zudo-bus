#!/usr/bin/env python3
"""Check the board, its legs, parts, plugs and terminal wires against the zudo-case envelope.

Run with KiCad's Python (pcbnew 10.x):

    /usr/bin/python3 scripts/check-case-fit.py [BOARD.kicad_pcb] [--json OUT]

The board hangs component side down on the printed legs of mechanical/adhesive-leg/spec.json. Parts, plugs
and wires are below it, solder ends and screw heads above it. Case data and assumed plug, wire, lead, screw
and tape allowances are in mechanical/case-fit.json. Every volume is an axis-aligned box. Two boards are
placed in each case, flat across the width, and every board is also tried turned by 180 degrees.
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


def pad_points(fp):
    boxes = [pad.GetBoundingBox() for pad in fp.Pads()]
    return [(pcb.ToMM(x), pcb.ToMM(y)) for box in boxes for x, y in
            ((box.GetLeft(), box.GetTop()), (box.GetRight(), box.GetBottom()))]


def square(x, y, side):
    return x - side / 2, x + side / 2, y - side / 2, y + side / 2


def board_volumes(board, codes, spec, leg):
    """Boxes (x0, x1, y0, y1, z0, z1) of a board that hangs component side down.

    The board centre is at x = y = 0 and the component face, where the legs seat, at z = 0. Seen from above,
    X is mirrored against KiCad and Y points up.
    """
    edge = board.GetBoardEdgesBoundingBox()
    stroke = max(d.GetWidth() for d in board.GetDrawings() if d.GetLayer() == pcb.Edge_Cuts)
    width, height = pcb.ToMM(edge.GetWidth() - stroke), pcb.ToMM(edge.GetHeight() - stroke)
    cx, cy = pcb.ToMM(edge.GetCenter().x), pcb.ToMM(edge.GetCenter().y)
    top = pcb.ToMM(board.GetDesignSettings().GetBoardThickness())
    volumes = {'PCB': (-width / 2, width / 2, -height / 2, height / 2, 0, top)}

    def flipped(points):
        return bounds([(cx - x, cy - y) for x, y in points])

    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref.startswith('H'):
            position = fp.GetPosition()
            x, y = cx - pcb.ToMM(position.x), cy - pcb.ToMM(position.y)
            base, pole, seat = leg['base'], leg['pole'], leg['seat_height_mm']
            fillet = pole['root_fillet_radius_mm']
            shoulder = -seat + base['thickness_mm']
            volumes[ref + ' leg base'] = (*square(x, y, base['width_mm']), -seat, shoulder)
            volumes[ref + ' leg fillet'] = (*square(x, y, pole['diameter_mm'] + 2 * fillet), shoulder, shoulder + fillet)
            volumes[ref + ' leg pole'] = (*square(x, y, pole['diameter_mm']), shoulder + fillet, 0)
            head = spec['screw_head_mm']
            volumes[ref + ' screw head'] = (*square(x, y, head['diameter']), top, top + head['height'])
            continue
        if ref not in codes:
            continue
        tall = spec['part_height_mm'].get(codes[ref], spec['default_height_mm'])
        header = codes[ref] == 'C4749189'
        x0, x1, y0, y1 = flipped(part_points(fp))
        outward = 1 if y0 + y1 > 0 else -1
        if header:
            # The plastic is wider than the pin field behind it, and a leg stands in the corner between them.
            px0, px1, py0, py1 = flipped(pad_points(fp))
            behind = [y for g in fp.GraphicalItems() if g.GetLayer() == pcb.F_Fab and g.GetClass() == 'PCB_SHAPE'
                      for y in (cy - pcb.ToMM(g.GetBoundingBox().GetTop()), cy - pcb.ToMM(g.GetBoundingBox().GetBottom()))]
            volumes[ref + ' pins'] = (px0, px1, py0, py1, -tall, 0)
            y0, y1 = (min(behind), y1) if outward > 0 else (y0, max(behind))
        volumes[ref] = (x0, x1, y0, y1, -tall, 0)
        if codes[ref] not in ('C4749189', 'C8465'):
            continue
        volumes[ref + ' leads'] = (*flipped(pad_points(fp)), top, top + spec['lead_above_mm'])
        reach = spec['plug_mm']['reach'] if header else spec['wire_reach_mm']
        if header:
            mid = (x0 + x1) / 2
            x0, x1 = mid - spec['plug_mm']['width'] / 2, mid + spec['plug_mm']['width'] / 2
        span = (y1, y1 + reach) if outward > 0 else (y0 - reach, y0)
        volumes[ref + (' plug' if header else ' wires')] = (x0, x1, *span, -tall, 0)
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


def check(board, codes, spec, leg):
    size, volumes = board_volumes(board, codes, spec, leg)
    legs = {n: v for n, v in volumes.items() if ' leg ' in n}
    others = {n: v for n, v in volumes.items() if n not in legs and n != 'PCB' and not n.endswith('screw head')}
    result = {'board_mm': size, 'volumes': len(volumes), 'cases': {'board alone': {'legs': {'parts': nearest(legs, others)}}}}
    above = ('leads', 'screw head')
    for case_name, case in spec['cases'].items():
        fixed = case_boxes(case)
        # Without tape the parts come closest to the floor. With tape the board comes closest to the side frame.
        low = case['floor_top_z'] + leg['seat_height_mm']
        rows = {}
        for turned in (False, True):
            placed = [place(volumes, y, low, turned) for y in case['board_centres_y']]
            raised = [place(volumes, y, low + spec['tape_max_mm'], turned) for y in case['board_centres_y']]
            for y, boxes, lifted in zip(case['board_centres_y'], placed, raised):
                key = f"y={y:+d}{' turned' if turned else ''}"
                sides = {n: o for n, o in fixed.items() if n not in ('floor', 'side frame')}
                rows[key] = {'side_parts': min(nearest(boxes, sides), nearest(lifted, sides)),
                             'floor': nearest({n: b for n, b in boxes.items() if ' leg ' not in n}, {'floor': fixed['floor']}),
                             'side_frame': nearest({n: b for n, b in lifted.items() if n.endswith(above)},
                                                   {'side frame': fixed['side frame']})}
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
    leg = json.loads((ROOT / 'mechanical/adhesive-leg/spec.json').read_text())
    result = check(pcb.LoadBoard(str(args.board)), codes, spec, leg)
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
