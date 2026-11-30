import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { render051StabilityPlugin } from './render-051-stability-plugin.mjs';

const shaderChunk = new URL(
  '../node_modules/@forgeax/engine/node_modules/@forgeax/engine-render/dist/chunk-LTDAUZDQ.mjs',
  import.meta.url,
);
const rendererChunk = new URL(
  '../node_modules/@forgeax/engine/node_modules/@forgeax/engine-render/dist/construct-renderer.mjs',
  import.meta.url,
);
const workerRuntimeChunk = new URL(
  '../node_modules/@forgeax/engine/node_modules/@forgeax/engine-app/dist/engine-worker-runtime.mjs',
  import.meta.url,
);
const assetsRuntimeChunk = new URL(
  '../node_modules/@forgeax/engine/node_modules/@forgeax/engine-assets-runtime/dist/index.mjs',
  import.meta.url,
);

test('ForgeaX 0.5.1 makeShaderDeviceAdapter retains strong shader module refs until invalidate/dispose', async () => {
  const source = await readFile(shaderChunk, 'utf8');
  const plugin = render051StabilityPlugin();
  const result = plugin.transform.call(
    { error(msg) { throw new Error(msg); } },
    source,
    shaderChunk.pathname,
  );
  assert.ok(result && typeof result.code === 'string');
  assert.ok(result.code.includes('const strongCache = /* @__PURE__ */ new Map();'));
  assert.ok(result.code.includes('strongCache.set(key2, module);'));
  assert.ok(result.code.includes('strongCache.delete(label);'));
  assert.ok(result.code.includes('strongCache.clear();'));
});

test('ForgeaX 0.5.1 construct-renderer prewarms template-backed forgeax.taa-resolve', async () => {
  const source = await readFile(rendererChunk, 'utf8');
  const plugin = render051StabilityPlugin();
  const result = plugin.transform.call(
    { error(msg) { throw new Error(msg); } },
    source,
    rendererChunk.pathname,
  );
  assert.ok(result && typeof result.code === 'string');
  assert.ok(
    result.code.includes(
      'if (entries.taaResolve !== void 0)\n      await prewarmTemporal(entries.taaResolve, "forgeax.taa-resolve");',
    ),
  );
  assert.ok(
    !result.code.includes(
      'if (entries.taaResolve !== void 0 && !isShaderTemplateManifestRow(entries.taaResolve))',
    ),
  );
});

test('ForgeaX 0.5.1 engine-worker-runtime caches direct-draw RenderReadLease per (renderer, world)', async () => {
  const source = await readFile(workerRuntimeChunk, 'utf8');
  const plugin = render051StabilityPlugin();
  const result = plugin.transform.call(
    { error(msg) { throw new Error(msg); } },
    source,
    workerRuntimeChunk.pathname,
  );
  assert.ok(result && typeof result.code === 'string');
  assert.ok(result.code.includes('let cachedDirectDrawLease = void 0;'));
  assert.ok(result.code.includes('disposeCachedDirectDrawLease(target?.world);'));
  assert.ok(result.code.includes('cachedDirectDrawLease.renderer === activeRenderer'));
  assert.ok(result.code.includes('source: drawSource,'));
});

test('ForgeaX 0.5.1 engine-assets-runtime copyRangeBytes avoids per-vertex subarray allocations', async () => {
  const source = await readFile(assetsRuntimeChunk, 'utf8');
  const plugin = render051StabilityPlugin();
  const result = plugin.transform.call(
    { error(msg) { throw new Error(msg); } },
    source,
    assetsRuntimeChunk.pathname,
  );
  assert.ok(result && typeof result.code === 'string');
  assert.ok(result.code.includes('const su = new Uint32Array(src.buffer, src.byteOffset, len >>> 2);'));
  assert.ok(!result.code.includes('write.bytes.subarray(source, source + rowBytes)'));
});

test('fails closed on unexpected engine-render/app changes and ignores non-engine files', () => {
  const plugin = render051StabilityPlugin();
  assert.equal(
    plugin.transform.call(
      { error(msg) { throw new Error(msg); } },
      'function makeShaderDeviceAdapter() {}',
      '/other/file.mjs',
    ),
    null,
  );
  assert.throws(
    () =>
      plugin.transform.call(
        { error(msg) { throw new Error(msg); } },
        'function makeShaderDeviceAdapter() { return {}; }',
        '/@forgeax/engine-render/dist/chunk-other.mjs',
      ),
    /Review the 0\.5\.1 stability adapter/,
  );
  assert.throws(
    () =>
      plugin.transform.call(
        { error(msg) { throw new Error(msg); } },
        'await prewarmTemporal(entries.taaResolve, "forgeax.taa-resolve");',
        '/@forgeax/engine-render/dist/construct-renderer.mjs',
      ),
    /Review the 0\.5\.1 stability adapter/,
  );
  assert.throws(
    () =>
      plugin.transform.call(
        { error(msg) { throw new Error(msg); } },
        'function drawFrame(activeRealm, activeRenderer, msg) { return null; }',
        '/@forgeax/engine-app/dist/engine-worker-runtime.mjs',
      ),
    /Review the 0\.5\.1 stability adapter/,
  );
});

test('shared bindings preserve the native union and invalidate on either publication change', async () => {
  const {patchSharedBindingUnion} = await import('./render-051-stability-plugin.mjs');
  const source = await readFile(shaderChunk,'utf8');
  const patched = patchSharedBindingUnion(source);
  const block = patched.slice(patched.indexOf('var bindingUnionsByFamily'),patched.indexOf('function projectSurfaceMaterialBindings'));
  const read = new Function('isShaderTemplateManifestRow','isCanonicalStandardPbrMaterialShader','materialUsesSurfaceSceneInputs',
    block + '\nreturn sharedMaterialBindingDeclarations;')(()=>false,()=>false,()=>false);
  const entry = binding=>({variants:[{entryPoints:[{bindings:[{group:1,binding}]}]}]});
  let primary=[1,7], family=entry(3);
  const registry={materialShaderManifestEntry:()=>family,findMaterialArtifact:()=>({ok:true,value:{program:{materialBindings:primary}}})};
  const original=read(registry,'test');
  assert.deepEqual(original,[1,3,7]);
  assert.equal(original,read(registry,'test'));
  primary=[6];
  assert.deepEqual(read(registry,'test'),[3,6]);
  family=entry(4);
  assert.deepEqual(read(registry,'test'),[4,6]);
  family={variants:[{}]};
  assert.equal(read(registry,'test'),undefined);
});


test('uncovered stationary pixels retain their colour in both WebGPU motion blur gather paths', async () => {
  const source = await readFile(shaderChunk, 'utf8');
  const result = render051StabilityPlugin().transform.call(
    { error(message) { throw new Error(message); } }, source, shaderChunk.pathname,
  );
  for (const receiver of ['background', 'uncoveredColor']) {
    assert.ok(result.code.includes(`let ${receiver} = select(centerColor.rgb, movingFallback, centerMoving);`));
    assert.ok(!result.code.includes(`let ${receiver} = select(vec3<f32>(0.0), movingFallback, centerMoving);`));
  }
});
