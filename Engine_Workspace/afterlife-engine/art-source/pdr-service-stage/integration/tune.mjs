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
await page.route('**/program-group-293*.js*',async route=>{
 const res=await route.fetch();let source=await res.text();
 const hook='readProbes:()=>Array.from(i.query';
 if(!source.includes(hook))throw Error('diagnostic target changed');
 const injection=`abStudy:()=>({world:i,Tr:X,assets:a,Name:Y,Filter:I,Vis:K,state:q,render:studyRenderer,lights:[RP,RS,RA]}),`;
 source='import{MeshRenderer as studyRenderer,PointLight as RP,SpotLight as RS,RectAreaLight as RA}from"'+source.match(/from"([^"]*render[^"]*.js)"/)[1]+'";'+source.replace(hook,injection+hook);
 await route.fulfill({response:res,body:source});
});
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

 await worker.evaluate(()=>globalThis.__pdrD189Calibration.resetPhysical([-15.42,1.64,-6],Math.PI/2));
 await page.waitForTimeout(2400);
 await worker.evaluate(()=>globalThis.__pdrD189Calibration.inspectAsset([-15.42,1.64,-6],[-18.22,1.64,-6]));
 await page.waitForTimeout(2200);
 const list=await worker.evaluate(()=>{
  const {world:w,Tr,assets:a,Name:N,Filter:F,Vis:V,render:R}=globalThis.__pdrD189Calibration.abStudy();
  const rows=[];
  for(const r of w.query({read:[N,F,R]}).unwrap()){
   const name=r.get(N).value;
   if(!/W04|S6_SUITE|PENDANT|VIP.*WEST/.test(name))continue;
   const e=r.entity,o=w.get(e,V);
   rows.push({name,e,scale:Array.from(w.get(e,Tr).unwrap().scale),slots:a.read(r.get(F).assetHandle).unwrap().materialSlots,vis:o.ok?o.value.state:null,mats:Array.from(r.get(R).materials).map(h=>{let p=a.read(h);if(!p.ok)return {h};const v=p.value.values;return {h,em:v?.emissiveIntensity,rgb:v?.emissive,c:v?.baseColor}})});
  }
  globalThis.__abStudyRows=rows;return rows;
 });
 await writeFile(resolve(out,'rows.json'),JSON.stringify(list,null,2));
 const summary=await worker.evaluate(()=>{
  const {world:w,assets:a,render:R}=globalThis.__pdrD189Calibration.abStudy();
  const targets=globalThis.__abStudyRows.filter(r=>r.name.includes('W04_INTERIOR_')&&/OPAL|HOT_CORE/.test(r.name));
  globalThis.__abSources=targets.map(r=>{let src=r.slots[0].defaultMaterial, h=a.copy(src).unwrap(),values=a.read(h).unwrap().values; w.set(r.e,R,{materials:[h]}).unwrap();return {name:r.name,h,values}});
  return globalThis.__abSources.map(({name,values:v})=>[name,v.emissiveIntensity,v.emissive,v.roughness])
 });
 console.log(summary);await writeFile(resolve(out,'emission.json'),JSON.stringify(summary));
 const ll=await worker.evaluate(()=>{
  const {world:w,lights,Tr,Name:N}=globalThis.__pdrD189Calibration.abStudy();
  const l=[];
  for(const t of lights)for(const r of w.query({read:[N,Tr,t]}).unwrap()){
   const [x,y,z]=r.get(Tr).pos;
   if(x< -19&&z>-11&&z<1)l.push({e:r.entity,t,n:r.get(N).value,pos:[x,y,z],v:r.get(t).intensity})
  }
  globalThis.__abLights=l;return l.map(({n,pos,v})=>[n,pos,v]);
 });
 console.log('lights',ll);await writeFile(resolve(out,'lights.json'),JSON.stringify(ll));
 const values=await worker.evaluate(()=>globalThis.__abSources.map(x=>x.values));await writeFile(resolve(out,'values.json'),JSON.stringify(values));
 for(const [k,h,o,l,scale,shift] of [['control',9.2,5,72,null,0],['glass',1.25,1.3,72,.007,0],['core',1.25,5,72,.007,0],['source',1.25,1.3,72,null,1.1],['both',1.25,1.3,72,.007,1.1],['low',1.25,1.3,6,null,0],['single',1.25,5,72,null,1.1],['level',2.8,2,72,.007,1.1]]){
  const r=await worker.evaluate(([hot,opal,l,scale,shift])=>{
   const {assets:a,world:w,Tr}=globalThis.__pdrD189Calibration.abStudy();
   const light=globalThis.__abLights.find(z=>z.n==='HQ_W04_LOUNGE_SCULPT_KEY');
   w.set(light.e,light.t,{intensity:l}).unwrap();
   w.set(light.e,Tr,{pos:[-26.9+shift,2.94,-5.005]}).unwrap();
   let errors=[];
   for(const {h,name,values:v} of globalThis.__abSources){
    if(name.includes('CHAMPAGNE'))continue;
    const core=name.endsWith('HOT_CORE'),reflect=scale!==null&&(core||opal<5);
    let patch={emissiveIntensity:core?hot:opal};
    if(reflect){patch.baseColor=[scale,scale,scale,1];patch.roughness=.92}
    const result=a.update(h,{values:{...v,...patch}});
    if(!result.ok)errors.push(JSON.stringify(result.error));
   }return errors
  },[h,o,l,scale,shift]);console.log(k,r);
  await page.waitForTimeout(1900);await page.screenshot({path:resolve(out,k+'.png')});
 }
}finally{console.log(report.errors);await browser.close()}
