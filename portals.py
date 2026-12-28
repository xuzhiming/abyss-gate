# Each doorway is a linked kit. The open leaves pivot on their own hinge origins.
def line(points,r,m=gold,depth=.39,n=9,close=False):
 tube([(x,-depth,z) for x,z in points],r,m,n,close)
def stroke(points,r,m=gold,depth=.39,k=1):
 p=bez([(x*k,-depth,z) for x,z in points],12)
 tube(p,[r*(.13+.87*sin(pi*(.09+.91*t))**.61) for t in seq(len(p)-1)],m,9)
def coin(x,z,R,w,m=gold,depth=.39):
 ring((x,-depth,z),R,w,m,(1,0,0),(0,0,1),48)
def squiddy(x,z,k,d):
 def P(a,b1,h=0):return(x+k*a,-d-k*h,z+k*b1)
 for s in [-1,1]:
  paths=[[(.07,.12),(.02,-.23),(.73,-.12),(.42,.05),(.26,.14),(.47,.31),(.61,.1)],
   [(.05,.07),(.12,-.29),(.69,-.11),(.56,-.49),(.53,-.57),(.64,-.63),(.62,-.71)],
   [(.02,.04),(.15,-.35),(.46,-.34),(.32,-.61),(.28,-.69),(.24,-.73),(.29,-.82)],
   [(.025,.01),(-.04,-.24),(.23,-.41),(.095,-.67),(.06,-.74),(.042,-.82),(.091,-.9)]]
  for j,path in enumerate(paths):
   p=bez([P(s*a,b1,.038+.014*j) for a,b1 in path],11)
   tube(p,[k*(.054*(1-t)**.76+.004) for t in seq(len(p)-1)],gold)
  ball(P(s*.104,.162,.123),(.048*k,.03*k,.048*k),ink)
  ball(P(s*.117,.169,.151),(.018*k,.016*k,.018*k),glint,8,5)
  p=bez([P(.15*s,.22,.11),P(.08*s,.33,.18),P(.019*s,.22,.2),P(0,.075,.18)])
  tube(p,[k*.024*(1-.8*t) for t in seq(len(p)-1)],gold)
 p=bez([P(0,.044),P(0,.24),P(0,.45),P(0,.68)],24)
 tube(p,[k*(.009+.212*sin(pi*(t**.77))**1.24*(1-.19*t)) for t in seq(len(p)-1)],gold,12)
 ball(P(0,.071,.139),(.054*k,.039*k,.077*k),darkgold)
def sundial(x,z,k,d):
 for r,w,m in [(.251,.037,ink),(.224,.024,gold),(.166,.018,glint),(.097,.02,gold)]:
  coin(x,z,r*k,w*k,m,d)
 ball((x,-d,z),(.058*k,.057*k,.058*k),glint)
 for i in range(16):
  a=i*pi/8;h=(.825 if i%8==0 else (.53 if i%2==0 else .378))
  def pt(u,v):return (x+(sin(a)*u+cos(a)*v)*k,z+(cos(a)*u-sin(a)*v)*k)
  stroke([pt(.252,0),pt(.29,.08),pt(h*.68,-.055),pt(h*.81,0),pt(h*.92,.035),pt(h*.96,.031),pt(h,0)],.039*k if i%2==0 else .024*k,gold if i%2==0 else glint,d)
def lantern(d):
 coin(0,2.21,.143,.024,glint,d);ball((0,-d,2.1),.069,gold)
 for poly in [[(-.33,1.93),(0,2.14),(.33,1.93)],[(-.175,1.16),(0,1.02),(.175,1.16)],[(-.061,1.05),(0,.69),(.061,1.05)],[(-.056,1.29),(-.092,1.48),(-.04,1.43),(.008,1.72),(.096,1.47),(.032,1.29)]]:
  prism(poly,d-.019,d+.018,glint,True)
 for s in (-1,1):
  for z,w in [(1.9,.34),(1.207,.155)]:line([(0,z),(w*s,z)],.032,gold,d)
  line([(s*.27,1.84),(s*.141,1.265),(0,1.23)],.026,glint,d)
  stroke([(.125,1.22),(.36,1.28),(.33,1.68),(.48,1.61),(.62,1.52),(.45,1.4),(.44,1.54)],.029,glint,d,s)
  stroke([(.11,1.19),(.2,1.25),(.38,1.44),(.426,1.28),(.46,1.18),(.29,1.21),(.364,1.28)],.028,gold,d,s)
def archline(r,base,w,d,m):
 line([(r,base)]+arc(r)+[(-r,base)],w,m,d)
