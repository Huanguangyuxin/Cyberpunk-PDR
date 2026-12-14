// Differential tests of the actual source modules, with a recording ECS for resource ownership.
import {readFileSync,writeFileSync} from 'node:fs';
import {stripTypeScriptTypes} from 'node:module';
import assert from 'node:assert/strict';
const {A,S,EV}=process.env;
const code=(base,file)=>readFileSync(base+'/assets/'+file+'.ts','utf8');
async function digits(base){
 const src=code(base,'pdr-roulette-digits');
 const map=new Map(), entities=Array.from({length:10},(_,i)=>({handle:i+1,materials:[50,51+(i%2)]}));
 let id=0,released=0;
 const api={Name:'name',Transform:'pose',Visibility:'visible',VisibilityStateValue:{inherited:0},MeshFilter:'mesh',MeshRenderer:'renderer',ShadowParticipation:'shadow',quat:{create:()=>[],fromEuler:(a,...b)=>b},STEP6_HOLO_DIGIT_GUIDS:entities,loadFixtureMeshes:async()=>({rows:entities,dispose(){released++}})};
 const world={
  spawn(...fields){const row={};for(const f of fields)row[f.component]=f.data;map.set(++id,row);return {unwrap:()=>id}},
  set(i,k,v){Object.assign(map.get(i)[k],v);return {unwrap(){}}},
  despawn(i){assert(map.delete(i));return {unwrap(){}}}
 };
 const parsed=stripTypeScriptTypes(src.slice(src.indexOf('type Table')).replaceAll('export ',''));
 const install=Function(...Object.keys(api),parsed+';return installRouletteDigits')(...Object.values(api));
 const d=await install(world,{});
 const frames=[],resident=map.size;
 for(const n of [0,1111,2345,6789,8765,1234,9000,99,3,0]){
  d.update(0,n);d.update(1,9999-n);
  const active=[...map.values()].filter(r=>r.pose.scale[0]===1);assert.equal(active.length,8);
  assert.equal(active.map(r=>r.mesh.assetHandle-1).join(''),d.read().amounts.join(''));
  frames.push(structuredClone(active.map(({pose,mesh,renderer,shadow})=>({pose,mesh,renderer,shadow}))));
 }
 for(const n of [-1,10000,.5,NaN])assert.throws(()=>d.update(1,n),RangeError);
 d.dispose();d.dispose();assert.equal(map.size,0);assert.equal(released,1);
 return {frames,resident};
}
const old=await digits(A),live=await digits(S);assert.deepEqual(old.frames,live.frames);
const liquidDepthProfiles=Function(stripTypeScriptTypes(code(A,'pdr-liquid-depth-data').replace('export ',''))+';return liquidDepthProfiles')();
async function liquid(base){
 const src=code(base,'pdr-liquid-motion');
 const block=src.slice(src.indexOf('  const ref=item'),src.indexOf('  const sourceKey='));
 const materials=[],pool=new Map(),seen=[],matCache=new Map(),opticalInstances=new Map();
 const ok=v=>({unwrap:()=>v});
 let id=100;
 const assets={read:i=>ok(pool.get(i)),copy:i=>{pool.set(++id,structuredClone(pool.get(i)));return ok(id)},update:(i,p)=>{pool.set(i,p);return ok(i)}};
 const opticalBases=liquidDepthProfiles.map((p,i)=>{pool.set(-1-i,{values:{type:p.type}});return -1-i});
 const get=Function('item','match','dims','opticalBases','assets','materials','matCache','opticalInstances','descriptors',
  'return (async()=>{const original={};const liquidDepthProfiles=descriptors;'+stripTypeScriptTypes('async function get(){'+block+' return material;}')+';return get();})()');
 for(const [i,profile] of liquidDepthProfiles.entries()){
  for(const factor of [1,1,1.01,1.02])for(const ref of [4,5,6]){
   pool.set(ref,{values:{attenuationColor:[1,.9,.8]}});
   const dims={radius:profile.radius,lo:profile.lo,hi:profile.top*factor};
   const h=await get({materials:[ref]},profile,dims,opticalBases,assets,materials,matCache,opticalInstances,liquidDepthProfiles);
   seen.push(pool.get(h));
  }
 }
 assert.equal(new Set(materials).size,materials.length);
 return {seen,copies:materials.length};
}
const a=await liquid(A),b=await liquid(S);assert.deepEqual(a.seen,b.seen);
const summary={digits:{transitions:old.frames.length,active:8,oldResident:old.resident,newResident:live.resident},liquidSynthetic:{cases:a.seen.length,oldInstances:a.copies,newInstances:b.copies}};
writeFileSync(EV+'/state-check.json',JSON.stringify(summary,null,2));console.log(summary);
