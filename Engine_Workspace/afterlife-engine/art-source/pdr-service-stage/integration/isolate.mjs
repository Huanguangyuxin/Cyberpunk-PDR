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
 const injection=`abStudy:()=>({world:i,Tr:X,assets:a,Name:Y,Filter:I,Vis:K,state:q,render:studyRenderer}),`;
 source='import{MeshRenderer as studyRenderer}from"'+source.match(/from"([^"]*render[^"]*.js)"/)[1]+'";'+source.replace(hook,injection+hook);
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
 for(const [k,re] of Object.entries({start:'^$',all:'W04_INTERIOR',warm:'W04_INTERIOR_WARM FLUTED OPAL',opal:'W04_INTERIOR_CHAMPAGNE OPAL',hot:'W04_INTERIOR_HOT_CORE',fixtures:'S6_SUITE',full:'W04|S6_SUITE',clear:'^$'})){
  const edited=await worker.evaluate(str=>{
   const {world:w,Tr,Vis:V,state:q}=globalThis.__pdrD189Calibration.abStudy();
   let names=[];
   for(const {e,name,vis,scale} of globalThis.__abStudyRows){
    if(vis===q.hidden)continue;
    if(RegExp(str).test(name)){
     w.set(e,Tr,{scale:[0,0,0]}).unwrap();
     names.push(name)
    }else w.set(e,Tr,{scale}).unwrap();
   }return names;
  },re);
  console.log(k,edited.length);
  await page.waitForTimeout(1700);await page.screenshot({path:resolve(out,k+'.png')});
 }
}finally{console.log(report.errors);await browser.close()}
