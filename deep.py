# Rings of column drums. Camera cuts are keyed only on near foreground masonry.
def cut(o,px,py):
 for idx in range(5):
  a=idx*pi/2;proj=-px*sin(a)-py*cos(a)
  o.hide_render=(idx!=4 and proj>6.6)
  o.hide_viewport=o.hide_render
  o.keyframe_insert('hide_viewport',frame=idx+1)
  o.keyframe_insert('hide_render',frame=idx+1)
 o.hide_viewport=False;o.hide_render=False
basalt=mat('深海柱 | slate','152f37',.23,.32,0,['091720','314956','695b3f'],.052,1.75)
for j in range(-11,12):
 a=j*pi/15;x=11.16*sin(a);y=11.16*cos(a);A=at(x,y,0,-a)
 h=6.95 if abs(j)<4 else 5.43 if abs(j)<7 else 4.52 if abs(j)<9 else (3.52 if abs(j)==9 else .88)
 begin(aqua,A)
 lathe(0,0,[(.826,-.1),(.815,.29),(.78,.42),(.633,.56),(.56,.715),(.522,h-.177),(.68,h-.1),(.669,h)],basalt,24)
 for i in range(16):
  x1,y1,z=xy(.519,i*tau/16)
  lathe(x1,y1,[(.091,.48),(.086,.701),(.052,h-.153),(.028,h-.074)],rock if i%3==0 else basalt,8)
 for z,r,w in [(.31,.785,.036),(.48,.71,.055),(.597,.639,.023),(.72,.602,.027),(h-.24,.588,.033),(h-.149,.644,.034),(h-.045,.669,.027)]+([(2.26,.602,.05),(2.39,.599,.021)] if h>3 else []):
  ring((0,0,z),r,w,gold if w>.028 else darkgold)
  if w>.043:
   for i in range(12):ball(xy(r+.018,i*pi/6,z),.056,gold,8,4,s=False)
 if h>3:
  squiddy(0,3.37 if h>4 else 1.55,.727,.603)
  for z in [1.04,2.16]:
   ball((0,-.602,z),(.055,.065,.12),darkgold,7,4,s=False)
 cut(obj('Column %02d'%(j+12)),x,y)
# set broken arcades along the edge of the abyss
for k in range(34):
 a=k*tau/34;x,y,z=xy(16.6,a);h=U(-2.7,-.65)
 begin(aqua,at(x,y,h,a-pi/2))
 for s in [-1,1]:
  lathe(s*1.53,0,[(.54,-9),(.35,-2),(.296,-.18),(.43,.005),(.43,.14)],aby,10)
  ring((s*1.53,0,-.45),.338,.041,rim,N=16)
 if k%5!=2:
  prism(arc(1.84,0)+arc(1.21,0)[::-1],-.32,.32,rock,True)
  line(arc(1.27,0),.074,rim,.362)
  for q in range(8):
   x1,y1=arc(1.532,0,q*pi/8,pi,2)[0];ball((x1,-.319,y1),.097,darkgold,7,5)
 obj('Drowned gallery',.035)
# column-like scattered silhouettes
begin(aqua)
for i in range(106):
 a=U(0,tau);r=U(18,24);z=U(-8,1);sz=U(.42,1.7)
 x,y,_=xy(r,a);lathe(x,y,[(sz,-17),(.74*sz,z-.61),(.79*sz,z-.23),(.4*sz,z)],aby,8)
