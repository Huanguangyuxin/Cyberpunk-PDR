// Project-local adapters to the immutable, versioned data published by ForgeaX 0.5.1.
// The renderer still owns all passes, draws, filtering, lighting and material state.
function replace(source, target, replacement) {
  if (source.split(target).length !== 2) throw Error('Review the 0.5.1 performance adapter: '+target.slice(0,80));
  return source.replace(target, () => replacement);
}

export function patchDispatchMembership(source) {
  const signature='function buildMatchedMaterialHandlesByRenderable(dispatch, selector, excludeSelector) {';
  // ForgeaX 0.6.0 replaced consumedBindings/workBindings with visitWorkBindings(work, visit).
  const visitHelper = source.includes('function visitWorkBindings(work, visit) {')
    ? `function pdrVisitPassBindings(work, visit) {
  visitWorkBindings(work, visit);
}`
    : `function pdrVisitPassBindings(work, visit) {
  const bindings2 = consumedBindings.get(work);
  if (bindings2 === void 0) {
    for (const binding of workBindings(work)) visit(binding);
    return;
  }
  for (let cursor = 0; cursor < bindings2.length; cursor++) {
    const binding = bindings2[cursor];
    if (binding !== void 0) visit(binding);
  }
}`;
  return replace(source,signature,`var nativeMemberships = new WeakMap();
var rootMemberships = new WeakMap();
${visitHelper}
function collectNativeMatchedHandles(dispatch, selector, excludeSelector) {
  if (dispatch.length === 0) return null;
  const handlesByRenderable = /* @__PURE__ */ new Map();
  const singletons = new FirstEntryMap();
  const singleton2 = (handle) => {
    let value = singletons.get(handle);
    if (value === void 0) {
      value = new SingleMaterialHandleSet(handle);
      singletons.set(handle, value);
    }
    return value;
  };
  let currentHandle;
  const addSlot = (slot) => {
    const handle = currentHandle;
    const index2 = dispatch.slots.indexOfSlot(slot);
    if (index2 === void 0) throw new Error("Missing material binding frame address");
    const handles = handlesByRenderable.get(index2);
    if (handles === void 0) handlesByRenderable.set(index2, singleton2(handle));
    else if (handles instanceof SingleMaterialHandleSet) {
      if (!handles.has(handle)) handlesByRenderable.set(index2, /* @__PURE__ */ new Set([handles.onlyHandle, handle]));
    } else handles.add(handle);
  };
  for (const node2 of nodes(dispatch.root)) {
    const work = node2.value;
    if (!matchPass(work.pass.tags, selector)) continue;
    currentHandle = work.pass.materialHandle;
    pdrVisitPassBindings(work, addSlot);
  }
  if (excludeSelector !== void 0) {
    const delSlot = (slot) => {
      const handle = currentHandle;
      const index2 = dispatch.slots.indexOfSlot(slot);
      if (index2 === void 0) throw new Error("Missing material binding frame address");
      const handles = handlesByRenderable.get(index2);
      if (handles === void 0) return;
      if (handles instanceof SingleMaterialHandleSet) {
        if (handles.has(handle)) handlesByRenderable.delete(index2);
      } else {
        handles.delete(handle);
        if (handles.size === 0) handlesByRenderable.delete(index2);
      }
    };
    for (const node2 of nodes(dispatch.root)) {
      const work = node2.value;
      if (!matchPass(work.pass.tags, excludeSelector)) continue;
      currentHandle = work.pass.materialHandle;
      pdrVisitPassBindings(work, delSlot);
    }
  }
  return handlesByRenderable;
}
${signature}
  const selected = stockSelectorIndex(selector);
  const excluded = stockSelectorIndex(excludeSelector);
  if (!(dispatch instanceof FrameDispatch) || dispatch[Symbol.iterator] !== nativeDispatchIterator ||
      selected < 0 || excluded < 0 || dispatch.length === 0)
    return collectMatchedHandles(dispatch, selector, excludeSelector);
  const key = selected * 4 + excluded;
  if (dispatch.root !== void 0 && dispatch.slots !== void 0) {
    const slotKey = dispatch.slots.root ?? dispatch.slots;
    let bySlots = rootMemberships.get(dispatch.root);
    if (bySlots === void 0) rootMemberships.set(dispatch.root, bySlots = new WeakMap());
    let selections = bySlots.get(slotKey);
    if (selections === void 0) bySlots.set(slotKey, selections = []);
    return selections[key] ??= collectNativeMatchedHandles(dispatch, selector, excludeSelector);
  }
  const generation = dispatch.dispatchEntries?.generation;
  let frame = nativeMemberships.get(dispatch);
  if (frame === void 0 || frame.generation !== generation) {
    frame = { generation, selections: [] };
    nativeMemberships.set(dispatch, frame);
  }
  return frame.selections[key] ??= collectMatchedHandles(dispatch, selector, excludeSelector);
}
function collectMatchedHandles(dispatch, selector, excludeSelector) {`);
}

export function patchBatchIndex(source) {
  const block=`    if (before2 !== void 0) {
      unindex(this.byBinding, before2, batchId);
      unindex(this.byMaterial, before2.material, batchId);
    }
    if (after !== void 0) {
      index(this.byBinding, after, batchId);
      index(this.byMaterial, after.material, batchId);
    }`;
  const helper=`function moveBatchIndex(map, before, after, id) {
  const old = map.get(before);
  // Preserve insertion order of both the map and its per-key set.
  if (old?.size === 1 && old.has(id) && (before === after || !map.has(after))) {
    map.delete(before);
    map.set(after, old);
    return;
  }
  unindex(map, before, id);
  index(map, after, id);
}
`;
  return replace(replace(source,block,`    if (before2 !== void 0 && after !== void 0) {
      moveBatchIndex(this.byBinding, before2, after, batchId);
      moveBatchIndex(this.byMaterial, before2.material, after.material, batchId);
      return;
    }
`+block),'function unindex(map, key2, id) {',helper+'function unindex(map, key2, id) {');
}

