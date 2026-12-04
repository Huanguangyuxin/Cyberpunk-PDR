import {
  patchFramePreparation,
  patchMainPhaseKeys,
  patchAdmissionKeys,
  patchBatchIndex,
  patchCompileDiagnostics,
  patchDispatchMembership,
  patchEmptySensorQueries,
  patchSmaaNightclubQuality,
  patchPlanarCaptureVisibility,
  patchClusterBinZeroClosure,
  patchDeferredRectAreaEarlyOut,
  patchRendererZeroChurn,
  patchReflectionBindFastCache,
} from './quality-perf-051.mjs';
// Source guards for ForgeAX Engine Render 0.5.1:
//
// 1) chunk-LTDAUZDQ.mjs (`makeShaderDeviceAdapter`):
//    `moduleCache` only retains `WeakRef<ShaderModule>`. When async `validated`
//    shader compilation completes between frames under large-scene memory
//    pressure (e.g. 8 startup ReflectionProbes capturing 48 cubemap faces),
//    V8 nursery GC collects the newly compiled ShaderModule wrappers before
//    the next frame can dereference and bind them to a RenderPipeline, causing
//    an infinite recompile livelock at `90% · Waiting for the first frame`.
//    Retaining a strong Map cleared on source-change, validated handoff,
//    `invalidateModule`, and `dispose` keeps adapter-lifetime ownership without
//    leaking across device recovery or teardown.
//
// 2) construct-renderer.mjs (`prewarmPostProcessPrograms`):
//    0.5.1 ships `forgeax_view::taa_resolve` as a shader-template manifest row
//    with a lazy `get wgsl()` getter, but `prewarmPostProcessPrograms` skips
//    `prewarmTemporal` whenever `isShaderTemplateManifestRow(entries.taaResolve)`
//    is true. On Frame 1, `taa-secondary-reactivity-rows` requires the
//    `forgeax.taa-resolve` pipeline synchronously and crashes with
//    `RhiError: TAA reactivity rows pipeline is ready before frame encoding`.
//    Removing the template-row skip restores startup prewarming while keeping
//    full `ANTIALIAS_TAA`.
//
// 3) engine-app/dist/engine-worker-runtime.mjs (`drawFrame` + `disposeRealm`):
//    When direct drawing runs (`FORGEAX_EXECUTION_WORKERS = { render: false }`),
//    `drawFrame()` calls `activeRenderer.attach(activeRealm.world)` every frame
//    and never disposes the returned `RenderReadLease`. That both leaks leases
//    in `attachedLeases` and breaks `sameCompositionInputs` identity (`entry.readLease === lease`),
//    forcing `reconcileComposition() -> invalidate()` on every frame (re-cloning
//    & deep-freezing all 345 materials + rebinding all 2,055 renderables every
//    frame, collapsing 0.5.1 to ~0.5–1 FPS). Caching one lease per
//    `(activeRenderer, activeRealm.world)` and disposing it on target change or
//    `disposeRealm` eliminates the per-frame full-scene invalidation storm.
//
// 4) engine-assets-runtime/dist/index.mjs (`copyRangeBytes`):
//    When writing an interleaved mesh attribute range (e.g. `position` on a
//    142k-vertex dynamic mesh), `copyRangeBytes` calls `write.bytes.subarray(...)`
//    inside the per-vertex loop, allocating 142k temporary `Uint8Array` wrappers
//    per `writeRange` call and triggering frequent 250ms+ V8 Full GCs (~62% of
//    frame time). Replacing the strided loop with a zero-allocation `Uint32Array`
//    (when 4-byte aligned) / byte copy loop removes all per-vertex allocations.

const weakCacheDeclTarget = `function makeShaderDeviceAdapter(rhiDevice, _errorRegistry, asyncCreateShaderModule, immediateCreateShaderModule, mode = "validated", completedValidatedModule) {
  const moduleCache = /* @__PURE__ */ new Map();`;
const weakCacheDeclRepl = `function makeShaderDeviceAdapter(rhiDevice, _errorRegistry, asyncCreateShaderModule, immediateCreateShaderModule, mode = "validated", completedValidatedModule) {
  const moduleCache = /* @__PURE__ */ new Map();
  const strongCache = /* @__PURE__ */ new Map();`;