obj('Further ruins')
# Deep water backdrop in 3D. Painted vertex radiance plus turbulent noise.
sea=mat('渊 | shafts','034856',0,.6,1)
att=node('VertexColor',-710,260,layer_name='Water')
f=node('TexNoise',-730,-140);f.inputs['Scale'].default_value=12;f.inputs['Detail'].default_value=6;f.inputs['Roughness'].default_value=.66
mix=node('MixRGB',-220,160,blend_type='MULTIPLY');mix.inputs[0].default_value=.89
link(att.outputs[0],mix,1);link(f.outputs[0],mix,2)
emit=node('Emission',120,100);link(mix.outputs[0],emit,0);link(emit.outputs[0],nodes.get('Material Output'),'Surface')
begin(aqua);v=[];rgb=[];N=1024;L=42
rays=[(U(0,tau),U(.007,.036),U(.1,.87)) for i in range(75)]+[(pi/2+t,.014,1.4) for t in [-.16,-.068,.065,.17]]
for j in range(L):
 z=-25+j
 for i in range(N):
  a=tau*i/N;v.append(xy(26,a,z))
  t=a+.41*sin(a*4)*z/22+.003*z
  b1=sum(power*exp(-((t-p)/w)**2) for p,w,power in rays if abs(t-p)<.16)
  q=(.054+.12*(1+cos(a*8))**2+.083*sin(17*a+z*.1)+b1)*exp((z+1)*.178)
  rgb.extend((.0006+.003*q,.022+.375*q,.037+.437*q,1))
