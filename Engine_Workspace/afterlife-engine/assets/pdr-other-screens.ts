import type {AssetHandle} from '@forgeax/engine/types';
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {MeshFilter, MeshRenderer} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import contactSpec from './pdr-furniture-clearance.json';
import {loadFixtureMeshes} from './pdr-fixtures-d051';

type OriginalBooth = {entity:EntityHandle; mesh:AssetHandle<'mesh'>; materials:AssetHandle<'material'>[]};

// Keep authored roots, drinks and physical navigation. Bind the Blender donor meshes
// before the scene's static trimesh colliders are registered.
//
// The ten dance-floor booths keep the refit table. Eight upper-gallery booths
// use their integrated tables. Entrance furniture is authored in the casino model.
export async function installOtherScreens(world:World, assets:AssetRegistry, hall:string, vip:string, stageTable:string) {
  const loaded = await loadFixtureMeshes(assets, [hall, vip, stageTable]);
  const tableDonor = loaded.rows[2];
  const saved: OriginalBooth[] = [];
  const glassware: {entity:EntityHandle; pos:number[]}[] = [];
  const tablePlacements: {name:string; pos:number[]; quat:number[]; scale:number[]}[] = [];
  const tables: EntityHandle[] = [];
  const adopted: string[] = [];
  const dispose = () => {
    for (const entity of tables) world.despawn(entity).unwrap();
    tables.length = 0;
    for (const {entity, mesh, materials} of saved) {
      world.set(entity, MeshFilter, {assetHandle:mesh}).unwrap();
      world.set(entity, MeshRenderer, {materials}).unwrap();
    }
    for (const {entity, pos} of glassware) world.set(entity, Transform, {pos}).unwrap();
    loaded.dispose();
  };
  try {
    for (const row of world.query({read:[Name,MeshFilter,MeshRenderer,Transform]}).unwrap()) {
      const name = row.get(Name).value;
      if (!/^BOOTH_(?:D[EW][1-5]|U[EW][1-4])$/.test(name)) continue;
      const isVip = name.startsWith('BOOTH_U');
      const donor = loaded.rows[isVip ? 1 : 0];
      saved.push({entity:row.entity, mesh:row.get(MeshFilter).assetHandle, materials:Array.from(row.get(MeshRenderer).materials)});
      world.set(row.entity, MeshFilter, {assetHandle:donor.handle}).unwrap();
      world.set(row.entity, MeshRenderer, {materials:donor.materials}).unwrap();
      adopted.push(name);
      if (!isVip) {
        const pose = row.get(Transform);
        // Defer the spawn: world.spawn inside a live query iteration bumps the
        // ECS structure epoch and throws QueryIterationInvalidatedError.
        tablePlacements.push({name:'SSB_TABLE_'+name.slice(6),
          pos:Array.from(pose.pos), quat:Array.from(pose.quat), scale:Array.from(pose.scale)});
      }
    }
    for (const place of tablePlacements) {
      tables.push(world.spawn(
        {component:Name, data:{value:place.name}},
        {component:Transform, data:{pos:place.pos, quat:place.quat, scale:place.scale}},
        {component:MeshFilter, data:{assetHandle:tableDonor.handle}},
        {component:MeshRenderer, data:{materials:tableDonor.materials}},
      ).unwrap());
    }
    for (const row of world.query({read:[Name,Transform]}).unwrap()) {
      if (!/^DRINK_BOOTH_(?:D[EW][1-5]|U[EW][1-4])_(?:COUPE|TUMBLER)$/.test(row.get(Name).value)) continue;
      const pos = Array.from(row.get(Transform).pos);
      glassware.push({entity:row.entity,pos});
      // Original glass contact plane at 554 mm; the new inset stone top is 690 mm.
      world.set(row.entity, Transform, {pos:[pos[0],pos[1]+.136,pos[2]]}).unwrap();
    }
    if (adopted.length!==18 || glassware.length!==36 || tables.length!==10) {
      throw new Error(`Incomplete D189 furniture installation: ${adopted.length} seats, ${tables.length} refit tables, ${glassware.length} glass placements`);
    }
  } catch (error) {
    dispose();
    throw error;
  }
  return {
    read: () => ({ready:true, expectedAssemblies:18, adopted, stageSideTables:tables.length,
      donorMeshes:loaded.rows.slice(0,2).map(r=>r.handle), stageTableMesh:tableDonor.handle,
      tableHeightM:.690, vipTableHeightM:.690+contactSpec.vipTableRise, glassware:glassware.length}),
    dispose,
  };
}
