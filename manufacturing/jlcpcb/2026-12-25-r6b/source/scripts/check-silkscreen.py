#!/usr/bin/env python3
"""Check that people can read the silkscreen: every part labelled, nothing hidden under screws or on holes.

Run with KiCad's Python (pcbnew 10.x):

    /usr/bin/python3 scripts/check-silkscreen.py [BOARD.kicad_pcb]

Native DRC covers text size, stroke, spacing, the board edge and pads. This adds what it cannot see.
"""
import argparse
import math
from pathlib import Path
import sys

import pcbnew as pcb

ROOT = Path(__file__).resolve().parents[1]
SILK = (pcb.F_SilkS, pcb.B_SilkS)
MIN_STROKE = 0.15
MIN_HEIGHT = 1.0
FIXING_RADIUS = 4.04  # keep-out of a 7 mm washer with its tolerances, as in scripts/check-mechanical.py
SAME_TYPE_MARGIN = 0.15  # how much nearer a designator must be to its part than to any part of the same letter, in mm
PART_EDGE_TOLERANCE = 0.1  # ink that only grazes a part's edge stays readable, in mm
TERMINAL_HEIGHT = 1.5  # rail names and P references at the screw terminals
RAILS = ('GND', '+12V', '-12V', '+5V')
OWN_PART_LIMIT = 3.0  # farthest a designator may sit from its own part, in mm; the rail names come first at P1-P8
VIA_EXCEPTIONS = {'C4'}  # The only free spot beside C4; two tented 0.3 mm vias touch the tops of its letters.


def rect(item):
    box = item.GetEffectiveTextShape().BBox() if hasattr(item, 'GetEffectiveTextShape') else item.GetBoundingBox()
    return tuple(pcb.ToMM(v) for v in (box.GetLeft(), box.GetTop(), box.GetRight(), box.GetBottom()))


def gap(a, b):
    return math.hypot(max(0, a[0] - b[2], b[0] - a[2]), max(0, a[1] - b[3], b[1] - a[3]))


def touches(shape, centre, radius):
    return shape.Collide(pcb.SHAPE_CIRCLE(centre, radius), 0)


def kind(ref):
    return ref.rstrip('0123456789')


def outline(fp):
    """Bounding box of the drawn part and its pads."""
    boxes = [rect(p) for p in fp.Pads()] + [rect(g) for g in fp.GraphicalItems()
                                          if g.GetLayer() in SILK and g.GetClass() == 'PCB_SHAPE']
    return tuple(f(v) for f, v in zip((min, min, max, max), zip(*boxes)))


def lies_on(text, fp):
    """The courtyard follows L-shaped parts, which a bounding box would not."""
    area = pcb.SHAPE_POLY_SET(fp.GetCourtyard(pcb.F_CrtYd))
    area.Deflate(pcb.FromMM(PART_EDGE_TOLERANCE), pcb.CORNER_STRATEGY_CHAMFER_ALL_CORNERS, pcb.FromMM(0.005))
    return area.Collide(text.GetEffectiveTextShape(), 0)


def union(a, b):
    return min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])


def rail_of(net):
    return net.split(' ')[0]


def rail_targets(parts, outlines, layer):
    """(name, box, rail) of everything that carries a printed rail name on this face."""
    for ref, fp in parts.items():
        pads = [(p.GetNumber(), rect(p), rail_of(p.GetNetname())) for p in fp.Pads()]
        if ref.startswith('P'):
            yield from ((f'{ref} pin {number}', box, rail) for number, box, rail in pads)
        elif layer == pcb.F_SilkS and ref.startswith('J'):
            yield from ((f'{ref} pin 1', box, rail) for number, box, rail in pads if number == '1')
        elif layer == pcb.F_SilkS and ref.startswith(('LED', 'TP')):
            # The rail name continues the designator, so both count as the target.
            box = union(outlines[ref], rect(fp.Reference()))
            yield from ((ref, box, rail) for number, _, rail in pads if rail in RAILS and (rail != 'GND' or ref.startswith('TP')))


def centre_distance(a, b):
    return math.dist(((a[0] + a[2]) / 2, (a[1] + a[3]) / 2), ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2))


