import {closeSync, openSync, readSync} from 'node:fs';
import {expect, it} from 'vitest';
import project from '../../forge.json';
import specification from '../pdr-wall-specification.json';

type MeshHeader = {
  nodes?: {name?: string; mesh?: number}[];
  meshes: {primitives: {material?: number}[]}[];
  materials: {name: string}[];
};

function readHeader(path: string): MeshHeader {
  const file = openSync(new URL('../../' + path, import.meta.url), 'r');
  try {
    const header = Buffer.alloc(20);
    expect(readSync(file, header, 0, header.length, 0)).toBe(header.length);
    expect(header.toString('ascii', 0, 4)).toBe('glTF');
    const json = Buffer.alloc(header.readUInt32LE(12));
    expect(readSync(file, json, 0, json.length, 20)).toBe(json.length);
    return JSON.parse(json.toString('utf8'));
  } finally {
    closeSync(file);
  }
}

it('binds architectural finishes only to material slots present on the shipping geometry', () => {
  const owners: Record<string, Record<string, string>> = specification.owners;
  const pending = new Set(Object.keys(owners));
  for (const root of project.assetRoots.filter(path => path.endsWith('.glb.meta.json'))) {
    const asset = readHeader(root.slice(0, -'.meta.json'.length));
    for (const node of asset.nodes ?? []) {
      if (!node.name || !owners[node.name] || node.mesh === undefined) continue;
      const slots = asset.meshes[node.mesh].primitives.flatMap(primitive =>
        primitive.material === undefined ? [] : [asset.materials[primitive.material].name]);
      expect(slots.some(slot => Object.hasOwn(owners[node.name!], slot)), node.name).toBe(true);
      pending.delete(node.name);
    }
  }
  expect([...pending]).toEqual([]);
});
