import assert from 'node:assert/strict';
import test from 'node:test';
import {readdirSync, readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {patchBatchIndex,patchDispatchMembership,patchEmptySensorQueries} from './quality-perf-051.mjs';
const base=new URL('../node_modules/@forgeax/engine/node_modules/@forgeax/',import.meta.url);
const renderDistDir=new URL('engine-render/dist/',base);
const mainRenderChunkName=readdirSync(fileURLToPath(renderDistDir))
  .filter(name=>name.startsWith('chunk-')&&name.endsWith('.mjs'))
  .find(name=>readFileSync(new URL(name,renderDistDir),'utf8').includes('function makeShaderDeviceAdapter('));
const render=readFileSync(new URL(mainRenderChunkName,renderDistDir),'utf8');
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

test('actual Rapier publication skips empty sensor worlds natively in 0.6+ or via 0.5.1 adapter',()=>{
  if (physics.includes('let hasSensors = false;')) {
    assert.ok(physics.includes('publishSensorExits(entityMap, completedSensorRosters, step);'));
    return;
  }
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
  if (render.includes('frameGraphCompileAttribution(')) {
    assert.ok(render.includes('const { dependencies, changes: changes2 } = frameGraphCompileAttribution(installedTopologyKey, key2);'));
    return;
  }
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
  if (render.includes('function registerScenePass(graph, request) {\n  const fixed2 = Object.freeze(request);')) {
    assert.match(patchMainPhaseKeys(render), /inputs\.phases\.of\(mainPhaseKeys\.forRequest\(request\)\)/);
  } else {
    assert.ok(render.includes('new ScenePassDeclarations('));
  }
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
  if (render.includes('variantSetForSurfaceDiscards(variantSet, requested)')) {
    assert.ok(render.includes('return requested === void 0 ? variantSet : variantSetForSurfaceDiscards(variantSet, requested);'));
    return;
  }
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
  if (render.includes('mayHaveWaterSources === false')) {
    assert.ok(render.includes('return NO_FOAM_MATERIALS;'));
    return;
  }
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

import {
  patchSmaaNightclubQuality,
  patchPlanarCaptureVisibility,
  patchClusterBinZeroClosure,
  patchRectAreaLtcWgsl,
  pdrDanceFloorVisible,
  pdrCameraMoved,
} from './quality-perf-051.mjs';

test('SMAA nightclub adapter enables perceptual sqrt edge detection, 96-step search, vec2 clamp and multi-step diagonals', () => {
  const patched = patchSmaaNightclubQuality(render);
  assert.ok(
    patched.includes('return sqrt(raw / (vec3<f32>(1.0) + raw));') ||
    patched.includes('sqrt(max(textureLoad(source, clamp(p, vec2<i32>(0), vec2<i32>(textureDimensions(source)) - 1), 0).rgb, vec3<f32>(0.0)))'),
  );
  assert.ok(patched.includes('var edge = step(vec2<f32>(0.05), d);'));
  assert.ok(patched.includes('for (var i = 0; i < 96; i++) {'));
  assert.ok(patched.includes('min(sqrt(abs(distance)), vec2<f32>(15.0))'));
  assert.ok(patched.includes('fn diagWeights(p: vec2<i32>, e: vec2<f32>, dims: vec2<i32>) -> vec2<f32>'));
});

test('PlanarCaptureState visibility & motion gate skips off-screen Rear Roulette and calms stationary Main Hall', () => {
  const patched = patchPlanarCaptureVisibility(render);
  assert.ok(patched.includes('if (!pdrDanceFloorVisible(camera)) return false;'));
  // Main Hall camera [-1.86, 1.63, -9.15] looking -Z sees dance floor
  const mainHallCam = {
    fov: 0.9,
    aspect: 16 / 9,
    world: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -1.86, 1.63, -9.15, 1],
  };
  assert.equal(pdrDanceFloorVisible(mainHallCam), true);
  assert.equal(pdrCameraMoved(mainHallCam, mainHallCam), false);
  // Rear Roulette camera [-8.15, 1.34, -10.06] looking -X towards [-9.13, 1.085, -10.21] does NOT see dance floor
  const rearRouletteCam = {
    fov: 0.9,
    aspect: 16 / 9,
    world: [0, 0, -1, 0, 0, 1, 0, 0, 1, 0, 0, 0, -8.15, 1.34, -10.06, 1],
  };
  assert.equal(pdrDanceFloorVisible(rearRouletteCam), false);
  // Corridor camera [-16.4, 1.64, -18] outside hall walls (|x| > 14.15) does NOT see dance floor
  const corridorCam = {
    fov: 0.9,
    aspect: 16 / 9,
    world: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -16.4, 1.64, -18.0, 1],
  };
  assert.equal(pdrDanceFloorVisible(corridorCam), false);
});

test('cluster bin fast path matches profiled occupancy & light index list bit-for-bit', () => {
  if (render.includes('function binProjected(lightCount,')) {
    const sliceProjected = (src) => {
      const s = src.indexOf('function binProjected(lightCount,');
      const e = src.indexOf('// src/pipeline/standard-lighting/layout.ts', s);
      return src.slice(s, e);
    };
    const makeProjected = (src) =>
      Function(
        'ensureScratchCapacity',
        'runClusterBinProfilePhase',
        'clusterEntryCapK',
        sliceProjected(src) + ';return binProjected;',
      )(() => {}, (_p, _n, fn) => fn(), () => 2);
    const nativeFn = makeProjected(render);
    const fastFn = makeProjected(patchClusterBinZeroClosure(render));
    const bounds = Int32Array.from([
      0, 0, 0, 2, 2, 2,
      1, 1, 1, 3, 3, 3,
      0, 0, 0, 3, 3, 3,
      -1, 0, 0, -1, -1, -1,
    ]);
    const grid = { x: 4, y: 4, z: 4 };
    for (const cap of [1000, 20]) {
      const mkScratch = () => ({
        clusterCounts: new Uint32Array(256),
        clusterCursors: new Uint32Array(256),
        lightBounds: new Int32Array(bounds),
        clusterDeltas: new Int32Array(512),
        occupiedClusterCount: 0,
        clusterEntryCapK: undefined,
        droppedClusterEntries: 0,
      });
      const gA = new Uint32Array(128), sA = mkScratch();
      const gB = new Uint32Array(128), sB = mkScratch();
      const wA = nativeFn(4, grid, gA, undefined, cap, sA, undefined, undefined);
      const wB = fastFn(4, grid, gB, undefined, cap, sB, undefined, undefined);
      assert.equal(wB, wA);
      assert.deepEqual(Array.from(gB), Array.from(gA));
      assert.equal(sB.occupiedClusterCount, sA.occupiedClusterCount);
      assert.equal(sB.droppedClusterEntries, sA.droppedClusterEntries);
    }
    return;
  }
  const sliceBin = (src) => {
    const s = src.indexOf('function writeClusterLight(');
    const b = src.indexOf('function bin(lights, view3,', s);
    const e = src.indexOf('\n}\n', b) + 3;
    return src.slice(s, e);
  };
  const makeBin = (src) =>
    Function(
      'createClusterBinScratch',
      'ensureScratchCapacity',
      'runClusterBinProfilePhase',
      'clusterSpaceObjectAabb',
      'calculateSphereClusterBounds',
      'clusterEntryCapK',
      'ok$1',
      sliceBin(src) + ';return bin;',
    )(
      () => ({
        clusterCounts: new Uint32Array(256),
        clusterCursors: new Uint32Array(256),
        lightBounds: new Int32Array(256),
        clusterDeltas: new Int32Array(512),
        aabbOutput: {},
        boundsOutput: {},
      }),
      () => {},
      (_p, _name, fn) => fn(),
      (pos, r) => ({ pos, r }),
      (aabb, gx, gy, gz) => ({
        min: { x: Math.max(0, aabb.pos[0]), y: Math.max(0, aabb.pos[1]), z: Math.max(0, aabb.pos[2]) },
        max: {
          x: Math.min(gx - 1, aabb.pos[0] + aabb.r),
          y: Math.min(gy - 1, aabb.pos[1] + aabb.r),
          z: Math.min(gz - 1, aabb.pos[2] + aabb.r),
        },
      }),
      () => 2,
      (v) => ({ ok: true, value: v }),
    );
  const nativeBin = makeBin(render);
  const fastBin = makeBin(patchClusterBinZeroClosure(render));
  const lights = [
    { position: [0, 0, 0], range: 2 },
    { position: [1, 1, 1], range: 2 },
    { position: [0, 1, 0], range: Number.POSITIVE_INFINITY },
    { position: [2, 2, 2], range: 0 },
  ];
  const grid = { x: 4, y: 4, z: 4 };
  for (const cap of [1000, 20]) {
    const gA = new Uint32Array(128), lA = new Uint32Array(1024);
    const gB = new Uint32Array(128), lB = new Uint32Array(1024);
    const rA = nativeBin(lights, null, null, grid, 0.1, 100, gA, lA, cap, undefined, undefined);
    const rB = fastBin(lights, null, null, grid, 0.1, 100, gB, lB, cap, undefined, undefined);
    assert.deepEqual(rB, rA);
    assert.deepEqual(Array.from(gB), Array.from(gA));
    assert.deepEqual(Array.from(lB.slice(0, rA.value)), Array.from(lA.slice(0, rA.value)));
  }
});

test('RectAreaLight LTC WGSL early-out preserves ShaderSource wrapper and injects range/backface guard', () => {
  class MockShaderSource {
    constructor(parts) { this.parts = parts; }
    read() { return this.parts.join(''); }
  }
  const sample = new MockShaderSource([
    'fn evalRectAreaLtcLobes(lp: vec3<f32>, lc: vec3<f32>, ax: vec3<f32>, ay: vec3<f32>, hw: f32, hh: f32, invRSq: f32, wp: vec3<f32>) -> DirectLobes {\n  return DirectLobes(vec3<f32>(1.0), vec3<f32>(0.0), vec3<f32>(0.0));\n}',
  ]);
  const out = patchRectAreaLtcWgsl(sample);
  assert.ok(out instanceof MockShaderSource);
  assert.ok(out.read().includes('let pdrToL = lp - wp;'));
  assert.ok(out.read().includes('invRSq >= 1.0 || dot(cross(ax, ay), -pdrToL) <= 0.0'));
});
