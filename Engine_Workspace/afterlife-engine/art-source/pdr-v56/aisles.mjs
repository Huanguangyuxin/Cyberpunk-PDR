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
  // Settle pointer lock at the entrance before positioning the first walk.
  await worker.evaluate(()=>globalThis.__pdrD189Calibration.resetPhysical([0,1.64,-14],0));
  await page.waitForTimeout(1800);
  const c=()=>worker.evaluate(()=>globalThis.__pdrD189Calibration.readNavigation().physical.position);
  report.walk=[];
  for(const [name,eye] of [['west',[-10.14,1.64,-23.57]],['east',[10.14,1.64,-23.57]],['bar',[8.23,1.64,-6.13]],['stage',[0,1.64,-31.47]]]){
    await worker.evaluate(p=>globalThis.__pdrD189Calibration.resetPhysical(p,0),eye);
    await page.waitForTimeout(1100);
    const yaw=await worker.evaluate(()=>globalThis.__pdrD189Calibration.readNavigation().yaw);
    const start=await c(); const now=Date.now();
    await page.keyboard.down('w');await page.waitForTimeout(1250);await page.keyboard.up('w');
    const elapsed=Date.now()-now;
    await page.waitForTimeout(500);const finish=await c();
    const dz=start[2]-finish[2];
    const finalYaw=await worker.evaluate(()=>globalThis.__pdrD189Calibration.readNavigation().yaw);
    report.walk.push({name,eye,yaw,finalYaw,start,finish,elapsed,dz});
    console.log(name,dz);
    await page.screenshot({path:resolve(out,name+'.png')});
  }
  if(report.errors.length||collision.admitted!==256||report.walk.some(m=>m.dz<1||Math.abs(m.yaw)>.1||Math.abs(m.finalYaw)>.1))throw new Error('Inspect route failures');
}finally{
  await writeFile(resolve(out,version+'.json'),JSON.stringify(report,null,2));
  console.log(JSON.stringify(report).slice(0,1300));
  await browser.close();
}
