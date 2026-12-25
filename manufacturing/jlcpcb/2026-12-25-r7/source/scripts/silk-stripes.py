#!/usr/bin/env python3
"""Draw the -12 V stripe of every module header on both silkscreens of zudo-bus.

Run with KiCad's Python (pcbnew 10.x):

    /usr/bin/python3 scripts/silk-stripes.py zudo-bus.kicad_pcb

The stripe marks the edge of the ribbon cable with the red wire. It covers the pads that carry -12 V in
the board's netlist and runs from behind the inner pad to the board edge. The back stripe carries "-12V RED"
as gaps in the ink. The front stripe leaves out the part under the plastic. Existing stripes are replaced,
so the command can be repeated.
KiCad rewrites the .kicad_pro next to the board on save: restore that file from git afterwards.
"""
import argparse
from pathlib import Path

import pcbnew as pcb

GROUP = '-12 V stripe'
RAIL = '-12V rail'
WIDTH = 3.0
EDGE_GAP = 0.55  # ink to the V-cut board edge
BEHIND = 1.15  # past the centre of the inner pad
MASK_GAP = 0.16  # ink to a pad's mask opening and to other ink
TEXT, TEXT_HEIGHT, TEXT_STROKE = '-12V RED', 1.5, 0.25
MIN_SLIVER = 0.15
ERROR = pcb.FromMM(0.005)
mm = pcb.FromMM


def grown(poly, amount):
    poly.Inflate(mm(amount), pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS, ERROR)
    return poly


def box(x0, y0, x1, y1):
    poly = pcb.SHAPE_POLY_SET()
    poly.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        poly.Append(int(x), int(y))
    return poly


def outside(footprint):
    """-1 when the header mouth faces the top edge, +1 for the bottom edge."""
    body = footprint.GetCourtyard(pcb.F_CrtYd).BBox()
    return -1 if body.GetCenter().y < footprint.GetPosition().y else 1


def plastic(footprint):
    """Y range of the header plastic, from the long body lines of its silkscreen."""
    ys = [y for g in footprint.GraphicalItems() if g.GetLayer() == pcb.F_SilkS and g.GetClass() == 'PCB_SHAPE'
          and g.GetShape() == pcb.SHAPE_T_SEGMENT for y in (g.GetStart().y, g.GetEnd().y)]
    return min(ys), max(ys)


def stripe(board, footprint, layer):
    pads = [p for p in footprint.Pads() if p.GetNetname().endswith(RAIL)]
    if len(pads) != 2 or abs(pads[0].GetPosition().x - pads[1].GetPosition().x) > mm(0.01):
        raise ValueError(f'{footprint.GetReference()}: the two -12 V pads are not in one column')
    side = outside(footprint)
    x = pads[0].GetPosition().x
    edges = board.GetBoardEdgesBoundingBox()
    stroke = max(d.GetWidth() for d in board.GetDrawings() if d.GetLayer() == pcb.Edge_Cuts) // 2
    edge = edges.GetTop() + stroke + mm(EDGE_GAP) if side < 0 else edges.GetBottom() - stroke - mm(EDGE_GAP)
    inner = (max if side < 0 else min)(p.GetPosition().y for p in pads) - side * mm(BEHIND)
    ink = box(x - mm(WIDTH / 2), min(edge, inner), x + mm(WIDTH / 2), max(edge, inner))
    keep_off = pcb.SHAPE_POLY_SET()
    mask = pcb.F_Mask if layer == pcb.F_SilkS else pcb.B_Mask
    for pad in board.GetPads():
        if pad.IsOnLayer(mask):
            pad.TransformShapeToPolygon(keep_off, mask, pad.GetSolderMaskExpansion(mask) + mm(MASK_GAP), ERROR, pcb.ERROR_OUTSIDE)
    for other in board.GetFootprints():
        for item in other.GraphicalItems():
            if item.GetLayer() == layer and item.GetClass() == 'PCB_SHAPE':
                item.TransformShapeToPolygon(keep_off, layer, mm(MASK_GAP), ERROR, pcb.ERROR_OUTSIDE)
    if layer == pcb.F_SilkS:
        low, high = plastic(footprint)
        ink.BooleanSubtract(box(x - mm(WIDTH), low, x + mm(WIDTH), high))
    else:
        text = pcb.PCB_TEXT(board)
        text.SetText(TEXT)
        text.SetLayer(layer)
        text.SetMirrored(True)
        text.SetTextSize(pcb.VECTOR2I(mm(1.2), mm(TEXT_HEIGHT)))
        text.SetTextThickness(mm(TEXT_STROKE))
        text.SetTextAngleDegrees(90)
        # Centred between the edge and the outer pad.
        outer = (min if side < 0 else max)(p.GetPosition().y for p in pads) + side * mm(1.1)
        text.SetPosition(pcb.VECTOR2I(int(x), int((edge + outer) / 2)))
        text.TransformTextToPolySet(keep_off, 0, ERROR, pcb.ERROR_INSIDE)
    keep_off.Simplify()
    ink.BooleanSubtract(keep_off)
    # Drop slivers thinner than the vendor's minimum line.
    ink.Deflate(mm(MIN_SLIVER / 2), pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS, ERROR)
    return grown(ink, MIN_SLIVER / 2)


def draw(board, reference, layer, ink):
    group = pcb.PCB_GROUP(board)
    group.SetName(f'{GROUP} {reference} {board.GetLayerName(layer)}')
    for i in range(ink.OutlineCount()):
        single = pcb.SHAPE_POLY_SET()
        single.AddOutline(ink.Outline(i))
        for h in range(ink.HoleCount(i)):
            single.AddHole(ink.Hole(i, h))
        single.Fracture()
        item = pcb.PCB_SHAPE(board, pcb.SHAPE_T_POLY)
        item.SetPolyShape(single)
        item.SetLayer(layer)
        item.SetFilled(True)
        item.SetWidth(0)
        board.Add(item)
        group.AddItem(item)
    board.Add(group)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('board', type=Path)
    args = parser.parse_args()
    board = pcb.LoadBoard(str(args.board))
    # Keep references to removed items: pcbnew aborts when Python frees them while the board still lives.
    removed = []
    for group in [g for g in board.Groups() if g.GetName().startswith(GROUP)]:
        items = list(group.GetItems())
        group.RemoveAll()
        for item in items + [group]:
            board.Remove(item)
            removed.append(item)
    headers = sorted((f for f in board.GetFootprints() if f.GetReference().startswith('J')), key=lambda f: f.GetReference())
    for footprint in headers:
        for layer in (pcb.F_SilkS, pcb.B_SilkS):
            draw(board, footprint.GetReference(), layer, stripe(board, footprint, layer))
    pcb.SaveBoard(str(args.board), board)
    print(f'{GROUP}: {len(headers)} headers on both faces')


if __name__ == '__main__':
    main()
