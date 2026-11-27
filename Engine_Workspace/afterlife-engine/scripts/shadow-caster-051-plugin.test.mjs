import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { shadowCaster051Plugin } from './shadow-caster-051-plugin.mjs';

const chunk = new URL(
  '../node_modules/@forgeax/engine/node_modules/@forgeax/engine-render/dist/chunk-LTDAUZDQ.mjs',
  import.meta.url,
);

test('ForgeaX 0.5.1 engine-render chunk patches residual ShadowCaster draw lookup cleanly', async () => {
  const source = await readFile(chunk, 'utf8');
  const plugin = shadowCaster051Plugin();
  const result = plugin.transform.call(
    { error(msg) { throw new Error(msg); } },
    source,
    chunk.pathname,
  );
  assert.ok(result && typeof result.code === 'string');
  assert.ok(result.code.includes('preparation ? "validated" : "immediate",'));
  assert.ok(!result.code.includes('preparation || entryShadowShaderId === SHADOW_CASTER_SHADER_ID ? "validated" : "immediate",'));
});

test('fails closed on unexpected engine-render changes and ignores other modules', () => {
  const plugin = shadowCaster051Plugin();
  assert.equal(
    plugin.transform.call({ error(msg) { throw new Error(msg); } }, 'function resolveShadowMaterialPipeline() {}', '/other/file.mjs'),
    null,
  );
  assert.throws(
    () => plugin.transform.call(
      { error(msg) { throw new Error(msg); } },
      'function resolveShadowMaterialPipeline() { return "changed"; }',
      '/@forgeax/engine-render/dist/chunk-other.mjs',
    ),
    /Review the 0\.5\.1 ShadowCaster adapter/,
  );
});
