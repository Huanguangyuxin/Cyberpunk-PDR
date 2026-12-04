import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {MeshFilter, MeshRenderer, SpotLight} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import type {AssetHandle} from '@forgeax/engine/types';

export async function installHallCeilingLighting(world: World, assets: AssetRegistry) {
  const lights: EntityHandle[] = [];
  const bindings: {entity: EntityHandle; materials: AssetHandle<'material'>[]}[] = [];
  const copies = new Map<string, AssetHandle<'material'>>();
  const nominal = new Map<AssetHandle<'material'>, number>();
  const restore = () => {
    for (const light of lights) world.despawn(light).unwrap();
    for (const {entity, materials} of bindings) world.set(entity, MeshRenderer, {materials}).unwrap();
    for (const material of copies.values()) assets.release(material).unwrap();
  };
  const spot = (name: string, position: number[], intensity: number, inner: number, outer: number, color: [number, number, number] = [.46, .74, 1], range = 12.8) => {
    lights.push(world.spawn(
      {component: Name, data: {value: name}},
      {component: Transform, data: {pos: position}},
      {component: SpotLight, data: {direction: [0,-1,0], color, intensity,
        innerConeDeg: inner, outerConeDeg: outer, range, castShadow: false}},
    ).unwrap());
  };
  try {
    const rows = Array.from(world.query({read:[Name,Transform,MeshFilter,MeshRenderer]}).unwrap(), r => ({
      entity:r.entity, name:r.get(Name).value, pos:Array.from(r.get(Transform).pos),
      mesh:r.get(MeshFilter).assetHandle, materials:Array.from(r.get(MeshRenderer).materials),
    }));
    for (const row of rows) {
      const recessed = /^CEIL_L_0[1-6]$/.test(row.name);
      if (!recessed && row.name !== 'ARCH_ROOF_SLAB' && row.name !== 'SF_CASINO_CHANDELIERS') continue;
      const slots = assets.read(row.mesh).unwrap().materialSlots;
      const materials = slots.map((_, index) => (row.materials[index] ?? 0) as AssetHandle<'material'>);
      let changed = false;
      for (const [index, {slotName}] of slots.entries()) {
        let intensity: number;
        if (recessed && slotName === 'WB015_M_OPAL_WHITE') intensity = 5.2;
        else if (row.name === 'SF_CASINO_CHANDELIERS' && slotName === 'SF_Crystal_Chandelier_Rod') intensity = 4.6;
        else if (row.name === 'ARCH_ROOF_SLAB' && slotName === 'Sapphire stage amber silk opal') intensity = 3.7;
        else if (row.name === 'ARCH_ROOF_SLAB' && slotName === 'Stage honey prismatic glass') intensity = 3.0;
        else continue;
        const ref = materials[index] || slots[index].defaultMaterial;
        if (!ref) throw new Error('Missing ceiling fixture material: ' + slotName);
        const key = slotName + ':' + ref;
        let handle = copies.get(key);
        if (handle === undefined) {
          const imported = typeof ref === 'string';
          const original = imported ? (await assets.load(assets.parseGuid(ref), 'material')).unwrap() : ref as AssetHandle<'material'>;
          try {
            handle = assets.copy(original).unwrap();
          } finally {
            if (imported) assets.release(original).unwrap();
          }
          copies.set(key, handle);
          nominal.set(handle, intensity);
          const source = assets.read(handle).unwrap();
          const color = recessed ? [1,.75,.48] : row.name === 'ARCH_ROOF_SLAB' ? [1,.49,.18] : [1,.74,.44];
          assets.update(handle,{values:{...source.values, emissive:color, emissiveIntensity:intensity}}).unwrap();
        }
        materials[index] = handle;
        changed = true;
      }
      if (changed) {
        bindings.push({entity:row.entity, materials:row.materials});
        world.set(row.entity, MeshRenderer, {materials}).unwrap();
      }
      if (recessed) {
        // Measured from the raised fixture origin. The lens is at -0.520 m, the lip at -0.543 m.
        spot('PDR/HALL_DOWNLIGHT/'+row.name,[row.pos[0],row.pos[1]-.552,row.pos[2]],240,30,58,[.46,.74,1],12.8);
      }
    }
    // Each five-strip stage bank is wired as one broad pool, clear of the louvres.
    for (const side of [-1,1]) spot('PDR/STAGE_OPAL_BANK/'+(side<0?'W':'E'),[side*3.52,7.29,-39.20],210,22,44,[1,.34,.22],10.5);
  } catch (error) {restore(); throw error;}
  const setEmission = (enabled: boolean) => {
    for (const [handle, intensity] of nominal) {
      const {values} = assets.read(handle).unwrap();
      assets.update(handle, {values:{...values, emissiveIntensity:enabled ? intensity : 0}}).unwrap();
    }
  };
  return {dispose:restore,setEmission,read:()=>({materials: Array.from(copies,([key,handle])=>({key,intensity:assets.read(handle).unwrap().values?.emissiveIntensity})),
    sources: lights.map(entity=>({name:world.get(entity,Name).unwrap().value,position:Array.from(world.get(entity,Transform).unwrap().pos),
      intensity:world.get(entity,SpotLight).unwrap().intensity,shadow:world.get(entity,SpotLight).unwrap().castShadow}))})};
}
