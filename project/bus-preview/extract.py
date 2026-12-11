"""Extract the native assembly, retaining KiCad's Y-down coordinates in the manifest."""
import csv
import hashlib
import json
import re
import struct
from pathlib import Path

from kicad_pcb import _arc_points, outline_loops, read_board, rot

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NUMBER = r'[-+]?(?:\d*\.\d+|\d+)(?:[Ee][+-]?\d+)?'
def num(v):
    value = round(float(v), 6)
    return 0 if value == 0 else value


def fmt(v):
    return f'{num(v):g}'


def layers_of(names, copper):
    if '*.Cu' in names:
        return set(copper)
    if 'F&B.Cu' in names:
        return {'F.Cu', 'B.Cu'}
    return set(names).intersection(copper)


def pad_position(fp, pad):
    x, y = rot(pad.x, pad.y, fp.rot)
    return num(fp.x + x), num(fp.y + y)


def copper_svg(board, bounds):
    """Project source copper as SVG; coordinates remain native KiCad Y-down mm."""
    x0, y0, x1, y1 = bounds
    out = {layer: [] for layer in board.copper}
    for layer in board.copper:
        for polygon in board.zones.get(layer, []):
            coords = ' '.join(f'{fmt(x)},{fmt(y)}' for x, y in polygon)
            out[layer].append(f'<polygon points="{coords}"/>')
        for a, b, c, d, w in board.segments.get(layer, []):
            out[layer].append(f'<path d="M{fmt(a)} {fmt(b)}L{fmt(c)} {fmt(d)}" fill="none" stroke-width="{fmt(w)}"/>')
        for arc in board.arcs.get(layer, []):
            coords = ' '.join(f'{fmt(x)},{fmt(y)}' for x, y in _arc_points(*arc[:6], step_deg=5))
            out[layer].append(f'<polyline points="{coords}" fill="none" stroke-width="{fmt(arc[6])}"/>')
    for fp in board.footprints:
        for p in fp.pads:
            if p.kind == 'np_thru_hole':
                continue
            x, y = pad_position(fp, p)
            tx = f'translate({fmt(x)} {fmt(y)}) rotate({fmt(-p.angle)})'
            if p.shape == 'circle':
                shape = f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(p.w / 2)}"/>'
            else:
                radius = min(p.w, p.h) / 2 if p.shape == 'oval' else min(p.w, p.h) * p.rratio if p.shape == 'roundrect' else 0
                shape = (f'<rect transform="{tx}" x="{fmt(-p.w / 2)}" y="{fmt(-p.h / 2)}" '
                         f'width="{fmt(p.w)}" height="{fmt(p.h)}" rx="{fmt(radius)}"/>')
                if p.shape == 'custom' and p.poly:
                    coords = ' '.join(f'{fmt(a)},{fmt(b)}' for a, b in p.poly)
                    shape += f'<polygon transform="{tx}" points="{coords}"/>'
            for layer in layers_of(p.layers, board.copper):
                out[layer].append(shape)
    for x, y, size, drill, layers in board.vias:
        # Through vias are present on every copper layer between their endpoints.
        indices = [board.copper.index(x) for x in layers if x in board.copper]
        for layer in board.copper[min(indices):max(indices) + 1] if indices else []:
            out[layer].append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(size / 2)}"/>')
    return [{'layer': layer, 'svg':
             f'<svg xmlns="http://www.w3.org/2000/svg" width="{fmt((x1-x0)*16)}" height="{fmt((y1-y0)*16)}" '
             f'viewBox="{fmt(x0)} {fmt(y0)} {fmt(x1-x0)} {fmt(y1-y0)}">'
             '<g fill="#d9b46b" stroke="#d9b46b" stroke-width="0" stroke-linecap="round" stroke-linejoin="round">'
             + ''.join(out[layer]) + '</g></svg>'} for layer in board.copper]


def read_wrl(source):
    """Only triangulated inline EasyEDA IndexedFaceSet geometry. One WRL unit = 2.54 mm."""
    if re.search(r'\b(?:Inline|ImageTexture|MovieTexture|AudioClip|Transform)\s*\{', source):
        raise ValueError('External resources and nested transforms are unsupported')
    meshes = []
    for block in re.split(r'\bShape\s*\{', source)[1:]:
        alpha = re.search(r'\btransparency\s+(' + NUMBER + r')', block)
        if alpha and float(alpha[1]) >= .99:
            continue
        coords = re.search(r'\bpoint\s*\[([^]]+)\]', block)[1]
        indices = re.search(r'\bcoordIndex\s*\[([^]]+)\]', block)[1]
        numbers = [num(float(v) * 2.54) for v in re.findall(NUMBER, coords)]
        points = [numbers[i:i+3] for i in range(0, len(numbers), 3)]
        faces = [int(v) for v in re.findall(r'-?\d+', indices)]
        if len(numbers) % 3 or len(faces) % 4 or any(i != -1 for i in faces[3::4]):
            raise ValueError('Non-triangular model')
        faces = [i for i in faces if i >= 0]
        if not faces or len(faces) % 3 or max(faces) >= len(points):
            raise ValueError('Invalid indices')
        color = [float(n) for n in re.search(r'diffuseColor\s+([^\n]+)', block)[1].split()]
        meshes.append(dict(points=points, faces=faces, color=color))
    if not meshes:
        raise ValueError('Empty model')
    return meshes


