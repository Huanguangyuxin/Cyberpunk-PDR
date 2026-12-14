/** Cross-check produced codecs, mips and asset IDs from the actual WebGPU packs. */
import { readFileSync,writeFileSync } from 'node:fs';
import { zstdDecompressSync } from 'node:zlib';
import { join } from 'node:path';
import assert from 'node:assert/strict';
const [baseline,candidate,report]=process.argv.slice(2);
const units=[...Object.keys(JSON.parse(readFileSync(join(report,'textures.json')))),'PDR-Step2-Sapphire-Foyer.glb','PDR-Step6-Architectural-Props.glb','PDR-Step9-Obsidian-Ceiling.glb','PDR-Step10-Ring-Walls.glb'];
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
      textures[id]={width,height,colorSpace,format,codec,levels,digest:a.artifacts.body.integrity.digest};
      codecs[codec]=(codecs[codec]||0)+1;
      mips[levels.kind]=(mips[levels.kind]||0)+1;
      if (unit==='PDR-Step2-Sapphire-Foyer.glb'||unit==='D189-Hall-Fittings.glb') {
        assert.equal(codec,'uastc-ldr');
        assert.equal(levels.kind,'packed');
        assert.equal(levels.levelCount,1+Math.floor(Math.log2(Math.max(width,height))));
      } else {
        assert.equal(codec,'rgba8');
        assert.equal(levels.kind,'generate');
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
assert.equal(Object.keys(after.textures).length,78);
assert.deepEqual(changed,['Fan blade uplight housing']);
const unit='PDR-Service-Stage.glb';
const decode=p=>JSON.parse(zstdDecompressSync(readFileSync(join(candidate,p))));
const {packageUrl}=decode('pack-index.json').entries.entries.find(e=>e.sourcePath==='assets/'+unit);
const assets=decode(packageUrl).pack.assets;
const source=JSON.parse(readFileSync(join('assets',unit+'.meta.json'))).subAssets;
const meshes=a=>a.filter(r=>r.kind==='mesh').map(({name,guid})=>[name,guid]).sort();
assert.equal(meshes(assets).length,6);
assert.deepEqual(meshes(assets),meshes(source));
assert(!assets.some(r=>r.kind==='texture'));
writeFileSync(join(report,'service-pack.json'),JSON.stringify(assets.map(({name,guid,kind})=>({name,guid,kind})),null,2));