const rememberTarget = `  const remember = (key2, module) => {
    const ref = new WeakRef(module);
    moduleCache.set(key2, ref);
    release.register(module, { key: key2, ref });
  };`;
const rememberRepl = `  const remember = (key2, module) => {
    strongCache.set(key2, module);
    const ref = new WeakRef(module);
    moduleCache.set(key2, ref);
    release.register(module, { key: key2, ref });
  };`;

const sourceMismatchTarget = `      if (previous !== void 0 && !previous.sameText(source)) {
        epochs.set(key2, (epochs.get(key2) ?? 0) + 1);
        moduleCache.delete(key2);`;
const sourceMismatchRepl = `      if (previous !== void 0 && !previous.sameText(source)) {
        epochs.set(key2, (epochs.get(key2) ?? 0) + 1);
        moduleCache.delete(key2);
        strongCache.delete(key2);`;

const validatedHandoffTarget = `      if (validated !== void 0) {
        moduleCache.delete(key2);`;
const validatedHandoffRepl = `      if (validated !== void 0) {
        moduleCache.delete(key2);
        strongCache.delete(key2);`;

const invalidateTarget = `    invalidateModule(label) {
      epochs.set(label, (epochs.get(label) ?? 0) + 1);
      moduleCache.delete(label);`;
const invalidateRepl = `    invalidateModule(label) {
      epochs.set(label, (epochs.get(label) ?? 0) + 1);
      moduleCache.delete(label);
      strongCache.delete(label);`;

const disposeTarget = `    dispose() {
      disposed = true;
      moduleCache.clear();`;
const disposeRepl = `    dispose() {
      disposed = true;
      moduleCache.clear();
      strongCache.clear();`;

const taaPrewarmTarget = `    if (entries.taaResolve !== void 0 && !isShaderTemplateManifestRow(entries.taaResolve))
      await prewarmTemporal(entries.taaResolve, "forgeax.taa-resolve");`;
const taaPrewarmRepl = `    if (entries.taaResolve !== void 0)
      await prewarmTemporal(entries.taaResolve, "forgeax.taa-resolve");`;

const disposeRealmTarget = `async function disposeRealm(target) {
  target.pendingSurface?.cancel();`;
const disposeRealmRepl = `let cachedDirectDrawLease = void 0;
function disposeCachedDirectDrawLease(worldFilter) {
  if (cachedDirectDrawLease === void 0) return;
  if (worldFilter !== void 0 && cachedDirectDrawLease.world !== worldFilter) return;
  try {
    cachedDirectDrawLease.lease.dispose?.();
  } catch {
  }
  cachedDirectDrawLease = void 0;
}
async function disposeRealm(target) {
  disposeCachedDirectDrawLease(target?.world);
  target.pendingSurface?.cancel();`;

const drawFrameAttachTarget = `function drawFrame(activeRealm, activeRenderer, message, sampleTimeSeconds, profileSession, profileFrame) {
  const attached = activeRenderer.attach(activeRealm.world);
  if (!attached.ok) throw attached.error;
  localHdr.beforeDraw(activeRenderer);
  const geometryLane = activeRealm.init.diagnostics?.geometryLane;
  return profilePhase(
    profileSession,
    "renderer-draw",
    () => activeRenderer.draw({
      source: attached.value,`;
const drawFrameAttachRepl = `function drawFrame(activeRealm, activeRenderer, message, sampleTimeSeconds, profileSession, profileFrame) {
  let drawSource;
  if (
    cachedDirectDrawLease !== void 0 &&
    cachedDirectDrawLease.renderer === activeRenderer &&
    cachedDirectDrawLease.world === activeRealm.world
  ) {
    drawSource = cachedDirectDrawLease.lease;
  } else {
    disposeCachedDirectDrawLease();
    const attached = activeRenderer.attach(activeRealm.world);
    if (!attached.ok) throw attached.error;
    drawSource = attached.value;
    cachedDirectDrawLease = { renderer: activeRenderer, world: activeRealm.world, lease: drawSource };
  }
  localHdr.beforeDraw(activeRenderer);
  const geometryLane = activeRealm.init.diagnostics?.geometryLane;
  return profilePhase(
    profileSession,
    "renderer-draw",
    () => activeRenderer.draw({
      source: drawSource,`;

