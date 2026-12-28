"""Equal-scale elevation plate, scale measured in the orthographic render."""
from pathlib import Path
import os,subprocess
os.chdir(Path(__file__).resolve().parent)
os.environ['XDG_CACHE_HOME']=str(Path('build').resolve())
gold='#e9bd76';paper='#ecdfc0';gray='#87b6b8';rule='#335457';thin='#16353b'
font='/System/Library/Fonts/Supplemental/'
cn=font+'Songti.ttc';latin=font+'Baskerville.ttc';sans=font+'GillSans.ttc'
cmd=['magick','-size','2400x2750','xc:#05161c']
def text(t,f,x,y,size,c,tracking=0):
 cmd.extend(['-font',f,'-pointsize',str(size),'-fill',c,'-stroke','none','-kerning',str(tracking),'-annotate',f'+{x}+{y}',t])
def draw(s,colour=gold,width=2,fill='none'):
 cmd.extend(['-stroke',colour,'-strokewidth',str(width),'-fill',fill,'-draw',s])
text('沉渊之眼',cn,101,121,74,paper,10)
text('九门立面',cn,522,114,47,gold,6)
text('ORTHOGRAPHIC   /   01 – 04',sans,864,110,26,gray,5)
for i in range(4):
 x=1760+128*i
 draw(f'rectangle {x},96 {x+128},110',gold,1,gold if i%2==0 else 'none')
for i in [0,1,2,4]:text(str(i)+(' m' if i==4 else ''),latin,1752+i*128,81,28,paper,1)
draw('line 96,171 2304,171',rule)
for j,(lab,side,direc) in enumerate([('正面','SOUTH','南'),('左侧','WEST','西'),('背面','NORTH','北'),('右侧','EAST','东')]):
 y=268+j*615
 text(f'0{j+1}',latin,101,y-24,40,gold,2)
 text(lab,cn,189,y-24,38,paper,5)
 text(side,sans,312,y-27,26,gray,6)
 draw(f'line 485,{y-34} 2304,{y-34}',rule,1)
 for t in range(17):
  x=176+128*t
  draw(f'line {x},{y+9} {x},{y+466}',rule if t==8 else thin,1)
 for z in [0,1,2,3,3.385]:
  h=y+466-round(128*z)
  draw(f'line 165,{h} 2235,{h}',thin if z in (1,2,3) else rule,1)
  draw(f'line 154,{h} 176,{h}',gold if z==3.385 else gray,2)
  text(('3.385' if z==3.385 else str(z)),sans,68 if z==3.385 else 116,h+8,25,gold if z==3.385 else gray)
 cmd.extend(['(',f'build/ortho{j}.png','-crop','2048x491+0+0','+repage',')','-geometry',f'+176+{y}','-composite'])
 draw(f'line 176,{y+491} 2224,{y+491}',rule,1)
text('同尺度正投影   /   柱廊、触腕与光效已隐藏',cn,105,2710,29,gray,2)
text('单位    m',cn,2140,2710,29,paper,2)
cmd.extend(['-depth','8','-strip','-sampling-factor','4:4:4','-quality','96','沉渊之眼·入口立面.jpg'])
subprocess.run(cmd,check=True)
