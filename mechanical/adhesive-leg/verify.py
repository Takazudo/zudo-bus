#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["cadquery==2.6.1", "trimesh==4.8.3", "networkx==3.5", "scipy>=1.14"]
# ///
"""Check the exported leg files against spec.json and the print-tested screw bore. Never imports the generator.

    uv run mechanical/adhesive-leg/verify.py

The fit in the case is checked by scripts/check-case-fit.py.
"""
import json
from pathlib import Path
import sys

import cadquery as cq
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
OUT = HERE / 'generated'
NAME = 'adhesive-leg-18mm-m3'
PROFILE_TOLERANCE = 1e-5  # mm; the STL stores 32-bit coordinates
TIP_CLEARANCE = 0.5  # mm that must stay between the screw tip and the bore floor


def require(ok, message):
    if not ok:
        raise ValueError(message)


def loops(mesh, z):
    """Closed outlines of a horizontal cut, the largest first."""
    path = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    return sorted((p[:-1, :2] for p in path.discrete), key=lambda p: np.ptp(p[:, 0]), reverse=True)


def corners(points):
    """Drop points that lie on a straight line between their neighbours."""
    keep = list(points)
    i = 0
    while i < len(keep):
        a, b, c = keep[i - 1], keep[i], keep[(i + 1) % len(keep)]
        d = c - a
        if abs(d[0] * (b - a)[1] - d[1] * (b - a)[0]) / np.linalg.norm(d) < 1e-6:
            keep.pop(i)
            i = 0
        else:
            i += 1
    return np.array(keep)


def bore_error(section, profile):
    """Largest corner error against the tested polygon, with the same corners in the same order."""
    found = corners(section)
    require(len(found) == len(profile), f'the bore has {len(found)} corners instead of {len(profile)}')
    distance = np.linalg.norm(found[:, None] - profile[None], axis=2)
    order = distance.argmin(axis=1)
    step = (np.roll(order, -1) - order) % len(profile)
    require(len(set(order)) == len(profile) and len(set(step)) == 1 and step[0] in (1, len(profile) - 1),
            'the bore corners are not in the tested order')
    return float(distance.min(axis=1).max())


def check_leg(mesh, spec, profile):
    height, depth = spec['seat_height_mm'], spec['screw_bore']['blind_depth_mm']
    width, thick = spec['base']['width_mm'], spec['base']['thickness_mm']
    fillet, radius = spec['pole']['root_fillet_radius_mm'], spec['pole']['diameter_mm'] / 2
    require(mesh.is_watertight and mesh.is_winding_consistent and mesh.volume > 0, 'mesh is not a closed solid')
    expected = [[-width / 2, -width / 2, 0], [width / 2, width / 2, height]]
    require(np.abs(mesh.bounds - expected).max() < 1e-4, f'bounds are {mesh.bounds.tolist()}')
    errors = []
    for z in np.arange(0.05, height, 0.1):
        cut = loops(mesh, z)
        inside_bore = z > height - depth
        require(len(cut) == (2 if inside_bore else 1), f'unexpected cavity or missing bore at Z{z:.2f}')
        if z > thick + fillet:
            require(np.abs(np.linalg.norm(cut[0], axis=1) - radius).max() < 0.02, f'the pole is not straight at Z{z:.2f}')
        if inside_bore:
            errors.append(bore_error(cut[1], profile))
    require(max(errors) < PROFILE_TOLERANCE, f'the bore differs from the tested polygon by {max(errors)} mm')
    return max(errors)


def main():
    spec = json.loads((HERE / 'spec.json').read_text())
    reference = json.loads((HERE / spec['screw_bore']['reference']).read_text())
    profile = np.array(reference['selected_profile']['centered_vertices_xy_mm'])
    require(len(profile) == 27 and spec['screw_bore']['blind_depth_mm'] == reference['tested_source_geometry']['through_depth_mm'],
            'the tested bore is 27 corners and 4.5 mm deep')

    leg = trimesh.load_mesh(OUT / f'{NAME}.stl')
    error = check_leg(leg, spec, profile)
    print(f'PASS single leg STL: closed solid, 14 x 14 x 18 mm, bore corners within {error:.1e} mm of the tested polygon')

    solid = cq.importers.importStep(str(OUT / f'{NAME}.step')).val()
    vertices, faces = solid.tessellate(0.01, 0.15)
    step = trimesh.Trimesh([v.toTuple() for v in vertices], faces)
    require(solid.isValid() and len(solid.Solids()) == 1, 'the STEP file is not one valid solid')
    check_leg(step, spec, profile)
    require(abs(leg.volume - solid.Volume()) / solid.Volume() < 0.001, 'STEP and STL volumes differ')
    print(f'PASS STEP: one valid solid of {solid.Volume():.0f} mm3, same shape as the STL')

    grid = spec['plate']
    parts = trimesh.load_mesh(OUT / f'{NAME}-12x.stl').split()
    require(len(parts) == spec['assembly']['quantity'] == grid['columns'] * grid['rows'], f'the plate has {len(parts)} legs')
    places = {(x * grid['pitch_mm'], y * grid['pitch_mm']) for x in range(grid['columns']) for y in range(grid['rows'])}
    for part in parts:
        centre = part.bounds[:, :2].mean(axis=0)
        place = min(places, key=lambda p: np.linalg.norm(centre - p))
        require(np.linalg.norm(centre - place) < 1e-4, f'a plate leg stands at {centre}')
        places.remove(place)
        part.apply_translation([-place[0], -place[1], 0])
        check_leg(part, spec, profile)
    print(f'PASS plate: {len(parts)} separate legs, each equal to the single leg')

    for screw in spec['assembly']['screws']:
        entry = screw['length_mm'] - spec['assembly']['board_thickness_mm'] - screw['washer_mm']
        spare = spec['screw_bore']['blind_depth_mm'] - entry
        require(spare >= TIP_CLEARANCE, f"{screw['name']} reaches the bore floor")
        print(f"PASS {screw['name']}: enters {entry:.1f} mm, {spare:.1f} mm above the bore floor (nominal)")

    public = HERE.parents[1] / 'doc/public/assets/adhesive-leg'
    names = {p.name for p in OUT.iterdir()}
    require(names == {p.name for p in public.iterdir()}, 'the site downloads are not the generated files')
    for name in names:
        require((OUT / name).read_bytes() == (public / name).read_bytes(), f'stale site download {name}')
    print(f'PASS site downloads: {len(names)} files equal to generated/')


if __name__ == '__main__':
    try:
        main()
    except ValueError as error:
        print('FAIL', error)
        sys.exit(1)
