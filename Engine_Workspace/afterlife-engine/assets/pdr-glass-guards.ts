import type {World, EntityHandle} from '@forgeax/engine/ecs';
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {AssetHandle} from '@forgeax/engine/types';
import {isVipShell} from './pdr-vip-roof';
import {Name} from '@forgeax/engine/scene';
import {Materials, MeshFilter, MeshRenderer} from '@forgeax/engine/render';

const legacyFill: Record<string, number> = {
  STAIR_E:4, STAIR_W:4, RAIL_GAL_E:2, RAIL_GAL_W:2, RAIL_DECK_SOUTH:2, RAIL_BRIDGE_NORTH:2,
};

// These are the glass-bearing objects in the WB015 hall. Newer rooms own their own finishes.
function ownsLegacyGlass(name: string) {
  return Object.hasOwn(legacyFill, name) || name === 'DECOR_ENTRANCE_DOORS' ||
    /^STAIR_[EW]_GLASS$/.test(name) || /^VIP_[EW][12]_DOOR_LEAF$/.test(name) || isVipShell(name);
}

export async function installGlassGuards(world: World, assets: AssetRegistry, observationWindowGuid: string) {
  // Distances are metres. Laminated rails have a light green interlayer.
  // Smoked door glass absorbs more light over the same optical path.
  function pane(roughness:number, thickness:number, absorption:[number,number,number], distance:number) {
    return assets.create(Materials.standard({
      baseColor:[1,1,1,1], metallic:0, specular:1, roughness, ior:1.52, transmission:1,
      thickness, attenuationColor:absorption, attenuationDistance:distance,
      renderState:{cullMode:'back'},
    })).unwrap();
  }
  // Slightly calmer laminated rail roughness (0.085 -> 0.13) prevents grazing
  // transparent-layer shimmer against TAA reprojection while keeping clear glass.
  const rail = pane(.13,.012,[.60,.82,.74],.020);
  const door = pane(.14,.010,[.45,.63,.60],.013);
  // The flat gallery panes have actual 10 mm bodies. Render one Fresnel interface
  // onto the real hall backdrop. Refraction here can expose the screen capture fallback.
  // ForgeaX 0.5.1 requires custom surfaceModule materials to load from the cooked pack asset.
  const observationWindow=(await assets.load(assets.parseGuid(observationWindowGuid),'material')).unwrap();
  // The polished 2 mm returns on the VIP shell become subpixel at corridor distances.
  // A satin oxide finish leaves a broad, readable highlight along the actual folded profile.
  const windowReturn = assets.create(Materials.standard({
    baseColor: [.14, .15, .16, 1], metallic: .64, roughness: .56, specular: .48,
  })).unwrap();
  const saved:{entity:EntityHandle;name:string;materials:AssetHandle<'material'>[]}[]=[];
  const slotNames = new Map<AssetHandle<'mesh'>, string[]>();
  const targets = [];
  for (const row of world.query({read:[Name,MeshFilter,MeshRenderer]}).unwrap()) {
    const name = row.get(Name).value;
    if (ownsLegacyGlass(name)) targets.push({
      entity: row.entity, name, mesh: row.get(MeshFilter).assetHandle,
      materials: Array.from(row.get(MeshRenderer).materials),
    });
  }
  for (const target of targets) {
    let names = slotNames.get(target.mesh);
    if (!names) {
      names = assets.read(target.mesh).unwrap().materialSlots.map(slot => slot.slotName.replace(/^WB015_/, ''));
      slotNames.set(target.mesh, names);
    }
    const materials = target.materials.slice();
    let changed = false;
    for (const [index, name] of names.entries()) {
      let replacement: AssetHandle<'material'>;
      if (name === 'M_STEEL_EDGE' && isVipShell(target.name)) replacement = windowReturn;
      else if (name === 'M_GLASS_DOOR') replacement = isVipShell(target.name) ? observationWindow : door;
      else if (name === 'M_GLASS_GUARD' || (name === 'M_LATTICE_STEEL' && legacyFill[target.name] === index)) replacement = rail;
      else continue;
      while (materials.length <= index) materials.push(0 as AssetHandle<'material'>);
      materials[index] = replacement;
      changed = true;
    }
    if (!changed) continue;
    saved.push(target);
    world.set(target.entity, MeshRenderer, {materials}).unwrap();
  }
  return {read:()=>({ready:true,pending:[],adopted:saved.map(row=>row.name),uniqueMeshesRead:slotNames.size,glassHandle:rail,values:assets.read(rail).unwrap()}),
    dispose:()=>{
      for(const row of saved) if(world.hasComponent(row.entity,MeshRenderer)) world.set(row.entity,MeshRenderer,{materials:row.materials}).unwrap();
      assets.release(windowReturn).unwrap();
      assets.release(rail).unwrap();
      assets.release(door).unwrap();
      assets.release(observationWindow).unwrap();
    }};
}