export function patchEmptySensorQueries(source) {
  const signature='function runPublishSensorOverlaps(readRaw, sensorIdentity, sensorColliderIdentities, entityMap, bodyForEntity, bodyColliders, completedSensorRosters, readFixedStep) {';
  let next=replace(source,signature,'var emptySensorEntries = Object.freeze([]);\n'+signature+'\n  let hasSensor = false;');
  next=replace(next,'    if (sensorIdentity(collider)) live.add(collider.handle);',
    '    if (sensorIdentity(collider)) live.add(collider.handle);\n    if (!hasSensor && collider.isSensor()) hasSensor = true;');
  const start=`    const found = /* @__PURE__ */ new Map();
    const body = bodyForEntity(entity);
    if (!body) continue;`;
  return replace(next,start,`    const body = bodyForEntity(entity);
    if (!body) continue;
    if (!hasSensor) {
      const previous = completedSensorRosters.get(entity);
      const exited = previous?.rootGeneration === record.generation ? previous.current : emptySensorEntries;
      completedSensorRosters.set(entity, Object.freeze({
        rootEntity: entity, rootGeneration: record.generation, completedStep: readFixedStep(),
        current: emptySensorEntries, entered: emptySensorEntries, exited, stale: emptySensorEntries
      }));
      continue;
    }
    const found = /* @__PURE__ */ new Map();`);
}

// The native keys are JSON.stringify output. Keep the previous parsed key for
// adjacent frames, compare scalar strings directly, and bound diagnostic previews.
// Cache only decoded, valid objects. Invalid input retains native diagnostic handling.
export function compileChangeDetails(previousKey, nextKey, fallback) {
  if (previousKey === undefined) return {changed:['cold'], values:[]};
  let left, right;
  try {
    left = lastDiagnosticKey?.key === previousKey ? lastDiagnosticKey.value : JSON.parse(previousKey);
    right = JSON.parse(nextKey);
    if (left === null || right === null || typeof left !== 'object' || typeof right !== 'object')
      return fallback();
  } catch { return fallback(); }
  lastDiagnosticKey = nextKey.length <= 4_194_304 ? {key:nextKey,value:right} : undefined;
  const changed=[], values=[];
  function preview(v) {
    if (typeof v === 'string') return JSON.stringify(v.slice(0,402)).slice(0,400);
    return (JSON.stringify(v) ?? 'undefined').slice(0,400);
  }
  function compare(a,b,prefix) {
    for (const k of new Set([...Object.keys(a),...Object.keys(b)])) {
      if (prefix === '' && k === 'topology') continue;
      const x=a[k], y=b[k];
      if (x===y || (x!==null && y!==null && typeof x==='object' && typeof y==='object' &&
                     JSON.stringify(x)===JSON.stringify(y))) continue;
      const dependency=prefix+k;
      changed.push(dependency);
      if(values.length<4) values.push({dependency,before:preview(x),after:preview(y)});
    }
  }
  compare(left.topology??{},right.topology??{},'topology.');
  compare(left,right,'');
  if (!changed.length) return fallback();
  return {changed,values};
}
let lastDiagnosticKey;

export function patchCompileDiagnostics(source) {
  const native='  const changedDependencies = frameGraphChangedDependencies(installedTopologyKey, key2);';
  const fn='function recordCompileCauses(featureMetrics, frame, installedTopologyKey, key2) {';
  const lookup=`  const details = compileChangeDetails(installedTopologyKey, key2, () => {
    const changed = frameGraphChangedDependencies(installedTopologyKey, key2);
    return {changed, values:frameGraphChangedValues(installedTopologyKey,key2,changed)};
  });
  const changedDependencies = details.changed;`;
  return replace(replace(source, fn+'\n'+native, 'var lastDiagnosticKey;\n'+compileChangeDetails.toString()+'\n'+fn+'\n'+lookup),
    'changes: frameGraphChangedValues(installedTopologyKey, key2, changedDependencies)', 'changes: details.values');
}

// Compare graph identities by exact string content. Tokens are issued only to
// long strings, in a namespace distinct from every untouched short string.
export function makeAdmissionKeyCache() {
  const tokens = new Map();
  let serial = 0;
  return (value) => {
    if (typeof value !== 'string' || value.length < 16384) return value;
    let token = tokens.get(value);
    if (token === undefined) {
      if (tokens.size === 8) tokens.delete(tokens.keys().next().value);
      // Native identities are strings. A JSON number cannot alias a short
      // string, even if that string contains the same digits.
      token = ++serial;
      tokens.set(value, token);
    }
    return token;
  };
}

export function patchAdmissionKeys(source) {
  const signature = 'function serializeFrameGraphKey(input) {\n  return JSON.stringify(input);\n}';
  const body = `var admissionKeyToken = (${makeAdmissionKeyCache.toString()})();
function serializeFrameGraphKey(input) {
  const admission = input.topology?.sceneDataAdmission;
  if (typeof admission?.identity !== "string" || admission.identity.length < 16384)
    return JSON.stringify(input);
  const compact = { ...admission, identity: admissionKeyToken(admission.identity) };
  return JSON.stringify({ ...input, topology: { ...input.topology, sceneDataAdmission: compact } });
}`;
  return replace(replace(source, signature, body),
    'sceneDataAdmission: sceneData.sceneDataAdmission?.identity,',
    'sceneDataAdmission: admissionKeyToken(sceneData.sceneDataAdmission?.identity),');
}

// A rebuilt graph has fresh request objects even for the unchanged main-view
// draw passes. Retain the native per-view phase across those rebuilds while
// leaving each graph's request roster and its live resources graph-local.
export function makeMainPhaseKeys(selectors) {
  const fields = ['selector', 'excludeSelector', 'recordMode', 'passKind', 'gpu', 'gpuFilter', 'late', 'capture'];
  const groups = [];
  const keys = new WeakMap();
  function register(request, roster) {
    if (request.capture !== false || Object.keys(request).length !== fields.length ||
        !fields.every(field => Object.hasOwn(request, field))) return;
    if (![request.selector, request.excludeSelector].every(value => value === undefined || selectors.includes(value))) return;
    if (![request.recordMode, request.passKind, request.gpuFilter].every(value => value === undefined || typeof value === 'string')) return;
    if (typeof request.gpu !== 'boolean' || typeof request.late !== 'boolean') return;

    let group = groups.find(entry => fields.every(field => Object.is(entry.request[field], request[field])));
    if (!group) {
      if (groups.length >= 64) return;
      group = {request, slots: []};
      groups.push(group);
    }
    const sameGraph = new Set(roster.map(previous => keys.get(previous)));
    let key = group.slots.find(slot => !sameGraph.has(slot));
    if (!key) {
      if (group.slots.length >= 8) return;
      key = Object.freeze({});
      group.slots.push(key);
    }
    keys.set(request, key);
  }
  return {register, forRequest: request => keys.get(request) ?? request};
}

