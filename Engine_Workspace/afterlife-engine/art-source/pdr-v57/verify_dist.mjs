/** Cross-check produced codecs, mips and asset IDs from the actual WebGPU packs. */
import { readFileSync,writeFileSync } from 'node:fs';
import { zstdDecompressSync } from 'node:zlib';
import { join } from 'node:path';
import assert from 'node:assert/strict';
const [baseline,candidate,report]=process.argv.slice(2);
const units=Object.keys(JSON.parse(readFileSync(join(report,'textures.json'))));
function scan(dir) {
  const decode=p=>JSON.parse(zstdDecompressSync(readFileSync(join(dir,p))));
  const index=decode('pack-index.json').entries.entries;
  const assets={},codecs={},mips={},textures={},meshes={};
  for(const unit of units){
    const {packageUrl}=index.find(e=>e.sourcePath==='assets/'+unit);
    for(const a of decode(packageUrl).pack.assets){
      const id=a.guid;
      assets[id]=[unit,a.kind,a.name];
      if(a.kind==='mesh')meshes[a.name]=a.artifacts.body.integrity.digest;
      if(a.kind!=='texture')continue;
      const c=a.artifacts.body.assetCodec;
      const codec=c.profile||c.name;
      const {shape:{extent:{width,height}},colorSpace,mips:levels,format}=a.payload;
      textures[id]={width,height,colorSpace,format};
      codecs[codec]=(codecs[codec]||0)+1;
      mips[levels.kind]=(mips[levels.kind]||0)+1;
      if(dir===candidate) {
        assert.equal(codec,'uastc-ldr');
        assert.equal(levels.kind,'packed');
        assert.equal(levels.levelCount,1+Math.floor(Math.log2(Math.max(width,height))));
      }
    }
  }
  return {assets,textures,meshes,codecs,mips};
}
const before=scan(baseline),after=scan(candidate);
const changed=Object.keys(before.meshes).filter(n=>after.meshes[n]!==before.meshes[n]);
writeFileSync(join(report,'cook.json'),JSON.stringify({before,after,changed},null,2));
console.log({changed,before:before.codecs,after:after.codecs,mips:after.mips,assets:Object.keys(after.assets).length});
assert.deepEqual(after.assets,before.assets);
assert.deepEqual(after.textures,before.textures);
assert.equal(Object.keys(after.textures).length,62);
assert.deepEqual(changed.sort(),Object.keys(JSON.parse(readFileSync(join(report,'mesh-delta.json')))).sort());
