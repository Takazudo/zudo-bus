#!/usr/bin/env python3
"""Draw the Takazudo Modular lockup on the back silkscreen of zudo-bus.

Run with KiCad's Python (pcbnew 10.x):

    /usr/bin/python3 scripts/silk-logo.py zudo-bus.kicad_pcb

Artwork comes from manufacturing/silkscreen/*.svg, taken from the header of takazudomodular.com.
Every existing back-silkscreen polygon is replaced, so the command can be repeated. Ink thinner
than the JLCPCB 0.15 mm minimum is thickened where it stands. The wordmark is split into two lines
under the logo and drawn larger, relative to it, than on the site so that it stays readable.
KiCad rewrites the .kicad_pro next to the board on save: restore that file from git afterwards.
"""
import argparse
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import numpy as np
import pcbnew as pcb
from scipy.ndimage import distance_transform_edt as distance

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'manufacturing/silkscreen'
MIN_INK = 0.15
MIN_ISLAND = 0.02  # mm2, one 0.15 mm dot
PIXEL = 0.01
LOGO_HEIGHT = 14.0
CAP_HEIGHT = 2.6
CAP_TOP, BASELINE = 583, 2127  # of the wordmark, in its own units
GROUP = 'Takazudo Modular lockup'
# The free area at the MOSFET end, between the header pads and the P1/P2 lettering. The lockup is centred
# there, so both side margins are equal. The heights keep all ink off the via holes.
FREE_X = (11.05, 33.21)
LOGO_TOP = 9.6
LINE_TOPS = (24.6, 28.7)
ERROR = pcb.FromMM(0.005)
CORNERS = pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS


def subpaths(data):
    """Flatten an SVG path that uses M L H V C S Q Z, absolute or relative."""
    tokens = re.findall(r'[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?', data)
    i, x, y, start, command, control = 0, 0.0, 0.0, (0.0, 0.0), '', None
    paths = []

    def take(count):
        nonlocal i
        values = [float(v) for v in tokens[i:i + count]]
        i += count
        return values

    while i < len(tokens):
        if tokens[i].isalpha():
            command = tokens[i]
            i += 1
        kind, relative = command.upper(), command.islower()
        ox, oy = (x, y) if relative else (0.0, 0.0)
        if kind == 'Z':
            x, y = start
            control = None
            continue
        if kind == 'M':
            dx, dy = take(2)
            x, y = start = ox + dx, oy + dy
            paths.append([start])
            command = 'l' if relative else 'L'
            control = None
            continue
        if kind in 'LHV':
            if kind == 'L':
                dx, dy = take(2)
                x, y = ox + dx, oy + dy
            elif kind == 'H':
                x = ox + take(1)[0]
            else:
                y = oy + take(1)[0]
            paths[-1].append((x, y))
            control = None
            continue
        if kind == 'C':
            v = take(6)
        elif kind == 'S':
            v = take(4)
            first = (2 * x - control[0], 2 * y - control[1]) if control else (x, y)
            v = [first[0] - ox, first[1] - oy, *v]
        elif kind == 'Q':
            q = take(4)
            cx, cy, ex, ey = ox + q[0], oy + q[1], ox + q[2], oy + q[3]
            v = [x + 2 / 3 * (cx - x) - ox, y + 2 / 3 * (cy - y) - oy,
                 ex + 2 / 3 * (cx - ex) - ox, ey + 2 / 3 * (cy - ey) - oy, ex - ox, ey - oy]
        else:
            raise ValueError('Unsupported SVG path command ' + command)
        p = [(x, y)] + [(ox + v[n], oy + v[n + 1]) for n in (0, 2, 4)]
        for n in range(1, 9):
            t, u = n / 8, 1 - n / 8
            paths[-1].append(tuple(u ** 3 * p[0][k] + 3 * u * u * t * p[1][k] + 3 * u * t * t * p[2][k] + t ** 3 * p[3][k]
                                   for k in (0, 1)))
        x, y = p[3]
        control = p[2] if kind != 'Q' else None
    return paths


def read(name):
    root = ET.parse(ART / name).getroot()
    paths = [q for e in root.iter() if e.tag.endswith('}path') for q in subpaths(e.attrib['d'])]
    xs, ys = zip(*[p for path in paths for p in path])
    return paths, (min(xs), min(ys), max(xs), max(ys))


def two_lines(paths):
    """Split the wordmark at its widest gap, the space between the two words."""
    spans = sorted((min(x for x, _ in path), max(x for x, _ in path)) for path in paths)
    end, widest, cut = spans[0][1], 0, 0
    for left, right in spans[1:]:
        if left - end > widest:
            widest, cut = left - end, (left + end) / 2
        end = max(end, right)
    return [[path for path in paths if (path[0][0] < cut) == first] for first in (True, False)]


def shape(paths, place):
    """Even-odd fill of closed paths, placed in board coordinates."""
    result = pcb.SHAPE_POLY_SET()
    for path in paths:
        ring = pcb.SHAPE_POLY_SET()
        ring.NewOutline()
        for p in path:
            x, y = place(p)
            ring.Append(pcb.FromMM(x), pcb.FromMM(y))
        ring.Simplify()
        result.BooleanXor(ring)
    return result


def copy(poly):
    return pcb.SHAPE_POLY_SET(poly)