const copyRangeBytesTarget = `function copyRangeBytes({ target, write, rowBytes, byteStride }) {
  if (rowBytes === byteStride) {
    target.set(write.bytes);
    return;
  }
  for (let source = 0, destination = 0; source < write.bytes.byteLength; source += rowBytes, destination += byteStride)
    target.set(write.bytes.subarray(source, source + rowBytes), destination);
}`;
const copyRangeBytesRepl = `function copyRangeBytes({ target, write, rowBytes, byteStride }) {
  const src = write.bytes;
  const len = src.byteLength;
  if (rowBytes === byteStride) {
    target.set(src);
    return;
  }
  if ((rowBytes & 3) === 0 && (byteStride & 3) === 0 && (src.byteOffset & 3) === 0 && (target.byteOffset & 3) === 0) {
    const su = new Uint32Array(src.buffer, src.byteOffset, len >>> 2);
    const tu = new Uint32Array(target.buffer, target.byteOffset, target.byteLength >>> 2);
    const nw = rowBytes >>> 2;
    const rw = byteStride >>> 2;
    if (nw === 3) {
      for (let s = 0, d = 0; s < su.length; s += 3, d += rw) {
        tu[d] = su[s];
        tu[d + 1] = su[s + 1];
        tu[d + 2] = su[s + 2];
      }
      return;
    }
    if (nw === 2) {
      for (let s = 0, d = 0; s < su.length; s += 2, d += rw) {
        tu[d] = su[s];
        tu[d + 1] = su[s + 1];
      }
      return;
    }
    if (nw === 4) {
      for (let s = 0, d = 0; s < su.length; s += 4, d += rw) {
        tu[d] = su[s];
        tu[d + 1] = su[s + 1];
        tu[d + 2] = su[s + 2];
        tu[d + 3] = su[s + 3];
      }
      return;
    }
    for (let s = 0, d = 0; s < su.length; s += nw, d += rw) {
      for (let k = 0; k < nw; k++) tu[d + k] = su[s + k];
    }
    return;
  }
  for (let s = 0, d = 0; s < len; s += rowBytes, d += byteStride) {
    for (let k = 0; k < rowBytes; k++) target[d + k] = src[s + k];
  }
}`;

function replaceOnce(source, target, replacement, label) {
  const index = source.indexOf(target);
  if (index < 0) return null;
  if (source.indexOf(target, index + target.length) >= 0) {
    throw new Error(`ForgeAX 0.5.1 ${label} matched multiple times; review adapter.`);
  }
  return source.slice(0, index) + replacement + source.slice(index + target.length);
}

export function patchShaderModuleStrongRetention(source) {
  let next = source;
  const steps = [
    ['makeShaderDeviceAdapter decl', weakCacheDeclTarget, weakCacheDeclRepl],
    ['makeShaderDeviceAdapter remember', rememberTarget, rememberRepl],
    ['makeShaderDeviceAdapter sourceMismatch', sourceMismatchTarget, sourceMismatchRepl],
    ['makeShaderDeviceAdapter validatedHandoff', validatedHandoffTarget, validatedHandoffRepl],
    ['makeShaderDeviceAdapter invalidateModule', invalidateTarget, invalidateRepl],
    ['makeShaderDeviceAdapter dispose', disposeTarget, disposeRepl],
  ];
  for (const [label, target, replacement] of steps) {
    const updated = replaceOnce(next, target, replacement, label);
    if (updated === null) return null;
    next = updated;
  }
  return next;
}

export function patchTaaTemplatePrewarm(source) {
  return replaceOnce(source, taaPrewarmTarget, taaPrewarmRepl, 'TAA template prewarm');
}

export function patchDirectDrawLeaseCache(source) {
  const step1 = replaceOnce(source, disposeRealmTarget, disposeRealmRepl, 'engine-worker-runtime disposeRealm');
  if (step1 === null) return null;
  return replaceOnce(step1, drawFrameAttachTarget, drawFrameAttachRepl, 'engine-worker-runtime drawFrame attach');
}

