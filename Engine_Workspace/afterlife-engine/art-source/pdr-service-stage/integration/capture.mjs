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
  const bounds=await worker.evaluate(()=>globalThis.__pdrD189Calibration.readAllBounds().map(({name,min,max,dimensions,vertexCount})=>({name,min,max,dimensions,vertexCount})));
  await writeFile(resolve(out,'bounds-'+version+'.json'),JSON.stringify(bounds));

 const views=JSON.parse(await (await import('node:fs/promises')).readFile(new URL('inspect.json',import.meta.url)));

 if(version==='after')views.push(['overhead',[0,2.08,-41.64],[0,1.56,-41.83]],['terrace-reverse',[11.57,5.20,-32.58],[11.91,4.688,-32.02]],['proscenium',[-6.31,8.7,-36.91],[-6.9,9.28,-37.8]]);
 report.browser=browser.version();
 report.lights=await worker.evaluate(()=>globalThis.__pdrD189Calibration.readLighting().localLights);
 const approach=async (x,z)=>worker.evaluate(([x,z])=>globalThis.__pdrD189Calibration.resetPhysical([x,1.64,z],-Math.sign(x)*Math.PI/2),[x,z]);
 const doors=()=>worker.evaluate(()=>globalThis.__pdrD189Calibration.readSuiteDoors());
 report.doors=[];
 for(const [name,eye,target] of views){
   if(process.env.LIMIT && !name.match(process.env.LIMIT))continue;
   if(name==='03-open'){
    await approach(eye[0],eye[2]);await page.waitForTimeout(2400);
    report.doors.push(await doors());
   }
   const [x,y,z]=eye,expected=Math.max(0,Math.min(1,Math.min(13.5-Math.abs(x),-15-z,z+44,y+.2,9.7-y)/1.3),Math.min(1,Math.min(17.6-Math.abs(x),3.6-z,z+47.6,y+.2,3.2-y,Math.max(Math.abs(x)-14.3,z-.3,-44.3-z))/.6));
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
   const occ=await worker.evaluate(()=>{const c=globalThis.__pdrD189Calibration;return {...c.readHallOcclusion(),intensity:c.readStep6ArchitecturalProps().readerIntensity}});
   if(name==='01-W04' && version.startsWith('after')){
      report.optics=[];for(let i=0;i<9;i++){report.optics.push(await worker.evaluate(()=>globalThis.__pdrD189Calibration.readStep6ArchitecturalProps().readerIntensity));await page.waitForTimeout(250)}
      const live=await worker.evaluate(()=>{const c=globalThis.__pdrD189Calibration;return {step6:c.readStep6ArchitecturalProps(),bounds:c.readAllBounds().filter(x=>x.name.includes('V61_')||x.name==='PDR/P2R_RING_CEILING')}});
      await writeFile(resolve(out,'mounted.json'),JSON.stringify(live,null,2));
   }
   const plants=await worker.evaluate(()=>globalThis.__pdrD189Calibration.readBotanicals());
   const ab=await worker.evaluate(()=>globalThis.__pdrD189Calibration.readServiceStage?.()??null);report.captures.push({name,ab,plants,pose,settings,grade,occ,doors:await doors()});
   await page.screenshot({path:resolve(out,name+'.png')});
   console.log(version,name,grade.stable,expected,settings.camera.lens.colorLutStrength);
 }

 if(version.startsWith('after')){
 report.extra=report.captures.splice(38);
 for(const door of await doors()){
   await approach(0,-12);await page.waitForTimeout(2450);
   const closed=await doors();
   await approach(Math.sign(door.x)*16,door.z);await page.waitForTimeout(1450);
   const open=await doors();
   await approach(0,-12);await page.waitForTimeout(2450);
   report.doors.push({id:door.id,closed,open,again:await doors()});
 }
 await page.reload({waitUntil:'domcontentloaded'});
 const next=await waitForSceneCollision(page,180000);
 await page.waitForFunction(()=>document.querySelector('#forgeax-loading')?.getAttribute('aria-hidden')==='true',undefined,{timeout:120000});
 await next.worker.evaluate(()=>globalThis.__pdrD189Calibration.resetPhysical([-16,1.64,-6],Math.PI/2));
 await page.waitForTimeout(2200);
 report.reload={collision:next.collision,doors:await next.worker.evaluate(()=>globalThis.__pdrD189Calibration.readSuiteDoors())};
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
