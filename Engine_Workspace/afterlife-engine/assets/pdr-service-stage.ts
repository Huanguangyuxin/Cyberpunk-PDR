import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import type {AssetHandle, MaterialValue} from '@forgeax/engine/types';
import {MeshFilter, MeshRenderer, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import {loadFixtureMeshes} from './pdr-fixtures-d051';
import {serviceStageAnchors} from './pdr-service-stage-anchors';
import {liquidDepthProfiles} from './pdr-liquid-depth-data';

type Material = AssetHandle<'material'>;
const localFinishes = new Map<string,Record<string,MaterialValue>>([
  ['PDR/P2R_VIP_BATCH_W04_INTERIOR_HOT_CORE',{emissiveIntensity:1.25}],
  ['PDR/P2R_VIP_BATCH_W04_INTERIOR_WARM FLUTED OPAL',{emissiveIntensity:1.30}],
  ['Fan blade uplight housing',{roughness:.46}],
]);

/** Static visual instances. No bodies, frame callbacks, unique tray materials or additional light entities. */
export async function installServiceStage(world:World, assets:AssetRegistry, meshes:readonly string[], shellGuid:string, amberGuid:string) {
  const loaded=await loadFixtureMeshes(assets,meshes);
  const held:Material[]=[];
  const instances:{entity:EntityHandle;name:string}[]=[];
  const restore:{entity:EntityHandle;before:Material[];name:string;copy:Material}[]=[];
  const dispose=()=>{
    for(const {entity} of instances)world.despawn(entity).unwrap();
    for(const {entity,before} of restore)world.set(entity,MeshRenderer,{materials:before}).unwrap();
    for(const h of held)assets.release(h).unwrap();
    loaded.dispose();
  };
  async function acquire(guid:string){
    const handle=(await assets.load(assets.parseGuid(guid),'material')).unwrap();
    held.push(handle);
    return handle;
  }
  function variant(source:Material, patch:Record<string,MaterialValue>){
    const handle=assets.copy(source).unwrap();held.push(handle);
    const base=assets.read(handle).unwrap();
    assets.update(handle,{values:{...base.values,...patch}}).unwrap();
    return handle;
  }
  try {
    const profile=liquidDepthProfiles[2];
    if(profile.type!=='AMBER'||loaded.rows.length!==6)throw Error('Service-stage asset binding mismatch');
    const shell=await acquire(shellGuid);
    // Second UV set encodes normalized radial/top and side depth in the D053 layout.
    const amber=variant(await acquire(amberGuid),{thickness:.30*.119/(profile.top-profile.lo)});
    const prev=Array.from(world.query({read:[Name,MeshFilter,MeshRenderer]}).unwrap(),r=>({
      entity:r.entity,name:r.get(Name).value,mesh:r.get(MeshFilter).assetHandle,before:Array.from(r.get(MeshRenderer).materials),
    })).filter(row=>localFinishes.has(row.name));
    for(const row of prev){
      const slots=assets.read(row.mesh).unwrap().materialSlots;
      if(slots.length!==1)throw Error('Unexpected material slots on '+row.name);
      const ref=row.before[0]||slots[0].defaultMaterial;
      if(!ref)throw Error('Missing local finish on '+row.name);
      const copy=variant(typeof ref==='string'?await acquire(ref):ref as Material,localFinishes.get(row.name)!);
      restore.push({...row,copy});
      world.set(row.entity,MeshRenderer,{materials:[copy]}).unwrap();
    }
    for(const [name,index,x,y,z,yaw,s] of serviceStageAnchors){
      const donor=loaded.rows[index];
      const materials=name==='AB D052 Shell'?[shell]:name==='AB D053 Amber'?[amber]:donor.materials;
      const entity=world.spawn(
        {component:Name,data:{value:name}},
        {component:Transform,data:{pos:[x,y,z],quat:[0,Math.sin(yaw/2),0,Math.cos(yaw/2)],scale:[s,s,s]}},
        {component:MeshFilter,data:{assetHandle:donor.handle}},
        {component:MeshRenderer,data:{materials}},
        {component:Visibility,data:{state:VisibilityStateValue.inherited}},
      ).unwrap();
      instances.push({entity,name});
    }
    const read=()=>({
      shellGuid,amberGuid,
      overrides:restore.map(({copy,name})=>{const v=assets.read(copy).unwrap().values;return {name,roughness:v?.roughness,emission:v?.emissiveIntensity}}),
      instances:instances.map(({entity,name})=>({name,mesh:world.get(entity,MeshFilter).unwrap().assetHandle,
        materials:Array.from(world.get(entity,MeshRenderer).unwrap().materials),
        hidden:world.get(entity,Visibility).unwrap().state===VisibilityStateValue.hidden})),
    });
    return {dispose,read};
  } catch (error) { dispose();throw error; }
}
