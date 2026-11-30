import assert from 'node:assert/strict';
import test from 'node:test';
import {readFileSync} from 'node:fs';
import {patchBatchIndex,patchDispatchMembership,patchEmptySensorQueries} from './quality-perf-051.mjs';
const base=new URL('../node_modules/@forgeax/engine/node_modules/@forgeax/',import.meta.url);
const render=readFileSync(new URL('engine-render/dist/chunk-LTDAUZDQ.mjs',base),'utf8');
const physics=readFileSync(new URL('engine-physics-rapier3d/dist/index.mjs',base),'utf8');
function section(source,start,end){return source.slice(source.indexOf(start),source.indexOf(end,source.indexOf(start)));}

test('batch relocation preserves key and member order through merges, splits and re-publication',()=>{
  const native=section(render,'function index(map,','function contribution(');
  const patched=section(patchBatchIndex(render),'function index(map,','function contribution(');
  const api=code=>Function(code+';return {index,unindex,move: typeof moveBatchIndex==="function"?moveBatchIndex:null}')();
  const a=api(native), b=api(patched), first=new Map(), second=new Map();
  for(const [key,id] of [[1,1],[1,2],[2,3],[3,4]]){a.index(first,key,id);b.index(second,key,id);}
  const dump=m=>Array.from(m,([k,ids])=>[k,Array.from(ids)]);
  for(const [prev,next,id] of [[1,3,2],[2,4,3],[1,1,1],[3,3,4],[4,3,3],[3,5,2]]){
    a.unindex(first,prev,id);a.index(first,next,id);
    b.move(second,prev,next,id);assert.deepEqual(dump(second),dump(first));
  }
});

test('native membership invalidates by generation and frame, bypasses custom traversal and selectors',()=>{
  const code=section(patchDispatchMembership(render),'var nativeMemberships =','function collectMatchedHandles(');
  class Frame extends Array{dispatchEntries={generation:0};}
  const f=new Frame(5); let reads=0;
  const get=Function('FrameDispatch','stockSelectorIndex','nativeDispatchIterator','collectMatchedHandles',code+';return buildMatchedMaterialHandlesByRenderable;')
    (Frame,s=>s===undefined?0:s==='forward'?1:s==='deferred'?2:-1,Frame.prototype[Symbol.iterator],()=>++reads);
  assert.equal(get(f,'forward'),get(f,'forward'));
  assert.notEqual(get(f,'deferred'),get(f,'deferred','forward'));
  ++f.dispatchEntries.generation;assert.notEqual(get(f,'forward'),1);
  assert.notEqual(get(f,'forward'),get(new Frame(5),'forward'));
  assert.notEqual(get(f,{}),get(f,{}));
  f[Symbol.iterator]=function*(){yield 5};
  assert.notEqual(get(f,'forward'),get(f,'forward'));
});

test('actual Rapier publication agrees for empty worlds, overlaps, sensor removal and entity generations',()=>{
  const native=section(physics,'function runPublishSensorOverlaps','function runGetSensorOverlaps');
  const patched=section(patchEmptySensorQueries(physics),'var emptySensorEntries','function runGetSensorOverlaps');
  function simulate(code){
    const run=Function(code+';return runPublishSensorOverlaps;')();
    let active=true, step=0, queries=0;
    const ids=new Map(), roster=new Map(), bodies=new Map([[1,{generation:1}],[2,{generation:1}]]);
    const colliders=[1,2].map(handle=>({handle,isSensor:()=>handle===2&&active}));
    const raw={forEachCollider:cb=>colliders.forEach(cb),intersectionPairsWith:(c,cb)=>{queries++;cb(colliders[2-c.handle]);},intersectionPair:()=>true};
    const out=[];
    for(step=0;step<6;step++){
      if(step===1)active=false;if(step===3)active=true;
      if(step===4)bodies.get(1).generation++;
      if(step===5){bodies.delete(2);colliders.pop();active=false;}
      run(()=>raw,c=>{if(!c||!bodies.has(c.handle))return; if(!ids.has(c.handle))ids.set(c.handle,{entity:c.handle,colliderId:c.handle});return ids.get(c.handle);},ids,bodies,e=>colliders[e-1],c=>[c],roster,()=>step);
      out.push(JSON.parse(JSON.stringify(Array.from(roster))));
      if(step===4){raw.intersectionPairsWith=()=>{};}
    }
    return {out,queries};
  }
  const before=simulate(native),after=simulate(patched);
  assert.deepEqual(after.out,before.out);assert.ok(after.queries<before.queries);
});

test('diagnostic counts, order and 400-character previews agree with native graph diagnostics',async()=>{
  const {patchCompileDiagnostics}=await import('./quality-perf-051.mjs');
  const harness=source=>{
    const native=section(source,'function frameGraphChangedValues','// src/record/graph-adoption');
    const fn=section(source,source.includes('var lastDiagnosticKey;')?'var lastDiagnosticKey;':'function recordCompileCauses','function applyFeatureGraphMetrics');
    return Function(native+fn+';return recordCompileCauses')();
  };
  const clean=harness(render), patched=harness(patchCompileDiagnostics(render));
  const state=()=>({compilePrimaryCauses:{},compileChangedDependencies:{},recentCompileChanges:[]});
  const a=state(),b=state();
  const large='stage\\\n"'.repeat(500);
  const sequence=[undefined,'null','bad',JSON.stringify({topology:{lights:1,shadow:{a:1}},key:large}),
    JSON.stringify({topology:{shadow:{a:2},lights:1},key:large+'x',other:null}),
    JSON.stringify({topology:{lights:1,shadow:{a:2}},key:large+'x',other:null}), '{}','{}',
    JSON.stringify({topology:{t:'a'.repeat(399)+'🎲',x:0,y:[1],z:{a:'"'}}}), 'null'];
  for(let i=1;i<sequence.length;i++){
    clean(a,i,sequence[i-1],sequence[i]);patched(b,i,sequence[i-1],sequence[i]);
    assert.deepEqual(b,a);
  }
});

