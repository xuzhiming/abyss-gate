'use strict'
const $=id=>document.getElementById(id)
const stage=$('stage'),space=$('space'),frame=$('frame'),main=document.querySelector('main')
const modes=[...document.querySelectorAll('.modes button')],marks=[...document.querySelectorAll('.mark')],slides=[...stage.children]
const labels=['正面','左侧','背面','右侧','俯视','四视图','入口立面']
const english=['SOUTH','WEST','NORTH','EAST','PLAN','FOUR VIEWS','ELEVATIONS']
const limit=(x,a,b)=>Math.min(b,Math.max(a,x))
let mode=0,idx=0,saved=0,plan=5,scale=1,dx=0,dy=0,orbit=null,loading=false,free=false
const list=()=>mode===2?[5,6]:[0,1,2,3,4]
const current=()=>slides[idx].firstElementChild
function label(){
  $('digit').textContent=free?'◇':'0'+(mode===2?idx-4:idx+1)
  $('caption').textContent=free?'自由视角':labels[idx]
  $('sub').textContent=free?'ORBIT':english[idx]
  marks.forEach((m,j)=>{m.hidden=!list().includes(j);m.setAttribute('aria-current',String(!free&&idx===j))})
  $('mist').src=marks[idx].firstElementChild.src
}
function refresh(){
  const w=main.clientWidth,h=main.clientHeight
  const ratio=current().width?Number(current().getAttribute('width'))/Number(current().getAttribute('height')):4/3
  const fitW=Math.min(w,h*ratio),fitH=fitW/ratio
  frame.hidden=scale!==1||mode===1
  frame.style.width=fitW+'px';frame.style.height=fitH+'px'
  stage.classList.toggle('enlarged',scale>1)
  dx=limit(dx,-Math.max(0,fitW*scale-w)/2,Math.max(0,fitW*scale-w)/2)
  dy=limit(dy,-Math.max(0,fitH*scale-h)/2,Math.max(0,fitH*scale-h)/2)
  stage.style.setProperty('--x',dx+'px');stage.style.setProperty('--y',dy+'px');stage.style.setProperty('--scale',scale)
  $('minus').disabled=scale<=(mode===1?.62:1)
  $('plus').disabled=scale>=(mode===1?3.2:6)
  $('percent').textContent=Math.round(scale*100)+'%'
  if(mode===1)orbit?.zoom(scale)
}
function zoom(k,x=0,y=0){
  const old=scale
  scale=limit(k,mode===1?.62:1,mode===1?3.2:6)
  dx=x+(dx-x)*scale/old;dy=y+(dy-y)*scale/old
  refresh()
}
function announce(){ $('status').textContent=modes[mode].textContent+'，'+labels[idx] }
function select(n,announceChange=true){
  idx=n;free=false;scale=1;dx=dy=0
  if(mode===2)plan=n;else saved=n
  label();refresh()
  if(mode===1)orbit?.preset(n)
  else stage.scrollLeft=slides[n].offsetLeft
  if(announceChange)announce()
}
function turn(d){const a=list();select(a[(a.indexOf(idx)+d+a.length)%a.length])}
class SceneDownloadError extends Error {}
async function loadScene(source){
  if(!source.dataset.files)return source.textContent
  const files=source.dataset.files.split(' '),chunk=Number(source.dataset.chunk)
  const data=new Uint8Array(Number(source.dataset.size))
  const controller=new AbortController()
  let next=0,received=0
  async function download(){
    while(next<files.length){
      const index=next++,offset=index*chunk
      for(let attempt=0;attempt<2;attempt++){
        try{
          const res=await fetch(files[index],{signal:controller.signal})
          if(!res.ok)throw Error('HTTP '+res.status)
          const bytes=new Uint8Array(await res.arrayBuffer())
          if(bytes.length!==Math.min(chunk,data.length-offset))throw Error('场景分片不完整')
          data.set(bytes,offset)
          received+=bytes.length
          $('message').textContent='正在载入九门环殿 · '+Math.floor(100*received/data.length)+'%'
          break
        }catch(err){
          if(attempt||controller.signal.aborted)throw err
        }
      }
    }
  }
  try{
    await Promise.all(Array.from({length:Math.min(5,files.length)},download))
    return data
  }catch(err){
    controller.abort()
    throw new SceneDownloadError('场景下载中断，请检查网络并重新选择视图。',{cause:err})
  }
}
async function view(k){
  mode=k
  const webgl=k===1||k===3
  $('app').classList.toggle('roam',k===3)
  space.setAttribute('aria-label',k===3?'第一人称漫游，WASD 移动，鼠标转向':'拖动旋转模型，用方向键调整角度')
  fingers.clear()
  modes.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===k)))
  stage.hidden=webgl;space.hidden=!webgl
  slides.forEach((slide,i)=>slide.hidden=!list().includes(i))
  $('message').hidden=true
  $('tip').hidden=k!==1||!orbit
  $('tip').textContent=matchMedia('(pointer:coarse)').matches?'拖动旋转 · 双指缩放':'拖动旋转 · 滚轮缩放'
  orbit?.active(webgl);orbit?.walking(k===3)
  select(k===2?plan:saved,false)
  if(webgl&&!orbit){
    $('message').hidden=false;$('message').textContent='正在载入九门环殿…'
    if(loading)return
    loading=true
    try{
      await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
      const data=await loadScene($('geo'))
      orbit=await Ocean.createOrbit(space,data,JSON.parse($('meta').textContent))
      orbit.active(mode===1||mode===3);orbit.walking(mode===3)
      $('message').hidden=true
      if(mode===1){orbit.preset(idx);refresh();$('tip').hidden=false}
    }catch(err){
      console.error(err)
      if(mode===1||mode===3){
        $('message').hidden=false
        $('message').textContent=err instanceof SceneDownloadError?err.message:'实时浏览需要 WebGL 2，请开启浏览器硬件加速，或切换到场景视图。'
      }
    }finally{loading=false}
  }
}
modes.forEach((b,j)=>b.onclick=()=>view(j))
marks.forEach((m,j)=>m.onclick=()=>select(j))
$('prev').onclick=()=>turn(-1);$('next').onclick=()=>turn(1)
$('plus').onclick=()=>zoom(scale*1.25);$('minus').onclick=()=>zoom(scale/1.25)
$('reset').onclick=()=>select(idx)
$('help').onclick=()=>$('info').showModal()
if(!document.fullscreenEnabled&&!document.documentElement.webkitRequestFullscreen)$('full').hidden=true
$('full').onclick=async()=>{
  if(document.fullscreenElement||document.webkitFullscreenElement) await (document.exitFullscreen||document.webkitExitFullscreen).call(document)
  else await (document.documentElement.requestFullscreen||document.documentElement.webkitRequestFullscreen).call(document.documentElement)
}
for(const event of ['fullscreenchange','webkitfullscreenchange'])document.addEventListener(event,()=>{
  const on=document.fullscreenElement||document.webkitFullscreenElement
  $('full').setAttribute('aria-label',on?'退出全屏':'全屏')
  $('full').firstChild.firstChild.setAttribute('d',on?'M9 3v6H3m12-6v6h6M3 15h6v6m6 0v-6h6':'M3 9V3h6m6 0h6v6M3 15v6h6m6 0h6v-6')
})
function settle(){
 if(stage.hidden||scale>1)return
 const n=list().reduce((a,b)=>Math.abs(slides[a].offsetLeft-stage.scrollLeft)<Math.abs(slides[b].offsetLeft-stage.scrollLeft)?a:b)
 if(n!==idx)select(n)
}
if('onscrollend' in stage)stage.addEventListener('scrollend',settle)
else{let timer;stage.addEventListener('scroll',()=>{clearTimeout(timer);timer=setTimeout(settle,125)})}
new ResizeObserver(()=>{refresh();if(mode!==1&&mode!==3)stage.scrollLeft=slides[idx].offsetLeft;else orbit?.resize()}).observe(main)
function rotate(x,y){
 if(!orbit)return
 orbit.move(x,y)
 if(!free){free=true;label()}
}
function center(e){const r=main.getBoundingClientRect();return [e.clientX-r.left-r.width/2,e.clientY-r.top-r.height/2]}
main.addEventListener('wheel',e=>{
 if(mode===3)return
 if(e.ctrlKey||Math.abs(e.deltaY)>Math.abs(e.deltaX)){
   e.preventDefault();zoom(scale*Math.exp(-limit(e.deltaY*(e.deltaMode?16:1),-120,120)*.0026),...center(e))
 }
},{passive:false})
const fingers=new Map()
let moved=0
const spread=()=>{const [a,b]=[...fingers.values()];return Math.hypot(a[0]-b[0],a[1]-b[1])}
for(const pane of [stage,space]){
 pane.addEventListener('pointerdown',e=>{
   if(mode===3||e.button!==0)return
   if(!fingers.size)moved=0
   fingers.set(e.pointerId,center(e))
   if(mode===1||scale>1)pane.setPointerCapture(e.pointerId)
 })
 pane.addEventListener('pointermove',e=>{
   const last=fingers.get(e.pointerId)
   if(!last)return
   const before=fingers.size===2?spread():0
   const p=center(e),x=p[0]-last[0],y=p[1]-last[1]
   fingers.set(e.pointerId,p);moved+=Math.abs(x)+Math.abs(y)
   if(fingers.size===2&&before>0)zoom(scale*spread()/before)
   else if(mode===1)rotate(x,y)
   else if(scale>1){dx+=x;dy+=y;refresh()}
 })
 for(const type of ['pointerup','pointercancel','lostpointercapture','pointerleave'])pane.addEventListener(type,e=>fingers.delete(e.pointerId))
}
stage.onclick=e=>{if(moved<6) zoom(scale>1?1:2,...center(e))}
document.addEventListener('keydown',e=>{
 if($('info').open||e.metaKey||e.ctrlKey||e.altKey)return
 if(mode===3&&e.key.toLowerCase()!=='f')return
 if(e.key==='0')select(idx)
 else if(/^[1-5]$/.test(e.key)&&Number(e.key)<=list().length)select(list()[Number(e.key)-1])
 else if(e.key==='+'||e.key==='=')zoom(scale*1.25)
 else if(e.key==='-')zoom(scale/1.25)
 else if(e.key.toLowerCase()==='f'&&!$('full').hidden)$('full').click()
 else if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){
   const x=(e.key==='ArrowRight')-(e.key==='ArrowLeft'),y=(e.key==='ArrowDown')-(e.key==='ArrowUp')
   if(mode===1)rotate(-x*32,-y*26)
   else if(scale>1){dx-=x*70;dy-=y*70;refresh()}
   else if(x)turn(x)
   else return
 }else return
 e.preventDefault()
})
view(location.hash==='#walk'?3:0)
