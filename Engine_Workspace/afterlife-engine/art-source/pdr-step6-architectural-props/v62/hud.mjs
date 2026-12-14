import {loadMonitor} from '../../pdr-v57/host_load.mjs';
import {measureRoutes} from '../../pdr-v57/measure_routes.mjs';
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
const guard=loadMonitor(out);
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
  const {createHash}=await import('node:crypto');
  const res=await page.request.get('http://localhost:'+port+'/forgeax-dist.json');
  report.manifest=createHash('sha256').update(await res.body()).digest('hex');
  const views=JSON.parse(await (await import('node:fs/promises')).readFile(resolve(process.argv[4],'views.json'))).filter(v=>['00-hall','03-front','01-node','04-stool'].includes(v[0]));
  report.browser=browser.version();
  const settle=Number(process.argv[5]??0);
  if(settle){
    report.settleMs=settle;
    await page.waitForTimeout(settle);
  }
  for(const [name,eye,target] of views){
    const pose=await worker.evaluate(([e,t])=>globalThis.__pdrD189Calibration.inspectAsset(e,t),[eye,target]);
    const [x,y,z]=eye,expected=Math.min(1,Math.max(0,Math.min(13.5-Math.abs(x),-15-z,z+44,y+.2,9.7-y)/1.3));
    for(let i=0;i<40;i++){
      await page.waitForTimeout(450);
      const lut=await worker.evaluate(()=>globalThis.__pdrD189Calibration.readCamera().lens.colorLutStrength);
      if(Math.abs(lut-expected)<1e-4)break;
    }
    await page.waitForTimeout(3100);
    await guard.ready(name);
    const settings=await worker.evaluate(()=>{const c=globalThis.__pdrD189Calibration;return {camera:c.readCamera(),exposure:c.readHallCeiling().camera,aa:c.readAntialias(),occ:c.readHallOcclusion()}});
    const stat=await page.evaluate(async()=>{
        const list=[];
        for(let i=0;i<10;i++){
          await new Promise(r=>setTimeout(r,1000));
          list.push({observed:performance.now(),hud:document.querySelector('#forgeax-fps')?.textContent,gap:document.querySelector('#forgeax-frame-gap')?.textContent,active:document.visibilityState});
        }
        return list;
    });
    console.log(name,stat.map(s=>s.hud).join(', '),stat[0].gap);
    const samples=stat.map(s=>Number(s.hud.match(/[0-9]+(?:[.][0-9]+)?/)[0]));
    const lens=settings.camera.lens;
    const workload={view:name,eye,target,width:1920,height:1080,fov:lens.fov,exposure:lens.exposure,strength:lens.colorLutStrength,browser:report.browser,canvas:settings.camera.depthOfField.outputExtent,collision:collision.admitted};
    if(settle)workload.settleMs=settle;
    await writeFile(resolve(out,name+'.json'),JSON.stringify({workload,manifest:report.manifest,samples,stat,settings},null,2));
    await page.screenshot({path:resolve(out,name+'.png')});
    report.captures.push({name,pose,settings,stat,samples});
    if(stat.some(s=>s.active!=='visible')||collision.admitted!==256||Math.abs(expected-lens.colorLutStrength)>1e-4)throw Error('profile mismatch');
  }
 if(process.env.PDR_COMBINED_WALK==='1'){
    const routeTag=version==='v55'?'routes55':'routes';
    const path=resolve(process.argv[4],routeTag);
    await mkdir(path,{recursive:true});
    const route={version:routeTag,errors:report.errors,captures:[],collision,manifest:report.manifest};
    try{await measureRoutes(page,worker,collision,route,path,guard)}
    finally{await writeFile(resolve(path,routeTag+'.json'),JSON.stringify(route,null,2))}
 }else{
 const c=()=>worker.evaluate(()=>globalThis.__pdrD189Calibration.readNavigation().physical.position);
 report.walk=[];
 for(const eye of [[0,1.64,-14],[0,1.64,-19],[0,1.64,-28]]){
 await worker.evaluate(p=>globalThis.__pdrD189Calibration.resetPhysical(p,0),eye);
 await page.waitForTimeout(700); const start=await c();
 await page.keyboard.down('w');await page.waitForTimeout(910);await page.keyboard.up('w');await page.waitForTimeout(350);
 report.walk.push({start,finish:await c()})
 }
 }
}finally{
  guard.close();
  await writeFile(resolve(out,version+'.json'),JSON.stringify(report,null,2));
  console.log(JSON.stringify(report).slice(0,1300));
  await browser.close();
}
