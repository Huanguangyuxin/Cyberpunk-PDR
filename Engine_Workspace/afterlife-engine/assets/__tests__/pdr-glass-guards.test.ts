import {AssetRegistry} from '@forgeax/engine/assets-runtime';
import {World} from '@forgeax/engine/ecs';
import {createBoxGeometry} from '@forgeax/engine/geometry';
import {Materials, MeshFilter, MeshRenderer} from '@forgeax/engine/render';
import {Name} from '@forgeax/engine/scene';
import {ok} from '@forgeax/engine/types';
import {expect, it, vi} from 'vitest';
import {installGlassGuards} from '../pdr-glass-guards';

it('binds surviving gallery glass once despite missing stairs and bridges, then restores existing finishes', async () => {
  const world = new World();
  const registry = new AssetRegistry();
  world.bindAssets(registry).unwrap();
  const original = registry.create(Materials.standard({baseColor:[1,1,1,1],roughness:.5})).unwrap();
  const window = registry.create(Materials.standard({baseColor:[1,1,1,1],roughness:.1})).unwrap();
  const mesh = registry.create({...createBoxGeometry(1,1,1).unwrap(),
    materialSlots:[{slotName:'WB015_M_GLASS_GUARD', defaultMaterial:original}]}).unwrap();
  const other = registry.create(createBoxGeometry(1,1,1).unwrap()).unwrap();
  const entities = ['RAIL_GAL_E', 'RAIL_GAL_W', 'PDR/NEW_FOYER'].map((value,index) => world.spawn(
    {component:Name, data:{value}},
    {component:MeshFilter, data:{assetHandle:index < 2 ? mesh : other}},
    {component:MeshRenderer, data:{materials:[original],lightingChannels:3}},
  ).unwrap());
  vi.spyOn(registry, 'load').mockResolvedValue(ok(window));
  const reads = vi.spyOn(registry, 'read');
  const guards = await installGlassGuards(world, registry, '01a18cc0-f159-7553-a50c-527de6f6d645');
  const status = guards.read();
  expect(status).toMatchObject({ready:true, pending:[], uniqueMeshesRead:1, adopted:['RAIL_GAL_E','RAIL_GAL_W']});
  expect(reads.mock.calls.filter(([handle])=>handle === mesh)).toHaveLength(1);
  expect(reads.mock.calls.some(([handle])=>handle === other)).toBe(false);
  for (const entity of entities.slice(0,2)) expect(world.get(entity,MeshRenderer).unwrap().materials[0]).toBe(status.glassHandle);
  expect(world.get(entities[2],MeshRenderer).unwrap().materials[0]).toBe(original);
  guards.dispose();
  for (const entity of entities) {
    const renderer = world.get(entity,MeshRenderer).unwrap();
    expect(renderer.materials[0]).toBe(original);
    expect(renderer.lightingChannels).toBe(3);
  }
});
