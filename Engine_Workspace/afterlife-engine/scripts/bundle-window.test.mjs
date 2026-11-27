import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { bundleResponseKind } from './bundle-window.mjs';
import { bundleWindowPlugin } from './bundle-window-plugin.mjs';

const sourcePath = new URL('../node_modules/@forgeax/engine/node_modules/@forgeax/engine-assets-runtime/dist/index.mjs', import.meta.url);
const src = bundleWindowPlugin().transform(readFileSync(sourcePath,'utf8'),sourcePath.pathname).code;
const start = src.indexOf('async function readStoredArtifact(');
const end = src.indexOf('\nasync function readArtifact(',start);
const digest = data => 'sha256:'+createHash('sha256').update(data).digest('hex');
const bundle = Uint8Array.of(6,7,8,9,10,11,12,13);
const range = {offset:2,length:3,bundleDigest:digest(bundle)};
const request = {descriptor:{path:'fixture.bin',mediaType:'application/octet-stream'}};
const partial = (body, span='bytes 2-4/8') => new Response(Uint8Array.from(body),{status:206,headers:{'content-range':span,'content-length':'3'}});
// Exercise the published reader with its normal success/error contract at the
// I/O and digest boundaries. The end-to-end test uses the actual browser SDK.
const read = new Function('bundleResponseKind','readPackage','bytesOf','verifyArtifactBytes',
  src.slice(start,end)+'\nreturn readStoredArtifact;')(bundleResponseKind,
  async (fetcher,url,body,init)=>({ok:true,value:await body(await fetcher(url,init))}),
  async res=>new Uint8Array(await res.arrayBuffer()),
  async (bytes,req)=>digest(bytes)===req.descriptor.integrity.digest ? {ok:true,value:bytes} : {ok:false,error:'digest'});

for(const [label,response,expectedCalls] of [
  ['valid partial',()=>partial([8,9,10]),1],
  ['empty partial',()=>partial([]),2],
  ['short partial',()=>partial([8]),2],
  ['wrong offset with the right length',()=>partial([9,10,11],'bytes 3-5/8'),2],
  ['missing range metadata',()=>new Response(Uint8Array.of(8,9,10),{status:206}),2],
  ['range ignored; server returned the complete bundle',()=>new Response(bundle),1],
]) test(label,async()=>{
  const calls=[];
  const result=await read(request,async(url,init)=>{calls.push(init);return calls.length===1?response():new Response(bundle);},'fixture.bin',range,{},true);
  assert.equal(result.ok,true);assert.equal(calls.length,expectedCalls);assert.equal(calls[0].headers.range,'bytes=2-4');
  assert.deepEqual(result.value,expectedCalls===1&&label==='valid partial'?bundle.slice(2,5):bundle);
  if(expectedCalls>1){assert.equal(calls[1].headers?.range,undefined);assert.equal(calls[1].cache,'no-store');}
});
test('corrupt whole bundle still fails integrity after range recovery',async()=>{
  const result=await read(request,async(url,options)=>options.headers?.range?partial([]):new Response(Uint8Array.of(1,2,3)), 'fixture.bin',range,{},true);
  assert.equal(result.ok,false);
});
test('HTTP compression length is not the decoded entity size',()=>{
  assert.equal(bundleResponseKind(new Response(bundle,{headers:{'content-encoding':'gzip','content-length':'28'}}),8,range,false),'whole');
});
