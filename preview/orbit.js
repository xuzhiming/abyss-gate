import {walkController} from './walk.js'
import * as T from 'three'
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js'

const shader = `
varying vec3 basin;
float salt(vec3 p) {
  p=fract(p*.1031);p+=dot(p,p.yzx+33.33);
  return fract((p.x+p.y)*p.z);
}
float mineral(vec3 p) {
  vec3 i=floor(p),f=fract(p);
  f=f*f*(3.-2.*f);
  vec2 k=vec2(1.,0.);
  return mix(mix(mix(salt(i),salt(i+k.xyy),f.x),mix(salt(i+k.yxy),salt(i+k.xxy),f.x),f.y),
    mix(mix(salt(i+k.yyx),salt(i+k.xyx),f.x),mix(salt(i+k.yxx),salt(i+k.xxx),f.x),f.y),f.z);
}`
function stone(program) {
  program.vertexShader='varying vec3 basin;\n'+program.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nbasin=position;')
  program.fragmentShader=shader+"\n"+program.fragmentShader.replace('#include <color_fragment>',`
    #include <color_fragment>
    vec3 p=basin;
    float f=mineral(p*2.8+2.*mineral(p*1.43))*.55+mineral(p*8.)*.29+mineral(p*34.)*.16;
    float pool=sin(p.x*2.+3.*f)+cos(p.y*3.-1.9*f)+sin(p.z*3.+p.y+f*5.);
    float glint=pow(1.-min(1.,abs(pool)*.79),8.);
    diffuseColor.rgb *= max(.14, .96+(f-.5)*mix(4.5,.86,metalness));
    diffuseColor.rgb+=vec3(.028,.136,.155)*glint*(1.-metalness)*smoothstep(.23,.6,f);
  `).replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
  roughnessFactor=clamp(roughnessFactor+(f-.5)*.37, .1, .65);`)
  .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
    float variation=(mineral(p*18.)-.5)*.08;
    normal=normalize(normal+vec3(variation,(f-.5)*.29,0.)*(1.-metalness*.76));`)
}
export async function createOrbit(container,packed,meta) {
  if(!('DecompressionStream' in window)) throw Error('请使用新版 Chrome 或 Safari 查看 3D 场景')
  const renderer=new T.WebGLRenderer({antialias:true,alpha:false,powerPreference:'high-performance'})
  const canvas=renderer.domElement
  const [mats,blocks]=meta
  const raw=packed instanceof Uint8Array?packed:typeof Uint8Array.fromBase64==='function'?Uint8Array.fromBase64(packed):Uint8Array.from(atob(packed),c=>c.charCodeAt(0))
  const buf=await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
  let offset=0
  const take=(C,n)=>{const arr=new C(buf,offset,n);offset=(offset+arr.byteLength+3)&~3;return arr}
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(33,1,.15,110)
  camera.up.set(0,0,1)
  scene.background=new T.Color(0x03212b)
  scene.fog=new T.FogExp2(0x003245,.009)
  renderer.toneMapping=T.ACESFilmicToneMapping
  renderer.toneMappingExposure=1.23
  renderer.shadowMap.enabled=true
  renderer.shadowMap.type=T.PCFSoftShadowMap
  renderer.shadowMap.autoUpdate=false
  renderer.shadowMap.needsUpdate=true
  const pm=new T.PMREMGenerator(renderer),room=new RoomEnvironment()
  scene.environment=pm.fromScene(room,.018).texture
  scene.environmentIntensity=.45
  room.dispose();pm.dispose()
  const surfaces={},cut=[]
  for (const [id,[r,g,b,met,rough,e]] of Object.entries(mats)) {
    const col=new T.Color(r,g,b)
    if(/shafts|stroma/.test(id)){
      surfaces[id]=new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide,color:new T.Color().setScalar(id.includes('shafts')?.6:1.05)})
    }else{
      const m=new T.MeshStandardMaterial({color:col,roughness:rough,metalness:met,side:T.DoubleSide,emissive:col,emissiveIntensity:e})
      if(/basalt|slate|jade|garnet|iolite|nacre|hammered|mantle|verdigris|brass|rift|edges|flesh/.test(id)) m.onBeforeCompile=stone
      if(id.includes('basalt')){m.envMapIntensity=.22;m.roughness=.32}
      if(id.includes('pupil')){m.envMapIntensity=.01;m.roughness=.75;m.metalness=1}
      surfaces[id]=m
    }
  }
  for (const [name,anchor,parts] of blocks) {
    const group=new T.Group()
    group.name=name
    if(anchor)cut.push([group,...anchor])
    for(const [id,n,length,color] of parts) {
      const geo=new T.BufferGeometry()
      const p=Float32Array.from(take(Int16Array,n*3),v=>v*.001)
      geo.setAttribute('position',new T.BufferAttribute(p,3))
      geo.setAttribute('normal',new T.BufferAttribute(take(Int8Array,n*3),3,true))
      if(color)geo.setAttribute('color',new T.BufferAttribute(Float32Array.from(take(Uint8Array,n*3),v=>2*(v/255)**2),3))
      geo.setIndex(new T.BufferAttribute(take(n<65536?Uint16Array:Uint32Array,length),1))
      const mesh=new T.Mesh(geo,surfaces[id])
      mesh.castShadow=mesh.receiveShadow=!color&&mats[id][5]<1
      group.add(mesh)
    }
    scene.add(group)
  }
  if(offset!==buf.byteLength)throw Error('模型数据不完整')
  const sun=new T.DirectionalLight(0xffecd1,2.16)
  sun.position.set(-6,-4,16)
  sun.castShadow=true
  Object.assign(sun.shadow.camera,{left:-14,right:14,top:14,bottom:-14,near:.5,far:45})
  sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.00022;sun.shadow.normalBias=.027
  const edge=new T.DirectionalLight(0x42edff,2.37)
  edge.position.set(5,12,4)
  scene.add(sun,edge,new T.HemisphereLight(0x8eeaff,0x0a2030,.56))
  for(const [x,y,z,power,c] of [[1.94,3.4,1.33,14,0xffaa34],[4.2,5.67,2.7,8,0xffbd56],[0,9,4,48,0x2cfaff],[-7,0,4,24,0x70faff],[0,-9,4.8,22,0xffd388]]){
    const l=new T.PointLight(c,power,10);l.position.set(x,y,z);scene.add(l)
  }
  container.append(canvas)
  let yaw=0,pitch=.64,scale=1,request=0,visible=true
  const draw=now=>{
    request=0
    if(!visible||!container.clientWidth||!container.clientHeight)return
    const w=container.clientWidth,h=container.clientHeight
    const ratio=Math.min(devicePixelRatio,1.8,Math.sqrt((walk.live?1350000:2400000)/(w*h)))
    if(canvas.width!==Math.round(w*ratio)||canvas.height!==Math.round(h*ratio))renderer.setSize(Math.round(w*ratio),Math.round(h*ratio),false)
    camera.aspect=w/h
    if(walk.live){walk.draw(now);return}
    camera.fov=33
    camera.updateProjectionMatrix()
    const top=T.MathUtils.smoothstep(pitch,1.14,1.56)
    const dist=Math.max(30+15*top,(29+16*top)/camera.aspect)/scale
    camera.near=Math.max(.15,dist-14-top*8)
    camera.far=Math.max(110,dist+55)
    camera.updateProjectionMatrix()
    const horiz=dist*Math.cos(pitch)
    camera.position.set(-horiz*Math.sin(yaw),-horiz*Math.cos(yaw),1.18+dist*Math.sin(pitch))
    camera.lookAt(0,0,1.18)
    for(const [o,x,y] of cut){
      const show=-(x*Math.sin(yaw)+y*Math.cos(yaw))*Math.min(1,Math.cos(pitch)*1.5)<6.6
      if(o.visible!==show)renderer.shadowMap.needsUpdate=true
      o.visible=show
    }
    renderer.render(scene,camera)
  }
  const update=()=>{if(!request&&visible)request=requestAnimationFrame(draw)}
  const walk=walkController({blocks,scene,camera,renderer,container,update})
  return {
    walking(v){
      walk.active(v)
      if(v)for(const [o] of cut)o.visible=true
      update()
    },
    resize:update,
    active(v){visible=v;update()},
    preset(i){yaw=i%4*Math.PI/2;pitch=i===4?1.57069:.64;scale=1;update()},
    move(x,y){yaw-=x/Math.max(110,container.clientWidth*.21);pitch=T.MathUtils.clamp(pitch+y/Math.max(220,container.clientHeight*.69),.08,1.57069);update()},
    zoom(k){scale=k;update()},
    get azimuth(){return yaw*180/Math.PI},
    get elevation(){return pitch*180/Math.PI}
  }
}
