from pathlib import Path
import os
v=Path(os.environ['V'])
p=Path('art-source/pdr-v57/profile.mjs').read_text()
p=p[:p.index(" report.status=")]+''' report.measure=[];
 const cameras=JSON.parse(await (await import('node:fs/promises')).readFile(resolve(process.argv[4],'views.json'))).filter(v=>['00-hall','03-front','01-node','04-stool'].includes(v[0]));
 await page.waitForTimeout(15000);
 for(const [name,eye,target] of cameras){
   const pose=await worker.evaluate(([eye,target])=>globalThis.__pdrD189Calibration.inspectAsset(eye,target),[eye,target]);
   await page.waitForTimeout(4000);
   const settings=await worker.evaluate(()=>{const c=globalThis.__pdrD189Calibration;return {camera:c.readCamera(),occ:c.readHallOcclusion(),aa:c.readAntialias(),lights:c.readLighting().localLights,plants:c.readRenderDiagnostics().botanicalMotion}});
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
       const v=begin.apply(this,args);const desc=args[0],label=desc.label||desc.depthStencilAttachment?.view.label||desc.colorAttachments[0]?.view?.label||'unnamed';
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
''' +p[p.index('}finally{\n await writeFile(resolve(out,\'profile.json\''):]
(v/'observe.mjs').write_text(p)
