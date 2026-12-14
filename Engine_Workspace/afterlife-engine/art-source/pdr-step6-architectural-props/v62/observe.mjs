import { readdir, writeFile, mkdir } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
const {waitForSceneCollision}=await import(resolve('scripts/wait-scene-collision.mjs'));
const dir=resolve('node_modules/.pnpm');
const pkg=(await readdir(dir)).find(name=>name.startsWith('playwright-core@'));
const {chromium}=createRequire(import.meta.url)(resolve(dir,pkg,'node_modules/playwright-core'));
const [port,version]=process.argv.slice(2);
const out=resolve(process.argv[4],'profile-'+version);
await mkdir(out,{recursive:true});
const browser=await chromium.launch({channel:'chrome',headless:false,args:['--enable-unsafe-webgpu','--ignore-gpu-blocklist']});
const page=await browser.newPage({viewport:{width:1920,height:1080}});
const report={version,errors:[]};
page.on('pageerror',err=>report.errors.push(err.message));
page.on('console',msg=>{if(msg.type()==='error')report.errors.push(msg.text())});
try{
 await page.goto('http://localhost:'+port+'/?tutorial=off',{waitUntil:'domcontentloaded'});
 const {worker,collision}=await waitForSceneCollision(page,180000);
 await page.waitForFunction(()=>document.querySelector('#forgeax-loading')?.getAttribute('aria-hidden')==='true',undefined,{timeout:120000});
 await page.waitForTimeout(2200);await page.click('canvas#app');
 report.collision=collision;
 const {createHash}=await import('node:crypto');
 report.manifest=createHash('sha256').update(await (await page.request.get('http://localhost:'+port+'/forgeax-dist.json')).body()).digest('hex');
 report.measure=[];
 const cameras=JSON.parse(await (await import('node:fs/promises')).readFile(resolve(process.argv[4],'views.json'))).filter(v=>['00-hall','03-front','01-node','04-stool'].includes(v[0]));
 await page.waitForTimeout(15000);
 for(const [name,eye,target] of cameras){
   const pose=await worker.evaluate(([eye,target])=>globalThis.__pdrD189Calibration.inspectAsset(eye,target),[eye,target]);
   await page.waitForTimeout(4000);
   const settings=await worker.evaluate(()=>{const c=globalThis.__pdrD189Calibration;return {camera:c.readCamera(),occ:c.readHallOcclusion(),aa:c.readAntialias(),lights:c.readLighting().localLights,plants:c.readBotanicals()}});
   const intervals=await worker.evaluate(async()=>{
     const proto=GPUCanvasContext.prototype, get=proto.getCurrentTexture;
     const t=[];let last;
     proto.getCurrentTexture=function(...args){
       const v=get.apply(this,args); if(v.width===1920&&v!==last){last=v;t.push(performance.now())}return v
     };
     try{await new Promise(r=>setTimeout(r,12600))}finally{proto.getCurrentTexture=get}
     return t.slice(1).map((x,i)=>x-t[i]);
   });
   const draws=await worker.evaluate(async()=>{
     const enc=GPUCommandEncoder.prototype,pass=GPURenderPassEncoder.prototype,begin=enc.beginRenderPass;
     const total={},old={},groups=new WeakMap();let submits=0;
     enc.beginRenderPass=function(...args){
       const v=begin.apply(this,args);const desc=args[0],label=desc.label||desc.depthStencilAttachment?.view.label||desc.colorAttachments?.[0]?.view?.label||'unnamed';
       const row=total[label]??={passes:0};groups.set(v,row);row.passes++;return v;
     };
     const q=GPUQueue.prototype,submit=q.submit;
     q.submit=function(...args){submits++;return submit.apply(this,args)};
     for(const k of ['drawIndexedIndirect','drawIndirect','drawIndexed','draw','setPipeline','setBindGroup']){
       old[k]=pass[k];pass[k]=function(...args){const row=groups.get(this);if(row)row[k]=(row[k]||0)+1;return old[k].apply(this,args)}
     }
     try{await new Promise(r=>setTimeout(r,3020))}finally{for(const k in old)pass[k]=old[k];enc.beginRenderPass=begin;q.submit=submit}
     return {total,submits}
   });
   console.log(name,intervals.length,draws.submits);
   report.measure.push({name,pose,intervals,draws,settings});
   await page.screenshot({path:resolve(out,name+'.png')});
 }
}finally{
 await writeFile(resolve(out,'profile.json'),JSON.stringify(report,null,2));await browser.close();
}
