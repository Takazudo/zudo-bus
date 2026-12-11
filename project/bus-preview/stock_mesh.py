"""Rebuild the retained KiCad 10.0.0 stock tessellations with CadQuery 2.7.0."""
import hashlib
import json
from pathlib import Path

import cadquery as cq

root = Path(__file__).resolve().parent / 'stock'
stock = {}
for path in sorted(root.glob('*.step')):
    vertices, triangles = cq.importers.importStep(str(path)).val().tessellate(0.01, 0.2)
    stock[path.name] = dict(
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        points=[[round(n, 5) for n in vertex.toTuple()] for vertex in vertices],
        faces=[index for face in triangles for index in face],
    )
(root / 'meshes.json').write_text(json.dumps(stock, separators=(',', ':')) + '\n')
