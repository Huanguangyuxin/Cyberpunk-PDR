/** Check actual delivery payload codecs, texture identity, dimensions and LOD chain. */
import {readFileSync,writeFileSync} from 'node:fs';
import {zstdDecompressSync} from 'node:zlib';
import {join,dirname} from 'node:path';
import {strict as assert} from 'node:assert';
import {createHash} from 'node:crypto';
const [original,candidate,out]=process.argv.slice(2);
const units=['D189-Hall-Fittings','D189-Stage-Side-Booth','PDR-R8-Bar-Stool','PDR-Step2-Sapphire-Foyer'];
const sum=b=>createHash('sha256').update(b).digest('hex');
function read(dir){
 const bundles=new Map();
 const pack=p=>JSON.parse(zstdDecompressSync(readFileSync(join(dir,p))));
 const rows=pack('pack-index.json').entries.entries;
 const result={manifest:sum(readFileSync(join(dir,'forgeax-dist.json'))),textures:{},mesh:{},codecs:{},mips:{},pixelCount:0};
 for(const base of units){
  const file=rows.find(r=>r.sourcePath==='assets/'+base+'.glb').packageUrl;
  const assets=pack(file).pack.assets;
  for(const a of assets){
   if(a.kind==='mesh'){
    const {path,byteRange,integrity,byteLength,contentEncoding}=a.artifacts.body;
    if(!bundles.has(path))bundles.set(path,readFileSync(join(dir,dirname(file),path)));
    const bytes=bundles.get(path).subarray(byteRange.offset,byteRange.offset+byteRange.length);
    const raw=contentEncoding==='zstd'?zstdDecompressSync(bytes):bytes;
    assert.equal(raw.length,byteLength);assert.equal('sha256:'+sum(raw),integrity.digest);
    result.mesh[a.guid]={digest:integrity.digest,refs:a.refs,name:a.name};
   }
   if(a.kind!=='texture')continue;
   const {extent:{width,height}}=a.payload.shape;
   const codec=a.artifacts.body.assetCodec, key=codec.profile||codec.name;
   const level=a.payload.mips;
   result.textures[a.guid]={base,name:a.name,width,height,color:a.payload.colorSpace,format:a.payload.format,codec:key,level};
   result.pixelCount+=width*height;
   result.codecs[key]=(result.codecs[key]||0)+1;
   result.mips[level.kind]=(result.mips[level.kind]||0)+1;
  }
 }
 console.log(dir,Object.keys(result.mesh).length,Object.keys(result.textures).length,result.codecs,result.mips,result.pixelCount);
 return result;
}
const before=read(original);
if(candidate!=='-'){
 const after=read(candidate);
 writeFileSync(join(out,'cook.json'),JSON.stringify({before,after},null,2));
 assert.equal(Object.keys(before.mesh).length,71);
 assert.equal(Object.keys(before.textures).length,91);
 assert.deepEqual(after.mesh,before.mesh);
 assert.deepEqual(Object.keys(before.textures).sort(),Object.keys(after.textures).sort());
 for(const [guid,t] of Object.entries(after.textures)){
   const {codec,level,...props}=t;
   const {codec:c,level:l,...base}=before.textures[guid];
   assert.deepEqual(props,base);assert.equal(codec,'uastc-ldr');assert.equal(level.kind,'packed');
   assert.equal(level.levelCount,Math.floor(Math.log2(Math.max(t.width,t.height)))+1);
 }
} else writeFileSync(join(out,'cook-original.json'),JSON.stringify(before,null,2));
