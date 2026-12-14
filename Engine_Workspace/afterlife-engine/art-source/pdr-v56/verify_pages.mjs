import { readdir, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { dirname,resolve } from 'node:path';
import { fileURLToPath,pathToFileURL } from 'node:url';
const dir=resolve('node_modules/.pnpm');
const pkg=(await readdir(dir)).find(name=>name.startsWith('playwright-core@'));
const {chromium}=createRequire(import.meta.url)(resolve(dir,pkg,'node_modules/playwright-core'));
const browser=await chromium.launch({channel:'chrome',headless:true});
const root=dirname(fileURLToPath(import.meta.url));
const path=process.argv[2];
const page=await browser.newPage({viewport:{width:1240,height:900}});
const errors=[], counts=[];
page.on('pageerror',e=>errors.push(e.message));
page.on('requestfailed',r=>errors.push(r.url()));
async function check(expected){
 const result=await page.evaluate(async()=>{const a=[...document.images];await Promise.all(a.map(el=>el.decode()));return a.filter(el=>el.naturalWidth>0&&el.naturalHeight>0).length});
 if(result!==expected)throw Error('missing images');
 counts.push(result);
}
try{
await page.goto(pathToFileURL(resolve(root,'构造检查.html')).href);
for(let i=1;i<=5;i++){
  await page.locator('button[data-v="'+i+'"]').evaluateAll(bs=>bs.forEach(b=>b.click()));
  await check(24);
  if(!await page.evaluate(n=>[...document.images].every(i=>i.src.includes('/v'+n+'/')),i))throw Error('revision switch');
}
if(process.argv[3]){
  await page.goto(pathToFileURL(resolve(path,'实机对照.html')).href);
  await check(process.argv[3]==='matched'?36:34);
}
if(errors.length)throw new Error(JSON.stringify(errors));
}finally{
await browser.close();
console.log({counts,errors});await writeFile(resolve(path,'pages.json'),JSON.stringify({counts,errors},null,2));
}
