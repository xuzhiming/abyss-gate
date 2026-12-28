// Build the hosted site or embed the very same assets for local file:// use.
import {build} from 'esbuild'
import {readFile,writeFile,mkdir} from 'node:fs/promises'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {gunzipSync} from 'node:zlib'
process.chdir(fileURLToPath(new URL('..', import.meta.url)))
const offline=process.argv.includes('--offline')
const read=path=>readFile(path,'utf8')
if(!offline)await mkdir('dist/static',{recursive:true})
async function resource(name,bytes) {
  const hash=createHash('sha256').update(bytes).digest('hex').slice(0,16)
  const path='static/'+hash+'-'+name
  await writeFile('dist/'+path,bytes)
  return path
}
async function picture(name){
 const bytes=await readFile('assets/'+name)
 return offline?'data:image/jpeg;base64,'+bytes.toString('base64'):resource(name,bytes)
}
const keys=['01_South','02_West','03_North','04_East','05_Plan','sheet','elevation']
const names=['正面','左侧','背面','右侧','俯视','四视图','入口立面']
const desc=['从南侧看中央巨眼、三组拱门和两条触腕','西侧可见提灯门背面的金色提灯','北侧远眺三座翡翠章鱼门','东侧的紫晶日轮门和金色光带','俯瞰九门和环形柱廊的完整布局','四座相机渲染对照','四向正投影及米制比例尺']
let slides='',marks='',thumb0=''
for(const [j,key] of keys.entries()){
 const [w,h]=j<5?[1920,1440]:j===5?[3360,2820]:[2400,2750]
 const opts=j?'loading="lazy" fetchpriority="low"':'fetchpriority="high"'
 const hide=j>=5?' hidden':'',tag=j<5?(j+1)+' / 5':(j-4)+' / 2'
 const thumb=await picture(key+'-tn.jpg')
 if(!j)thumb0=thumb
 slides+='<div class="slide" role="group" aria-roledescription="视图" aria-label="'+tag+' '+names[j]+'"'+hide+'><img alt="'+desc[j]+'" '+opts+' draggable="false" width="'+w+'" height="'+h+'" src="'+await picture(key+'.jpg')+'"></div>'
 marks+='<button class="mark" aria-current="'+(j===0)+'"'+hide+'><img alt="" width="240" height="180" src="'+thumb+'">'+names[j]+'</button>'
}
const meta=await read('assets/scene.json')
const model=await readFile('assets/scene.gz')
const [,blocks]=JSON.parse(meta)
const expected=blocks.reduce((sum,[,,groups])=>groups.reduce((n,[,count,indices,hasColor])=>{
 for(const size of [6*count,3*count,hasColor?3*count:0,indices*(count<65536?2:4)])n+=(size+3)&~3
 return n
},sum),0)
if(gunzipSync(model).length!==expected)throw Error('Invalid mesh or mismatched metadata')
const bundle=await build({entryPoints:['preview/orbit.js'],bundle:true,format:'iife',globalName:'Ocean',write:false,minify:true})
const orbit=bundle.outputFiles[0].contents
let template=await read('preview/view.html')
if(!offline){
 const js=await resource('orbit.js',orbit)
 const parts=[],chunk=1024*1024
 for(let i=0;i<model.length;i+=chunk){
   parts.push(await resource('scene-'+parts.length+'.bin',model.subarray(i,i+chunk)))
 }
 template=template.replace('<script>@@orbit@@</script>','<script src="'+js+'"></script>')
   .replace('id="geo"','id="geo" data-files="'+parts.join(' ')+'" data-size="'+model.length+'" data-chunk="'+chunk+'"')
}
const vals={marks,slides,thumb0,meta,geo:offline?model.toString('base64'):'',orbit:offline?bundle.outputFiles[0].text:'',app:await read('preview/app.js')}
let html=template.replace(/@@(\w+)@@/g,(_,key)=>vals[key])
html=html.replace('<html lang="zh-CN">','<html lang="zh-CN">\n<!-- Three.js\n'+await read('preview/THREE-LICENSE.txt')+'\n-->')
await writeFile(offline?'沉渊之眼.html':'dist/index.html',html)
if(!offline){
 const revision=process.env.GITHUB_SHA||'local'
 const home=process.env.GITHUB_REPOSITORY?'/'+encodeURIComponent(process.env.GITHUB_REPOSITORY.split('/')[1])+'/':'/'
 await writeFile('dist/version.txt',revision+'\n')
 await writeFile('dist/404.html','<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>未找到页面</title><a href="'+home+'">返回沉渊之眼</a></html>')
 console.log('Built',revision,'HTML',Buffer.byteLength(html),'Model',model.length)
}
