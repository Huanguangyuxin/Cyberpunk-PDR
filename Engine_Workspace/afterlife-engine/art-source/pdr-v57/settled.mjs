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
  const bounds=await worker.evaluate(()=>globalThis.__pdrD189Calibration.readAllBounds().map(({name,min,max,dimensions,vertexCount})=>({name,min,max,dimensions,vertexCount})));
  await writeFile(resolve(out,'bounds-'+version+'.json'),JSON.stringify(bounds));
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
   await page.screenshot({path:resolve(out,name+'.png')});
   console.log(version,name,grade.stable,expected,settings.camera.lens.colorLutStrength);
 }
 const c=()=>worker.evaluate(()=>globalThis.__pdrD189Calibration.readNavigation().physical.position);
 report.walk=[];
 await worker.evaluate(()=>globalThis.__pdrD189Calibration.resetPhysical([0,1.64,-14],0));
 await page.waitForTimeout(1800);
 for(const eye of [[0,1.64,-14],[0,1.64,-19],[0,1.64,-28]]){
 await worker.evaluate(p=>globalThis.__pdrD189Calibration.resetPhysical(p,0),eye);
 await page.waitForTimeout(700); const start=await c();
 await page.keyboard.down('w');await page.waitForTimeout(910);await page.keyboard.up('w');await page.waitForTimeout(350);
 report.walk.push({start,finish:await c()})
 }
}finally{
  await writeFile(resolve(out,version+'.json'),JSON.stringify(report,null,2));
  console.log(JSON.stringify(report).slice(0,1300));
  await browser.close();
}
