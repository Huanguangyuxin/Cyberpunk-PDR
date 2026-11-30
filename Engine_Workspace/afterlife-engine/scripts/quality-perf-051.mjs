// Project-local adapters to the immutable, versioned data published by ForgeaX 0.5.1.
// The renderer still owns all passes, draws, filtering, lighting and material state.
function replace(source, target, replacement) {
  if (source.split(target).length !== 2) throw Error('Review the 0.5.1 performance adapter: '+target.slice(0,80));
  return source.replace(target, () => replacement);
}

export function patchDispatchMembership(source) {
  const signature='function buildMatchedMaterialHandlesByRenderable(dispatch, selector, excludeSelector) {';
  return replace(source,signature,`var nativeMemberships = new WeakMap();
${signature}
  const selected = stockSelectorIndex(selector);
  const excluded = stockSelectorIndex(excludeSelector);
  if (!(dispatch instanceof FrameDispatch) || dispatch[Symbol.iterator] !== nativeDispatchIterator ||
      selected < 0 || excluded < 0 || dispatch.length === 0)
    return collectMatchedHandles(dispatch, selector, excludeSelector);
  const generation = dispatch.dispatchEntries.generation;
  let frame = nativeMemberships.get(dispatch);
  if (frame === void 0 || frame.generation !== generation) {
    frame = { generation, selections: [] };
    nativeMemberships.set(dispatch, frame);
  }
  const key = selected * 4 + excluded;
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

  const shadow = 'function shadowViewVariantSet(variantSet, clipping, lodCoverage = false, artifact) {';
  code = replace(code, shadow, 'var shadowVariantsByMask = new Map();\n' + shadow);
  code = replace(code, `  return applySurfaceDiscardAxis(
    variantSet,
    materialAbiRasterConstants(
      void 0,
      artifact === void 0 ? mask : effectiveStandardSurfaceDiscards(artifact, mask)
    )
  ).variantSet;`, `  const effective = artifact === void 0 ? mask : effectiveStandardSurfaceDiscards(artifact, mask);
  if (effective === void 0) return variantSet;
  let variants = shadowVariantsByMask.get(effective);
  if (variants === void 0) shadowVariantsByMask.set(effective, variants = new Map());
  if (variants.has(variantSet)) return variants.get(variantSet);
  const selected = applySurfaceDiscardAxis(variantSet, materialAbiRasterConstants(void 0, effective)).variantSet;
  if (variants.size >= 128) variants.clear();
  variants.set(variantSet, selected);
  return selected;`);

  const draws = '  const draws3 = dispatch === void 0 ? void 0 : [...dispatch];\n  for (const [index2, row] of [...renderables].entries()) {';
  code = replace(code, draws, `  // Custom iterators retain their native eager snapshot and observable call order.
  let draws3 = dispatch === void 0 || isCapturedDispatch(dispatch) ? void 0 : [...dispatch];
  for (const [index2, row] of [...renderables].entries()) {`);
  return replace(code, '    const materials = source === void 0 ? row.materials.filter(',
    '    if (source === void 0 && draws3 === void 0 && dispatch !== void 0) draws3 = [...dispatch];\n    const materials = source === void 0 ? row.materials.filter(');
}
