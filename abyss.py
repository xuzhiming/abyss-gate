"""Blender 5.3 • Nine gates, south entrance looking toward +Y. SI units."""
import bpy as b, math, os, sys, random
from math import sin,cos,pi,tau,sqrt,atan2,exp,radians
from mathutils import Vector as V,Matrix as M
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='block' in args
random.seed(319)
U=random.uniform
C=b.context; D=b.data
b.ops.wm.read_factory_settings(use_empty=True)
S=C.scene
S.name='沉渊之眼  |  Sanctuary'
def coll(name,parent=None):
 c=D.collections.new(name);(parent or S.collection).children.link(c);return c
floor=coll('01  •  潮汐轮盘   /   Tide dial')
eye=coll('02  •  神谕之眼   /   Oracle')
gates=coll('03  •  九扇门   /   Portals')
aqua=coll('04  •  深海遗迹   /   Colonnade')
arms=coll('05  •  卷须   /   Kraken')
life=coll('06  •  珊瑚与鱼群   /   Reef')
fx=coll('07  •  引路之光   /   Particles')
lights=coll('08  •  潮光   /   Lighting')
cams=coll('09  •  机位   /   Cameras')
def clr(hex):
 if type(hex)!=str:return tuple(hex)
 return tuple((int(hex[i:i+2],16)/255)**2.2 for i in (0,2,4))
def node(t,x,y,**kw):
 n=nodes.new('ShaderNode'+t);n.location=x,y
 for k,v in kw.items():setattr(n,k,v)
 return n
def link(out,n,i):links.new(out,n.inputs[i])
def mathn(op,x,y,px,py):
 n=node('Math',px,py,operation=op)
 for a,j in ((x,0),(y,1)):
  if isinstance(a,(float,int)):n.inputs[j].default_value=a
  else:link(a,n,j)
 return n.outputs[0]
def ramp(x,stops,px,py):
 n=node('ValToRGB',px,py); link(x,n,0); r=n.color_ramp;r.elements.remove(r.elements[1])
 for i,(s,c) in enumerate(stops):
  e=r.elements.new(s) if i else r.elements[0];e.position=s;e.color=(*clr(c),1)
 return n.outputs[0]
def mat(name,col,met=0,rough=.35,em=0,pat=None,bump=0,scale=2.2):
 global nodes,links,bs
 m=D.materials.new(name);m.use_nodes=True
 nodes=m.node_tree.nodes;links=m.node_tree.links;bs=nodes.get('Principled BSDF')
 bs.location=(380,0);nodes.get('Material Output').location=(700,0)
 m.diffuse_color=(*clr(col),1);m.metallic=met;m.roughness=rough
 def inp(k,v):bs.inputs[k].default_value=v
 inp('Base Color',m.diffuse_color);inp('Metallic',met);inp('Roughness',rough)
 if em:inp('Emission Color',m.diffuse_color);inp('Emission Strength',em);m.cycles.emission_sampling='NONE'
 if pat or bump:
  xyz=node('TexCoord',-1020,20).outputs['Object']
  n=node('TexNoise',-810,180);link(xyz,n,0)
  for k,v in [('Scale',scale),('Detail',5),('Roughness',.64),('Distortion',1.5)]:n.inputs[k].default_value=v
  if pat:
   o=ramp(n.outputs[0],[(.31,pat[0]),(.52,col),(.69,pat[1]),(.75,pat[-1])],-420,220)
   link(o,bs,'Base Color')
   if em:link(o,bs,'Emission Color')
  if bump:
   f=node('TexNoise',-800,-200);link(xyz,f,0);f.inputs['Scale'].default_value=scale*5;f.inputs['Detail'].default_value=3
   z=node('Bump',50,-260);z.inputs['Strength'].default_value=.38;z.inputs['Distance'].default_value=bump
   link(f.outputs[0],z,'Height');link(z.outputs[0],bs,'Normal')
   link(mathn('ADD',mathn('MULTIPLY',f.outputs[0],.27,-510,-260),rough-.135,-270,-260),bs,'Roughness')
 return m
