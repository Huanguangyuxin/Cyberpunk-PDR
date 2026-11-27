import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';

test('every explicit ring material binding resolves after Blender reimport', async () => {
  const source = new URL('../assets/pdr-phase2-ring.ts', import.meta.url);
  const metadata = new URL('../assets/D189-Phase2-Ring.glb.meta.json', import.meta.url);
  const [code, catalog] = await Promise.all([readFile(source, 'utf8'), readFile(metadata, 'utf8')]);
  const materials = new Set(JSON.parse(catalog).subAssets
    .filter(entry => entry.sourceKey.startsWith('material:')).map(entry => entry.guid));
  const bindings = [...code.matchAll(/\bguid\s*:\s*['"]([0-9a-f-]{36})['"]/g)];
  assert.ok(bindings.length > 0, 'Ring fixture commissioning profiles should be covered');
  for (const [, guid] of bindings) assert.ok(materials.has(guid), 'Missing imported material ' + guid);
});