export function patchCopyRangeBytesZeroAlloc(source) {
  return replaceOnce(source, copyRangeBytesTarget, copyRangeBytesRepl, 'engine-assets-runtime copyRangeBytes');
}

// Registry publication replaces the manifest row and program bindings when a
// shader is reloaded. Cache only the successful union, by both object identities.
// Weak keys let unloaded manifests and device-specific publications be collected.
export function patchSharedBindingUnion(source) {
  const header = 'function sharedMaterialBindingDeclarations(registry, materialShaderId) {';
  const cache = 'var bindingUnionsByFamily = new WeakMap();';
  let next = replaceOnce(source, header, cache + '\n' + header, 'shared binding declarations');
  if (next === null) return null;
  const start = '  const bindings2 = new Set(primary);\n  for (const variant of family.variants)';
  next = replaceOnce(next, start, `  let byPrimary = bindingUnionsByFamily.get(family);
  const previous = byPrimary?.get(primary);
  if (previous !== void 0) return previous;
` + start, 'shared binding union lookup');
  if (next === null) return null;
  return replaceOnce(next, '  return [...bindings2].sort((a, b) => a - b);\n}\nfunction projectSurfaceMaterialBindings',
    `  const merged = [...bindings2].sort((a, b) => a - b);
  if (byPrimary === void 0) {
    byPrimary = new WeakMap();
    bindingUnionsByFamily.set(family, byPrimary);
  }
  byPrimary.set(primary, merged);
  return merged;
}
function projectSurfaceMaterialBindings`, 'shared binding union result');
}