gold=mat('鎏金 | bright edges','f9bd5c',.86,.2,.045,['aa581f','ffdf93'],.004,5)
darkgold=mat('汞金 | old brass','b17933',.85,.3,0,['522813','e5ab50'],.009,4)
ink=mat('乌金 | niello','141317',.65,.26)
glint=mat('金线 | sun wire','ffbf55',.56,.23,.65)
st=mat('孔雀岩 | flooded basalt','122831',.37,.204,0,['061720','27454d','967855'],.085,1.92)
rim=mat('青铜 | hammered','32434a',.65,.275,0,['111624','638084','937b51'],.019,2.1)
rock=mat('海蚀柱 | verdigris','25424b',.36,.32,0,['0e1924','48686c','a2845e'],.043,1.6)
aby=mat('玄武岩 | rift','0d202a',.15,.41,0,['06111d','254654'],.09,1)
panels=[mat('翠玉 | jade','004534',.25,.255,.16,['001e22','007453','bf974d'],.019,2.7),mat('朱砂 | garnet','6d1c18',.22,.25,.12,['270915','922f1c','ffae47'],.018,2.5),mat('堇青 | iolite','423567',.27,.29,.14,['191631','67589b','bb8d56'],.018,2.3)]
gem=[mat('切面 | '+s,s,.48,.13,.36) for s in ['02bc89','e63a0a','9950dd']]
shine=mat('日冕 | amber fire','ffb027',0,.35,3.4)
core=mat('星核 | white fire','ffcf6b',0,.33,8)
dust=mat('浮游 | cyan sparks','2afaff',.12,.3,3)
# Local mesh builders. Z up, local -Y faces the viewer.
I=M.Identity(4)
def at(x=0,y=0,z=0,ang=0):return M.Translation((x,y,z))@M.Rotation(ang,4,'Z')
def xy(r,a,z=0):return (r*cos(a),r*sin(a),z)
def seq(n):return [j/n for j in range(n+1)]
def begin(c,A=I):
 global vs,fs,mi,sm,ms,col,T
 vs=[];fs=[];mi=[];sm=[];ms=[];col=c;T=A.copy()
def surface(v,f,m,s=False):
 j=len(vs);vs.extend(v)
 if m not in ms:ms.append(m)
 mi.extend([ms.index(m)]*len(f));sm.extend([s]*len(f))
 fs.extend(tuple(i+j for i in face) for face in f)
def obj(name,bevel=0):
 global vs,fs,ms,sm,mi
 mesh=D.meshes.new(name);mesh.from_pydata(vs,[],fs);mesh.update()
 for m in ms:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',mi);mesh.polygons.foreach_set('use_smooth',sm)
 o=D.objects.new('SM_'+name,mesh);col.objects.link(o);o.matrix_world=T
 if bevel:
  mod=o.modifiers.new('Worn edges','BEVEL');mod.width=bevel;mod.segments=3;mod.harden_normals=True
  mod=o.modifiers.new('Face normals','WEIGHTED_NORMAL');mod.keep_sharp=True
 vs=[];fs=[];ms=[];sm=[];mi=[]
 return o
def grid(n,l,loop=False):
 return [(k*n+i,k*n+(i+1)%n,((k+1)%l)*n+(i+1)%n,((k+1)%l)*n+i) for k in range(l-1+loop) for i in range(n)]
def lathe(x,y,profile,m,n=48):
 v=[(x+r*cos(t*tau/n),y+r*sin(t*tau/n),z) for r,z in profile for t in range(n)]
 f=grid(n,len(profile))
 surface(v,f+[tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))],m,True)
def cyl(x,y,z,r,h,m,n=48):
 lathe(x,y,[(r,z-h/2),(r,z+h/2)],m,n)
def ball(p,r,m,n=12,q=8,rot=None,s=True):
 a,b1,c=r if isinstance(r,(tuple,list)) else (r,)*3
 v=[];f=[]
 for j in range(1,q):
  t=pi*(j/q-.5)
  for i in range(n):
   u=i*tau/n;v.append((a*cos(u)*cos(t),b1*sin(u)*cos(t),c*sin(t)))
 f=grid(n,q-1);k=len(v);v+=[(0,0,-c),(0,0,c)]
 for i in range(n):
  f.extend([(k,(i+1)%n,i),(k+1,k-n+i,k-n+(i+1)%n)])
 surface([V(p)+(rot@V(x) if rot else V(x)) for x in v],f,m,s)
