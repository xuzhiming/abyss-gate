// Metres. Blender XY floor, +Z up. Door transforms come from the actual hinge objects.
export const limit=(x,min,max)=>Math.max(min,Math.min(max,x))
const smooth=t=>t*t*(3-2*t)
export const swing=g=>smooth(g.open)*Math.PI*.49
export const local=(g,p)=>[(p.x-g.x)*g.c+(p.y-g.y)*g.s,(p.y-g.y)*g.c-(p.x-g.x)*g.s]
export function makeHall(blocks){
 const portals=[]
 for(const [,,,meta] of blocks){
   if(!meta)continue
   const [i,,,x,y,a]=meta
   portals[i]??={i,x,y,a,c:Math.cos(a),s:Math.sin(a),side:1,open:0,near:false}
 }
 if(portals.filter(Boolean).length!==9)throw Error('Missing door')
 const p={x:0,y:0,yaw:0,pitch:0,z:1.62}
 function reset(i=1,side=-1){
   const g=portals[i],d=side*(i<3?3.47:i%3===2?2.62:3.02)
   Object.assign(p,{x:g.x-d*g.s,y:g.y+d*g.c,z:1.62,yaw:-g.a+(side>0?Math.PI:0),pitch:-.028})
   for(const gate of portals){gate.open=0;gate.near=false}
 }
 function look(x,y){
   p.yaw+=x
   p.pitch=limit(p.pitch-y,-1.45,1.43)
 }
 // Swept movement is sampled in small steps; resolve local jambs and both moving leaves.
 function collide(g,u,v){
   const x0=u,y0=v
   for(const sign of [-1,1]){
     const x=sign*limit(sign*u,.775,1.13),y=limit(v,-.39,.39)
     const gap=Math.hypot(u-x,v-y)
     if(gap>1e-7&&gap<.205){
       u=x+(u-x)*.205/gap;v=y+(v-y)*.205/gap
     }
     const a=sign*g.side*swing(g),hx=sign*.794
     const ax=-sign*Math.cos(a),ay=-sign*Math.sin(a)
     const t=limit((u-hx)*ax+v*ay,0,.79)
     const ex=hx+ax*t,ey=ay*t
     const d=Math.hypot(u-ex,v-ey)
     if(d>1e-7&&d<.335){
       u=ex+(u-ex)*.335/d;v=ey+(v-ey)*.335/d
     }
   }
   p.x+=(u-x0)*g.c-(v-y0)*g.s;p.y+=(u-x0)*g.s+(v-y0)*g.c
 }
 function advance(dt,forward,strafe,run){
   const n=Math.max(1,Math.ceil(dt/.012)),h=dt/n
   const speed=(run?4.55:2.65)*h/Math.max(1,Math.hypot(forward,strafe))
   const vx=(Math.sin(p.yaw)*forward+Math.cos(p.yaw)*strafe)*speed
   const vy=(Math.cos(p.yaw)*forward-Math.sin(p.yaw)*strafe)*speed
   let dirty=false,threshold=0
   for(let step=0;step<n;step++){
     p.x+=vx;p.y+=vy
     const r=Math.hypot(p.x,p.y)
     if(r>11.88){p.x*=11.88/r;p.y*=11.88/r}
     for(let j=-11;j<=11;j++){
       const a=j*Math.PI/15,x=11.16*Math.sin(a),y=11.16*Math.cos(a)
       const d=Math.hypot(p.x-x,p.y-y)
       if(d<1&&d>0){
         p.x=x+(p.x-x)/d;p.y=y+(p.y-y)/d
         if(Math.hypot(p.x,p.y)>11.88){
           const edgeAngle=Math.acos((11.88**2+11.16**2-1)/(2*11.88*11.16))
           const b=a+(p.x*y-p.y*x>0?edgeAngle:-edgeAngle)
           p.x=11.88*Math.sin(b);p.y=11.88*Math.cos(b)
         }
       }
     }
     // At walking height the two rear tentacles rise out of the pavement here.
     for(const sign of [-1,1]){
       const x=sign*6.54,y=7.57,d=Math.hypot(p.x-x,p.y-y)
       if(d<1.18&&d>0){p.x=x+(p.x-x)*1.18/d;p.y=y+(p.y-y)*1.18/d}
     }
     threshold=0
     for(const g of portals){
       const [u,v]=local(g,p),d=Math.hypot(u,v)
       if(!g.near&&d<2.38&&Math.abs(u)<1.28){
         if(g.open===0)g.side=v<0?-1:1
         g.near=true
       }
       if(g.near&&(d>2.93||Math.abs(u)>1.91))g.near=false
       const next=limit(g.open+h*(g.near?1/.55:-1/.77),0,1)
       if(next!==g.open)dirty=true
       g.open=next
       if(d<1.92)collide(g,u,v)
       if(Math.abs(u)<1.34)threshold=Math.max(threshold,.269*smooth(limit((.89-Math.abs(v))/.38,0,1)))
     }
   }
   const iris=.27+.48*limit(1-(p.x/3.1)**2-(p.y/2.18)**2,0,1)
   const plinth=limit(Math.min(p.y+2.25,4.16-1.57*Math.abs(p.x)-p.y)*4,0,1)
   const height=1.62+Math.max(threshold,iris*plinth)
   p.z+=(height-p.z)*(1-Math.exp(-dt*17))
   return dirty||Math.abs(p.z-height)>.001
 }
 reset()
 return {p,portals,advance,look,reset}
}