export function render051StabilityPlugin() {
  return {
    name: 'afterlife-render-051-stability',
    enforce: 'pre',
    transform(source, id) {
      const path = id.split('?')[0].replaceAll('\\', '/');
      const isEngineRender = path.includes('/@forgeax/engine-render/dist/');
      const isEngineApp = path.includes('/@forgeax/engine-app/dist/');
      const isAssetsRuntime = path.includes('/@forgeax/engine-assets-runtime/dist/');
      if (
        path.endsWith('/@forgeax/engine-physics-rapier3d/dist/index.mjs') &&
        source.includes('function runPublishSensorOverlaps(') &&
        !source.includes('let hasSensors = false;') &&
        !source.includes('var emptySensorEntries =')
      ) {
        return {code: patchEmptySensorQueries(source), map: null};
      }
      if (
        path.endsWith('/@forgeax/engine-types/dist/index.mjs') &&
        source.includes('function fnv1a32(values) {\n  let hash = 2166136261;\n  for (const value of values) hash = Math.imul(hash ^ value, 16777619);\n  return hash >>> 0;\n}')
      ) {
        return {
          code: source.replace(
            'function fnv1a32(values) {\n  let hash = 2166136261;\n  for (const value of values) hash = Math.imul(hash ^ value, 16777619);\n  return hash >>> 0;\n}',
            'function fnv1a32(values) {\n  let hash = 2166136261;\n  if (ArrayBuffer.isView(values) || Array.isArray(values)) {\n    const len = values.length;\n    for (let i = 0; i < len; i++) hash = Math.imul(hash ^ values[i], 16777619);\n  } else {\n    for (const value of values) hash = Math.imul(hash ^ value, 16777619);\n  }\n  return hash >>> 0;\n}',
          ),
          map: null,
        };
      }
      if (!isEngineRender && !isEngineApp && !isAssetsRuntime) return null;

      let code = source;
      let changed = false;
      if (isEngineRender && code.includes('fn integrateLongColor(')) {
        // A moving object activates neighbouring 16-pixel tiles. A stationary pixel
        // still owns its background colour for every tap that misses the object.
        for (const receiver of ['background', 'uncoveredColor']) {
          const original = `let ${receiver} = select(vec3<f32>(0.0), movingFallback, centerMoving);`;
          const corrected = `let ${receiver} = select(centerColor.rgb, movingFallback, centerMoving);`;
          if (code.includes(corrected)) continue;
          const patched = replaceOnce(code, original, corrected, 'motion blur background');
          if (patched === null) this.error('Review the ForgeaX motion blur coverage integrator.');
          code = patched;
          changed = true;
        }
      }

      if (isEngineRender && code.includes('function buildMatchedMaterialHandlesByRenderable(') && !code.includes('var nativeMemberships =')) {
        code = patchFramePreparation(code);
        code = patchSmaaNightclubQuality(code);
        code = patchPlanarCaptureVisibility(code);
        code = patchClusterBinZeroClosure(code);
        if (code.includes('var ReflectionLayout = class {') && !code.includes('fast = /* @__PURE__ */ new WeakMap();')) {
          code = patchReflectionBindFastCache(code);
        }
        code = patchBatchIndex(patchDispatchMembership(code));
        if (code.includes('const changedDependencies = frameGraphChangedDependencies(installedTopologyKey, key2);')) {
          code = patchCompileDiagnostics(code);
        }
        if (code.includes('sceneDataAdmission: sceneData.sceneDataAdmission?.identity,')) {
          code = patchAdmissionKeys(code);
        }
        if (code.includes('function registerScenePass(graph, request) {\n  const fixed2 = Object.freeze(request);')) {
          code = patchMainPhaseKeys(code);
        }
        changed = true;
      }

      if (
        isEngineRender &&
        (code.includes('async function prepareStandardSceneSources(') ||
          code.includes('async function prewarmStandardScenePrograms(')) &&
        !code.includes('function patchRectAreaLtcWgsl(')
      ) {
        code = patchDeferredRectAreaEarlyOut(code);
        changed = true;
      }

      if (isEngineRender && code.includes('var ReflectionProbeRecordOwner = class {') && !code.includes('const pdrFormatJoinCache = new WeakMap();')) {
        code = patchRendererZeroChurn(code);
        changed = true;
      }

      if (
        isEngineRender &&
        code.includes('function sharedMaterialBindingDeclarations(') &&
        !code.includes('isRuntimeMaterialVariantFamily(') &&
        !code.includes('var bindingUnionsByFamily = new WeakMap();')
      ) {
        const patched = patchSharedBindingUnion(code);
        if (patched === null) this.error('Review the ForgeaX shared binding union adapter.');
        code = patched;
        changed = true;
      }

      if (isEngineRender && code.includes('function makeShaderDeviceAdapter(')) {
        const patched = patchShaderModuleStrongRetention(code);
        if (patched === null) {
          if (!code.includes(weakCacheDeclRepl)) {
            this.error('ForgeAX makeShaderDeviceAdapter changed. Review the 0.5.1 stability adapter.');
          }
        } else {
          code = patched;
          changed = true;
        }
      }

      if (isEngineRender && code.includes('prewarmTemporal(entries.taaResolve, "forgeax.taa-resolve")')) {
        const patched = patchTaaTemplatePrewarm(code);
        if (patched === null) {
          if (
            !code.includes(taaPrewarmRepl) &&
            !code.includes('if (entries.taaResolve !== void 0) {\n      await prewarmTemporal(entries.taaResolve, "forgeax.taa-resolve");')
          ) {
            this.error('ForgeAX prewarmTemporal(taaResolve) changed. Review the 0.5.1 stability adapter.');
          }
        } else {
          code = patched;
          changed = true;
        }
      }

      if (isEngineApp && code.includes('function drawFrame(activeRealm, activeRenderer,')) {
        const patched = patchDirectDrawLeaseCache(code);
        if (patched === null) {
          if (
            !code.includes('let cachedDirectDrawLease = void 0;') &&
            !code.includes('const source = activeRealm.sourceLease;')
          ) {
            this.error('ForgeAX engine-worker-runtime drawFrame changed. Review the 0.5.1 stability adapter.');
          }
        } else {
          code = patched;
          changed = true;
        }
      }

      if (isAssetsRuntime && code.includes('function copyRangeBytes(')) {
        const patched = patchCopyRangeBytesZeroAlloc(code);
        if (patched === null) {
          if (
            !code.includes('const su = new Uint32Array(src.buffer') &&
            !code.includes('copyAssetRows(write.bytes, rowBytes, target,')
          ) {
            this.error('ForgeAX engine-assets-runtime copyRangeBytes changed. Review the 0.5.1 stability adapter.');
          }
        } else {
          code = patched;
          changed = true;
        }
      }

      return changed ? { code, map: null } : null;
    },
  };
}