def rail_problems(board, parts, outlines):
    """Every rail name must agree with the pad it stands next to, and every such pad needs its name.

    Terminal names are 1.5 mm high and centred on their pin. Smaller names belong to LEDs, test points and pin 1.
    """
    problems = []
    for layer in SILK:
        names = [(d.GetText(), rect(d), d.GetTextHeight() >= pcb.FromMM(TERMINAL_HEIGHT)) for d in board.GetDrawings()
                 if d.GetClass() == 'PCB_TEXT' and d.GetLayer() == layer and d.GetText() in RAILS]
        targets = [(*target, target[0].startswith('P')) for target in rail_targets(parts, outlines, layer)]
        for terminal, distance in ((True, centre_distance), (False, gap)):
            near = [t[:3] for t in targets if t[3] == terminal]
            text = [n[:2] for n in names if n[2] == terminal]
            if near and not text:
                problems.append(f'no rail names for {near[0][0]} on {board.GetLayerName(layer)}')
                continue
            for target, box, rail in near:
                name, _ = min(text, key=lambda n: distance(box, n[1]))
                if name != rail:
                    problems.append(f'{target}: nearest rail name is {name}, but the pad is {rail}')
            for name, box in text if near else ():
                target, _, rail = min(near, key=lambda t: distance(box, t[1]))
                if name != rail:
                    problems.append(f'{name} at {box[0]:.1f}, {box[1]:.1f}: stands next to {target}, which is {rail}')
    return problems


def check(board):
    problems = []
    holes = [fp for fp in board.GetFootprints() if fp.GetReference().startswith('H')]
    parts = {fp.GetReference(): fp for fp in board.GetFootprints() if not fp.GetReference().startswith('H')}
    outlines = {ref: outline(fp) for ref, fp in parts.items()}
    texts = [(f"{d.GetText()} at {pcb.ToMM(d.GetPosition().x):.1f}, {pcb.ToMM(d.GetPosition().y):.1f}", d)
             for d in board.GetDrawings() if d.GetClass() == 'PCB_TEXT' and d.GetLayer() in SILK]
    ink = list(texts)
    for ref, fp in parts.items():
        field = fp.Reference()
        if not field.IsVisible() or field.GetLayer() not in SILK:
            problems.append(f'{ref}: designator is not on the silkscreen')
            continue
        texts.append((ref, field))
        ink.append((ref, field))
        box = rect(field)
        own = gap(box, outlines[ref])
        nearest = min((gap(box, o), other) for other, o in outlines.items()
                      if other != ref and kind(other) == kind(ref))
        if own > OWN_PART_LIMIT:
            problems.append(f'{ref}: designator is {own:.2f} mm from its part')
        elif nearest[0] - own < SAME_TYPE_MARGIN:
            problems.append(f'{ref}: designator is {own:.2f} mm from its part but {nearest[0]:.2f} mm from {nearest[1]}')
        for shape in fp.GraphicalItems():
            if shape.GetLayer() in SILK and shape.GetClass() == 'PCB_SHAPE':
                if shape.GetWidth() < pcb.FromMM(MIN_STROKE) and not shape.IsSolidFill():
                    problems.append(f'{ref}: outline stroke {pcb.ToMM(shape.GetWidth()):.2f} mm')
                if ref.startswith('J') and shape.IsSolidFill():
                    ink.append((ref + ' pin-1 mark', shape))
    for name, text in texts:
        if text.GetLayer() == pcb.F_SilkS:
            problems += [f'{name}: text lies on {other}' for other, fp in parts.items()
                         if other != name and lies_on(text, fp)]
    problems += rail_problems(board, parts, outlines)
    for name, text in texts:
        if text.GetTextHeight() < pcb.FromMM(MIN_HEIGHT) or text.GetTextThickness() < pcb.FromMM(MIN_STROKE):
            problems.append(f'{name}: text is too small or too thin')
        if text.IsMirrored() != (text.GetLayer() == pcb.B_SilkS):
            problems.append(f'{name}: text is mirrored on the wrong face')
    for name, item in ink:
        shape = item.GetEffectiveTextShape() if hasattr(item, 'GetEffectiveTextShape') else item.GetEffectiveShape()
        for hole in holes:
            if touches(shape, hole.GetPosition(), pcb.FromMM(FIXING_RADIUS)):
                problems.append(f'{name}: within {FIXING_RADIUS} mm of the centre of {hole.GetReference()}')
        for via in board.GetTracks():
            if name not in VIA_EXCEPTIONS and via.GetClass() == 'PCB_VIA' and touches(shape, via.GetPosition(), via.GetDrillValue() // 2):
                p = via.GetPosition()
                problems.append(f'{name}: ink over the via hole at {pcb.ToMM(p.x):.2f}, {pcb.ToMM(p.y):.2f}')
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('board', nargs='?', type=Path, default=ROOT / 'zudo-bus.kicad_pcb')
    args = parser.parse_args()
    problems = check(pcb.LoadBoard(str(args.board)))
    for problem in problems:
        print('FAIL', problem)
    if not problems:
        print('PASS every part has a readable designator beside it; no text or pin-1 mark under a screw or on a via hole')
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
