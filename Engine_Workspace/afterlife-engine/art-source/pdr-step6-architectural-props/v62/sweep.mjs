import {execFileSync} from 'node:child_process';
if(process.platform==='darwin'){
 const status=execFileSync('pmset',['-g','batt'],{encoding:'utf8'});
 if(Number(status.match(/(\d+)%/)?.[1])<12 && status.includes('discharging')){
   console.log('Supplementary review deferred due to low power', status);
   process.exit(2);
 }
}
import { readdir, writeFile, mkdir } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
const {waitForSceneCollision}=await import(resolve('scripts/wait-scene-collision.mjs'));
const dir=resolve('node_modules/.pnpm');
const pkg=(await readdir(dir)).find(name=>name.startsWith('playwright-core@'));
const {chromium}=createRequire(import.meta.url)(resolve(dir,pkg,'node_modules/playwright-core'));
const [port,version]=process.argv.slice(2);
const out=resolve(process.argv[4],version);
await mkdir(out,{recursive:true});
const browser=await chromium.launch({channel:'chrome',headless:false,args:['--enable-unsafe-webgpu','--ignore-gpu-blocklist']});
const page=await browser.newPage({viewport:{width:1920,height:1080}});
const report={version,errors:[],captures:[]};
page.on('response',r=>{if(r.status()>=400)report.errors.push([r.status(),r.url()])});
 page.on('pageerror',err=>report.errors.push(err.message));
page.on('console',msg=>{if(msg.type()==='error')report.errors.push(msg.text())});
try{
  await page.goto('http://localhost:'+port+'/?tutorial=off',{waitUntil:'domcontentloaded'});
    const {worker,collision}=await waitForSceneCollision(page,180000);
    await page.waitForFunction(()=>document.querySelector('#forgeax-loading')?.getAttribute('aria-hidden')==='true',undefined,{timeout:120000});
    await page.waitForTimeout(2200);
    await page.click('canvas#app');

  report.collision=collision;
  report.roster=await worker.evaluate(()=>globalThis.__pdrD189Calibration.readCollision().roster.map(r=>r.name).sort());
  const {createHash}=await import('node:crypto');
  const meta=await page.request.get('http://localhost:'+port+'/forgeax-dist.json');
  report.manifest=createHash('sha256').update(await meta.body()).digest('hex');
  if(report.roster.length!==256||report.roster.some(n=>n.includes('SF_BRIDGE_TRUSS')))throw new Error('Unexpected truss collider or admission count');
  const views=[
   ['jump',[-16.745,1.4,-7.42],[-17.546,1.4,-7.475]],
   ['hall',[0,1.64,-9.5],[0,3.25,-32]],
   ['repeat',[-16.745,1.4,-7.42],[-17.546,1.4,-7.475]],
   ...Array.from({length:8},(_,i)=>['trim'+i,[15.55,1.64,-31.75-i*.19],[17.55,1.20,-33.83-i*.19]]),
   ...Array.from({length:6},(_,i)=>['corner'+i,[-16.52+i*.18,1.64,-46.61],[-14.409,1.1,-44.405]])
  ];
  for(const [name,eye,target] of views){
   const timed=await worker.evaluate(async([eye,target,ms])=>{
    const proto=GPUCanvasContext.prototype, native=proto.getCurrentTexture;
    const start=performance.now(),times=[0];let last;
    proto.getCurrentTexture=function(...args){
      const v=native.apply(this,args);
      if(v.width===1920&&v!==last){last=v;times.push(performance.now()-start)}
      return v
    };
    try{
     const pose=globalThis.__pdrD189Calibration.inspectAsset(eye,target);
     await new Promise(r=>setTimeout(r,ms));
     return {pose,intervals:times.slice(1).map((x,i)=>x-times[i]),camera:globalThis.__pdrD189Calibration.readCamera()};
    }finally{proto.getCurrentTexture=native}
   },[eye,target,['jump','hall','repeat','trim0','corner0'].includes(name)?4500:550]);
   report.captures.push({name,...timed});
   console.log(name,timed.intervals.length,Math.max(...timed.intervals));
   await page.screenshot({path:resolve(out,name+'.png')});
  }
}catch(e){
  report.errors.push(String(e));
  await writeFile(resolve(out,'fatal.txt'),await page.locator('body').innerText().catch(()=>String(e)));
  throw e;
}finally{
  await writeFile(resolve(out,version+'.json'),JSON.stringify(report,null,2));
  console.log(JSON.stringify(report).slice(0,1300));
  await browser.close();
}
