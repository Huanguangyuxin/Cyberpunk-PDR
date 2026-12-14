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
  const bounds=await worker.evaluate(()=>globalThis.__pdrD189Calibration.readAllBounds().map(({name,min,max,dimensions,vertexCount})=>({name,min,max,dimensions,vertexCount})));
  await writeFile(resolve(out,'bounds-'+version+'.json'),JSON.stringify(bounds));
  const views=JSON.parse(await (await import('node:fs/promises')).readFile(resolve(process.argv[4],'views.json'))).filter(v=>['00-hall','03-front','01-node','04-stool'].includes(v[0]));
  await worker.evaluate(()=>{
 const proto=GPUCanvasContext.prototype, original=proto.getCurrentTexture;
 globalThis.samples=[];
 proto.getCurrentTexture=function(...a){const t=original.apply(this,a);if(t.width>900 && globalThis.lastTex!==t){globalThis.samples.push(performance.now());globalThis.lastTex=t}return t}
});
for(const [name,eye,target] of views){
    const pose=await worker.evaluate(([eye,target])=>globalThis.__pdrD189Calibration.inspectAsset(eye,target),[eye,target]);
    await page.waitForTimeout(2200);
    await worker.evaluate(()=>{globalThis.samples.length=0});
    await page.waitForTimeout(5500);
    const times=await worker.evaluate(()=>globalThis.samples.slice());
    const fps=(times.length-1)*1000/(times.at(-1)-times[0]);console.log(version,name,fps)
    const settings=await worker.evaluate(()=>{const c=globalThis.__pdrD189Calibration;return {camera:c.readCamera(),exposure:c.readHallCeiling().camera}});
    await page.screenshot({path:resolve(out,name+'.png')});
    report.captures.push({name,pose,settings,times,fps});
  }
 const c=()=>worker.evaluate(()=>globalThis.__pdrD189Calibration.readNavigation().physical.position);
 report.walk=[];
 for(const eye of [[0,1.64,-14],[0,1.64,-19],[0,1.64,-28]]){
 await worker.evaluate(p=>globalThis.__pdrD189Calibration.resetPhysical(p,0),eye);
 await page.waitForTimeout(700); const start=await c();
 await page.keyboard.down('w');await page.waitForTimeout(2100);await page.keyboard.up('w');await page.waitForTimeout(350);
 report.walk.push({start,finish:await c()})
 }
}finally{
  await writeFile(resolve(out,version+'.json'),JSON.stringify(report,null,2));
  console.log(JSON.stringify(report).slice(0,1300));
  await browser.close();
}
