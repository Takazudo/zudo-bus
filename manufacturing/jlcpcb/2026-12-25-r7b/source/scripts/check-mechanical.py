#!/usr/bin/env python3
"""Check M3 fixing envelopes around the zudo-bus mounting holes on both board faces.

Run with KiCad's Python (pcbnew 10.x):

    /usr/bin/python3 scripts/check-mechanical.py [BOARD.kicad_pcb] [--json OUT] [--strict-covered]

For every mounting hole (default: references H1-H12) and every hardware envelope
(screw head, hex standoff, plain washer, pole of the printed leg) the script measures, on the front and the
back face, the shortest distance from the hole centre to:

* exposed copper (pads with a mask opening on that face, untented vias) -> VIOLATION
* component bodies (hull of the footprint's Fab graphics, and hull of its pads and leads, on its own side) -> VIOLATION
* mask-covered copper (tracks, refilled zones, tented vias, covered pads) -> WARN
  (solder mask is not rated insulation under a clamped metal fixing; --strict-covered
  promotes non-GND covered copper to a violation)
* component courtyards -> WARN (courtyard includes assembly margin, body does not)
* the board outline -> INFO when an envelope overhangs the edge

An item is inside an envelope when its distance is below the envelope radius plus the
envelope's positional tolerance. The exit status is 1 when any VIOLATION is found.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

import pcbnew

# Envelope data. Every value carries its source; values not taken from a standard or a
# vendor page are marked as assumptions. Fixing hardware is not selected in this
# repository, so these are generic M3 envelopes, not a purchased part.
SHANK_MIN_DIAMETER = 2.874  # ISO 965 / ISO 261 M3 6g major diameter minimum (mm)
HOLE_DIAMETER_MAX = 3.30  # 3.20 mm NPTH plus assumed +0.10 mm; JLCPCB lists no round-NPTH tolerance
HOLE_POSITION_TOL = 0.075  # JLCPCB capabilities page: hole position +/-0.075 mm
SCREW_FLOAT = (HOLE_DIAMETER_MAX - SHANK_MIN_DIAMETER) / 2
WASHER_BORE_MAX = 3.38  # ISO 7089 M3 d1 max (Westfield ISO 7089 table)
WASHER_FLOAT = (WASHER_BORE_MAX - SHANK_MIN_DIAMETER) / 2

ENVELOPES = {
    "screw_head": {
        "diameter": 6.0,
        "tolerance": HOLE_POSITION_TOL + SCREW_FLOAT,
        "source": "Assumption: 6.0 mm covers ISO 7380-1 button head dk max 5.7 mm "
        "(accu-components SSB-M3-6-A2), ISO 7045 pan head 5.6 mm and ISO 4762 socket head 5.5 mm",
    },
    "hex_standoff": {
        "diameter": 5.5 / math.cos(math.radians(30)),
        "tolerance": HOLE_POSITION_TOL + SCREW_FLOAT,
        "source": "5.5 mm across flats (Wurth 970100321 M3 standoff, RS 176-8102); "
        "diameter is across corners; any rotation assumed",
    },
    "washer": {
        "diameter": 6.0,
        "tolerance": HOLE_POSITION_TOL + SCREW_FLOAT + WASHER_FLOAT,
        "source": "ISO 7092 M3 small washer d2 6.00 mm; bore float as for ISO 7089. The largest washer allowed "
        "between headers",
    },
    "leg_pole": {
        "diameter": 7.0,
        "tolerance": HOLE_POSITION_TOL + SCREW_FLOAT,
        "source": "Pole of the printed leg, mechanical/adhesive-leg/spec.json; it seats on the component side between "
        "the headers. Print tolerance is not included",
    },
    "wide_washer": {
        "diameter": 7.0,
        "tolerance": HOLE_POSITION_TOL + SCREW_FLOAT + WASHER_FLOAT,
        "holes": ["H1", "H12"],
        "source": "ISO 7089 M3 plain washer d2 7.00 mm nominal/max, d1 max 3.38 mm (Westfield ISO 7089 table). "
        "Only at the board ends: it would touch a header housing elsewhere",
    },
}

FACES = {"front": (pcbnew.F_Cu, pcbnew.F_Mask, pcbnew.F_CrtYd, pcbnew.F_Fab),
         "back": (pcbnew.B_Cu, pcbnew.B_Mask, pcbnew.B_CrtYd, pcbnew.B_Fab)}
GROUND_NETS = re.compile(r"^(GND|/GND|GNDA|GNDD)$")


@dataclass
class Finding:
    severity: str
    hole: str
    face: str
    envelope: str
    kind: str
    item: str
    net: str
    distance_mm: float
    limit_mm: float


def mm(value: float) -> float:
    return pcbnew.ToMM(value)


def poly_distance(poly: "pcbnew.SHAPE_POLY_SET", point) -> float:
    if poly.OutlineCount() == 0:
        return math.inf
    return mm(math.sqrt(poly.SquaredDistance(point)))


def item_polygon(item, layer) -> "pcbnew.SHAPE_POLY_SET":
    poly = pcbnew.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(poly, layer, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
    return poly


def convex_hull(points):
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def hull_distance(hull, point) -> float:
    if not hull:
        return math.inf
    x, y = point
    inside = len(hull) >= 3
    best = math.inf
    for i, a in enumerate(hull):
        b = hull[(i + 1) % len(hull)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        seg = dx * dx + dy * dy
        t = 0.0 if seg == 0 else max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / seg))
        best = min(best, math.hypot(x - a[0] - t * dx, y - a[1] - t * dy))
        if (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) < 0:
            inside = False
    return 0.0 if inside else best


def boundary_distance(poly, point) -> float:
    """Distance from point to the nearest board-outline or cut-out edge (polygon boundary)."""
    chains = []
    for o in range(poly.OutlineCount()):
        chains.append(poly.Outline(o))
        for h in range(poly.HoleCount(o)):
            chains.append(poly.Hole(o, h))
    best = math.inf
    for chain in chains:
        pts = [(mm(chain.CPoint(i).x), mm(chain.CPoint(i).y)) for i in range(chain.PointCount())]
        for i, a in enumerate(pts):
            b = pts[(i + 1) % len(pts)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            seg = dx * dx + dy * dy
            t = 0.0 if seg == 0 else max(0.0, min(1.0, ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / seg))
            best = min(best, math.hypot(point[0] - a[0] - t * dx, point[1] - a[1] - t * dy))
    return best


def hull_area(hull) -> float:
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(hull, hull[1:] + hull[:1]))) / 2 if len(hull) >= 3 else 0.0


def body_hulls(footprint, fab_layer, cu_layer):
    """Hulls covering a component body, measured separately.

    The first hull is the Fab outline. The second spans the pads and their straight leads: every pad
    point plus its projection onto the Fab bounding box. One hull over both would also fill the empty
    corners beside the leads of a right-angle header, where nothing exists. Footprints whose Fab layer
    is only a pin-1 dot keep a single hull bounded by the pads.
    """
    fab = fab_hull(footprint, fab_layer)
    pads = []
    for pad in footprint.Pads():
        if not pad.IsOnLayer(cu_layer):
            continue
        poly = pad.GetEffectivePolygon(cu_layer)
        for o in range(poly.OutlineCount()):
            outline = poly.Outline(o)
            for i in range(outline.PointCount()):
                q = outline.CPoint(i)
                pads.append((mm(q.x), mm(q.y)))
    if hull_area(fab) < 1.0:
        return [convex_hull(list(fab) + pads)]
    xs, ys = [p[0] for p in fab], [p[1] for p in fab]
    leads = [(min(max(x, min(xs)), max(xs)), min(max(y, min(ys)), max(ys))) for x, y in pads]
    return [fab, convex_hull(pads + leads)]


def fab_hull(footprint, fab_layer):
    points = []
    for shape in footprint.GraphicalItems():
        if shape.GetLayer() != fab_layer or shape.GetClass() not in ("MGRAPHIC", "PCB_SHAPE"):
            continue
        poly = item_polygon(shape, fab_layer)
        for o in range(poly.OutlineCount()):
            outline = poly.Outline(o)
            for i in range(outline.PointCount()):
                p = outline.CPoint(i)
                points.append((mm(p.x), mm(p.y)))
    return convex_hull(points)


def check(board_path: Path, hole_pattern: str, refill: bool, strict_covered: bool):
    board = pcbnew.LoadBoard(str(board_path))
    if refill:
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())

    holes = sorted((f for f in board.GetFootprints() if re.fullmatch(hole_pattern, f.GetReference())),
                   key=lambda f: int(re.sub(r"\D", "", f.GetReference()) or 0))
    outline = pcbnew.SHAPE_POLY_SET()
    board.GetBoardPolygonOutlines(outline, False)

    findings: list[Finding] = []
    nearest: dict = {}

    for hole in holes:
        centre = hole.GetPosition()
        cxy = (mm(centre.x), mm(centre.y))
        for face, (cu, mask, crtyd, fab) in FACES.items():
            items = []  # (kind, label, net, distance, exposed)
            for fp in board.GetFootprints():
                if fp.m_Uuid.AsString() == hole.m_Uuid.AsString():
                    continue
                ref = fp.GetReference()
                for pad in fp.Pads():
                    if not pad.IsOnLayer(cu):
                        continue
                    d = poly_distance(pad.GetEffectivePolygon(cu), centre)
                    exposed = pad.IsOnLayer(mask)
                    items.append(("exposed copper" if exposed else "covered copper",
                                  f"{ref} pad {pad.GetName() or '?'}", pad.GetNetname(), d))
                fp.BuildCourtyardCaches()
                court = fp.GetCourtyard(crtyd)
                items.append(("courtyard", ref, "", poly_distance(court, centre)))
                if fp.IsFlipped() == (face == "back"):
                    items.append(("component body", ref, "", min(hull_distance(h, cxy) for h in body_hulls(fp, fab, cu))))
            for track in board.GetTracks():
                if not track.IsOnLayer(cu):
                    continue
                d = poly_distance(item_polygon(track, cu), centre)
                if track.GetClass() == "PCB_VIA":
                    tented = track.IsTented(mask)
                    items.append(("covered copper" if tented else "exposed copper",
                                  "via", track.GetNetname(), d))
                else:
                    items.append(("covered copper", "track", track.GetNetname(), d))
            for zone in board.Zones():
                if zone.GetIsRuleArea() or not zone.IsOnLayer(cu):
                    continue
                d = poly_distance(zone.GetFilledPolysList(cu), centre)
                items.append(("covered copper", f"zone {zone.GetZoneName() or zone.GetNetname()}",
                              zone.GetNetname(), d))
            for drawing in board.GetDrawings():
                if drawing.GetLayer() == cu:
                    items.append(("covered copper", "copper graphic", "",
                                  poly_distance(item_polygon(drawing, cu), centre)))

            for kind, label, net, d in items:
                key = (hole.GetReference(), face, kind)
                if d < nearest.get(key, (math.inf,))[0]:
                    nearest[key] = (d, label, net)
                for env_name, env in ENVELOPES.items():
                    if kind == "component body" and hole.GetReference() not in env.get("holes", [hole.GetReference()]):
                        continue
                    limit = env["diameter"] / 2 + env["tolerance"]
                    if d >= limit:
                        continue
                    if kind in ("exposed copper", "component body"):
                        severity = "VIOLATION"
                    elif kind == "covered copper" and strict_covered and net and not GROUND_NETS.match(net):
                        severity = "VIOLATION"
                    else:
                        severity = "WARN"
                    findings.append(Finding(severity, hole.GetReference(), face, env_name, kind,
                                            label, net, round(d, 3), round(limit, 3)))

            edge_d = boundary_distance(outline, cxy)
            for env_name, env in ENVELOPES.items():
                limit = env["diameter"] / 2 + env["tolerance"]
                if edge_d < limit:
                    findings.append(Finding("INFO", hole.GetReference(), face, env_name,
                                            "board edge overhang", "Edge.Cuts", "",
                                            round(edge_d, 3), round(limit, 3)))
    coverage = {"no_courtyard": [], "no_fab_body": []}
    for fp in board.GetFootprints():
        if re.fullmatch(hole_pattern, fp.GetReference()):
            continue
        side = (pcbnew.B_CrtYd, pcbnew.B_Fab) if fp.IsFlipped() else (pcbnew.F_CrtYd, pcbnew.F_Fab)
        fp.BuildCourtyardCaches()
        if fp.GetCourtyard(side[0]).OutlineCount() == 0:
            coverage["no_courtyard"].append(fp.GetReference())
        if hull_area(fab_hull(fp, side[1])) < 1.0:
            coverage["no_fab_body"].append(fp.GetReference())
    return holes, findings, nearest, coverage


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("board", nargs="?", default="zudo-bus.kicad_pcb", type=Path)
    parser.add_argument("--holes", default=r"H\d+", help="regex for mounting-hole references")
    parser.add_argument("--expect-holes", type=int, default=12)
    parser.add_argument("--no-refill", action="store_true", help="use stored zone fills")
    parser.add_argument("--strict-covered", action="store_true",
                        help="treat mask-covered non-GND copper inside an envelope as a violation")
    parser.add_argument("--json", type=Path, help="write findings as JSON")
    args = parser.parse_args()

    holes, findings, nearest, coverage = check(args.board, args.holes, not args.no_refill, args.strict_covered)

    print(f"Board: {args.board}  (pcbnew {pcbnew.Version()})")
    for name, env in ENVELOPES.items():
        print(f"  envelope {name}: dia {env['diameter']:.2f} mm + tol {env['tolerance']:.3f} mm "
              f"-> keep-out radius {env['diameter'] / 2 + env['tolerance']:.3f} mm  [{env['source']}]")
    errors = []
    if len(holes) != args.expect_holes:
        errors.append(f"expected {args.expect_holes} mounting holes, found {len(holes)}")
    for hole in holes:
        drills = [round(mm(p.GetDrillSize().x), 3) for p in hole.Pads()]
        if drills != [3.2]:
            errors.append(f"{hole.GetReference()} drill {drills} is not a single 3.2 mm hole")

    for key, label in (("no_courtyard", "without a courtyard (KiCad courtyard DRC cannot see them)"),
                       ("no_fab_body", "with Fab body graphics under 1 mm2 (body = convex hull of pads only)")):
        refs = sorted(coverage[key], key=lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r) or 0)))
        print(f"\n{len(refs)} footprint(s) {label}: {' '.join(refs) or '-'}")

    print("\nNearest item per hole/face (mm):")
    for hole in holes:
        ref = hole.GetReference()
        p = hole.GetPosition()
        parts = []
        for face in FACES:
            for kind in ("exposed copper", "covered copper", "component body", "courtyard"):
                d, label, net = nearest.get((ref, face, kind), (math.inf, "-", ""))
                if math.isfinite(d):
                    parts.append(f"{face[0].upper()} {kind.split()[0]} {d:.2f} ({label}{' ' + net if net else ''})")
        print(f"  {ref} @ ({mm(p.x):.2f}, {mm(p.y):.2f}): " + "; ".join(parts))

    order = {"VIOLATION": 0, "WARN": 1, "INFO": 2}
    print("\nFindings (one line per item; envelopes it intrudes, with keep-out radius):")
    grouped: dict = {}
    for f in findings:
        key = (f.severity, f.hole, f.face, f.kind, f.item, f.net, f.distance_mm)
        entry = f"{f.envelope}<{f.limit_mm:.2f}"
        if entry not in grouped.setdefault(key, []):
            grouped[key].append(entry)
    hole_no = lambda h: int(re.sub(r"\D", "", h) or 0)
    for key in sorted(grouped, key=lambda k: (order[k[0]], hole_no(k[1]), k[2], k[6])):
        severity, hole, face, kind, item, net, d = key
        print(f"  {severity:9} {hole:3} {face:5} {kind:19} {item}{' [' + net + ']' if net else ''} "
              f"at {d:.3f} mm: {', '.join(grouped[key])}")
    for e in errors:
        print(f"  ERROR     {e}")
    violations = [f for f in findings if f.severity == "VIOLATION"]
    counts = {s: sum(f.severity == s for f in findings) for s in order}
    items = {s: sum(k[0] == s for k in grouped) for s in order}
    print(f"\nSummary: {items['VIOLATION']} violating item(s) ({counts['VIOLATION']} item-envelope pairs), "
          f"{items['WARN']} warned item(s), {items['INFO']} info, {len(errors)} error(s)")

    if args.json:
        args.json.write_text(json.dumps({
            "board": str(args.board),
            "pcbnew": pcbnew.Version(),
            "envelopes": ENVELOPES,
            "findings": [asdict(f) for f in findings],
            "coverage": coverage,
            "errors": errors,
        }, indent=2) + "\n")
    return 1 if violations or errors else 0


if __name__ == "__main__":
    sys.exit(main())
