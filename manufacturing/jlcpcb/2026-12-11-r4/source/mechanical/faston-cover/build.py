#!/usr/bin/env python3
"""Build a single-piece rigid slide-on FASTON cover and clearance report."""
from pathlib import Path
import hashlib
import json
import math
import re
import subprocess

import cadquery as cq
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUT = ROOT / 'doc/public/models/faston-cover'
P = json.loads((HERE / 'parameters.json').read_text())

def box(x0,x1,y0,y1,z0,z1):
    return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0,centered=(False,False,False)).translate((x0,y0,z0)).val()

def mirror_y(shape):
    return shape.mirror('XZ',(0,19.5,0))

def build_cover():
    x0,x1=P['outer_x']; y0,y1=P['outer_y']
    roof=P['cavity_height']+P['roof_thickness']
    gap=P['pcb_face_clearance']; lip=P['rail_lip_thickness']
    bottom=-P['pcb_thickness']-gap
    outer=cq.Workplane(obj=box(x0,x1,y0,y1,gap,roof)).edges('|Z').fillet(0.6).val()
    # Open the entire inboard throat: a rear wall would hit the tabs during sliding.
    cavity=box(x0-1,P['inner_x'][1],*P['inner_y'],-1,P['cavity_height'])
    hood=outer.cut(cavity)
    rail=box(*P['rail_x'],*P['rail_web_y'],bottom-lip,gap+lip)
    rail=rail.fuse(box(*P['rail_x'],*P['rail_top_y'],gap,gap+lip),
                   box(*P['rail_x'],*P['rail_bottom_y'],bottom-lip,bottom))
    hood=hood.fuse(rail,mirror_y(rail))
    # Positive seating stop against the PCB short edge; no clamping preload.
    hood=hood.fuse(box(P['pcb_right_edge'],x1,y0,y1,bottom-lip,gap+0.1))
    return hood.clean()

def board_context():
    board=box(170,200,0,39,-P['pcb_thickness'],0)
    for a,b in P['slot_y']:
        board=board.cut(box(*P['slot_x'],a,b,-3,1))
    for x,y in P['mount_holes']:
        drill=cq.Workplane('XY').center(x,y).circle(1.6).extrude(-3).val()
        board=board.cut(drill)
    for y in P['terminal_rows'].values():
        for x in [P['terminal_origin_x']-2.54,P['terminal_origin_x']+2.54]:
            board=board.cut(cq.Workplane('XY').center(x,y).circle(0.7).extrude(-3).val())
    return board

