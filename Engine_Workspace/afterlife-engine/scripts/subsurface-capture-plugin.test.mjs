import assert from 'node:assert/strict';
import {readdirSync, readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import test from 'node:test';
import {subsurfaceCapturePlugin} from './subsurface-capture-plugin.mjs';

const distDir = fileURLToPath(new URL('../node_modules/@forgeax/engine/node_modules/@forgeax/engine-render/dist/', import.meta.url));
const chunkName = readdirSync(distDir).find(name => name.startsWith('chunk-') && name.endsWith('.mjs') && readFileSync(distDir + name, 'utf8').includes('var SubsurfaceSelection = class {'));
assert.ok(chunkName, 'SubsurfaceSelection chunk not found in @forgeax/engine-render/dist');
const chunkPath = distDir + chunkName;
const source = readFileSync(chunkPath, 'utf8');
const plugin = subsurfaceCapturePlugin();
const apply = text => plugin.transform.call({error(message) { throw new Error(message); }}, text, chunkPath);
test('checked engine chunk retains all slots except hidden unbound defaults without a frame receipt', () => {
  const result = apply(source);
  if (result === null) {
    // ForgeaX 0.5.1+ tracks hidden unprepared rows natively via `unadmitted` and `authorVisible !== false`.
    assert.match(source, /unadmitted\s*=/);
    assert.match(source, /row\.authorVisible\s*!==\s*false/);
    return;
  }
  const patched = result.code;
  const start = patched.indexOf('  add(source, materials) {', patched.indexOf('var SubsurfaceSelection = class {'));
  const end = patched.indexOf('  addMember(resource, materials) {', start);
  const Selection = Function('return class {' + patched.slice(start, end) + 'addMember(slot) { this.accepted.push(slot); }}')();
  for (const authorVisible of [true, false, undefined]) {
    const records = [0, 0, 23].map(materialHandle => ({snapshot:{materialHandle}}));
    const receipts = new Map([[records[1], {}]]);
    const selection = new Selection();
    selection.accepted = [];
    selection.add({authorVisible, materials:records}, receipts);
    assert.deepEqual(selection.accepted, authorVisible === false ? records.slice(1) : records);
    selection.accepted = [];
    selection.add({authorVisible, materials:[], material:records[0]}, receipts);
    assert.equal(selection.accepted.length, authorVisible === false ? 0 : 1);
  }
});
test('fails closed on SDK changes and ignores other project modules', () => {
  assert.throws(() => apply(source.replace('unadmitted =', 'renamed =').replace('this.addMember(slots[index2], materials)', 'renamed()')));
  assert.equal(plugin.transform(source, '/project/src/other.mjs'), null);
});