export function patchMainPhaseKeys(source) {
  const prefix = 'function registerScenePass(graph, request) {\n  const fixed2 = Object.freeze(request);';
  const setup = 'var mainPhaseKeys = (' + makeMainPhaseKeys.toString() +
    ')([FORWARD_PASS_SELECTOR, TRANSMISSION_BACK_PASS_SELECTOR, DEFERRED_PASS_SELECTOR, COLOR_PASS_SELECTOR, SHADOW_CASTER_PASS_SELECTOR]);';
  return replace(replace(source, prefix, setup + '\n' + prefix +
    '\n  mainPhaseKeys.register(fixed2, requestsByGraph.get(graph) ?? []);'),
    'const phase = inputs.phases.of(request);', 'const phase = inputs.phases.of(mainPhaseKeys.forRequest(request));');
}

// Repeated graph construction consumes the same private SMAA byte tables.
// GPU resource creation and uploads keep their original per-texture lifetime.
export function patchFramePreparation(source) {
  let code = replace(source, 'function smaaLookupData() {',
    'var decodedSmaaLookup;\nfunction smaaLookupData() {\n  if (decodedSmaaLookup !== void 0) return decodedSmaaLookup;');
  code = replace(code, 'return { area: decode(area), search: decode(search) };',
    'return decodedSmaaLookup = { area: decode(area), search: decode(search) };');

  // Same two shadow selections used by the 64876 preview, retained separately per view.
  code = replace(code, 'var GPU_LANE_SHADOWS = {};', 'var GPU_LANE_SHADOWS = {};\nvar GPU_LANE_CAPTURE_SHADOWS = {};');
  code = replace(code, 'return shadowRows(inputs, GPU_LANE_SHADOWS, [batchExecutions, captureShadows],',
    'return shadowRows(inputs, captureShadows ? GPU_LANE_CAPTURE_SHADOWS : GPU_LANE_SHADOWS, [batchExecutions, captureShadows],');

  const shadow051 = `  return applySurfaceDiscardAxis(
    variantSet,
    materialAbiRasterConstants(
      void 0,
      artifact === void 0 ? mask : effectiveStandardSurfaceDiscards(artifact, mask)
    )
  ).variantSet;`;
  if (code.includes(shadow051)) {
    const shadow = 'function shadowViewVariantSet(variantSet, clipping, lodCoverage = false, artifact) {';
    code = replace(code, shadow, 'var shadowVariantsByMask = new Map();\n' + shadow);
    code = replace(code, shadow051, `  const effective = artifact === void 0 ? mask : effectiveStandardSurfaceDiscards(artifact, mask);
  if (effective === void 0) return variantSet;
  let variants = shadowVariantsByMask.get(effective);
  if (variants === void 0) shadowVariantsByMask.set(effective, variants = new Map());
  if (variants.has(variantSet)) return variants.get(variantSet);
  const selected = applySurfaceDiscardAxis(variantSet, materialAbiRasterConstants(void 0, effective)).variantSet;
  if (variants.size >= 128) variants.clear();
  variants.set(variantSet, selected);
  return selected;`);
  }

  const draws = '  const draws3 = dispatch === void 0 ? void 0 : [...dispatch];\n  for (const [index2, row] of [...renderables].entries()) {';
  if (code.includes(draws)) {
    code = replace(code, draws, `  // Custom iterators retain their native eager snapshot and observable call order.
  let draws3 = dispatch === void 0 || isCapturedDispatch(dispatch) ? void 0 : [...dispatch];
  for (const [index2, row] of [...renderables].entries()) {`);
    code = replace(code, '    const materials = source === void 0 ? row.materials.filter(',
      '    if (source === void 0 && draws3 === void 0 && dispatch !== void 0) draws3 = [...dispatch];\n    const materials = source === void 0 ? row.materials.filter(');
  }
  return code;
}