def register(key, meshes, rotation, params):
    points = [p for mesh in meshes for p in mesh['points']]
    x, y, z = zip(*points)
    if key == 'C305825':
        # The WRL datum differs from STEP. Register the tails and top once.
        offset = [0, -7.02, num(params['terminal_height'] - max(z))]
    elif key == 'C8465':
        offset = [2.54, 0, 0]  # Local tails are at -5.08 and 0.
    elif key == 'C4749189':
        offset = [0, .006, 0]  # Right angle header referenced to pin rows, not the housing.
    else:
        offset = [0, 0, num(-min(z))]
    if any(abs(a) > .025 for a in ((min(x)+max(x))/2, (min(y)+max(y))/2)) and key not in ('C8465', 'C4749189'):
        raise ValueError(f'Review package center for {key}')
    if rotation[:2] != [0, 0]:
        raise ValueError('Review model rotation')
    return offset


def extract():
    inputs = {}

    def read(path):
        path = path.resolve(strict=True)
        relative = path.relative_to(ROOT).as_posix()
        data = path.read_bytes()
        inputs[relative] = hashlib.sha256(data).hexdigest()
        return data

    pcb = ROOT / 'zudo-bus.kicad_pcb'
    read(pcb)
    board = read_board(pcb)
    outline, = outline_loops(board.edges)
    low, high = zip(*[(min(c), max(c)) for c in zip(*outline)])
    bounds = low + high
    cover = ROOT / 'doc/public/models/faston-cover'
    report = json.loads(read(cover / 'fit-report.json'))
    stl = read(cover / 'faston-cover-v2.stl')
    if report['pcb_sha256'] != inputs[pcb.name] or report['meshes']['cover']['sha256'] != hashlib.sha256(stl).hexdigest():
        raise ValueError('Stale FASTON cover fit report')
    params = report['parameters']
    # Invert the 180 degree X rotation and positive-octant normalization in print_orientation.
    triangles, = struct.unpack_from('<I', stl, 80)
    if len(stl) != 84 + triangles * 50 or triangles != report['meshes']['cover']['triangles']:
        raise ValueError('Invalid STL')
    cover_points = []
    for i in range(triangles):
        for j in range(3):
            x, y, z = struct.unpack_from('<3f', stl, 96 + 50*i + 12*j)
            cover_points.extend([num(params['outer_x'][0]+x), num(y-(high[1]-params['rail_web_y'][0])),
                                 num(params['cavity_height'] + params['roof_thickness'] - z)])
    inventory = {}
    for row in csv.DictReader(read(ROOT / 'components/bom.csv').decode().splitlines()):
        for ref in row['Designators'].split(', '):
            inventory[ref] = row
    stock = json.loads(read(HERE / 'stock/meshes.json'))
    models, parts = {}, []
    holes = [[x, y, d, d, 0] for x, y, _, d, _ in board.vias]
    for fp in board.footprints:
        for pad in fp.pads:
            if pad.drill:
                holes.append([*pad_position(fp, pad), pad.drill, pad.drill_h, pad.angle])
        ref = fp.props['Reference']
        if ref not in inventory:
            if fp.models:
                raise ValueError(f'Unaccounted model {ref}')
            continue
        row = inventory.pop(ref)
        key = row['LCSC Part']
        model, = fp.models
        name = Path(model['path']).name
        if fp.side != 'F.Cu' or model['scale'] != [1]*3 or model['hidden']:
            raise ValueError(f'Unsupported transform for {ref}')
        if name not in models:
            if name in stock:
                raw = read(HERE / 'stock' / name)
                if hashlib.sha256(raw).hexdigest() != stock[name]['sha256']:
                    raise ValueError('Regenerate stock mesh')
                meshes = [dict(**stock[name], color=[.21,.23,.26])]
            else:
                meshes = read_wrl(read(ROOT / 'footprints/3dshapes' / name).decode())
            models[name] = meshes
        offset = register(key, models[name], model['rotation'], params)
        if key == 'C305825' and (fp.y != params['terminal_rows'][ref] or fp.x != params['terminal_origin_x'] or fp.rot != 90):
            raise ValueError('Check FASTON seating')
        parts.append(dict(ref=ref, value=fp.props['Value'], mpn=row['MPN'], maker=row['Manufacturer'],
                          id=key, x=fp.x, y=fp.y, rotation=fp.rot, name=name, offset=offset,
                          modelRotation=-model['rotation'][2], sourceOffset=model['offset'],
                          fidelity='Generic KiCad package' if name in stock else 'Illustrative project WRL'))
    if inventory or len(parts) != 49:
        raise ValueError('Check fitted component inventory')
    return dict(parts=sorted(parts,key=lambda p:p['ref']), models=models, inputs=inputs,
                thickness=board.thickness, bounds=bounds, outline=outline, holes=holes,
                copper=copper_svg(board, bounds), counts=board.counts, cover=cover_points,
                travel=params['insertion_travel'])


if __name__ == '__main__':
    print(json.dumps(extract(), separators=(',', ':'), allow_nan=False))