def dress(k):
 box(0,0,.106,2.68,1.18,.23,rock)
 box(0,0,.237,2.43,1,.068,darkgold)
 for j in range(7):box((j-3)*.368,0,.139,.352,1.215,.189,rim if j%3 else rock)
 obj('Threshold',.031)
 for r0,r,d,m in [(.836,1.086,.332,rim),(1.07,1.135,.241,rock),(.79,.85,.354,darkgold)]:
  prism(arch(r,.255)+arch(r0,.255)[::-1],-d,d,m,True)
 obj('Archivolt',.016)
 for side in (-1,1):
  for r,w,d,m in [(1.105,.032,.255,darkgold),(1.022,.047,.332,gold),(.929,.016,.34,darkgold),(.839,.024,.363,glint),(.8,.029,.34,gold),(.765,.018,.273,darkgold),(1.13,.018,.13,gold)]:
   archline(r,.25,w,side*d,m)
  for i in range(15):
   a=i*pi/14
   ball((.93*cos(a),side*.347,1.96+.93*sin(a)),.036,gold,8,5)
  for i in range(9):
   a=i*pi/8;line(arc(1.128,1.96,max(0,a-.012),min(pi,a+.012),2),.025,gold,side*.24)
   if 0<i<8:tube([(1.13*cos(a),-.227,1.96+1.13*sin(a)),(1.13*cos(a),.227,1.96+1.13*sin(a))],.015,darkgold)
  for s in (-1,1):
   x=s*.952;y=side*.342
   lathe(x,y,[(.11,.27),(.117,.44),(.069,.6),(.063,1.81),(.112,1.95),(.107,2.04)],darkgold,12)
   for z,r,h in [(.31,.143,.1),(.488,.119,.062),(.547,.093,.038),(1.84,.103,.05),(1.945,.145,.087),(2.024,.136,.039)]:
    cyl(x,y,z,r,h,gold,12)
   for z in [.74,1.14,1.56,1.925]:ball((x,y+side*.08,z),.044,gold,8,5,s=False)
   stroke([(0,2.93),(.118,3.07),(.18,3.05),(.29,3.2),(.189,3.14),(.11,3.29),(.014,3.31)],.045,gold,side*.348,s)
   stroke([(0,2.87),(.017,2.75),(.23,2.86),(.173,2.65),(.101,2.57),(.071,2.73),(.121,2.696)],.022,gold,side*.358,s)
  for m,r,h,d in [(darkgold,.173,.33,.36),(gold,.151,.263,.406),(ink,.105,.174,.441),(gem[k],.083,.149,.471)]:
   ball((0,side*d,3.055),(r,.082,h),m,8,6,s=False)
 tube([(0,-.394,3.055),(0,.394,3.055)],.094,darkgold,10)
 obj('Crown • chased gold')

# Cut each original motif at the centre seam, cap it and reuse it on the reverse.
import bmesh
def half_seal(mesh,side):
 bm=bmesh.new();bm.from_mesh(mesh)
 cut=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
       plane_co=(0,0,0),plane_no=(side,0,0),dist=.00001,clear_inner=True)
 edges=[e for e in cut['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
 if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
 out=mesh.copy();bm.normal_update();bm.to_mesh(out);out.update();bm.free()
 return out
templates={};seals={};doors={}
for j in range(9):
 k=j//3;A=place(j);opened=j==8
 c=coll('%02d  '%(j+1)+['潮生','长明','曜轮'][k]+('  •  OPEN' if opened else ''),gates)
 if k not in templates:
  begin(c,A);dress(k);templates[k]=list(c.objects)
  if k==0:squiddy(0,1.56,1.035,.148)
  if k==1:lantern(.15)
  if k==2:sundial(0,1.54,1.09,.148)
  name=['Nautilus','Vigil','Helios'][k]
  motif=obj(name)
  for sign in [-1,1]:
   seals[k,sign]=half_seal(motif.data,sign)
  D.objects.remove(motif,do_unlink=True)
 else:
  for orig in templates[k]:
   ob=orig.copy();ob.matrix_world=A;c.objects.link(ob)
 for s in [-1,1]:
  angle=s*radians(42 if s<0 else 82) if opened else 0
  H=A@at(s*.794,0,0,angle)
  begin(c,H)
  pts=[(0,.27),(-s*.791,.27)]+[(-s*(.794-x),z) for x,z in arc(.794,1.96,pi/2-.0038,0,32)]
  prism(pts,-.109,.109,panels[k],True)
  for n in range(1,5):
   x=s*(.168*n-.794);h=1.96+sqrt(.79**2-(n*.168)**2)
   box(x,0,(h+.269)/2,.007,.221,h-.269,ink)
  pivot=obj('Leaf • pivot %02d %s'%(j+1,'L' if s<0 else 'R'),.012)
  pivot['gate']=j;pivot['wing']=s;pivot['pose']=angle
  pivot['center']=[A.translation.x,A.translation.y,A.to_euler().z]
  for f in [-1,1]:
   line(pts,.016,darkgold,f*.106,close=True)
   if opened:line([((x+s*.4)*.88-s*.4,(z-1.44)*.94+1.44) for x,z in pts],.011,gold,f*.114,close=True)
  trim=obj('Leaf • trim');trim.parent=pivot;trim.matrix_basis=I
  if opened:
   sundial(0,1.548,.593,.144)
   medallion=obj('Leaf • solar crest')
  for face in [1,-1]:
   if opened:
    crest=medallion if face==1 else medallion.copy()
    if face==-1:c.objects.link(crest)
   else:
    crest=D.objects.new('SM_'+['Nautilus','Vigil','Helios'][k]+' • '+('front' if face==1 else 'back'),seals[k,s*face])
    c.objects.link(crest)
   crest.parent=pivot
   crest.matrix_basis=at(-s*(.398 if opened else .794),0,0,0 if face==1 else pi)
   crest['face']=face