def tube(points,r,m,n=9,loop=False):
 pts=list(map(V,points));v=[];u=None;L=len(pts)
 for j,p in enumerate(pts):
  d=(pts[(j+1)%L if loop else min(j+1,L-1)]-pts[j-1 if loop else max(j-1,0)]).normalized()
  u=d.orthogonal().normalized() if u==None else (u-d*u.dot(d)).normalized()
  w=d.cross(u);rad=r[j] if type(r) in (tuple,list) else r
  for i in range(n):
   a=tau*i/n;v.append(p+rad*(u*cos(a)+w*sin(a)))
 f=grid(n,L,loop)
 if not loop:f+=[tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))]
 surface(v,f,m,True)
def ring(p,r,w,m,X=(1,0,0),Y=(0,1,0),N=48,n=8):
 # start tangent frame on the ring's normal
 X=V(X);Y=V(Y);u=X.cross(Y).normalized()
 surface([V(p)+(r+w*cos(j*tau/n))*(X*cos(i*tau/N)+Y*sin(i*tau/N))+u*w*sin(j*tau/n) for i in range(N) for j in range(n)], [f[::-1] for f in grid(n,N,True)],m,True)
def prism(poly,l,h,m,wall=False):
 if sum(x*y1-y*x1 for (x,y),(x1,y1) in zip(poly,poly[1:]+poly[:1]))<0:poly=poly[::-1]
 n=len(poly);v=[(x,-t,y) if wall else (x,y,t) for t in [l,h] for x,y in poly]
 surface(v,grid(n,2)+[tuple(reversed(range(n))),tuple(range(n,2*n))],m)
def box(x,y,z,a,b,c,m):prism([(x+i*a*.5,y+j*b*.5) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],z-c*.5,z+c*.5,m)
def bez(pts,n=18):
 out=[]
 for i in range(0,len(pts)-1,3):
  a,h,k,d=map(V,pts[i:i+4])
  out.extend([(1-t)**3*a+3*t*(1-t)**2*h+3*t*t*(1-t)*k+t**3*d for t in seq(n)[:-1]])
 return out+[V(pts[-1])]
def segment(r1,r2,a,b,z,h,m,n=7):
 poly=[xy(r2,a+(b-a)*t)[:2] for t in seq(n)]+[xy(r1,b-(b-a)*t)[:2] for t in seq(n)]
 prism(poly,z-h,z,m)
def arc(r,H=1.96,a=0,b=pi,n=48):
 return [(r*cos(a+(b-a)*t),H+r*sin(a+(b-a)*t)) for t in seq(n)]
def arch(r,z=.19,H=1.96):return [(r,z)]+arc(r,H)+[(-r,z)]
def place(i):
 if i<3:return at((i-1)*3.52, -6.48,0,0)
 s=-1 if i<6 else 1;j=i%3
 return at(s*(5.62-1.78*j),-1.27+2.9*j,0,-s*radians(19 if i==8 else 46.5))
def camera(name,loc,target,lens,frame,ortho=0):
 d=D.cameras.new(name);o=D.objects.new('CAM_'+name,d);cams.objects.link(o);o.location=loc;o.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler()
 d.lens=lens;d.clip_end=160
 if ortho:d.type='ORTHO';d.ortho_scale=ortho
 marker=S.timeline_markers.new(name,frame=frame);marker.camera=o
 return o
views=[]
for i,label in enumerate(['01_South','02_West','03_North','04_East']):
 a=i*pi/2;views.append(camera(label,(-23.8*sin(a),-23.8*cos(a),18.85),(0,0,1.3),52 if i==0 else 49,i+1))
