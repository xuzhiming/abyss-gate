"""Contact sheet for the four Cycles renders. Uses ImageMagick and macOS fonts."""
from pathlib import Path
import subprocess,sys,os
os.chdir(Path(__file__).resolve().parent)
os.environ['XDG_CACHE_HOME']=str(Path('build').resolve())
preview='proof' in sys.argv
src=Path('build' if preview else 'views')
w,h=1600,1200
gold='#e9bd76'
paper='#ecdfc0'
gray='#87b6b8'
line='#486060'
font='/System/Library/Fonts/Supplemental/'
cn=font+'Songti.ttc';latin=font+'Baskerville.ttc';sans=font+'GillSans.ttc'
cmd=['magick','-size','3360x2820','xc:#05161c']
def text(t,f,x,y,size,c,tracking=0):
 cmd.extend(['-font',f,'-pointsize',str(size),'-fill',c,'-stroke','none','-kerning',str(tracking),'-annotate',f'+{x}+{y}',t])
def draw(s,colour=gold,width=2,fill='none'):
 cmd.extend(['-stroke',colour,'-strokewidth',str(width),'-fill',fill,'-draw',s])
draw('path "M 68,139 L 127,42 L 186,139 Z M 84,128 Q 127,68 170,128 Q 127,144 84,128 Z"')
draw('circle 127,116 141,116')
draw('circle 127,116 132,116',gold,1,gold)
draw('line 127,62 127,78')
text('沉渊之眼',cn,227,132,87,paper,12)
text('ABYSSAL OCULUS',latin,690,123,39,gold,10)
text('九门环殿',cn,2730,120,43,paper,5)
draw('line 2969,83 2969,127',line)
text('场景四视图',cn,3022,120,43,gold,5)
for j,(num,name,lab,side) in enumerate([('01','South','正面','SOUTH'),('02','West','左侧','WEST'),('03','North','背面','NORTH'),('04','East','右侧','EAST')]):
 x=64+1632*(j%2);y=189+1308*(j//2)
 file=src/(num+'_'+name+'.png')
 draw(f'rectangle {x-2},{y-2} {x+w+1},{y+h+1}',line,1)
 cmd.extend(['(',str(file),'-resize',f'{w}x{h}!',')','-geometry',f'+{x}+{y}','-composite'])
 b=y+h+64
 text(num,latin,x,b,45,gold,3)
 draw(f'line {x+86},{b-28} {x+86},{b+1}',line,2)
 text(lab,cn,x+119,b,40,paper,5)
 text(side,sans,x+260,b-4,29,gray,7)
 draw(f'line {x+464},{b-15} {x+1556},{b-15}',line,1)
 draw(f'polygon {x+1581},{b-24} {x+1588},{b-15} {x+1581},{b-6} {x+1574},{b-15}',gold,1,gold)
cmd.extend(['-depth','8','-strip'])
if preview:cmd+=['-resize','1200x','build/board.png']
else:cmd+=['-sampling-factor','4:4:4','-quality','96','沉渊之眼·四视图.jpg']
subprocess.run(cmd,check=True)