def raster(poly, x0, y0, shape):
    """Even-odd fill sampled at pixel centres, PIXEL mm apart."""
    flips = np.zeros((shape[0], shape[1] + 1), dtype=np.int32)
    for o in range(poly.OutlineCount()):
        for chain in [poly.Outline(o)] + [poly.Hole(o, h) for h in range(poly.HoleCount(o))]:
            points = [((pcb.ToMM(chain.CPoint(i).x) - x0) / PIXEL, (pcb.ToMM(chain.CPoint(i).y) - y0) / PIXEL)
                      for i in range(chain.PointCount())]
            for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
                if ay > by:
                    ax, ay, bx, by = bx, by, ax, ay
                for row in range(math.ceil(ay - .5), math.ceil(by - .5)):
                    x = ax + (row + .5 - ay) * (bx - ax) / (by - ay)
                    flips[row, math.ceil(x - .5)] += 1
    return np.cumsum(flips, axis=1)[:, :-1] % 2 == 1


def skeleton(image):
    """Zhang-Suen thinning."""
    image = image.copy()
    changed = True
    while changed:
        changed = False
        for first in (True, False):
            p = np.pad(image, 1)
            n = [p[:-2, 1:-1], p[:-2, 2:], p[1:-1, 2:], p[2:, 2:], p[2:, 1:-1], p[2:, :-2], p[1:-1, :-2], p[:-2, :-2]]
            count = sum(q.astype(np.int8) for q in n)
            turns = sum((~a & b).astype(np.int8) for a, b in zip(n, n[1:] + n[:1]))
            if first:
                sides = ~(n[0] & n[2] & n[4]) & ~(n[2] & n[4] & n[6])
            else:
                sides = ~(n[0] & n[2] & n[6]) & ~(n[0] & n[4] & n[6])
            drop = image & (count >= 2) & (count <= 6) & (turns == 1) & sides
            if drop.any():
                image &= ~drop
                changed = True
    return image


def thicken(poly):
    """Trace the centre line of ink thinner than MIN_INK with a MIN_INK pen; leave other ink alone."""
    box = poly.BBox()
    x0, y0 = pcb.ToMM(box.GetLeft()) - 4 * PIXEL, pcb.ToMM(box.GetTop()) - 4 * PIXEL
    shape = tuple(math.ceil(pcb.ToMM(n) / PIXEL) + 8 for n in (box.GetHeight(), box.GetWidth()))
    ink = raster(poly, x0, y0, shape)
    pen = MIN_INK / 2 / PIXEL
    wide = distance(distance(ink) < pen) <= pen
    # Corners of wide strokes also have a centre line. They are within reach of the wide part.
    thin = skeleton(ink) & (distance(~wide) > 1.1 * pen)
    spine = pcb.SHAPE_POLY_SET()
    for row, column in np.argwhere(thin).tolist():
        spine.NewOutline()
        for dx, dy in ((0, 0), (1.1, 0), (1.1, 1.1), (0, 1.1)):
            spine.Append(pcb.FromMM(x0 + (column + dx) * PIXEL), pcb.FromMM(y0 + (row + dy) * PIXEL))
    spine.Simplify()
    spine.Inflate(pcb.FromMM(MIN_INK / 2), CORNERS, ERROR)
    result = copy(poly)
    result.BooleanAdd(spine)
    return result


def draw(board, poly):
    poly.Simplify()
    group = pcb.PCB_GROUP(board)
    group.SetName(GROUP)
    for i in range(poly.OutlineCount()):
        single = pcb.SHAPE_POLY_SET()
        single.AddOutline(poly.Outline(i))
        for h in range(poly.HoleCount(i)):
            hole = poly.Hole(i, h)
            if abs(hole.Area()) / 1e12 >= MIN_ISLAND / 2:
                single.AddHole(hole)
        if single.Area() / 1e12 < MIN_ISLAND:
            continue
        single.Fracture()
        item = pcb.PCB_SHAPE(board, pcb.SHAPE_T_POLY)
        item.SetPolyShape(single)
        item.SetLayer(pcb.B_SilkS)
        item.SetFilled(True)
        item.SetWidth(0)
        board.Add(item)
        group.AddItem(item)
    board.Add(group)
    return group


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('board', type=Path)
    args = parser.parse_args()
    board = pcb.LoadBoard(str(args.board))
    # Keep references to removed items: pcbnew aborts when Python frees them while the board still lives.
    removed = [i for i in board.GetDrawings() if i.GetLayer() == pcb.B_SilkS
               and i.GetClass() == 'PCB_SHAPE' and i.GetShape() == pcb.SHAPE_T_POLY]
    groups = [g for g in board.Groups() if g.GetName() == GROUP]
    for group in groups:
        group.RemoveAll()
    for item in groups + removed:
        board.Remove(item)

    logo, a = read('takazudo-logo.svg')
    word, _ = read('takazudo-modular-wordmark.svg')
    logo_scale, word_scale = LOGO_HEIGHT / (a[3] - a[1]), CAP_HEIGHT / (BASELINE - CAP_TOP)

    def on_back(u, v):
        return -u, v  # The back is seen mirrored in X.

    ink = thicken(shape(logo, lambda p: on_back((p[0] - (a[0] + a[2]) / 2) * logo_scale, LOGO_TOP + (p[1] - a[1]) * logo_scale)))
    for line, top in zip(two_lines(word), LINE_TOPS, strict=True):
        xs = [x for path in line for x, _ in path]
        middle = (min(xs) + max(xs)) / 2
        ink.BooleanAdd(shape(line, lambda p: on_back((p[0] - middle) * word_scale, top + (p[1] - CAP_TOP) * word_scale)))
    box = ink.BBox()
    ink.Move(pcb.VECTOR2I(pcb.FromMM(sum(FREE_X) / 2) - (box.GetLeft() + box.GetRight()) // 2, 0))
    group = draw(board, ink)
    box = group.GetBoundingBox()
    pcb.SaveBoard(str(args.board), board)
    print('Lockup', [round(pcb.ToMM(n), 2) for n in (box.GetLeft(), box.GetTop(), box.GetRight(), box.GetBottom())],
          'mm,', len(group.GetItems()), 'polygons')


if __name__ == '__main__':
    main()
