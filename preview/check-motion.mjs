import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {makeHall,local} from './motion.mjs'
const [,blocks]=JSON.parse(readFileSync(new URL('../assets/scene.json',import.meta.url)))
const hall=makeHall(blocks)
const {p,portals,reset,advance}=hall
for(const g of portals){
 const parts=blocks.filter(b=>b[3]?.[0]===g.i)
 assert.equal(parts.length,8)
 for(const side of [-1,1]){
  for(const run of [false,true]){
   reset(g.i,side)
   for(let step=0;step<200;step++){
     advance(.016,1,0,run)
     if(side*local(g,p)[1]<.1)break
   }
   assert(Math.abs(local(g,p)[1])<.12,'gate '+g.i+' approach failed')
   for(let t=0;t<80;t++)advance(.05,0,0,run)
   assert.equal(g.open,1)
   for(let t=0;t<65;t++)advance(.02,1,0,false)
   assert(local(g,p)[1]*side<-3)
   for(let t=0;t<80;t++)advance(.05,0,0,run)
   assert.equal(g.open,0)
  }
 }
 console.log(g.i+1,'passed both directions, walking, sprinting, dwell and close')
}
for(let t=0;t<12000;t++){
 if(t%19===0)hall.look(Math.sin(t)*1.5,0)
 advance(.032,1,Math.sin(t),true)
 assert(Math.hypot(p.x,p.y)<11.9)
 for(const g of portals){
  const [x,y]=local(g,p)
  assert(!(Math.abs(y)<.39&&Math.abs(x)>.774&&Math.abs(x)<1.14))
 }
}
console.log('Perimeter and jamb checks passed')