// Perceptual sqrt(rgb / (1 + rgb)) edge luminance (threshold 0.05) catches dark
// structural steel trusses and bronze bevels while staying bounded on 0.6.0
// pre-Tonemap HDR inputs; 96-step (192 px) search and multi-step diagonal
// staircase weights smooth shallow LED strips and ~30-50 deg trusses while
// 90 deg corners remain untouched.
export function patchSmaaNightclubQuality(source) {
  const color060 = `fn color(uv: vec2<f32>, size: vec2<i32>) -> vec3<f32> {\n  let p = clamp(vec2<i32>(uv * vec2<f32>(size)), vec2<i32>(0), size - 1);\n  return textureLoad(source, p, 0).rgb;\n}`;
  const color051 = `fn color(p: vec2<i32>) -> vec3<f32> {\n  return textureLoad(source, clamp(p, vec2<i32>(0), vec2<i32>(textureDimensions(source)) - 1), 0).rgb;\n}`;
  let code = source.includes(color060)
    ? replace(
        source,
        color060,
        `fn color(uv: vec2<f32>, size: vec2<i32>) -> vec3<f32> {\n  let p = clamp(vec2<i32>(uv * vec2<f32>(size)), vec2<i32>(0), size - 1);\n  let raw = max(textureLoad(source, p, 0).rgb, vec3<f32>(0.0));\n  return sqrt(raw / (vec3<f32>(1.0) + raw));\n}`,
      )
    : replace(
        source,
        color051,
        `fn color(p: vec2<i32>) -> vec3<f32> {\n  return sqrt(max(textureLoad(source, clamp(p, vec2<i32>(0), vec2<i32>(textureDimensions(source)) - 1), 0).rgb, vec3<f32>(0.0)));\n}`,
      );
  code = replace(code, `  var edge = step(vec2<f32>(0.1), d);`, `  var edge = step(vec2<f32>(0.05), d);`);
  code = replace(code, `  for (var i = 0; i < 8; i++) {`, `  for (var i = 0; i < 96; i++) {`);
  code = replace(
    code,
    `  let p = 16.0 * floor(4.0 * crossing + 0.5) + sqrt(abs(distance));`,
    `  let p = 16.0 * floor(4.0 * crossing + 0.5) + min(sqrt(abs(distance)), vec2<f32>(15.0));`,
  );
  const diagWgsl = `fn loadEdge(p: vec2<i32>, dims: vec2<i32>) -> vec2<f32> {
  if (p.x < 0 || p.y < 0 || p.x >= dims.x || p.y >= dims.y) { return vec2<f32>(0.0); }
  return textureLoad(source, p, 0).rg;
}
fn diagWeights(p: vec2<i32>, e: vec2<f32>, dims: vec2<i32>) -> vec2<f32> {
  if (e.r > 0.5) {
    var d1 = 0;
    for (var k = 1; k < 20; k++) {
      let q = loadEdge(p + vec2<i32>(-k, k), dims);
      if (q.r > 0.5 && q.g > 0.5) { d1 += 1; } else { break; }
    }
    var d2 = 0;
    for (var k = 1; k < 20; k++) {
      let q = loadEdge(p + vec2<i32>(k, -k), dims);
      if (q.r > 0.5 && q.g > 0.5) { d2 += 1; } else { break; }
    }
    if (d1 + d2 >= 1) {
      let len = f32(d1 + d2 + 1);
      let t = (f32(d1) + 0.5) / len;
      return vec2<f32>(clamp(0.5 * t, 0.14, 0.38), clamp(0.5 * (1.0 - t), 0.14, 0.38));
    }
  }
  let rightEdge = loadEdge(p + vec2<i32>(1, 0), dims);
  if (rightEdge.r > 0.5) {
    var d1 = 0;
    for (var k = 1; k < 20; k++) {
      let qg = loadEdge(p + vec2<i32>(-k, -k), dims);
      let qr = loadEdge(p + vec2<i32>(-k + 1, -k), dims);
      if (qg.g > 0.5 && qr.r > 0.5) { d1 += 1; } else { break; }
    }
    var d2 = 0;
    for (var k = 1; k < 20; k++) {
      let qg = loadEdge(p + vec2<i32>(k, k), dims);
      let qr = loadEdge(p + vec2<i32>(k + 1, k), dims);
      if (qg.g > 0.5 && qr.r > 0.5) { d2 += 1; } else { break; }
    }
    if (d1 + d2 >= 1) {
      let len = f32(d1 + d2 + 1);
      let t = (f32(d1) + 0.5) / len;
      return vec2<f32>(clamp(0.5 * (1.0 - t), 0.14, 0.38), clamp(0.5 * t, 0.14, 0.38));
    }
  }
  return vec2<f32>(0.0);
}
`;
  code = replace(
    code,
    `fn area(distance: vec2<f32>, crossing: vec2<f32>) -> vec2<f32> {`,
    diagWgsl + `fn area(distance: vec2<f32>, crossing: vec2<f32>) -> vec2<f32> {`,
  );
  return replace(
    code,
    `  var result = vec4<f32>(0.0);
  if (e.g > 0.0) {
    let left = search(uv + pixel * vec2<f32>(-0.25, -0.125), false, false, pixel);
    let right = search(uv + pixel * vec2<f32>(1.25, -0.125), false, true, pixel);
    let y = uv.y - 0.25 * pixel.y;
    let crossing = vec2<f32>(edge(vec2<f32>(left, y)).r, edge(vec2<f32>(right + pixel.x, y)).r);
    let a = area((vec2<f32>(left, right) - uv.x) / pixel.x, crossing);
    result.r = a.x;
    result.g = a.y;
  }`,
    `  let dims = vec2<i32>(textureDimensions(source));
  let p = vec2<i32>(in.position.xy);
  var result = vec4<f32>(0.0);
  if (e.g > 0.0) {
    let diag = diagWeights(p, e, dims);
    if (diag.x + diag.y > 0.0) {
      result.r = diag.x;
      result.g = diag.y;
    } else {
      let left = search(uv + pixel * vec2<f32>(-0.25, -0.125), false, false, pixel);
      let right = search(uv + pixel * vec2<f32>(1.25, -0.125), false, true, pixel);
      let y = uv.y - 0.25 * pixel.y;
      let crossing = vec2<f32>(edge(vec2<f32>(left, y)).r, edge(vec2<f32>(right + pixel.x, y)).r);
      let a = area((vec2<f32>(left, right) - uv.x) / pixel.x, crossing);
      result.r = a.x;
      result.g = a.y;
    }
  }`,
  );
}

// Gate periodic PlanarReflection re-captures to views where ARCH_DANCE_FLOOR
// is inside the hall sightline/frustum, and calm stationary cadence so
// steady-state views reuse the compiled RenderGraph without losing live SSR
// or 2-frame motion responsiveness.
export function pdrDanceFloorVisible(camera) {
  const m = camera?.world;
  if (!m || m.length < 16) return true;
  const cx = m[12], cy = m[13], cz = m[14];
  if (Math.abs(cx) > 14.15 || cz > 0.35) return false;
  const ty = Math.tan((camera.fov ?? 0.9) * 0.5) * 1.18;
  const tx = ty * (camera.aspect ?? 1.78);
  const xs = [-8.0, 8.0], ys = [-0.6, 0.3], zs = [-38.8, -23.5];
  let allBehind = true, allL = true, allR = true, allB = true, allT = true;
  for (let xi = 0; xi < 2; xi++) {
    for (let yi = 0; yi < 2; yi++) {
      for (let zi = 0; zi < 2; zi++) {
        const dx = xs[xi] - cx, dy = ys[yi] - cy, dz = zs[zi] - cz;
        const vx = dx * m[0] + dy * m[1] + dz * m[2];
        const vy = dx * m[4] + dy * m[5] + dz * m[6];
        const depth = -(dx * m[8] + dy * m[9] + dz * m[10]);
        if (depth > 0.02) allBehind = false;
        const dClamp = Math.max(depth, 0.02);
        if (vx >= -dClamp * tx) allL = false;
        if (vx <= dClamp * tx) allR = false;
        if (vy >= -dClamp * ty) allB = false;
        if (vy <= dClamp * ty) allT = false;
      }
    }
  }
  return !(allBehind || allL || allR || allB || allT);
}