views.append(camera('05_Plan',(0,0,35),(0,0,0),50,5,33.6))
S.frame_end=len(views);S.camera=views[0]
def light(name,pos,energy,color,size,target=None,rect=None):
 l=D.lights.new(name,'AREA' if target else 'POINT');o=D.objects.new(name,l);lights.objects.link(o);o.location=pos
 l.energy=energy;l.color=clr(color)
 if target:
  o.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler();l.shape='DISK';l.size=size
  if rect:l.shape='RECTANGLE';l.size_y=rect
 else:l.shadow_soft_size=size
 return o
S.world=D.worlds.new('Pelagic blue');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.007,.036,.051,1)
light('Pearl',(-5,-7,14),1420,'ffebd6',6,(0,0,0))
light('Zenith',(4,1,14),795,'d1eeff',5,(1,0,0))
light('Tide',(-1,10,9),1350,'32e9ff',6,(0,0,2),1.5)
light('Blue caustic',(-11,4,5),690,'33ceff',4,(-3,0,1),1)
light('Eastern glint',(10,-3,6),770,'ffd89e',3,(3,0,1),.8)
light('Portal',(1.79,3.08,.64),75,'ffb33a',.34)
if draft:
 begin(floor);cyl(0,0,-.25,12,.5,st,128);obj('Dial')
 begin(eye);prism([(0,3.95),(-3.96,-2.12),(3.96,-2.12)],0,.24,gold);ball((0,0,.24),(2,1.95,.36),dust);obj('Eye')
 for j in range(9):
  begin(gates,place(j));prism(arch(1.1),-.4,.4,panels[j//3] if j!=8 else shine,True);box(0,0,.13,2.65,1.2,.26,rim);obj('Gate')
 for j in range(-8,9):
  a=j*pi/14;begin(aqua);cyl(11.2*sin(a),11.2*cos(a),3,.56,6,rock);obj('Drum')
else:
 for src in ['stone','portals','deep']:
  exec((root/(src+'.py')).read_text())
S.render.engine='CYCLES';cy=S.cycles;cy.samples=16;cy.adaptive_threshold=.03;cy.use_denoising=True;cy.max_bounces=4;cy.diffuse_bounces=1;cy.glossy_bounces=3;cy.sample_clamp_indirect=4;cy.use_adaptive_sampling=True
S.view_settings.exposure=-.38;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.render.resolution_x=1920;S.render.resolution_y=1440;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath='//views/Gate-'
g=D.node_groups.new('Bioluminescence','CompositorNodeTree');S.compositing_node_group=g
g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
render=g.nodes.new('CompositorNodeRLayers');render.location=(-350,0);gl=g.nodes.new('CompositorNodeGlare')
gl.inputs['Type'].default_value='Fog Glow';gl.inputs['Threshold'].default_value=1.03;gl.inputs['Strength'].default_value=1.37;gl.inputs['Size'].default_value=.56
out=g.nodes.new('NodeGroupOutput');out.location=(320,0);g.links.new(render.outputs[0],gl.inputs[0]);g.links.new(gl.outputs[0],out.inputs[0])
for screen in D.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.region_3d.view_distance=18;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD';sp.clip_end=250
print('Geometry:',len(D.objects),sum(len(me.polygons) for me in D.meshes),'faces',flush=True)
S.frame_set(1);S.camera=views[0]
C.preferences.filepaths.save_version=0
S['Navigation']='01 South • 02 West • 03 North • 04 East • 05 Plan / all geometry'
S['Units']='metres'
for src in ['abyss.py','stone.py','portals.py','deep.py','设计记录.md']:
 t=D.texts.new(src);t.write((root/src).read_text())
if not draft:
 b.ops.wm.save_as_mainfile(filepath=str(root/'沉渊之眼.blend'),compress=True)
if args:
 S.render.resolution_percentage=40 if draft else int(args[0]);cy.samples=2 if draft else int(args[1])
 S.render.use_persistent_data=True
 for ix in [1] if draft else map(int,args[2:]):
  S.frame_set(ix);S.camera=views[ix-1];S.render.filepath=str(root/('build' if S.render.resolution_percentage<100 else 'views')/(S.camera.data.name+'.png'))
  b.ops.render.render(write_still=True)
