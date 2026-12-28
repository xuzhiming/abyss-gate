"""Render true elevations from the saved Blender scene. No edits to the .blend."""
import bpy as b
from pathlib import Path
from mathutils import Vector as V
from math import pi,sin,cos
folder=Path(__file__).resolve().parent
s=b.context.scene
for m in list(s.timeline_markers):s.timeline_markers.remove(m)
s.frame_set(5)
for c in s.collection.children:
 if c.name[:2] in ('04','05','06','07'):c.hide_render=True
for o in s.objects:
 if o.type=='LIGHT' and o.name in ('Gilded reflection','Portal','Solar path','Luminous wake'):o.hide_render=True
s.render.resolution_x=2048;s.render.resolution_y=512;s.render.resolution_percentage=100
s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA'
s.render.use_compositing=False;s.cycles.samples=8
s.render.use_persistent_data=True
s.view_settings.exposure=.22
cam=s.camera
cam.data.type='ORTHO';cam.data.ortho_scale=16
gates=next(c for c in s.collection.children if c.name.startswith('03'))
for c in gates.children:
 pts=[o.matrix_world@V(p) for o in c.objects for p in o.bound_box]
 print('Door',c.name,[(round(min(p[i] for p in pts),4),round(max(p[i] for p in pts),4)) for i in range(3)],flush=True)
for j in range(4):
 a=j*pi/2
 cam.location=(-26*sin(a),-26*cos(a),1.64)
 cam.rotation_euler=(V((0,0,1.64))-cam.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(folder/'build'/('ortho%d.png'%j))
 b.ops.render.render(write_still=True)
