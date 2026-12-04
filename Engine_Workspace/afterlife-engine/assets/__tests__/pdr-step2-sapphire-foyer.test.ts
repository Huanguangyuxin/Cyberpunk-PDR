import {AssetRegistry} from '@forgeax/engine/assets-runtime';
import {createBoxGeometry, packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {ok, type AssetHandle, type MeshAsset} from '@forgeax/engine/types';
import {expect, it} from 'vitest';
import {World} from '@forgeax/engine/ecs';
import {MeshFilter, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name} from '@forgeax/engine/scene';
import {
  installStep2SapphireFoyer,
  isRetiredSapphireFoyerVisual,
  SAPPHIRE_FOYER_RETIRED_COLLIDERS,
  SAPPHIRE_FOYER_SOLID_COLLIDERS,
} from '../pdr-step2-sapphire-foyer';

function makeIndexedMesh(triangles: Array<[[number, number, number], [number, number, number], [number, number, number]]>): MeshAsset {
  const base = createBoxGeometry(1, 1, 1).unwrap();
  const positions: number[] = [];
  const normals: number[] = [];
  const uvs: number[] = [];
  const indices: number[] = [];
  let idx = 0;
  for (const tri of triangles) {
    for (const v of tri) {
      positions.push(v[0], v[1], v[2]);
      normals.push(0, 1, 0);
      uvs.push(0, 0);
      indices.push(idx++);
    }
  }
  const attributes = {
    position: new Float32Array(positions),
    normal: new Float32Array(normals),
    uv0: new Float32Array(uvs),
  };
  const packed = packInterleavedVertexAttributes(attributes, idx).unwrap();
  return {
    ...base,
    attributes,
    vertices: packed.vertices,
    indices: new Uint32Array(indices),
    submeshes: [{...base.submeshes[0], indexOffset: 0, indexCount: indices.length, vertexCount: idx, materialSlot: 0}],
  };
}

it('retires bridge pillars and legacy casino, clips front ARCH_COLUMNS with collision update, and restores on dispose', async () => {
  const world = new World();
  const registry = new AssetRegistry();
  world.bindAssets(registry).unwrap();

  // ARCH_COLUMNS has one front bridge column at z = -20.0 (should drop) and one stage column at z = -32.5 (must keep)
  const colMeshHandle: AssetHandle<'mesh'> = registry.create(makeIndexedMesh([
    [[-10.5, 0, -20.0], [-10.5, 3, -20.0], [-10.2, 3, -19.8]],
    [[-10.5, 0, -32.5], [-10.5, 3, -32.5], [-10.2, 3, -32.3]],
  ])).unwrap();
  const colsEntity = world.spawn(
    {component: Name, data: {value: 'ARCH_COLUMNS'}},
    {component: MeshFilter, data: {assetHandle: colMeshHandle}},
  ).unwrap();
  const pylonEntity = world.spawn(
    {component: Name, data: {value: 'ARCH_PYLONS'}},
  ).unwrap();
  const doorLeafEntity = world.spawn(
    {component: Name, data: {value: 'PDR/INNER_DOOR_W'}},
  ).unwrap();
  const hallCollisionSources = new Map<number, any>([[colsEntity, colMeshHandle]]);

  const adapter = {
    parseGuid: (g: string) => g,
    read: (h: any) => registry.read(h),
    create: (d: any) => registry.create(d),
    load: async () => ok(999 as any),
    release: (h: any) => (h === 999 ? ok(undefined) : registry.release(h)),
    instantiate: (_scene: any, w: World) => {
      const root = w.spawn({component: Name, data: {value: 'SF_ROOT'}}).unwrap();
      for (const name of SAPPHIRE_FOYER_SOLID_COLLIDERS) {
        w.spawn({component: Name, data: {value: name}}, {component: MeshFilter, data: {assetHandle: colMeshHandle}}).unwrap();
      }
      return ok(root);
    },
  } as any;

  const mod = await installStep2SapphireFoyer(world, adapter, 'test-guid', hallCollisionSources);

  // Pylon retired, openable inner door leaf untouched
  expect(world.get(pylonEntity, Visibility).unwrap().state).toBe(VisibilityStateValue.hidden);
  expect(world.hasComponent(doorLeafEntity, Visibility)).toBe(false);
  expect(isRetiredSapphireFoyerVisual('PDR/INNER_DOOR_FRAME')).toBe(true);
  expect(isRetiredSapphireFoyerVisual('PDR/INNER_DOOR_W')).toBe(false);
  expect(isRetiredSapphireFoyerVisual('PDR/P2R_CLUB_ROULETTE_A_CARCASS')).toBe(true);
  expect(SAPPHIRE_FOYER_RETIRED_COLLIDERS).toContain('ARCH_PYLONS');
  expect(SAPPHIRE_FOYER_RETIRED_COLLIDERS).toContain('Bridge portal pier');

  // ARCH_COLUMNS clipped from 2 tris to 1 tri AND hallCollisionSources updated to clipped handle
  const newHandle = world.get(colsEntity, MeshFilter).unwrap().assetHandle;
  expect(newHandle).not.toBe(colMeshHandle);
  expect(hallCollisionSources.get(colsEntity)).toBe(newHandle);
  expect(registry.read(newHandle).unwrap().indices?.length).toBe(3);

  // Architectural lights are deferred until mountLights() (after 32-light fixed budget check)
  expect(mod.read().lights).toHaveLength(0);
  mod.mountLights();
  expect(mod.read().lights).toHaveLength(6);

  // Dispose restores original handle & visibility
  mod.dispose();
  expect(world.get(colsEntity, MeshFilter).unwrap().assetHandle).toBe(colMeshHandle);
  expect(hallCollisionSources.get(colsEntity)).toBe(colMeshHandle);
  expect(world.get(pylonEntity, Visibility).unwrap().state).toBe(VisibilityStateValue.inherited);
});