surface(v,[p[::-1] for p in grid(N,L)],sea,True);o=obj('Sun shafts • water column')
o.data.color_attributes.new(name='Water',type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',rgb)
# Kraken. Swept skin with two irregular rows of recessed acetabula.
skin=mat('须 | blue mantle','224552',.26,.272,0,['0d1a28','436675','937955'],.026,2.8)
suck=mat('吸盘 | bronze flesh','a77754',.4,.27,0,['4e3b36','e4bd92'],.009,3)
def kraken(points,r,side,detail=True,cutaway=True):
 path=bez([(x*side,y,z) for x,y,z in points],26)
 begin(arms);rads=[r*(1-t)**.83+.013 for t in seq(len(path)-1)]
 tube(path,rads,skin,22)
 if detail:
  for row in (-1,1):
   carry=0
   for j in range(2+int(row==1),len(path)-3):
    carry+=(path[j]-path[j-1]).length
    R=rads[j]
    if carry<R*.796+.043:continue
    carry=0
    tangent=(path[j+1]-path[j-1]).normalized()
    q=tangent.cross(V((0,-1,.23))).normalized()
    normal=(q.cross(tangent)+q*(row*.445+.31*sin(j*.061))).normalized()
    u=normal.cross(tangent);p=path[j]+normal*(R*.966)
    size=R*.197;rot=normal.to_track_quat('Z','Y').to_matrix()
    ball(p,(1.167*size,1.167*size,size*.564),suck,10,6,rot)
    ring(p+normal*size*.429,size*.801,size*.229,suck,tangent,u,12,6)
    ball(p+normal*size*.544,(.602*size,.602*size,.088*size),darkgold,10,5,rot)
 for i in range(2,len(path)-2,2):
  d=(path[i+1]-path[i-1]).normalized();n=d.orthogonal();w=d.cross(n)
  a=U(-pi,pi);p=path[i]+(cos(a)*n+sin(a)*w)*rads[i]*.98
  ball(p,rads[i]*U(.04,.103),rim if i%6 else darkgold,7,4)
 o=obj('Tendril')
 if cutaway:cut(o,side*6,9)
for s in [-1,1]:
 kraken([(10.3,10,-4),(4.82,8.7,-2),(3.8,8.25,-.03),(5.52,7.77,.45),(7.23,7.24,1.1),(8.13,7.81,4.35),(6.33,8.04,5.18),(4.74,8.4,5.95),(3.16,8.14,4.81),(3.72,7.44,3.79),(4.01,7.27,3.29),(4.65,7.19,3.41),(4.68,7.16,3.78)],.741,s)
 kraken([(12,7,-4),(9,10,0),(12.87,7.5,4.82),(10.78,7.35,5.93),(8.44,7.26,7.51),(6.68,8.57,5.26),(7.76,8.15,4.62),(8.22,7.93,4.42),(8.84,8.08,4.65),(8.77,8.08,5.18)],.668,s)
 kraken([(3.93,-6.67,-.62),(5.15,-5.85,.49),(6.88,-5.78,.11),(6.84,-4.14,.244),(6.93,-2.95,.42),(6.13,-2.61,.225),(6.66,-1.6,.244),(7.12,-.64,.19),(7.61,-1.3,.29),(7.27,-1.42,.41)],.353,s,True,False)
# paths of light escaping the open door
begin(fx)
portal=place(8)
prism(arch(.779,.27),-.022,.022,shine,True)
o=obj('Portal • amber membrane');o.matrix_world=portal
begin(fx)
for j in range(24):
 path=bez([(1.816,4.06,.85),(2.51,5.58,3.04),(3.3,5.24,2.9),(3.99,5.38,2.35),(5.11,5.41,1.57),(6.33,6.38,3.91),(5.04,6.74,3.54),(4.69,6.76,3.44),(4.95,6.47,2.97),(5.25,6.44,3.24)],22)
 phase=U(0,tau);rad=U(.025,.3);size=U(.003,.017)
 for i,t in enumerate(seq(len(path)-1)):
  path[i]+=V((0,cos(16*t+phase),sin(16*t+phase)))*rad*(1-t)**.61
 tube(path,[size*(1-t)**.75+.0009 for t in seq(len(path)-1)],core if j%6==1 else (shine if j%2 else glint),6)
 for i in range(9):
  p=random.choice(path[:44]);ball(p+V([U(-.35,.35) for v in p]),U(.006,.033),shine if i%3 else core,7,5)
obj('Ariadne • solar ribbon')
for j in range(850):
 a=U(0,tau);r=U(7.7,16.2);p=xy(r,a,U(-.4,5.7))
 ball(p,U(.005,.024),dust if j%5 else glint,6,4)
obj('Bioluminescent plankton')
light('Gilded reflection',(2.2,4.68,1.23),52,'ffad32',.41)
light('Grazing strip',(-2,-11,5.5),195,'ffe0ac',5,(0,-5,1.4),.59)
light('Luminous wake',(5.2,6.45,2.97),139,'ffba53',.64)
# Branching gorgonians, kelp blades and encrusting sponges
red=mat('海柳 | gorgonian','b44634',.2,.34,.074,['572635','f9855b'],.008,4)
bud=mat('珊瑚 | tips','ff9870',.32,.32,.17)
kelp=mat('海草 | ribbon','127070',.26,.27,0,['052928','64b799'],.02,3.5)
blue=mat('管海绵 | lapis','255176',.18,.27,0,['281f46','657fa6'],.01,4)
def reef(x,y,k):
 begin(life,at(x,y,0,U(-1.63,1.63)))
 for i in range(18):
  a=U(0,tau);r=U(.03,.77)*k;sz=U(.064,.34)*k
  ball(xy(r,a,.04*k),(sz,sz*.89,sz*U(.54,1.07)),random.choice([rock,aby,basalt]),8,5,s=False)
 def twig(p,ang,h,l):
  q=p+V((sin(ang)*h,U(-.24,.24)*h,cos(ang)*h))
  tube([p,p.lerp(q,.6)+V((h*.08,0,0)),q],[h*.205,h*.143,h*.117],red,7)
  if l:
   twig(q,ang*.73+U(.19,.81),h*U(.57,.83),l-1)
   twig(q,ang*.66-U(.14,.72),h*U(.57,.93),l-1)
  else:ball(q,h*.168,bud,6,4)
 for i in range(4):
  twig(V((U(-.32,.24)*k,U(-.18,.2)*k,.073*k)),(i-1.5)*.53,.31*k,3)
 for i in range(9):
  a=U(0,tau);r=U(.32,.62)*k
  size=U(.04,.088)*k;h=U(.17,.391)*k
  pos=xy(r,a,h)
  tube([xy(r*.81,a,.027),xy(r*.89,a,h*.67),pos],[size*.66,size,size*.82],blue,8)
  ring(pos,.79*size,.143*size,gold if i%4==0 else rim,N=9,n=5)
  ball(pos,(.68*size,.68*size,.11*size),ink,7,4)
 for i in range(11):
  a=U(0,tau);r=U(.22,.41)*k;h=U(.2,.57)*k
  path=[xy(r+k*(.32*t*t+.047*sin(t*6)),a+.4*t,t*h) for t in seq(9)]
  tube(path,[.004+.057*k*sin(t*pi)**.83 for t in seq(9)],kelp,5)
 obj('Reef cluster')
for s in [-1,1]:
 for x,y,k in [(7.11,-.94,.64),(5.1,3.24,.61),(3.49,5.57,.56),(8.39,5.15,1.02),(9.94,1.32,1.21),(9.3,-3.87,.81),(8.4,-6.32,1.21),(6.81,-8.02,1.34),(5.6,-9.73,.76),(3.21,8.34,.94),(7.76,7.83,1.13),(1.19,-10.95,1.25)]:reef(x*s,y,k*U(.83,1.1))
# Shoals swim behind the colonnade
fish=mat('青鲭 | school','104153',.53,.32,0,['001521','8cebdd'],.006,7)
for j in range(14):
 a=tau*j/14+.096;begin(life,at(*xy(U(13.5,15.2),a,U(.27,2.9)),a+pi/2))
 for i in range(16):
  x=U(-1.91,1.91);y=U(-1.36,1.36);z=U(-.61,.61)+x*.21;w=U(.1,.242)
  ball((x,y,z),(w,w*.305,w*.42),fish,9,6)
  prism([(x-w*.68,z),(x-w*1.48,z+w*.49),(x-w*1.31,z),(x-w*1.48,z-w*.49)],-y-.009,-y+.009,fish,True)
  ball((x+w*.54,y+w*.254,z+w*.055),w*.056,dust,6,4)
 obj('Mackerel')
# Ocean floor, bright slivers of refracted skylight and gold on the threshold
begin(aqua);cyl(0,0,-18,25.94,.25,aby,96);obj('Abyssal shelf')
for i,(p,t,e,w) in enumerate([((-6,11.6,7),(-4,6,0),1030,2),((.7,13,7),(.24,5,0),1450,1.1),((5.3,10.6,7.8),(6,6,1),980,2),((-8,-3,6),(-8,-5,0),420,1.42),((8,-6,7),(7,-7,0),570,1.74),((1.1,-11,6),(.3,-8,.2),440,1.2)]):
 light('Refraction %02d'%i,p,e,'4aeaff',w,t,.205)
light('Skylight',(-.5,-3.6,8),520,'fff3da',2.6,(-2,-5,1),.4)
light('Solar path',(2.1,4.06,1.67),242,'ffb840',1.1,(1.4,3.4,0),.59)
# Flame membrane and gold dust
begin(fx,place(8))
veil=mat('光幕 | dawn','ffba2e',0,.35,6.4,['ad5006','ffef98'],0,1.75)
prism(arch(.747,.276),-.049,.049,veil,True)
for j in range(85):
 ball((U(-.691,.691),U(-.74,-.11),U(.41,2.36)),U(.005,.026),core,6,4)
obj('Dawn • motes')
# Thin glints on the moving water film
begin(fx)
for j in range(1190):
 r=sqrt(U(10,130));a=U(0,tau)
 ball(xy(r,a,.006),(.011,U(.009,.033),.008),random.choice([glint,darkgold,darkgold,rim,rim,dust]),5,4)
obj('Glints • tide pool')
# A stream of sparks fading out into the hall
begin(fx,place(8))
for j in range(13):
 offset=U(-.27,.21)
 p=bez([(-.12,-.17,1.9+offset),(.41,-.54,1.37+offset),(-.22,-.66,.69+offset),(-.48,-1.37,.53+offset),(-.84,-1.86,.71+offset),(-1.09,-1.66,.42+offset),(-1.08,-1.61,.32+offset*.18)],18)
 for i,t in enumerate(seq(len(p)-1)):p[i]+=V((.14*sin(15*t+offset*16),.23*cos(9*t+offset*22),.06*sin(24*t+offset*29)))
 tube(p,[U(.004,.013)*(1-t)**1.28+.0003 for t in seq(len(p)-1)],shine if j%3 else core,6)
obj('Wisp • spill')
