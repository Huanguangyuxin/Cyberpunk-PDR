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
 report.status=await worker.evaluate(()=>{
   const c=globalThis.__pdrD189Calibration;c.inspectAsset([0,1.64,-9.5],[0,3.25,-32]);
   return {camera:c.readCamera(),light:c.readLighting()?.localLights,lod:c.readPhase2().dynamicLod,windows:c.readWindowsOptimization()?.startupProfile}
 });
 await page.waitForTimeout(3900);
 await page.screenshot({path:resolve(out,'hall.png')});
 const sample=await worker.evaluate(async()=>{
 const samples=[],totals={},latencies=[];let current,frame=0;
 function tap(proto,key,fn){
    const native=proto[key];if(!native)return;
    proto[key]=function(...args){const value=native.apply(this,args);fn(this,args,value);return value;};
 }
 const count=(key,n=1)=>{totals[key]=(totals[key]||0)+n};
 tap(GPUCanvasContext.prototype,'getCurrentTexture',(_,args,t)=>{
  if(t.width>900&&current!==t){
   samples.push([performance.now(),t.width,t.height]);frame++;current=t;
  }
 });
 for(const k of ['drawIndexedIndirect','drawIndirect','drawIndexed','draw','setPipeline','setBindGroup'])tap(GPURenderPassEncoder.prototype,k,(_,a)=>{count(k);if(k==='drawIndexed')count('directIndices',a[0]*(a[1]||1))});
 for(const k of ['createBindGroup','createBuffer','createTexture','createRenderPipeline','createComputePipeline','createCommandEncoder'])tap(GPUDevice.prototype,k,(_,a)=>count(k));
 for(const k of ['writeBuffer','writeTexture','submit'])tap(GPUQueue.prototype,k,(obj,a)=>{
   count(k);
   if(k==='writeBuffer')count('writtenBytes',(a[4]??a[2].length??a[2].byteLength)*(a[2].BYTES_PER_ELEMENT??1));
   if(k==='submit'&&latencies.length<200){const t=performance.now();obj.onSubmittedWorkDone().then(()=>latencies.push([t,performance.now()-t]))}
 });
 await new Promise(r=>setTimeout(r,5200));
 return {samples,totals,latencies,frame};
 });
 report.sample=sample;
 console.log(port,sample.frame,sample.totals, sample.latencies.slice(0,5));
 function dbg(o){console.log(JSON.stringify(o).slice(0,340))}
 try{
 const s=await page.context().newCDPSession(page);
 const {targetInfos}=await s.send('Target.getTargets'); const target=targetInfos.find(t=>t.type==='worker'&&t.url===worker.url())||targetInfos.find(t=>t.type==='worker');
 if(!target)throw new Error('No local worker target');
 const {sessionId}=await s.send('Target.attachToTarget',{targetId:target.targetId,flatten:false});
 let seq=0;
 const rpc=(method,params={})=>new Promise((resolve,reject)=>{
 const id=++seq;
 const receive=msg=>{if(msg.sessionId!==sessionId)return;const m=JSON.parse(msg.message);if(m.id!==id)return;
 s.off('Target.receivedMessageFromTarget',receive);clearTimeout(timer);m.error?reject(Error(m.error.message)):resolve(m.result)};
 const timer=setTimeout(()=>reject(Error('Worker profiler timeout')),15000);
 s.on('Target.receivedMessageFromTarget',receive);
 s.send('Target.sendMessageToTarget',{sessionId,message:JSON.stringify({id,method,params})}).catch(reject);
 });
 await rpc('Profiler.enable');await rpc('Profiler.start');await page.waitForTimeout(4400);
 const {profile}=await rpc('Profiler.stop');await rpc('Profiler.disable');
 await writeFile(resolve(out,'worker.cpuprofile'),JSON.stringify(profile));
 report.hot=profile.nodes.sort((a,b)=>b.hitCount-a.hitCount).slice(0,35).map(n=>[n.hitCount,n.callFrame.functionName,n.callFrame.url.split('/').pop().slice(-80),n.callFrame.lineNumber,n.callFrame.columnNumber]);
 dbg(report.hot);
 report.target=target;
 report.heapSamples=[await rpc('Runtime.getHeapUsage')];
 report.heapFlags={samplingInterval:65536,includeObjectsCollectedByMinorGC:true,includeObjectsCollectedByMajorGC:true};
 await rpc('HeapProfiler.startSampling',report.heapFlags);
 await page.waitForTimeout(3600);
 const {profile:h}=await rpc('HeapProfiler.stopSampling');
 report.heapSamples.push(await rpc('Runtime.getHeapUsage'));
 await writeFile(resolve(out,'worker.heapprofile'),JSON.stringify(h));
 console.log('heap',report.heapSamples);
 }catch(err){report.profilerIssue=String(err);console.error(String(err))}
 if (process.argv[5]==='profileOnly') {await writeFile(resolve(out,'profile.json'),JSON.stringify(report));} else {
 const shots=resolve(process.argv[4],'matched',version);
 await mkdir(shots,{recursive:true});
 report.captures=[];
 const views=JSON.parse(await (await import('node:fs/promises')).readFile(resolve(process.argv[4],'views.json')));
 views.push(['04-aisle',[7.25,1.64,-6.5],[9.25,.8,-9]]);
 views.sort((a,b)=>a[1][2]-b[1][2]); // Limit the number of long grade transitions.
 for(const [name,eye,target] of views){
   const [x,y,z]=eye,expected=Math.min(1,Math.max(0,Math.min(13.5-Math.abs(x),-15-z,z+44,y+.2,9.7-y)/1.3));
   const pose=await worker.evaluate(([eye,target])=>globalThis.__pdrD189Calibration.inspectAsset(eye,target),[eye,target]);
   await page.waitForTimeout(1600);
   const grade=await worker.evaluate(async expected=>{
     const c=globalThis.__pdrD189Calibration;
     const start=performance.now();
     let stable=0, n=0, elapsed=0,last;
     const ctx=GPUCanvasContext.prototype, native=ctx.getCurrentTexture;
     ctx.getCurrentTexture=function(...args){
       const tex=native.apply(this,args);
       if(tex.width>900&&last!==tex){last=tex;n++}
       return tex
     };
     try{
       let prior=0;
       do {
         await new Promise(r=>setTimeout(r,120));
         if(n!==prior){
           const strength=c.readCamera().lens.colorLutStrength;
           stable=Math.abs(strength-expected)<1e-4?stable+1:0;prior=n;
         }
         elapsed=performance.now()-start;
       }while(stable<4&&elapsed<18000);
       return {expected,stable,n,elapsed};
     }finally{ctx.getCurrentTexture=native}
   },expected);
   const settings=await worker.evaluate(()=>{const c=globalThis.__pdrD189Calibration;return {camera:c.readCamera(),exposure:c.readHallCeiling().camera}});
   report.captures.push({name,pose,settings,grade});
   await page.screenshot({path:resolve(shots,name+'.png')});
   console.log(version,name,grade.stable,expected,settings.camera.lens.colorLutStrength);
 }
 report.walk=JSON.parse(await (await import('node:fs/promises')).readFile(resolve(process.argv[4],version,version+'.json'))).walk;
 report.walkSource='../'+version+'/'+version+'.json';
 await writeFile(resolve(shots,version+'.json'),JSON.stringify(report,null,2));
}
}finally{
 await writeFile(resolve(out,'profile.json'),JSON.stringify(report,null,2));await browser.close();
}