export function pdrCameraMoved(prevCam, nextCam) {
  const a = prevCam?.world, b = nextCam?.world;
  if (!a || !b || a.length < 16 || b.length < 16) return true;
  const dx = b[12] - a[12], dy = b[13] - a[13], dz = b[14] - a[14];
  if (dx * dx + dy * dy + dz * dz > 0.0004) return true;
  const dotFwd = a[8] * b[8] + a[9] * b[9] + a[10] * b[10];
  return dotFwd < 0.99998;
}

export function patchPlanarCaptureVisibility(source) {
  const target = `var PlanarCaptureState = class {
  completed;
  pending;
  selected;
  /** What the view's recording did with the selection; RenderCommit settles it. */
  recorded;
  dispose() {
    this.completed = this.pending = this.selected = this.recorded = void 0;
  }
  /** Pure cadence check: whether \`prepare\` would select a new capture this frame. */
  isDue(camera, physical, frame) {
    const reflection = camera.planarReflection;
    if (reflection === void 0) return false;
    const pending3 = this.pending?.physical === physical ? this.pending : void 0;
    const previous = pending3 ?? this.completed;
    return previous === void 0 || previous.physical !== physical || previous.target !== camera.target || previous.camera.planarReflection?.requestVersion !== reflection.requestVersion || previous.camera.planarReflection?.generateMipmaps !== reflection.generateMipmaps || frame - previous.frame >= reflection.updateIntervalFrames;
  }`;
  const replacement = `${pdrDanceFloorVisible.toString()}
${pdrCameraMoved.toString()}
var PlanarCaptureState = class {
  completed;
  pending;
  selected;
  /** What the view's recording did with the selection; RenderCommit settles it. */
  recorded;
  dispose() {
    this.completed = this.pending = this.selected = this.recorded = void 0;
  }
  /** Pure cadence check: whether \`prepare\` would select a new capture this frame. */
  isDue(camera, physical, frame) {
    const reflection = camera.planarReflection;
    if (reflection === void 0) return false;
    const pending3 = this.pending?.physical === physical ? this.pending : void 0;
    const previous = pending3 ?? this.completed;
    if (
      previous === void 0 ||
      previous.physical !== physical ||
      previous.target !== camera.target ||
      previous.camera.planarReflection?.requestVersion !== reflection.requestVersion ||
      previous.camera.planarReflection?.generateMipmaps !== reflection.generateMipmaps
    ) {
      return true;
    }
    if (!pdrDanceFloorVisible(camera)) return false;
    const interval = pdrCameraMoved(previous.camera, camera)
      ? reflection.updateIntervalFrames
      : Math.max(reflection.updateIntervalFrames, 16);
    return frame - previous.frame >= interval;
  }`;
  return replace(source, target, replacement);
}

