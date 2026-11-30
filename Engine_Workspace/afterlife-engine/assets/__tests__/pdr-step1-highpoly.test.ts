import {AssetRegistry} from '@forgeax/engine/assets-runtime';
import {createBoxGeometry} from '@forgeax/engine/geometry';
import {expect, it} from 'vitest';
import {World} from '@forgeax/engine/ecs';
import {Materials, MeshFilter, MeshRenderer, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import {ok} from '@forgeax/engine/types';
import {detachRetiredHallRenderers, installStep1HighPoly} from '../pdr-step1-highpoly';

it('replaces the 5 low-poly P0 stage/bar nodes at their exact live transforms and restores them on dispose', async () => {
  const world = new World();
  const registry = new AssetRegistry();
  world.bindAssets(registry).unwrap();

  const specs: Array<[string, [number, number, number], [number, number, number, number]]> = [
    ['STAGE_MONITOR_1', [-2.5, 0.45, -39.35], [0, -1, 0, 0]],
    ['STAGE_MONITOR_2', [2.5, 0.45, -39.35], [0, -1, 0, 0]],
    ['LA_E', [6.9, 6.05, -37.8], [0, -0.08715575, 0, 0.9961947]],
    ['LA_W', [-6.9, 6.05, -37.8], [0, 0.08715575, 0, 0.9961947]],
    ['BAR_POS_AND_MATS', [0, 0.007, 0], [0, 0, 0, 1]],
  ];
  const legacyEntities = specs.map(([name, pos, quat]) =>
    world.spawn(
      {component: Name, data: {value: name}},
      {component: Transform, data: {pos, quat, scale: [1, 1, 1]}},
    ).unwrap(),
  );

  const meshHandles = [0, 1, 2].map(() => registry.create(createBoxGeometry(0.1, 0.1, 0.1).unwrap()).unwrap());
  const matHandle = registry.create(Materials.standard({baseColor: [0.2, 0.2, 0.2, 1]})).unwrap();
  const byGuid = new Map<string, (typeof meshHandles)[number]>([
    ['g-mon', meshHandles[0]],
    ['g-la', meshHandles[1]],
    ['g-pos', meshHandles[2]],
  ]);
  const released: unknown[] = [];
  const adapter = {
    parseGuid: (g: string) => g,
    load: async (g: string) => ok(byGuid.get(g)!),
    read: (handle: (typeof meshHandles)[number]) => ok({...registry.read(handle).unwrap(), materialSlots: [{defaultMaterial: matHandle}]}),
    release: (h: unknown) => { released.push(h); return ok(undefined); },
  } as unknown as Parameters<typeof installStep1HighPoly>[1];

  const handle = await installStep1HighPoly(world, adapter, ['g-mon', 'g-la', 'g-pos']);
  const summary = handle.read();
  expect(summary.replaced).toHaveLength(5);

  for (const entity of legacyEntities) {
    expect(world.get(entity, Visibility).unwrap().state).toBe(VisibilityStateValue.hidden);
  }
  const spawned = Array.from(world.query({read: [Name, Transform, MeshFilter, MeshRenderer]}).unwrap(), r => ({
    name: r.get(Name).value,
    pos: Array.from(r.get(Transform).pos),
  }));
  expect(spawned).toHaveLength(5);
  expect(spawned.find(s => s.name === 'PDR/HP/LA_E')?.pos[1]).toBeCloseTo(6.05, 4);
  expect(spawned.find(s => s.name === 'PDR/HP/BAR_POS_AND_MATS')?.pos[1]).toBeCloseTo(0.007, 4);

  handle.dispose();
  expect(handle.read().replaced).toEqual([]);
  for (const entity of legacyEntities) {
    expect(world.get(entity, Visibility).unwrap().state).toBe(VisibilityStateValue.inherited);
  }
  expect(released).toHaveLength(3);
});

it('removes only superseded drawings, including duplicate legacy names, and preserves collider meshes and renderer bindings', () => {
  const world = new World();
  const registry = new AssetRegistry();
  world.bindAssets(registry).unwrap();
  const mesh = registry.create(createBoxGeometry(1, 1, 1).unwrap()).unwrap();
  const material = registry.create(Materials.standard({baseColor: [1, 0, 0, 1]})).unwrap();
  const names = ['LA_E','LA_E','OLD_STAIR','PDR/HP/LA_E','STAGE_MOVING_HEAD_5'];
  const entities = names.map(value => world.spawn(
    {component: Name, data: {value}},
    {component: MeshFilter, data: {assetHandle: mesh}},
    {component: MeshRenderer, data: {materials: [material], lightingChannels: 3}},
  ).unwrap());
  const retired = detachRetiredHallRenderers(world, new Set(['LA_E']), n => n === 'OLD_STAIR');
  expect(retired.read()).toEqual({removed: names.slice(0, 3), stillRenderable: []});
  for (const [i, entity] of entities.entries()) {
    expect(world.hasComponent(entity, MeshRenderer)).toBe(i >= 3);
    expect(world.get(entity, MeshFilter).unwrap().assetHandle).toBe(mesh);
  }
  retired.dispose();
  for (const entity of entities) {
    expect(world.get(entity, MeshRenderer).unwrap().lightingChannels).toBe(3);
    expect(Array.from(world.get(entity, MeshRenderer).unwrap().materials)).toEqual([material]);
  }
});
