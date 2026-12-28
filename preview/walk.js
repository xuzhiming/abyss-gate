import {canopy} from './canopy.js'
import * as T from 'three'
import {makeHall,swing,limit} from './motion.mjs'
const el=id=>document.getElementById(id)
const labels=['潮生','长明','曜轮']
const themes=[0x3efbd6,0xff8c49,0xffcb65]
export function walkController({blocks,scene,camera,renderer,container,update}){
 const hall=makeHall(blocks),{portals,p}=hall
 const canvas=renderer.domElement
 const keys=new Set(),leaves=[],scripted=[]
 let live=false,clock=0,drag=null,stick=null,sx=0,sy=0,focus='',dirty=true
 for(const g of portals)g.open=0
 for(const [name,,,meta] of blocks){
   const group=scene.getObjectByName(name)
   if(/SM_(Portal|Ariadne|Dawn|Wisp|Sun shafts)/.test(name))scripted.push(group)
   if(!meta)continue
   const [i,sign,pose,,,,x,y]=meta
   group.position.set(x,y,0)
   for(const mesh of group.children)mesh.position.set(-x,-y,0)
   leaves.push({group,g:portals[i],sign,pose})
 }
 const roof=canopy();scene.add(roof)
 const welcome=new T.PointLight(0xffcd75,0,4.2)
 scene.add(welcome)
 const lamps=scene.children.filter(o=>o.isPointLight&&o.position.x>1&&o.position.y>3)
 const hud=el('gate-map'),ctx=hud.getContext('2d')
 const dist=g=>Math.hypot(g.x-p.x,g.y-p.y)
 function indicators(){
   let closest=portals[0]
   for(const g of portals)if(dist(g)<dist(closest))closest=g
   const d=dist(closest)
   const key=closest.i+' '+d.toFixed(1)+' '+closest.near
   if(key!==focus){
     el('where').textContent=labels[Math.floor(closest.i/3)]+'门 · 0'+(closest.i+1)
     el('distance').textContent=(closest.near?'已感应':'最近入口')+'   '+d.toFixed(1)+' m'
     focus=key
   }
   ctx.clearRect(0,0,320,320)
   ctx.save();ctx.translate(160,160);ctx.scale(11.4,-11.4)
   ctx.strokeStyle='#d9c28f6e';ctx.lineWidth=.1
   for(const r of [10,12.42]){
     ctx.beginPath();ctx.arc(0,0,r,0,2*Math.PI);ctx.stroke()
   }
   for(let j=0;j<60;j++){
     ctx.rotate(Math.PI/30);ctx.fillStyle='#e4c1798a';ctx.fillRect(0,12.42,.065,j%5?.27:.63)
   }
   ctx.beginPath();ctx.moveTo(-3.9,-2.1);ctx.lineTo(0,4.08);ctx.lineTo(3.9,-2.1);ctx.closePath();ctx.stroke()
   ctx.beginPath();ctx.arc(0,0,1.45,0,2*Math.PI);ctx.stroke()
   for(const g of portals){
     ctx.save();ctx.translate(g.x,g.y);ctx.rotate(g.a)
     ctx.strokeStyle=['#45d9bb','#ff805a','#c9a0ff'][Math.floor(g.i/3)];ctx.lineWidth=.54
     for(const side of [-1,1]){
       ctx.save();ctx.translate(side*1.15,0);ctx.rotate(side*g.side*swing(g))
       ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(-side*1.13,0);ctx.stroke();ctx.restore()
     }
     if(g===closest){
       ctx.strokeStyle='#ffe8ac';ctx.lineWidth=.13;ctx.beginPath();ctx.arc(0,0,1.68,0,Math.PI*2);ctx.stroke()
     }
     ctx.restore()
   }
   ctx.translate(p.x,p.y);ctx.rotate(-p.yaw)
   ctx.fillStyle='#fff0b12b';ctx.beginPath();ctx.moveTo(0,0);ctx.arc(0,0,4.4,.92,2.22);ctx.fill()
   ctx.fillStyle='#fff4c3';ctx.beginPath();ctx.moveTo(0,1.06);ctx.lineTo(-.63,-.57);ctx.lineTo(0,-.29);ctx.lineTo(.63,-.57);ctx.fill()
   ctx.restore()
   welcome.intensity=closest.open*4.8
   welcome.color.setHex(themes[Math.floor(closest.i/3)])
   welcome.position.set(closest.x,closest.y,1.42)
 }
 function articulate(){
   for(const {group,g,sign,pose} of leaves)group.rotation.z=live?g.side*sign*swing(g)-pose:0
 }
 const axis=(a,b)=>Number(keys.has(a))-Number(keys.has(b))
 function draw(now){
   const dt=clock?limit((now-clock)/1000,0,.13):0
   clock=now
   const x=axis('ArrowRight','ArrowLeft'),y=axis('ArrowDown','ArrowUp')
   if(x||y)hall.look(x*dt*1.85,y*dt*1.45)
   const f=axis('KeyW','KeyS')+sy,r=axis('KeyD','KeyA')+sx
   const moving=hall.advance(dt,f,r,keys.has('ShiftLeft')||keys.has('ShiftRight'))
   if(moving||keys.size||stick!==null)update()
   if(dirty||moving||f||r||x||y){
     articulate();indicators()
     dirty=false
   }
   camera.near=.045;camera.far=82;camera.fov=limit(72/Math.min(1,camera.aspect**.54),66,94)
   camera.updateProjectionMatrix()
   camera.position.set(p.x,p.y,p.z)
   const flat=Math.cos(p.pitch)
   camera.lookAt(p.x+Math.sin(p.yaw)*flat,p.y+Math.cos(p.yaw)*flat,p.z+Math.sin(p.pitch))
   roof.position.copy(camera.position)
   renderer.render(scene,camera)
 }
 function clear(){
   keys.clear();drag=null;stick=null;sx=sy=0
   el('knob').style.transform=''
 }
 function reset(i=1){
   clear();hall.reset(i);dirty=true;clock=0;update()
 }
 function active(v){
   if(v===live)return
   live=v;clear();clock=0
   if(v)reset()
   else if(document.pointerLockElement===canvas)document.exitPointerLock()
   for(const group of [...scripted,...lamps])group.visible=!v
   for(const {group} of leaves)for(const mesh of group.children)mesh.castShadow=!v
   renderer.toneMappingExposure=v?1.01:1.23
   roof.visible=v
   articulate();welcome.visible=v;renderer.shadowMap.needsUpdate=true
   update()
 }
 function turn(x,y){
   hall.look(x,y);dirty=true;update()
 }
 function accepts(){return live&&!el('info').open}
 const codes=['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','ShiftLeft','ShiftRight']
 document.addEventListener('keydown',e=>{
   if(!accepts()||e.metaKey||e.ctrlKey||e.altKey)return
   if(codes.includes(e.code)){
     e.preventDefault()
     if(!keys.size)clock=performance.now()
     keys.add(e.code);update()
   }else if(/^Digit[1-9]$/.test(e.code)&&!e.repeat)reset(+e.code.slice(-1)-1)
   else if(e.code==='KeyR'||e.code==='Digit0')reset()
 })
 document.addEventListener('keyup',e=>keys.delete(e.code))
 window.addEventListener('blur',clear)
 document.addEventListener('visibilitychange',clear)
 document.addEventListener('pointerlockchange',()=>{
   const locked=document.pointerLockElement===canvas
   el('pointer-note').textContent=locked?'Esc 释放鼠标':'点击画面锁定鼠标'
   if(!locked)clear()
 })
 const fallback=()=>{el('pointer-note').textContent='按住鼠标拖动转向'}
 document.addEventListener('pointerlockerror',fallback)
 document.addEventListener('mousemove',e=>{
   if(accepts()&&document.pointerLockElement===canvas)turn(e.movementX*.00235,e.movementY*.00235)
 })
 canvas.addEventListener('pointerdown',e=>{
   if(!accepts()||e.button!==0||document.pointerLockElement===canvas)return
   drag={id:e.pointerId,x:e.clientX,y:e.clientY}
   canvas.setPointerCapture(e.pointerId)
 })
 canvas.addEventListener('pointermove',e=>{
   if(!accepts()||drag?.id!==e.pointerId||document.pointerLockElement===canvas)return
   const factor=e.pointerType==='touch'?.005:.0035
   turn((e.clientX-drag.x)*factor,(e.clientY-drag.y)*factor)
   drag.x=e.clientX;drag.y=e.clientY
 })
 canvas.addEventListener('lostpointercapture',()=>drag=null)
 canvas.addEventListener('click',e=>{
   if(!accepts()||e.pointerType==='touch'||document.pointerLockElement||matchMedia('(pointer:coarse)').matches)return
   if(!canvas.requestPointerLock)return fallback()
   try{canvas.requestPointerLock()?.catch(fallback)}catch{fallback()}
 })
 function joystick(e){
   if(stick!==e.pointerId)return
   const rect=el('joystick').getBoundingClientRect(),x=e.clientX-rect.x-rect.width/2,y=e.clientY-rect.y-rect.height/2
   const length=Math.max(32,Math.hypot(x,y));sx=x/length;sy=-y/length
   el('knob').style.transform='translate('+sx*32+'px,'+-sy*32+'px)';update()
 }
 el('joystick').onpointerdown=e=>{stick=e.pointerId;clock=performance.now();e.currentTarget.setPointerCapture(stick);joystick(e)}
 el('joystick').onpointermove=joystick
 el('joystick').onlostpointercapture=()=>{stick=null;sx=sy=0;el('knob').style.transform=''}
 el('home').onclick=()=>reset()
 el('help').addEventListener('click',clear)
 return {active,draw,get live(){return live}}
}