// Fast closure-free light cluster occupancy & reserve path when profile2 === undefined
// (same pattern already used at line 4858 for writeClusterMembership).
export function patchClusterBinZeroClosure(source) {
  const sig060 = 'function binProjected(lightCount, grid, clusterGrid2, lightIndexList, capacity, binScratch, profile2, project) {';
  if (source.includes(sig060)) {
    const target060 = `${sig060}
  const gridX = grid.x;
  const gridY = grid.y;
  const gridZ = grid.z;
  const clusterCount = gridX * gridY * gridZ;
  ensureScratchCapacity(binScratch, clusterCount, lightCount, gridX, gridY, gridZ);
  const { clusterCounts, clusterCursors, lightBounds, clusterDeltas } = binScratch;
  let attemptedTotal = 0;
  runClusterBinProfilePhase(profile2, "light-bounds-and-occupancy", () => {`;
    const repl060 = `${sig060}
  const gridX = grid.x;
  const gridY = grid.y;
  const gridZ = grid.z;
  const clusterCount = gridX * gridY * gridZ;
  ensureScratchCapacity(binScratch, clusterCount, lightCount, gridX, gridY, gridZ);
  const { clusterCounts, clusterCursors, lightBounds, clusterDeltas } = binScratch;
  let attemptedTotal = 0;
  if (profile2 === void 0) {
    const diffX = gridX + 1;
    const diffY = gridY + 1;
    const diffRow = diffX * diffY;
    clusterDeltas.fill(0, 0, diffRow * (gridZ + 1));
    for (let lightIdx = 0; lightIdx < lightCount; lightIdx++) {
      const boundsOffset = lightIdx * 6;
      const minX = lightBounds[boundsOffset] ?? -1;
      if (minX < 0) continue;
      const minY = lightBounds[boundsOffset + 1] ?? 0;
      const minZ = lightBounds[boundsOffset + 2] ?? 0;
      const endX = (lightBounds[boundsOffset + 3] ?? -1) + 1;
      const endY = (lightBounds[boundsOffset + 4] ?? -1) + 1;
      const endZ = (lightBounds[boundsOffset + 5] ?? -1) + 1;
      const zMin = minZ * diffRow, zEnd = endZ * diffRow;
      const yMin = minY * diffX, yEnd = endY * diffX;
      clusterDeltas[zMin + yMin + minX] += 1;
      clusterDeltas[zMin + yMin + endX] -= 1;
      clusterDeltas[zMin + yEnd + minX] -= 1;
      clusterDeltas[zEnd + yMin + minX] -= 1;
      clusterDeltas[zMin + yEnd + endX] += 1;
      clusterDeltas[zEnd + yMin + endX] += 1;
      clusterDeltas[zEnd + yEnd + minX] += 1;
      clusterDeltas[zEnd + yEnd + endX] -= 1;
    }
    let cell = 0;
    for (let z = 0; z < gridZ; z++) {
      for (let y = 0; y < gridY; y++) {
        let index2 = z * diffRow + y * diffX;
        let rowSum = 0;
        for (let x = 0; x < gridX; x++, index2++, cell++) {
          rowSum += clusterDeltas[index2];
          let count = rowSum;
          if (y > 0) count += clusterDeltas[index2 - diffX];
          if (z > 0) count += clusterDeltas[index2 - diffRow];
          if (y > 0 && z > 0) count -= clusterDeltas[index2 - diffRow - diffX];
          clusterDeltas[index2] = count;
          clusterCounts[cell] = count;
          attemptedTotal += count;
        }
      }
    }
    const capK = attemptedTotal > capacity ? clusterEntryCapK(clusterCounts, clusterCount, capacity) : void 0;
    let reserved = 0;
    let occupied = 0;
    for (let ci = 0; ci < clusterCount; ci++) {
      const base = ci * 2;
      const rawCount = clusterCounts[ci];
      const count = capK === void 0 ? rawCount : rawCount < capK ? rawCount : capK;
      clusterGrid2[base] = reserved;
      clusterGrid2[base + 1] = count;
      clusterCursors[ci] = reserved;
      reserved += count;
      if (count > 0) occupied++;
    }
    binScratch.occupiedClusterCount = occupied;
    binScratch.clusterEntryCapK = capK;
    binScratch.droppedClusterEntries = attemptedTotal - reserved;
    return reserved;
  }
  runClusterBinProfilePhase(profile2, "light-bounds-and-occupancy", () => {`;
    return replace(source, target060, repl060);
  }
  const target = `function bin(lights, view3, proj, grid, near, far, clusterGrid, lightIndexList, capacity, scratch, profile2, options = {}) {
  const gridX = grid.x;
  const gridY = grid.y;
  const gridZ = grid.z;
  const clusterCount = gridX * gridY * gridZ;
  const binScratch = scratch ?? createClusterBinScratch();
  ensureScratchCapacity(binScratch, clusterCount, lights.length, gridX, gridY, gridZ);
  const { clusterCounts, clusterCursors, lightBounds, clusterDeltas } = binScratch;
  clusterGrid.fill(0, 0, clusterCount * 2);
  clusterCounts.fill(0, 0, clusterCount);
  let attemptedTotal = 0;
  runClusterBinProfilePhase(profile2, "light-bounds-and-occupancy", () => {`;
  const fastPrefix = `function bin(lights, view3, proj, grid, near, far, clusterGrid, lightIndexList, capacity, scratch, profile2, options = {}) {
  const gridX = grid.x;
  const gridY = grid.y;
  const gridZ = grid.z;
  const clusterCount = gridX * gridY * gridZ;
  const binScratch = scratch ?? createClusterBinScratch();
  ensureScratchCapacity(binScratch, clusterCount, lights.length, gridX, gridY, gridZ);
  const { clusterCounts, clusterCursors, lightBounds, clusterDeltas } = binScratch;
  clusterGrid.fill(0, 0, clusterCount * 2);
  clusterCounts.fill(0, 0, clusterCount);
  let attemptedTotal = 0;
  if (profile2 === void 0) {
    for (let lightIdx = 0; lightIdx < lights.length; lightIdx++) {
      const boundsOffset = lightIdx * 6;
      lightBounds[boundsOffset] = -1;
      const light = lights[lightIdx];
      if (!light) continue;
      if (light.range === Number.POSITIVE_INFINITY) {
        lightBounds[boundsOffset] = 0;
        lightBounds[boundsOffset + 1] = 0;
        lightBounds[boundsOffset + 2] = 0;
        lightBounds[boundsOffset + 3] = gridX - 1;
        lightBounds[boundsOffset + 4] = gridY - 1;
        lightBounds[boundsOffset + 5] = gridZ - 1;
        continue;
      }
      const radius = light.range;
      if (radius <= 0) continue;
      const aabb = clusterSpaceObjectAabb(light.position, radius, view3, proj, binScratch.aabbOutput);
      const bounds = calculateSphereClusterBounds(aabb, gridX, gridY, gridZ, near, far, binScratch.boundsOutput);
      if (bounds.min.x > bounds.max.x || bounds.min.y > bounds.max.y || bounds.min.z > bounds.max.z) continue;
      lightBounds[boundsOffset] = bounds.min.x;
      lightBounds[boundsOffset + 1] = bounds.min.y;
      lightBounds[boundsOffset + 2] = bounds.min.z;
      lightBounds[boundsOffset + 3] = bounds.max.x;
      lightBounds[boundsOffset + 4] = bounds.max.y;
      lightBounds[boundsOffset + 5] = bounds.max.z;
    }
    const diffX = gridX + 1;
    const diffY = gridY + 1;
    const diffRow = diffX * diffY;
    clusterDeltas.fill(0, 0, diffRow * (gridZ + 1));
    for (let lightIdx = 0; lightIdx < lights.length; lightIdx++) {
      const boundsOffset = lightIdx * 6;
      const minX = lightBounds[boundsOffset] ?? -1;
      if (minX < 0) continue;
      const minY = lightBounds[boundsOffset + 1] ?? 0;
      const minZ = lightBounds[boundsOffset + 2] ?? 0;
      const endX = (lightBounds[boundsOffset + 3] ?? -1) + 1;
      const endY = (lightBounds[boundsOffset + 4] ?? -1) + 1;
      const endZ = (lightBounds[boundsOffset + 5] ?? -1) + 1;
      const zMin = minZ * diffRow, zEnd = endZ * diffRow;
      const yMin = minY * diffX, yEnd = endY * diffX;
      clusterDeltas[zMin + yMin + minX] += 1;
      clusterDeltas[zMin + yMin + endX] -= 1;
      clusterDeltas[zMin + yEnd + minX] -= 1;
      clusterDeltas[zEnd + yMin + minX] -= 1;
      clusterDeltas[zMin + yEnd + endX] += 1;
      clusterDeltas[zEnd + yMin + endX] += 1;
      clusterDeltas[zEnd + yEnd + minX] += 1;
      clusterDeltas[zEnd + yEnd + endX] -= 1;
    }
    for (let cz = 0; cz < gridZ; cz++) {
      const zOff = cz * diffRow;
      const cZOff = cz * gridY * gridX;
      for (let cy = 0; cy < gridY; cy++) {
        const yOff = zOff + cy * diffX;
        const cYOff = cZOff + cy * gridX;
        for (let cx = 0; cx < gridX; cx++) {
          const diffIdx = yOff + cx;
          let count = clusterDeltas[diffIdx];
          if (cx > 0) count += clusterDeltas[diffIdx - 1];
          if (cy > 0) count += clusterDeltas[diffIdx - diffX];
          if (cz > 0) count += clusterDeltas[diffIdx - diffRow];
          if (cx > 0 && cy > 0) count -= clusterDeltas[diffIdx - diffX - 1];
          if (cx > 0 && cz > 0) count -= clusterDeltas[diffIdx - diffRow - 1];
          if (cy > 0 && cz > 0) count -= clusterDeltas[diffIdx - diffRow - diffX];
          if (cx > 0 && cy > 0 && cz > 0) count += clusterDeltas[diffIdx - diffRow - diffX - 1];
          clusterDeltas[diffIdx] = count;
          clusterCounts[cYOff + cx] = count;
          attemptedTotal += count;
        }
      }
    }
    const capK = attemptedTotal > capacity ? clusterEntryCapK(clusterCounts, clusterCount, capacity) : void 0;
    let reserved = 0;
    for (let ci = 0; ci < clusterCount; ci++) {
      const base = ci * 2;
      const rawCount = clusterCounts[ci];
      const count = capK === void 0 ? rawCount : rawCount < capK ? rawCount : capK;
      clusterGrid[base] = reserved;
      clusterGrid[base + 1] = count;
      clusterCursors[ci] = reserved;
      reserved += count;
      if (capK !== void 0) clusterCounts[ci] = reserved;
    }
    binScratch.clusterEntryCapK = capK;
    binScratch.droppedClusterEntries = attemptedTotal - reserved;
    if (capK !== void 0 && options.writeMembership !== false) {
      for (let lightIdx = 0; lightIdx < lights.length; lightIdx++) {
        const at2 = lightIdx * 6;
        if ((lightBounds[at2] ?? -1) < 0) continue;
        writeCappedClusterLight(lightIdx, lightBounds, at2, gridX, gridY, clusterCursors, clusterCounts, lightIndexList);
      }
      return ok$1(reserved);
    }
    if (options.writeMembership !== false) {
      writeClusterMembership(lights.length, lightBounds, gridX, gridY, clusterCursors, lightIndexList);
    }
    return ok$1(reserved);
  }
  runClusterBinProfilePhase(profile2, "light-bounds-and-occupancy", () => {`;
  return replace(source, target, fastPrefix);
}