test('admission keys share equal text and never alias after eviction or on a changed suffix',async()=>{
  const {makeAdmissionKeyCache}=await import('./quality-perf-051.mjs');
  const token=makeAdmissionKeyCache(), prefix='field'.repeat(3400);
  const first=token(prefix+'0');
  assert.equal(token('1'),'1');assert.equal(token(undefined),undefined);
  assert.equal(first,token([prefix,'0'].join('')));
  for(let i=1;i<=8;i++) assert.notEqual(token(prefix+String(i)),first);
  assert.notEqual(token(prefix+'0'),first);
});

import {makeMainPhaseKeys, patchMainPhaseKeys} from './quality-perf-051.mjs';
test('equivalent main passes reuse phases, with distinct slots in each graph', () => {
  const selector = Object.freeze({});
  const cache = makeMainPhaseKeys([selector]);
  const example = {selector, excludeSelector:undefined, recordMode:'opaque', passKind:'forward', gpu:true, gpuFilter:'opaque', late:false, capture:false};
  function register(overrides, roster = []) {
    const request = Object.freeze({...example, ...overrides});
    cache.register(request, roster);
    return request;
  }
  const a = register({}), b = register({}, [a]);
  const c = register({}), d = register({}, [c]);
  assert.equal(cache.forRequest(a), cache.forRequest(c));
  assert.equal(cache.forRequest(b), cache.forRequest(d));
  assert.notEqual(cache.forRequest(a), cache.forRequest(b));
  assert.notEqual(cache.forRequest(a), cache.forRequest(register({late:true})));
  for (const changes of [{capture:true}, {selector:{}}, {gpuFilter:()=>true}, {camera:()=>({})}]) {
    const custom = register(changes);
    assert.equal(cache.forRequest(custom), custom);
  }
  assert.match(patchMainPhaseKeys(render), /inputs\.phases\.of\(mainPhaseKeys\.forRequest\(request\)\)/);
});

import {patchFramePreparation} from './quality-perf-051.mjs';
test('SMAA uses byte-identical private lookup tables on graph rebuilds', () => {
  const start = '// src/features/smaa/lookup-data.ts', end = '// src/features/smaa/graph.ts';
  const load = text => Function(section(text, start, end) + ';return smaaLookupData;')();
  const native = load(render), cached = load(patchFramePreparation(render));
  assert.deepEqual(cached(), native());
  assert.equal(cached(), cached());
});

test('shadow variants use the native effective mask including unsupported discard axes', () => {
  const start = 'function shadowViewClipping2', end = 'function shadowPipeline(';
  const load = text => Function('standardSurfaceDiscardMask','effectiveStandardSurfaceDiscards',
    'applySurfaceDiscardAxis','materialAbiRasterConstants',section(text,start,end)+';return shadowViewVariantSet;')(
    (lod,clip)=>Number(lod)*2+Number(clip), (a,mask)=>a.supports?mask:undefined,
    (v,c)=>({variantSet:c===undefined?v:String(v)+'|'+c.mask}), (_,m)=>m===undefined?undefined:{mask:m});
  const a = load(render), b = load(patchFramePreparation(render));
  for (const v of [undefined,'','s',...Array.from({length:140},(_,i)=>String(i))])
    for (const clip of [undefined,{clipShadows:true,planes:[1]}])
      for (const lod of [false,true]) for (const art of [undefined,{supports:true},{supports:false}])
        assert.equal(b(v,clip,lod,art),a(v,clip,lod,art));
});

test('foam snapshots native dispatch only for rows requiring draw membership', () => {
  let reads = 0;
  const dispatch = {[Symbol.iterator]:function*(){reads++;yield {renderableIndex:1,materialHandle:2}}};
  const load = (text,native)=>Function('isCapturedDispatch','waterFluidFoamOwnerKey',
    section(text,'function captureWaterFluidFoamMaterials','function prepareWaterFluidFoamFrame')+
    ';return captureWaterFluidFoamMaterials;')(()=>native,()=>1);
  const code = patchFramePreparation(render), owner={guid:'a',generation:1,worldIdentity:'w'};
  const material={snapshot:{materialHandle:2,staticSwitches:{waterOceanFoam:true}}};
  const rows=[{}, {waterOwner:owner,materials:[material]}];
  const before=load(render,false)(rows,'view',dispatch); reads=0;
  assert.deepEqual(load(code,true)([{}],'view',dispatch),[]); assert.equal(reads,0);
  assert.deepEqual(load(code,true)(rows,'view',dispatch),before); assert.equal(reads,1);
  load(code,false)([],'view',dispatch); assert.equal(reads,2);
  assert.deepEqual(load(code,true)(rows,'view',undefined),load(render,false)(rows,'view',undefined));
});
