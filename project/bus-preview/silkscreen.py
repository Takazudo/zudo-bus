"""Cache the silkscreen artwork as polygons. Requires KiCad 10's Python; the page build only reads the cache."""
import hashlib
import json
import sys
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
PCB = HERE.parents[1] / 'zudo-bus.kicad_pcb'
CACHE = HERE / 'stock/silkscreen.json'
FACES = {'F.SilkS': (pcbnew.F_SilkS, pcbnew.F_Mask), 'B.SilkS': (pcbnew.B_SilkS, pcbnew.B_Mask)}
ERROR = pcbnew.FromMM(.005)
TOLERANCE = pcbnew.FromMM(.02)  # Covers the 0.01 mm coordinate grid and curve approximation.


def add(item, layer, target, clearance=0):
    if isinstance(item, pcbnew.PCB_TEXT):
        # TransformShapeToPolygon returns the bounding box of a text instead of its glyphs.
        item.TransformTextToPolySet(target, clearance, ERROR, pcbnew.ERROR_INSIDE)
    else:
        item.TransformShapeToPolygon(target, layer, clearance, ERROR, pcbnew.ERROR_INSIDE)


def graphics(board, layer):
    items = list(board.GetDrawings())
    for footprint in board.GetFootprints():
        items += footprint.GraphicalItems()
        items += [field for field in footprint.GetFields() if field.IsVisible()]
    for item in items:
        if item.IsOnLayer(layer):
            if not isinstance(item, (pcbnew.PCB_SHAPE, pcbnew.PCB_TEXT)) or isinstance(item, pcbnew.PCB_TEXTBOX):
                raise ValueError(f'Unsupported silkscreen or mask item {item.GetClass()}')
            if isinstance(item, pcbnew.PCB_TEXT) and item.IsKnockout():
                raise ValueError('Knockout text is unsupported')
            yield item
    if any(zone.IsOnLayer(layer) for zone in board.Zones()):
        raise ValueError('Silkscreen and mask zones are unsupported')


def drills(board):
    cut = pcbnew.SHAPE_POLY_SET()
    for pad in board.GetPads():
        if pad.HasHole():
            pad.TransformHoleToPolygon(cut, 0, ERROR, pcbnew.ERROR_OUTSIDE)
    for via in board.GetTracks():
        if isinstance(via, pcbnew.PCB_VIA):
            hole = pcbnew.PCB_SHAPE(None, pcbnew.SHAPE_T_CIRCLE)
            hole.SetCenter(via.GetPosition())
            hole.SetRadius(via.GetDrillValue() // 2)
            hole.SetFilled(True)
            hole.SetWidth(0)
            add(hole, pcbnew.F_SilkS, cut)
    return cut


def artwork(board, silk, mask):
    """Ink left after the fab clips it at mask openings, drills and the board outline."""
    ink, cut, outline = pcbnew.SHAPE_POLY_SET(), drills(board), pcbnew.SHAPE_POLY_SET()
    for item in graphics(board, silk):
        add(item, silk, ink)
    for item in graphics(board, mask):
        add(item, mask, cut)
    for pad in board.GetPads():
        if pad.IsOnLayer(mask):
            add(pad, mask, cut, pad.GetSolderMaskExpansion(mask))
    for via in board.GetTracks():
        if isinstance(via, pcbnew.PCB_VIA) and not via.IsTented(mask):
            add(via, mask, cut, via.GetSolderMaskExpansion())
    if not board.GetBoardPolygonOutlines(outline, False):
        raise ValueError('Open board outline')
    ink.Simplify()
    cut.Simplify()
    ink.BooleanSubtract(cut)
    ink.BooleanIntersection(outline)
    return ink


def ring(chain):
    points = []
    for i in range(chain.PointCount()):
        point = chain.CPoint(i)
        xy = [round(pcbnew.ToMM(point.x), 2), round(pcbnew.ToMM(point.y), 2)]
        if not points or points[-1] != xy:
            points.append(xy)
    if points[0] == points[-1]:
        points.pop()
    return [v for xy in points for v in xy] if len(points) > 2 else None


def serialize(ink):
    shapes = []
    for i in range(ink.OutlineCount()):
        rings = [ring(ink.COutline(i))] + [ring(ink.CHole(i, j)) for j in range(ink.HoleCount(i))]
        if rings[0]:
            shapes.append([r for r in rings if r])
    return sorted(shapes)


def deserialize(shapes):
    ink = pcbnew.SHAPE_POLY_SET()
    for rings in shapes:
        ink.NewOutline()
        for i, points in enumerate(rings):
            if i:
                ink.NewHole()
            for x, y in zip(points[::2], points[1::2]):
                ink.Append(pcbnew.VECTOR2I_MM(x, y), -1, i - 1)
    ink.Simplify()
    return ink


def exceeds(a, b):
    """Whether a has more than rounding slivers of ink farther than the tolerance from b."""
    rest, near = pcbnew.SHAPE_POLY_SET(a), pcbnew.SHAPE_POLY_SET(b)
    near.Inflate(TOLERANCE, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, ERROR)
    rest.BooleanSubtract(near)
    return rest.Area() / pcbnew.FromMM(1) ** 2 > .01


def main():
    digest = hashlib.sha256(PCB.read_bytes()).hexdigest()
    board = pcbnew.LoadBoard(str(PCB))
    faces = {name: artwork(board, *layers) for name, layers in FACES.items()}
    if '--check' in sys.argv:
        # Compare geometry, since a KiCad patch release may order or split polygons differently.
        cache = json.loads(CACHE.read_text())
        stale = cache['pcb_sha256'] != digest
        for name, ink in faces.items():
            cached = deserialize(cache['faces'][name])
            stale = stale or exceeds(ink, cached) or exceeds(cached, ink)
        if stale:
            sys.exit('Stale silkscreen artwork. Run /usr/bin/python3 project/bus-preview/silkscreen.py, '
                     'then pnpm previews:3d:generate.')
    else:
        CACHE.write_text(json.dumps(dict(pcb_sha256=digest, faces={k: serialize(v) for k, v in faces.items()}),
                                    separators=(',', ':')) + '\n')
    print('silkscreen:', ', '.join(f'{k} {v.OutlineCount()} shapes' for k, v in faces.items()))


if __name__ == '__main__':
    main()
