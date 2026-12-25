#!/usr/bin/env python3
"""Check that people can read the silkscreen on both faces of a board that is mounted component side down.

Every part is labelled, nothing is hidden under screws or on holes, every header has its -12 V stripe on both
faces, and the LEDs stand at a long edge with their voltage on both faces.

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
LED_EDGE_LIMIT = 4.0  # farthest the light opening of an LED may sit from the board edge, in mm
STRIPE_MIN_WIDTH = 2.5  # the red wire side of a 1.27 mm pitch ribbon stays recognisable at this width, in mm
STRIPE_EDGE_LIMIT = 1.0  # the stripe must run out to the board edge, in mm
STRIPE_FILL = {pcb.F_SilkS: 0.95, pcb.B_SilkS: 0.6}  # inked share between the plastic or pads and the edge; the back carries text
TERMINAL_HEIGHT = 1.5  # rail names and P references at the screw terminals
RAILS = ('GND', '+12V', '-12V', '+5V')
OWN_PART_LIMIT = 3.0  # farthest a designator may sit from its own part, in mm; the rail names come first at P1-P8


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
        elif layer == pcb.B_SilkS and ref.startswith('LED'):
            yield from ((ref, outlines[ref], rail) for number, _, rail in pads if rail in RAILS and rail != 'GND')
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


def edge_box(board):
    stroke = max(d.GetWidth() for d in board.GetDrawings() if d.GetLayer() == pcb.Edge_Cuts) / 2
    box = board.GetBoardEdgesBoundingBox()
    return tuple(pcb.ToMM(v) for v in (box.GetLeft() + stroke, box.GetTop() + stroke, box.GetRight() - stroke, box.GetBottom() - stroke))


def filled_ink(board, layer):
    ink = pcb.SHAPE_POLY_SET()
    for d in board.GetDrawings():
        if d.GetClass() == 'PCB_SHAPE' and d.GetLayer() == layer and d.IsSolidFill():
            d.TransformShapeToPolygon(ink, layer, 0, pcb.FromMM(0.005), pcb.ERROR_INSIDE)
    ink.Simplify()
    return ink


def box_poly(x0, y0, x1, y1):
    poly = pcb.SHAPE_POLY_SET()
    poly.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        poly.Append(pcb.FromMM(x), pcb.FromMM(y))
    return poly


def inked_share(ink, *corners):
    window = box_poly(*corners)
    whole = window.Area()
    window.BooleanIntersection(ink)
    return window.Area() / whole


def stripe_problems(board, parts):
    """The stripe shows the red wire of the ribbon: over both -12 V pads and out to the edge, and over no other pad."""
    problems = []
    _, top, _, bottom = edge_box(board)
    for layer in SILK:
        ink = filled_ink(board, layer)
        for ref in sorted(r for r in parts if r.startswith('J')):
            fp = parts[ref]
            place = f'{ref} on {board.GetLayerName(layer)}'
            centres = [(p, pcb.ToMM(p.GetPosition().x), pcb.ToMM(p.GetPosition().y)) for p in fp.Pads()]
            minus = [(x, y) for p, x, y in centres if rail_of(p.GetNetname()) == '-12V']
            x = minus[0][0]
            ys = [y for _, y in minus]
            upper = sum(ys) / len(ys) < (top + bottom) / 2
            half = STRIPE_MIN_WIDTH / 2
            # The outer pad's own opening ends 1 mm from its centre; on the front the plastic hides the rest.
            band = (x - half, min(ys) - 1.3, x + half, max(ys) + 1.3)
            if inked_share(ink, *band) < 0.25:
                problems.append(f'{place}: no -12 V stripe over pins 1 and 2')
                continue
            if layer == pcb.B_SilkS:
                window = (x - half, top + STRIPE_EDGE_LIMIT, x + half, min(ys) - 1.3) if upper else \
                         (x - half, max(ys) + 1.3, x + half, bottom - STRIPE_EDGE_LIMIT)
            else:
                window = (x - half, top + STRIPE_EDGE_LIMIT, x + half, top + STRIPE_EDGE_LIMIT + 0.5) if upper else \
                         (x - half, bottom - STRIPE_EDGE_LIMIT - 0.5, x + half, bottom - STRIPE_EDGE_LIMIT)
            if inked_share(ink, *window) < STRIPE_FILL[layer]:
                problems.append(f'{place}: the -12 V stripe does not run out to the board edge')
            for p, px, py in centres:
                if rail_of(p.GetNetname()) != '-12V' and inked_share(ink, px - 1, py - 1.2, px + 1, py + 1.2) > 0:
                    problems.append(f'{place}: the -12 V stripe touches pad {p.GetNumber()}')
    return problems


def led_problems(board, parts):
    """The board hangs face down, so an LED must shine through its opening at a long edge and be named on both faces."""
    problems = []
    _, top, _, bottom = edge_box(board)
    for ref in sorted(r for r in parts if r.startswith('LED')):
        cutout = [g.GetBoundingBox() for g in parts[ref].GraphicalItems() if g.GetLayer() == pcb.Edge_Cuts]
        if not cutout:
            problems.append(f'{ref}: no light opening through the board')
            continue
        y = pcb.ToMM(min(c.GetTop() for c in cutout) + max(c.GetBottom() for c in cutout)) / 2
        if min(y - top, bottom - y) > LED_EDGE_LIMIT:
            problems.append(f'{ref}: light opening is {min(y - top, bottom - y):.2f} mm from the nearest long edge')
        rail = next(r for r in (rail_of(p.GetNetname()) for p in parts[ref].Pads()) if r in RAILS and r != 'GND')
        box = outline(parts[ref])
        for layer in SILK:
            names = [rect(d) for d in board.GetDrawings() if d.GetClass() == 'PCB_TEXT' and d.GetLayer() == layer and d.GetText() == rail]
            if min((gap(box, n) for n in names), default=math.inf) > OWN_PART_LIMIT:
                problems.append(f'{ref}: no {rail} name beside it on {board.GetLayerName(layer)}')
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
    problems += rail_problems(board, parts, outlines) + stripe_problems(board, parts) + led_problems(board, parts)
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
            if via.GetClass() == 'PCB_VIA' and touches(shape, via.GetPosition(), via.GetDrillValue() // 2):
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
        print('PASS every part has a readable designator beside it, no text or pin-1 mark under a screw or on a via hole, '
              'and -12 V stripes and LED voltages on both faces')
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