def terminals():
    # The source STEP's tails are centred at local y=4.48 and 9.56, with the seating shoulder at z=-5.335.
    source=ROOT/'footprints/3dshapes/CONN-TH_1217754-1.step'
    raw=cq.importers.importStep(str(source)).val()
    bounds=raw.BoundingBox()
    assert abs(bounds.ylen-P['terminal_body_length'])<0.03
    assert abs(bounds.zlen-(P['terminal_height']+P['terminal_tail_length']))<0.03
    z_offset=P['terminal_height']-bounds.zmax
    parts={name:raw.rotate((0,0,0),(0,0,1),90).translate((P['terminal_origin_x']+7.02,y,z_offset)) for name,y in P['terminal_rows'].items()}
    return parts,{'source':str(source.relative_to(ROOT)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'registration':'Rotate +90 degrees around Z; translate x by footprint origin + 7.02 mm, y by the actual row position; align top to 8.89 mm above PCB top.','z_offset_mm':z_offset,'note':'The PCB visualization currently uses zero Z offset for this model. This cover assembly corrects the source registration without editing the PCB.'}

def print_orientation(shape):
    shape=shape.rotate((0,0,0),(1,0,0),180)
    b=shape.BoundingBox()
    return shape.translate((-b.xmin,-b.ymin,-b.zmin))

def export_mesh(shape,path):
    cq.exporters.export(shape,str(path),tolerance=0.015,angularTolerance=0.08)
    mesh=trimesh.load_mesh(path)
    assert mesh.is_watertight and mesh.is_winding_consistent
    assert len(mesh.split())==1
    assert mesh.volume>0
    return {'watertight':True,'consistent_winding':True,'connected_shells':1,'triangles':len(mesh.faces),'volume_mm3':round(float(mesh.volume),3),'bounding_box_mm':[round(float(x),3) for x in mesh.extents],'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}

def checked_board_geometry():
    text=(ROOT/'zudo-bus.kicad_pcb').read_text()
    expected=[(190,2),(200,2),(200,4),(190,4),(190,35),(200,35),(200,37),(190,37)]
    for x,y in expected:
        assert re.search(r'\(xy '+str(x)+r'(?:\.0+)? '+str(y)+r'(?:\.0+)?\)',text),f'Missing expected slot vertex {x},{y}'
    placements=json.loads((ROOT/'components/placements.json').read_text())['C305825']
    for item in placements:
        assert all(abs(p['xy_mm'][1]-P['terminal_rows'][item['reference']])<1e-6 for p in item['pads'])

def validate(cover,board,parts):
    assert cover.isValid() and len(cover.Solids())==1
    assert cover.intersect(board).Volume()<1e-6
    clearances={}
    for name,part in parts.items():
        assert cover.intersect(part).Volume()<1e-6
        clearances[name]=round(cover.distance(part),4)
        assert clearances[name]>0.3
    # Expand each terminal's above-board bounding box for 0.2 mm lateral/longitudinal error and 0.3 mm seating-height error.
    envelope_checks={}
    for name,part in parts.items():
        b=part.BoundingBox()
        envelope=box(b.xmin-0.2,b.xmax+0.2,b.ymin-0.2,b.ymax+0.2,0,b.zmax+0.3)
        overlap=cover.intersect(envelope).Volume()
        assert overlap<1e-6
        envelope_checks[name]={'extra_xy_mm':0.2,'extra_height_mm':0.3,'intersection_mm3':round(overlap,8)}
    for x,y in P['mount_holes']:
        head=cq.Workplane('XY').center(x,y).circle(P['mount_head_diameter_envelope']/2).extrude(4).val()
        assert cover.intersect(head).Volume()<1e-6
    travel=P['insertion_travel']
    # Continuous conservative swept obstacle envelopes in the stationary cover frame.
    swept_board=box(170-travel,200,0,39,-P['pcb_thickness'],0)
    for a,b in P['slot_y']:
        swept_board=swept_board.cut(box(*P['slot_x'],a,b,-3,1))
    assert cover.intersect(swept_board).Volume()<1e-6
    for part in parts.values():
        b=part.BoundingBox()
        swept=box(b.xmin-travel-0.2,b.xmax+0.2,b.ymin-0.2,b.ymax+0.2,b.zmin-0.3,b.zmax+0.3)
        assert cover.intersect(swept).Volume()<1e-6
    for x in np.linspace(0,travel,61):
        moved=cover.translate((float(x),0,0))
        assert moved.intersect(board).Volume()<1e-6
        for part in parts.values():assert moved.intersect(part).Volume()<1e-6
    # Rails restrain lifting/lateral displacement, while the front face stops over-insertion.
    assert cover.translate((0,0,0.5)).intersect(board).Volume()>0.1
    assert cover.translate((0,0,-0.5)).intersect(board).Volume()>0.1
    for dy in [-0.6,0.6]:assert cover.translate((0,dy,0)).intersect(board).Volume()>0.1
    assert cover.translate((-0.2,0,0)).intersect(board).Volume()>0.1
    return {'cad_valid_single_solids':True,'pcb_collision_volume_mm3':0,'nominal_terminal_clearance_mm':clearances,'terminal_tolerance_envelopes':envelope_checks,'mount_head_envelope_mm':P['mount_head_diameter_envelope'],'horizontal_insertion_mm':travel,'sampled_path_positions':61,'continuous_conservative_swept_envelopes_clear':True,'lift_lateral_and_inward_stop_checks':True,'guide_to_slot_side_clearance_mm':0.4,'pcb_face_clearance_mm':P['pcb_face_clearance'],'hardware_required':False,'qualification':'Geometric checks only. No physical fit, resin shrinkage, retention strength, dielectric or thermal qualification. Freely removable along +X; no latch.'}

def render(shapes,path,title,elev=26,azim=-48,limits=None):
    import vtk
    renderer=vtk.vtkRenderer()
    renderer.SetBackground(0.96,0.97,0.98)
    points=[]
    for shape,color,alpha in shapes:
        vs,ts=shape.tessellate(0.06,0.15)
        vertices=np.array([[v.x,v.y,v.z] for v in vs])
        mesh=trimesh.Trimesh(vertices=vertices,faces=np.array(ts),process=True)
        mesh.fix_normals()
        vtk_points=vtk.vtkPoints()
        for vertex in mesh.vertices:vtk_points.InsertNextPoint(*vertex)
        cells=vtk.vtkCellArray()
        for triangle in mesh.faces:
            cells.InsertNextCell(3)
            for index in triangle:cells.InsertCellPoint(int(index))
        poly=vtk.vtkPolyData();poly.SetPoints(vtk_points);poly.SetPolys(cells)
        normals=vtk.vtkPolyDataNormals();normals.SetInputData(poly);normals.ConsistencyOn();normals.AutoOrientNormalsOn();normals.SetFeatureAngle(35)
        mapper=vtk.vtkPolyDataMapper();mapper.SetInputConnection(normals.GetOutputPort())
        actor=vtk.vtkActor();actor.SetMapper(mapper)
        rgb=tuple(int(color[i:i+2],16)/255 for i in (1,3,5))
        actor.GetProperty().SetColor(*rgb);actor.GetProperty().SetOpacity(alpha);actor.GetProperty().SetAmbient(0.25);actor.GetProperty().SetDiffuse(0.75)
        renderer.AddActor(actor)
        points.extend(vertices)
    points=np.array(points)
    lo=points.min(axis=0);hi=points.max(axis=0)
    if limits is not None:lo,hi=map(np.array,limits)
    centre=(lo+hi)/2
    e,a=math.radians(elev),math.radians(azim)
    direction=np.array([math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)])
    camera=renderer.GetActiveCamera();camera.SetFocalPoint(*centre);camera.SetPosition(*(centre+direction*120));camera.SetViewUp(0,0,1);camera.ParallelProjectionOn()
    camera.SetParallelScale(max(hi-lo)*0.73)
    window=vtk.vtkRenderWindow();window.SetOffScreenRendering(1);window.SetSize(1500,1100);window.AddRenderer(renderer);window.SetMultiSamples(8)
    for text,pos,size in [(title,(45,1040),27),('JLC3DP resin prototype | millimetres | physical fit test required',(45,28),18)]:
        label=vtk.vtkTextActor();label.SetInput(text);label.SetPosition(*pos);label.GetTextProperty().SetFontSize(size);label.GetTextProperty().SetColor(0.1,0.15,0.2);renderer.AddViewProp(label)
    renderer.ResetCameraClippingRange();window.Render()
    capture=vtk.vtkWindowToImageFilter();capture.SetInput(window);capture.SetScale(1);capture.ReadFrontBufferOff();capture.Update()
    writer=vtk.vtkPNGWriter();writer.SetFileName(str(path));writer.SetInputConnection(capture.GetOutputPort());writer.Write();window.Finalize()

def main():
    OUTPUT.mkdir(parents=True,exist_ok=True)
    checked_board_geometry()
    cover=build_cover()
    board=board_context()
    parts,registration=terminals()
    checks=validate(cover,board,parts)
    mesh_cover=export_mesh(print_orientation(cover),OUTPUT/'faston-cover-v2.stl')
    cq.exporters.export(cover,str(OUTPUT/'faston-cover-v2.step'))
    assembly=cq.Assembly(name='FASTON_cover_fit_reference')
    assembly.add(board,name='PCB_end_1p6mm',color=cq.Color(0.08,0.32,0.23))
    for name,part in parts.items():assembly.add(part,name=name,color=cq.Color(0.7,0.72,0.74))
    assembly.add(cover,name='Cover',color=cq.Color(0.15,0.48,0.82,0.4))
    assembly.export(str(OUTPUT/'faston-cover-fit-assembly.step'))
    metal=[(v,'#bfc5cd',1) for v in parts.values()]
    render([(board,'#23604b',1),*metal,(cover.translate((30,0,0)),'#3f87c4',1)],OUTPUT/'exploded.png','One-piece cover: slide left onto the PCB short edge',azim=-125)
    render([(cover,'#3f87c4',1)],OUTPUT/'underside.png','Hollow interior, open throat and two integral slide rails',elev=-27,azim=-135)
    render([(board,'#23604b',1),*metal,(cover,'#3f87c4',0.25)],OUTPUT/'fitted.png','Fitted position — transparent cover for clearance review')
    render([(board,'#23604b',1),(cover,'#3f87c4',1)],OUTPUT/'rails.png','Underside: rail lips capture the PCB beside its slots',elev=-25,azim=-45)
    report={'revision':P['revision'],'units':'mm','material_assumption':'JLC3DP SLA resin; exact resin grade to be selected with the service. Rigid slide fit; no flexing required.','hardware':'None. One printed part; no screws, latch or separate retaining plate.','parameters':P,'source_drawing':'components/sources/C305825.pdf, TE C-1217754 D1, sheet 1','manufacturer_page':'https://www.te.com/en/product-1217754-1.html','pcb_sha256':hashlib.sha256((ROOT/'zudo-bus.kicad_pcb').read_bytes()).hexdigest(),'model_registration':registration,'geometry_checks':checks,'meshes':{'cover':mesh_cover},'physical_fit_tested':False,'pcb_modified':False}
    (OUTPUT/'fit-report.json').write_text(json.dumps(report,indent=2)+'\n')
    formatter=ROOT/'doc/node_modules/.bin/prettier'
    if formatter.exists():
        subprocess.run([str(formatter),'--write',str(OUTPUT/'fit-report.json')],check=True)
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
