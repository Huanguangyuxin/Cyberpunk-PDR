import {loadMonitor} from './host_load.mjs';
import {measureRoutes} from './measure_routes.mjs';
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
  const {createHash}=await import('node:crypto');
  report.manifest=createHash('sha256').update(await (await page.request.get('http://localhost:'+port+'/forgeax-dist.json')).body()).digest('hex');
  const guard=loadMonitor(out);
  try {await measureRoutes(page,worker,collision,report,out,guard)} finally {guard.close()}
}finally{
  await writeFile(resolve(out,version+'.json'),JSON.stringify(report,null,2));
  console.log(JSON.stringify(report).slice(0,1300));
  await browser.close();
}