// Bit-exact WGSL early-out for RectAreaLight LTC evaluation when a pixel is
// outside the light's finite range or strictly behind its one-sided emitting plane.
export function patchRectAreaLtcWgsl(rawSource) {
  const text = typeof rawSource === 'string' ? rawSource : rawSource.read();
  const next = text.replace(
    /fn\s+(evalRectAreaLtcLobes[\w$]*)\s*\(\s*([\w$]+)\s*:[^,]+,\s*([\w$]+)\s*:[^,]+,\s*([\w$]+)\s*:[^,]+,\s*([\w$]+)\s*:[^,]+,\s*([\w$]+)\s*:[^,]+,\s*([\w$]+)\s*:[^,]+,\s*([\w$]+)\s*:[^,]+,\s*([\w$]+)\s*:[^)]+\)\s*->\s*([\w$]+)\s*\{/,
    (sig, _fn, pLP, _pLC, pAX, pAY, _pHW, _pHH, pInvRSq, pWP, retT) =>
      `${sig}\n  let pdrToL = ${pLP} - ${pWP};\n  if (dot(pdrToL, pdrToL) * ${pInvRSq} >= 1.0 || dot(cross(${pAX}, ${pAY}), -pdrToL) <= 0.0) { return ${retT}(vec3<f32>(0.0), vec3<f32>(0.0), vec3<f32>(0.0)); }`,
  );
  if (next === text) return rawSource;
  return typeof rawSource === 'string' ? next : new rawSource.constructor([next]);
}

export function patchDeferredRectAreaEarlyOut(source) {
  const anchor060 = 'async function prepareStandardSceneSources(registry, compileUtility, seed, caps) {';
  const anchor051 = 'async function prewarmStandardScenePrograms(registry, compileUtility, seed, caps) {';
  const anchor = source.includes(anchor060) ? anchor060 : anchor051;
  const target060 = `    const source = materialShaderSource(selected.variant);\n    const reflection = selected.variant.reflection;`;
  if (source.includes(target060)) {
    return replace(
      replace(source, anchor, `${patchRectAreaLtcWgsl.toString()}\n${anchor}`),
      target060,
      `    const source = patchRectAreaLtcWgsl(materialShaderSource(selected.variant));\n    const reflection = selected.variant.reflection;`,
    );
  }
  const target051 = `    const label = \`standard_deferred_\${clustered}_\${directDfgLut}\`;
    seed(
      label,
      await compileUtility(label, materialShaderSource(variant), "Deferred"),
      materialShaderSource(variant)
    );
    return materialShaderSource(variant);`;
  const replacement051 = `    const label = \`standard_deferred_\${clustered}_\${directDfgLut}\`;
    const patchedDeferredSource = patchRectAreaLtcWgsl(materialShaderSource(variant));
    seed(
      label,
      await compileUtility(label, patchedDeferredSource, "Deferred"),
      patchedDeferredSource
    );
    return patchedDeferredSource;`;
  return replace(
    replace(source, anchor, `${patchRectAreaLtcWgsl.toString()}\n${anchor}`),
    target051,
    replacement051,
  );
}

