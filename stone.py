begin(floor)
cyl(0,0,-1.05,12.65,1.64,aby,192);cyl(0,0,-.22,12.35,.31,ink,192)
obj('Foundation',.04)
for level,(a,b1,num) in enumerate([(0.02,3.9,14),(3.92,4.74,26),(4.76,5.1,32),(5.12,6.51,32),(6.53,7.82,36),(7.84,8.74,36),(8.76,10.07,42),(10.09,11.25,50),(11.27,12.35,56)]):
 for i in range(num):
  ang=(i+level*.5)*tau/num
  segment(a,b1,ang+.002,ang+tau/num-.002,U(-.023,0),.21,st if level!=2 else rim)
 obj('Sector %02d'%level,.023)
for r,w in [(3.87,.026),(3.95,.021),(4.72,.035),(4.82,.02),(5.12,.044),(5.21,.013),(6.54,.024),(7.8,.05),(7.95,.017),(8.73,.044),(10.05,.043),(11.2,.022),(12.28,.06)]:
 ring((0,0,-.002),r,w,gold if w>.022 else darkgold,N=224)
for i in range(240):
 a=tau*i/240;h=.41 if i%10==0 else (.3 if i%5==0 else .18)
 tube([xy(5.23,a,.001),xy(5.23+h,a,.001)],.018 if i%5==0 else .011,gold,6)
 if i%10==0:
  tube([xy(3.88,a,.006),xy(4.72,a,.006)],.021,darkgold,7)
  tube([xy(5.79,a,.006),xy(7.8,a,.006)],.024,darkgold,7)
  for r in [4.85,7.94,8.73]:ball(xy(r,a,.024),.059,gold,8,5)
 if i%4==0:
  ball(xy(5.13,a,.025),.033,glint,7,4)
obj('Astrolabe • meridians')
# triangular stepped bezel
begin(eye)
poly=[(0,4.08),(-3.94,-2.13),(3.94,-2.13)]
for f,z,h,m in [(1.04,-.05,.11,rim),(1,.105,.18,darkgold),(.964,.17,.203,aby)]:prism([(x*f,y*f) for x,y in poly],z,h,m)
obj('Trinity • plinth',.035)
for a,b1 in zip(poly,poly[1:]+poly[:1]):
 a=V(a);b1=V(b1)
 for f,h,w,m in [(1,.185,.04,gold),(.945,.223,.018,gold),(.975,.21,.01,darkgold)]:
  tube([(*(a*f),h),(*(b1*f),h)],w,m)
 for j in range(28):
  p=a.lerp(b1,j/28)*.975;ball((*p,.226),.033 if j%4==0 else .018,gold,8,5)
for s in (-1,1):
 def curl(pts,k=.028):
  p=bez([(s*x,y,.34+.19*(y<0)*max(0,1-x/3.1)) for x,y in pts]);tube(p,[k*(.33+.8*sin(t*pi)**.5) for t in seq(len(p)-1)],gold)
 curl([(0,3.77),(.19,3.24),(-.19,2.58),(.2,2.28),(.56,1.99),(.83,2.54),(.52,2.59),(.31,2.64),(.27,2.36),(.44,2.4)])
 curl([(0,2.48),(.01,3.42),(.9,2.92),(1.01,2.35),(1.12,1.89),(.68,2.02),(.81,2.2)],.021)
 curl([(0,-1.79),(.88,-1.28),(1.24,-2.04),(2.19,-1.63),(2.93,-1.34),(2.95,-1.98),(2.64,-1.84),(2.45,-1.76),(2.67,-1.6),(2.69,-1.71)])
 curl([(2.15,-1.65),(2.68,-1.19),(3.13,-1.87),(3.32,-1.61),(3.44,-1.45),(3.15,-1.31),(3.18,-1.53)],.021)
 for x,y in [(0,3.57),(0,-1.85),(3.66,-1.99)]:
  ball((s*x,y,.41),(.145,.23,.131),gold,8,5,s=False)
  ball((s*x,y,.488),(.075,.14,.078),glint,8,4,s=False)
obj('Filigree • scrolls')
ivory=mat('月贝 | nacre','907e71',.21,.29,.055,['583528','dfcaba'],.018,3)
def lid(u):
 return bez([(-3.05,-1.39,.265),(-2.48,-1.01,.3),(-1.47,2.08,.32),(0,2.08,.32),(1.47,2.08,.32),(2.48,-1.01,.3),(3.05,-1.39,.265)],64) if u else bez([(-3.05,-1.39,.265),(-2,-1.6,.3),(-1.39,-1.81,.32),(0,-1.84,.32),(1.39,-1.81,.32),(2,-1.6,.3),(3.05,-1.39,.265)],64)
top=lid(True);bot=lid(False)
# convex lens cut to the almond contour
def height(x,y):return .29+.39*max(0,1-(x/3.16)**2-(y/2.18)**2)
loop=bot[:-1]+top[::-1][:-1];N=len(loop)
for w,m,h in [(.076,ink,-.016),(.041,gold,.034)]:
 tube([(x,y,height(x,y)+h) for x,y,z in loop],w,m,10,True)
obj('Kohl • almond rim')
v=[];f=[];rgb=[];NN=38
for i,(x,y,z) in enumerate(loop):
 for t in seq(NN)[1:]:v.append((x*t,y*t,height(x*t,y*t)))
 for j in range(NN-1):
  a=i*NN+j;b2=(i+1)%N*NN+j;f.append((a,a+1,b2+1,b2))
surface(v,f+[tuple(range(0,len(v),NN))],ivory,True)
obj('Sclera')
# A radial lattice with per-vertex radiance. Dark limbal ring, turquoise fibres, inner aureole.
iris=mat('虹膜 | radial stroma','04bfc8',.01,.42,.21)
bs.inputs['Specular IOR Level'].default_value=.025
att=node('VertexColor',-80,0,layer_name='Pigment')
link(att.outputs[0],bs,'Base Color');link(att.outputs[0],bs,'Emission Color')
v=[];f=[];nr=640;rows=24
for i in range(nr):
 a=tau*i/nr;strand=U(.09,1.23);phase=U(-.18,.18)
 for j in range(rows):
  t=j/(rows-1);r=.54+1.36*t+.013*sin(31*a)*t+.01*sin(57*a)*t
  A=a+.018*sin(t*10+4*a)+.012*sin(t*17+14*a)
  x=r*cos(A);y=r*sin(A)
  v.append((x,y,height(x,y)+.022))
  q=(.001+exp(-((t-.45-phase)/.255)**2)*strand**2+exp(-((t-.155-phase*.24)/.116)**2)*strand*.53)*(.7+.3*sin(39*a+4*t))*U(.68,1.27)
  fade=max(0,(t-.85)/.15)**1.45*(1+.45*sin(a*32))
  rgb.extend((q*(.011+.19*exp(-((t-.155)/.165)**2))+.077*fade,q*.68+.123*fade,q*(.26+.72*t)+.12*fade,1))
  if j:
   l=i*rows+j;k=((i+1)%nr)*rows+j;f.append((l-1,l,k,k-1))
surface(v,f,iris,True);o=obj('Iris • 640 fibres')
o.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',rgb)
black=mat('黑曜 | pupil','020809',.0,.23)
bs.inputs['Specular IOR Level'].default_value=.006
ball((0,0,.667),(.631,.631,.122),black,80,30)
ball((-.265,.21,.776),(.104,.048,.018),mat('冰白 | catchlight','f0ffff',.0,.24,3),20,9,M.Rotation(.58,3,'Z'))
ball((-.4,.134,.763),(.026,.026,.009),core)
obj('Pupil • catchlight')
