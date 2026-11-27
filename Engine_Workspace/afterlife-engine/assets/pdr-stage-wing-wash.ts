import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {quat} from '@forgeax/engine/math';
import {MeshFilter, MeshRenderer, ShadowParticipation} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import type {AssetHandle,MeshAsset} from '@forgeax/engine/types';

type V3 = [number, number, number];
type FixtureMesh = {handle:AssetHandle<'mesh'>;mesh:MeshAsset;materials:AssetHandle<'material'>[]};

// Both clamps sit on the south lower chord (centre y=5.15, z=-39.45).
export const wingWashScale = 1.17;
export const wingWashColor: V3 = [.038,.195,1];
export const wingWashCone: [number,number] = [8,16];
export const stageWingWash = ([1,-1] as const).map((side,index) => {
  const pivot: V3 = [side*6.04,4.407,-39.45];
  const target: V3 = [side*7.35,.07,-37.35];
  const delta = target.map((v,i)=>v-pivot[i]);
  const length = Math.hypot(...delta);
  const direction = delta.map(v=>v/length) as V3;
  const position = pivot.map((v,i)=>v+direction[i]*.215*wingWashScale) as V3;
  const yaw = Math.atan2(-delta[0],-delta[2]);
  const pitch = Math.atan2(delta[1],Math.hypot(delta[0],delta[2]));
  return {slot:19+index,side,pivot,target,position,direction,yaw,pitch};
});

export function installStageWingFixtures(world:World,assets:AssetRegistry,parts:FixtureMesh[]) {
  const [,,head] = parts;
  const optic = head.mesh.materialSlots.findIndex(slot=>slot.slotName==='D051_OPTICAL_APERTURE');
  if(optic<0) throw new Error('Stage wing wash requires the authored D051 optical aperture');
  const blue = assets.copy(head.materials[optic]).unwrap();
  const entities:EntityHandle[]=[];
  const dispose=()=>{for(const e of entities)world.despawn(e).unwrap();assets.release(blue).unwrap();};
  try {
    const base=assets.read(blue).unwrap();
    assets.update(blue,{values:{...base.values,emissive:[...wingWashColor],emissiveIntensity:5.4}}).unwrap();
    for (const mount of stageWingWash) {
      const {pivot,yaw,pitch,side} = mount;
      for (const [i,part] of parts.entries()) {
        const materials=[...part.materials];
        if(i===2)materials[optic]=blue;
        const rotation=Array.from(quat.fromEuler(quat.create(),i===2?pitch:0,i===0?0:yaw,0,'YXZ'));
        entities.push(world.spawn(
          {component:Name,data:{value:'PDR/STAGE_WING_WASH/'+(side===1?'E':'W')+'/'+['clamp','yoke','optics'][i]}},
          {component:Transform,data:{pos:[...pivot],quat:rotation,scale:[wingWashScale,wingWashScale,wingWashScale]}},
          {component:MeshFilter,data:{assetHandle:part.handle}},
          {component:MeshRenderer,data:{materials}},
          {component:ShadowParticipation,data:{cast:false,receive:true}},
        ).unwrap());
      }
    }
  } catch (error) {dispose();throw error;}
  return {dispose};
}
