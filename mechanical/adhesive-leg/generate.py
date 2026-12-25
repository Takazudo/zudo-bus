#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["cadquery==2.6.1", "trimesh==4.8.3", "networkx==3.5"]
# ///
"""Build the printed adhesive leg of zudo-bus: one STL, one STEP, a twelve-leg plate and two pictures.

    uv run mechanical/adhesive-leg/generate.py

On a machine without a display, prefix the command with xvfb-run.

The geometry is the leg of zudo-pd (3dp-files/adhesive-leg at commit ea94388), unchanged. The screw bore is the
polygon in reference-bore.json, copied from a rail that the owner has print-tested. Keep it: a round pilot hole
of a similar size has not been tested.
"""
import json
import math
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh
import vtk

HERE = Path(__file__).resolve().parent
OUT = HERE / 'generated'
NAME = 'adhesive-leg-18mm-m3'
COLOR = (0.15, 0.43, 0.51)


def mesh(shape):
    vertices, faces = shape.tessellate(0.01, 0.15)
    return trimesh.Trimesh(np.array([v.toTuple() for v in vertices]), np.array(faces), process=True)


def build(spec, profile):
    height, base, pole = spec['seat_height_mm'], spec['base'], spec['pole']
    depth, thickness = spec['screw_bore']['blind_depth_mm'], base['thickness_mm']
    foot = (cq.Workplane('XY').rect(base['width_mm'], base['depth_mm']).extrude(thickness)
            .edges('|Z').fillet(base['corner_radius_mm']).val())
    stem = cq.Workplane('XY').workplane(offset=thickness).circle(pole['diameter_mm'] / 2).extrude(height - thickness).val()
    body = foot.fuse(stem).clean()
    root = [e for e in body.Edges() if e.geomType() == 'CIRCLE' and abs(e.Center().z - thickness) < 1e-6
            and abs(e.Length() - math.pi * pole['diameter_mm']) < 1e-6]
    if len(root) != 1:
        raise ValueError('The edge between pole and base is ambiguous')
    body = body.fillet(pole['root_fillet_radius_mm'], root)
    bore = cq.Workplane('XY').polyline(profile).close().extrude(depth + 0.1).translate((0, 0, height - depth)).val()
    return body.cut(bore).clean()


def render(shape, destination, elevation, azimuth, zoom=0.51):
    solid = mesh(shape)
    points, cells = vtk.vtkPoints(), vtk.vtkCellArray()
    for vertex in solid.vertices:
        points.InsertNextPoint(*vertex)
    for face in solid.faces:
        cells.InsertNextCell(3)
        for index in face:
            cells.InsertCellPoint(int(index))
    data = vtk.vtkPolyData()
    data.SetPoints(points)
    data.SetPolys(cells)
    normals = vtk.vtkPolyDataNormals()
    normals.SetInputData(data)
    normals.SetFeatureAngle(40)
    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputConnection(normals.GetOutputPort())
    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    actor.GetProperty().SetColor(*COLOR)
    renderer = vtk.vtkRenderer()
    renderer.SetBackground(0.94, 0.95, 0.97)
    renderer.AddActor(actor)
    low, high = solid.bounds
    size = np.linalg.norm(high - low)
    a, e = math.radians(azimuth), math.radians(elevation)
    camera = renderer.GetActiveCamera()
    camera.SetFocalPoint(*((low + high) / 2))
    camera.SetPosition(*((low + high) / 2 + 2 * size * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])))
    camera.SetViewUp(0, 0, 1)
    camera.ParallelProjectionOn()
    camera.SetParallelScale(size * zoom)
    window = vtk.vtkRenderWindow()
    window.SetOffScreenRendering(1)
    window.SetSize(1200, 900)
    window.SetMultiSamples(8)
    window.AddRenderer(renderer)
    renderer.ResetCameraClippingRange()
    window.Render()
    capture = vtk.vtkWindowToImageFilter()
    capture.SetInput(window)
    capture.ReadFrontBufferOff()
    writer = vtk.vtkPNGWriter()
    writer.SetFileName(str(destination))
    writer.SetInputConnection(capture.GetOutputPort())
    writer.Write()


def main():
    spec = json.loads((HERE / 'spec.json').read_text())
    profile = json.loads((HERE / spec['screw_bore']['reference']).read_text())['selected_profile']['centered_vertices_xy_mm']
    leg = build(spec, profile)
    grid = spec['plate']
    plate = cq.Compound.makeCompound([leg.translate((x * grid['pitch_mm'], y * grid['pitch_mm'], 0))
                                      for y in range(grid['rows']) for x in range(grid['columns'])])
    OUT.mkdir(exist_ok=True)
    mesh(leg).export(OUT / f'{NAME}.stl')
    mesh(plate).export(OUT / f'{NAME}-12x.stl')
    cq.exporters.export(leg, str(OUT / f'{NAME}.step'))
    render(plate, OUT / 'plate.png', 35, -60)
    cutter = cq.Workplane('XY').box(40, 20, 40).translate((0, -10, 18)).val()
    render(leg.cut(cutter), OUT / 'section.png', 15, -90)
    print(f'Wrote {OUT}')


if __name__ == '__main__':
    main()
