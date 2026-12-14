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
 const injection=`abStudy:()=>({world:i,Tr:J,assets:a,Name:q,Filter:j,Vis:U,state:W,render:studyRenderer,lights:[RP,RS,RA]}),`;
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


 const pose=async(eye,target)=>worker.evaluate(([e,t])=>globalThis.__pdrD189Calibration.inspectAsset(e,t),[eye,target])
 const front=[[11.22,4.953,-31.74],[11.8,4.678,-32.02]];
 await pose(...front)
 const summary=await worker.evaluate(()=>{
  const {world:w,assets:a,render:R,Name:N,Filter:F,Tr}=globalThis.__pdrD189Calibration.abStudy();
  const study=[];
  for(const r of w.query({read:[N,F,R]}).unwrap()){
   const name=r.get(N).value;
   if(!['PDR/HP3/VIP_E1_LOUNGE_TABLE','AB_TERRACE_VIP_E1','Fan blade footlight glass','Fan blade uplight housing'].includes(name))continue;
   const slots=a.read(r.get(F).assetHandle).unwrap().materialSlots;
   const materials=Array.from(r.get(R).materials);
   const handles=slots.map((s,i)=>a.copy(materials[i]||s.defaultMaterial).unwrap());
   const refs=handles.map(h=>a.read(h).unwrap().values);
   w.set(r.entity,R,{materials:handles}).unwrap();
   study.push({name,handles,refs,e:r.entity,pos:Array.from(w.get(r.entity,Tr).unwrap().pos)})
  }
  globalThis.__study=study;
  return study.map(({name,refs,pos})=>[name,pos,refs.map(v=>[v.emissiveIntensity,v.emissive,v.baseColor,v.roughness])]);
 });
 console.log(summary);await writeFile(resolve(out,'study.json'),JSON.stringify(summary));
 const photo=async(k)=>{await page.waitForTimeout(1700);await page.screenshot({path:resolve(out,k+'.png')});console.log(k)}
 for (const [k,lamp,alloy,offset] of [['origin',1,0,0],['side',1,0,.17],['opposite',1,0,-.17],['lamp',.55,0,0],['dimmer',.2,0,0],['dark',0,0,0],['alloy',1,.51,0],['joint',.55,.51,0]]){
  await worker.evaluate(([lamp,alloy,offset])=>{
   const {assets:a,world:w,Tr}=globalThis.__pdrD189Calibration.abStudy();
   for(const {name,handles,refs,e,pos} of globalThis.__study){
    if(name.startsWith('Fan '))continue;
    const table=name.startsWith('PDR');
    if(!table)w.set(e,Tr,{pos:[12-Math.sqrt(.04-offset*offset),pos[1],pos[2]+offset]}).unwrap();
    for(const [i,h] of handles.entries()){
     const v=refs[i];
     const patch=table?{emissiveIntensity:lamp*(v.emissiveIntensity??1)}:alloy?{roughness:alloy}:{};
     a.update(h,{values:{...v,...patch}}).unwrap()
    }
   }
  },[lamp,alloy,offset]);await photo(k);
 }
 await pose([11.57,5.20,-32.58],[11.91,4.688,-32.02]);await photo('reverse');
 await pose([0,2.08,-41.64],[0,1.56,-41.83]);await photo('overhead');
 await pose([-3.24,1.11,-39.86],[-4.34,.89,-42.68]);
 for(const [k,b] of [['foot',1],['opal',.65],['wash',.38]]){
  await worker.evaluate(b=>{
   const {assets:a}=globalThis.__pdrD189Calibration.abStudy();
   const row=globalThis.__study.find(s=>s.name==='Fan blade footlight glass');
   const v=row.refs[0];
   a.update(row.handles[0],{values:{...v,emissiveIntensity:v.emissiveIntensity*b}}).unwrap()
  },b);await photo(k);
 }
}finally{console.log(report.errors);await browser.close()}
