import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {World} from '@forgeax/engine/ecs';
import {Materials, MeshFilter, MeshRenderer} from '@forgeax/engine/render';
import {Name} from '@forgeax/engine/scene';
import {RenderQueue, type AssetHandle} from '@forgeax/engine/types';
import {streetSolidInputs} from './pdr-street-finish-inputs';
import {nativeFloorGuid} from './pdr-native-floor-assets';

const glassSlot = 'Street | Glass';
const opticalSlots = [...Object.keys(streetSolidInputs), glassSlot];
const assetKey = (slot: string) => 'material/street/' + slot.split(' | ')[1].toLowerCase().replaceAll(' ', '-');

export const streetMaterialRefs = () => opticalSlots.map(slot => ({$asset: nativeFloorGuid(assetKey(slot))}));

export function streetFinishAssets() {
  const textures = {set: 0} as const;
  const sampler = '01a2067f-8d28-70c7-9157-9e309d0fbe6d'; // Original ring repeat sampler.
  const binding = (texture: string) => ({texture,sampler,coordinates:textures});
  const solids = Object.entries(streetSolidInputs).map(([slot,input]) => {
    const material = Materials.standard({
      surfaceModule: 'cyberpunk_pdr::street_solid_finish',
      parameters: [
        {name:'baseColor',type:'color',colorSpace:'linear'},
        {name:'roughness',type:'f32'}, {name:'metallic',type:'f32'},
        {name:'ior',type:'f32'}, {name:'specular',type:'f32'}, {name:'normalScale',type:'vec2'},
        {name:'baseColorTexture',type:'texture'}, {name:'metallicRoughnessTexture',type:'texture'},
        {name:'normalTexture',type:'texture'},
      ],
      values: {
        baseColor:input.color, roughness:input.roughness, metallic:input.metallic,
        ior:1.52,specular:1,normalScale:[input.normalScale,input.normalScale],
        baseColorTexture:binding(input.albedo), metallicRoughnessTexture:binding(input.orm),
        normalTexture:binding(input.normal),
      },
    });
    return [assetKey(slot), material] as const;
  });
  const base = Materials.standard({baseColor:[.028,.037,.040,1],roughness:.105,ior:1.53});
  const glass = Materials.standard({
    surfaceModule:'cyberpunk_pdr::street_smoked_glass',
    parameters:base.parameters!, values:{...base.values,alphaMode:0}, queue:RenderQueue.Transparent,
    renderState:{cullMode:'back',depthWriteEnabled:false,blend:{
      color:{srcFactor:'src-alpha',dstFactor:'one-minus-src-alpha',operation:'add'},
      alpha:{srcFactor:'one',dstFactor:'one-minus-src-alpha',operation:'add'},
    }},
  });
  return {...Object.fromEntries(solids),[assetKey(glassSlot)]:{
    ...glass,passes:glass.passes!.filter(pass=>pass.name==='forward'),
  }};
}

/** Rebind only triangles exported under the four street-specific material names. */
export async function installStreetFinishes(world:World, assets:AssetRegistry, guids:readonly string[]) {
  const rows = Array.from(world.query({read:[Name,MeshFilter,MeshRenderer]}).unwrap(), row => ({
    entity:row.entity, name:row.get(Name).value, mesh:row.get(MeshFilter).assetHandle,
    before:Array.from(row.get(MeshRenderer).materials),
  })).filter(row => row.name.startsWith('PDR/P2R_'));
  const held:AssetHandle<'material'>[] = [];
  const restores:(()=>void)[] = [];
  function dispose() {
    while(restores.length) restores.pop()!();
    while(held.length) assets.release(held.pop()!).unwrap();
  }
  try {
    for (const guid of guids) held.push((await assets.load(assets.parseGuid(guid),'material')).unwrap());
    const bound = new Set<string>();
    for (const row of rows) {
      const mesh = assets.read(row.mesh).unwrap();
      const after = [...row.before];
      let changed = false;
      for (const part of mesh.submeshes) {
        const index = part.materialSlot;
        const slot = mesh.materialSlots[index].slotName;
        const id = opticalSlots.indexOf(slot);
        if (id < 0) continue;
        after[index] = held[id];
        bound.add(slot);
        changed = true;
      }
      if (!changed) continue;
      world.set(row.entity,MeshRenderer,{materials:after}).unwrap();
      restores.push(()=>world.set(row.entity,MeshRenderer,{materials:row.before}).unwrap());
    }
    for (const slot of opticalSlots) if (!bound.has(slot)) throw Error('Missing street finish on imported geometry: '+slot);
    return dispose;
  } catch (error) {
    dispose();
    throw error;
  }
}
