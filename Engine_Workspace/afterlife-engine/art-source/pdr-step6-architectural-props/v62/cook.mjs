import {readFileSync,writeFileSync} from 'node:fs';
import {zstdDecompressSync} from 'node:zlib';
import {join} from 'node:path';
import assert from 'node:assert/strict';
function inspect(folder){
 const get=path=>JSON.parse(zstdDecompressSync(readFileSync(join(folder,path))));
 const index=get('pack-index.json').entries.entries;
 const inventory={},textures={},meshes={},slots={};
 for(const unit of ['PDR-Step6-Architectural-Props.glb','PDR-Step9-Obsidian-Ceiling.glb','PDR-Step10-Ring-Walls.glb']){
  const {packageUrl}=index.find(e=>e.sourcePath==='assets/'+unit);
  for(const a of get(packageUrl).pack.assets){
   inventory[a.guid]=[unit,a.kind,a.name];
   if(a.kind==='texture')textures[a.guid]=[a.artifacts.body.integrity.digest,a.artifacts.body.assetCodec,a.payload.mips];
   if(a.kind==='mesh'){
    meshes[a.name]=a.artifacts.body.integrity.digest;
    if(/V61|S6_SUITE_DOOR_LEAF/.test(a.name))slots[a.name]=a.payload.materialSlots??Object.keys(a.payload);
   }
  }
 }
 return {inventory,textures,meshes,slots}
}
const [ref,cur,out]=process.argv.slice(2);
const a=inspect(ref);
console.log(Object.keys(a.meshes).slice(0,10),JSON.stringify(a.slots).slice(0,1300));
if(cur){
 const b=inspect(cur);
 const changed=Object.keys(a.meshes).filter(n=>a.meshes[n]!==b.meshes[n]);
 const added=Object.keys(b.meshes).filter(n=>!(n in a.meshes));
 writeFileSync(join(out,'cook.json'),JSON.stringify({a,b,changed,added},null,2));
 for (const id in a.inventory)assert.deepEqual(a.inventory[id],b.inventory[id]);
 assert.deepEqual(a.textures,b.textures);
 assert.deepEqual(a.inventory,b.inventory);
 assert.deepEqual(a.slots,b.slots);
 assert.equal(changed.length,12);assert(changed.every(n=>n.includes('S6_V61_')));
 assert.equal(added.length,0);
 console.log('textures',Object.keys(a.textures).length,'changed',changed,'added',added);
}
