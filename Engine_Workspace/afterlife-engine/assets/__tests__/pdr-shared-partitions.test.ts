import {AssetRegistry} from '@forgeax/engine/assets-runtime';
import {World} from '@forgeax/engine/ecs';
import {createBoxGeometry} from '@forgeax/engine/geometry';
import {Layer, Materials, MeshFilter, MeshRenderer} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import {expect, it} from 'vitest';
import {installDisplayHierarchy} from '../pdr-display-hierarchy';

it('keeps one partition including end caps and preserves different winding, frames and authored sort layers', () => {
  const world = new World(), assets = new AssetRegistry();
  world.bindAssets(assets).unwrap();
  const material = assets.create(Materials.standard({baseColor: [.2, .2, .2, 1]})).unwrap();
  const box = createBoxGeometry(3.51, 3.4, .12).unwrap();
  const original = {...box, materialSlots: [{slotName: 'WB015_M_WALL_NAVY', defaultMaterial: material}]};
  const first = assets.create(original).unwrap();
  const indices = Uint32Array.from(original.indices!);
  [indices[0], indices[1]] = [indices[1], indices[0]];
  // The next triangle shares its winding despite a different start vertex.
  [indices[3], indices[4], indices[5]] = [indices[4], indices[5], indices[3]];
  const second = assets.create({...original, indices}).unwrap();
  function spawn(name: string, handle: typeof first, x = 0) {
    return world.spawn(
      {component: Name, data: {value: name}},
      {component: Transform, data: {pos: [x, 5, -33.4]}},
      {component: MeshFilter, data: {assetHandle: handle}},
      {component: MeshRenderer, data: {materials: [material]}},
      {component: Layer, data: {value: 7}},
    ).unwrap();
  }
  const e2 = spawn('VIP_E2_SHELL', second);
  spawn('VIP_E1_SHELL', first);
  const w2 = spawn('VIP_W2_SHELL', first, .015);
  spawn('VIP_W1_SHELL', first);
  const glass = spawn('DRINK_EXAMPLE_GLASS', first);
  const liquid = spawn('DRINK_EXAMPLE_LIQUID', first);
  const water = spawn('Y-layer flowing water', first);
  const cover = spawn('Y-layer clear glazing', first);
  const installed = installDisplayHierarchy(world, assets);
  expect(world.get(water, Layer).unwrap().value).toBe(10);
  expect(world.get(cover, Layer).unwrap().value).toBe(20);
  expect(installed.read().sharedPartitionTrianglesRemoved).toEqual({VIP_E2_SHELL: 10});
  expect(assets.read(world.get(e2, MeshFilter).unwrap().assetHandle).unwrap().indices).toEqual(indices.slice(0, 3));
  expect(world.get(w2, MeshFilter).unwrap().assetHandle).toBe(first);
  expect(world.get(e2, Layer).unwrap().value).toBe(7);
  expect(world.get(glass, Layer).unwrap().value).toBe(20);
  expect(world.get(liquid, Layer).unwrap().value).toBe(10);
  expect(installed.read().transparentLayers.overlays).toBe(0);
  installed.dispose();
  expect(world.get(e2, MeshFilter).unwrap().assetHandle).toBe(second);
  expect(world.get(glass, Layer).unwrap().value).toBe(7);

  const otherFinish = assets.create(Materials.standard({baseColor: [.5, .4, .2, 1]})).unwrap();
  world.set(e2, MeshRenderer, {materials: [otherFinish]}).unwrap();
  const refinished = installDisplayHierarchy(world, assets);
  expect(refinished.read().sharedPartitionTrianglesRemoved).toEqual({});
  refinished.dispose();
});