// Eliminate per-draw formats.join(",") allocations in pipelineForFragment and,
// on 0.5.1, 2,055x/frame redundant Object.freeze + refreshFallbackReceipt() churn
// (0.6.0 already replaced fallbackGenerations with fallbackConsumers upstream).
export function patchRendererZeroChurn(source) {
  const join060 = `  return (formats, formatKey, preparation = false, sampleCount = shape.sampleCount, opaqueDepthPrimed = false) => {\n    const key = formatKey ?? formats.join(",");`;
  const join051 = `  return (formats, formatKey, preparation = false, sampleCount = shape.sampleCount, opaqueDepthPrimed = false) => {\n    const key = \`\${formatKey ?? formats.join(",")}|\${sampleCount}|\${opaqueDepthPrimed ? 1 : 0}\`;`;
  let code = source.includes(join060)
    ? replace(
        source,
        join060,
        `  const pdrFormatJoinCache = new WeakMap();
  return (formats, formatKey, preparation = false, sampleCount = shape.sampleCount, opaqueDepthPrimed = false) => {
    let key = formatKey;
    if (key === void 0) {
      key = pdrFormatJoinCache.get(formats);
      if (key === void 0) {
        key = formats.join(",");
        pdrFormatJoinCache.set(formats, key);
      }
    }`,
      )
    : replace(
        source,
        join051,
        `  const pdrFormatJoinCache = new WeakMap();
  return (formats, formatKey, preparation = false, sampleCount = shape.sampleCount, opaqueDepthPrimed = false) => {
    let joined = formatKey;
    if (joined === void 0) {
      joined = pdrFormatJoinCache.get(formats);
      if (joined === void 0) {
        joined = formats.join(",");
        pdrFormatJoinCache.set(formats, joined);
      }
    }
    const key = \`\${joined}|\${sampleCount}|\${opaqueDepthPrimed ? 1 : 0}\`;`,
      );
  if (!code.includes('this.fallbackGenerations.get(renderableKey)')) {
    return code;
  }
  code = replace(
    code,
    `      reflectionFallbacks: [...this.fallbackReceipts.values()],`,
    `      reflectionFallbacks: [...this.fallbackReceipts.entries()].map(([key, receipt]) => {
        const frameId = this.fallbackCommittedFrames.get(key);
        return frameId === void 0 || frameId === receipt.frameId ? receipt : Object.freeze({ ...receipt, frameId });
      }),`,
  );
  code = replace(
    code,
    `  commitNeutralFallbacks(fallbackTickets) {
    let committed = 0;
    for (const [renderableKey, pending] of fallbackTickets) {
      if (pending.projection.source === "neutral" && this.latestFallbackTickets.get(renderableKey) === pending && pending.deviceGeneration === recordContext(this.internals).deviceScope.generation) {
        this.commitFallbackProjection(renderableKey, pending, "neutral");
        committed += 1;
      }
    }
    return committed;
  }
  commitFallbackProjection(renderableKey, pending, state) {
    const signature = pending.signature;
    const previousSignature = this.fallbackSignatures.get(renderableKey);
    const changed = signature !== previousSignature;
    const previous = this.fallbackReceipts.get(renderableKey);
    const known = this.fallbackGenerations.get(renderableKey);`,
    `  commitNeutralFallbacks(fallbackTickets) {
    let committed = 0;
    for (const [renderableKey, pending] of fallbackTickets) {
      if (pending.projection.source === "neutral" && this.latestFallbackTickets.get(renderableKey) === pending && pending.deviceGeneration === recordContext(this.internals).deviceScope.generation) {
        this.commitFallbackProjection(renderableKey, pending, "neutral", true);
        committed += 1;
      }
    }
    if (committed > 0) this.refreshFallbackReceipt();
    return committed;
  }
  commitFallbackProjection(renderableKey, pending, state, deferRefresh = false) {
    const signature = pending.signature;
    const previousSignature = this.fallbackSignatures.get(renderableKey);
    const changed = signature !== previousSignature;
    const previous = this.fallbackReceipts.get(renderableKey);
    const known = this.fallbackGenerations.get(renderableKey);
    if (
      !changed &&
      known !== void 0 &&
      previous !== void 0 &&
      previous.state === state &&
      previous.deviceGeneration === pending.deviceGeneration &&
      renderableKey !== this.fallbackReceiptKey
    ) {
      this.fallbackCommittedFrames.set(renderableKey, pending.frameId);
      if (this.fallbackReceiptKey === void 0) this.fallbackReceiptKey = renderableKey;
      if (!deferRefresh) this.refreshFallbackReceipt();
      return;
    }`,
  );
  code = replace(
    code,
    `    if (this.fallbackReceiptKey === void 0) this.fallbackReceiptKey = renderableKey;
    this.refreshFallbackReceipt();
  }`,
    `    if (this.fallbackReceiptKey === void 0) this.fallbackReceiptKey = renderableKey;
    if (!deferRefresh) this.refreshFallbackReceipt();
  }`,
  );
  return replace(
    code,
    `    for (const [renderableKey, pending] of eligible) {
      this.commitFallbackProjection(
        renderableKey,
        pending,
        pending.projection.source === "neutral" ? "neutral" : "active"
      );
    }`,
    `    for (const [renderableKey, pending] of eligible) {
      this.commitFallbackProjection(
        renderableKey,
        pending,
        pending.projection.source === "neutral" ? "neutral" : "active",
        true
      );
    }`,
  );
}

export function patchReflectionBindFastCache(source) {
  const target = `  groups = /* @__PURE__ */ new WeakMap();
  bind(device, base, reflection) {
    let node2 = bindGroupChainNode(this.groups, base);
    if (this.mask & 1) node2 = bindGroupChainNode(node2, reflection.prefilterView);
    if (this.mask & 2) node2 = bindGroupChainNode(node2, reflection.prefilterSampler);
    if (this.mask & 4) node2 = bindGroupChainNode(node2, reflection.intensityBuffer);
    const installed = node2.get(this);
    if (installed !== void 0) return installed;`;
  const replacement = `  groups = /* @__PURE__ */ new WeakMap();
  fast = /* @__PURE__ */ new WeakMap();
  bind(device, base, reflection) {
    const m = this.mask;
    const pv = m & 1 ? reflection.prefilterView : void 0;
    const ps = m & 2 ? reflection.prefilterSampler : void 0;
    const ib = m & 4 ? reflection.intensityBuffer : void 0;
    const cached = this.fast.get(base);
    if (cached !== void 0 && cached.pv === pv && cached.ps === ps && cached.ib === ib) return cached.group;
    let node2 = bindGroupChainNode(this.groups, base);
    if (m & 1) node2 = bindGroupChainNode(node2, pv);
    if (m & 2) node2 = bindGroupChainNode(node2, ps);
    if (m & 4) node2 = bindGroupChainNode(node2, ib);
    const installed = node2.get(this);
    if (installed !== void 0) {
      this.fast.set(base, { pv, ps, ib, group: installed });
      return installed;
    }`;
  const setTarget = `    node2.set(this, group2);
    return group2;`;
  const setReplacement = `    node2.set(this, group2);
    this.fast.set(base, { pv, ps, ib, group: group2 });
    return group2;`;
  return replace(replace(source, target, replacement), setTarget, setReplacement);
}
