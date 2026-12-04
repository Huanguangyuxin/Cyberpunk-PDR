import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {World} from '@forgeax/engine/ecs';
import {packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {Materials,MeshFilter,MeshRenderer,ShadowParticipation,Visibility,VisibilityStateValue} from '@forgeax/engine/render';
import {Name,Transform} from '@forgeax/engine/scene';

const sides = 64;
const outerAngle = 13.5 * Math.PI / 180;
const radiusAtEnd = Math.tan(outerAngle);
const stageDeck = .53;

export function stageShaftMaterial() {
 const standard = Materials.standard({baseColor:[0,0,0,1],roughness:1,specular:0});
 const material = Materials.standard({
  surfaceModule:'cyberpunk_pdr::stage_light_shaft_d189',
  parameters:standard.parameters!,values:{...standard.values,alphaMode:0},
  renderState:{cullMode:'back',depthWriteEnabled:false,blend:{
   color:{srcFactor:'one',dstFactor:'one',operation:'add'},
   alpha:{srcFactor:'zero',dstFactor:'one',operation:'add'},
  }},
 });
 const forward = material.passes!.find(pass=>pass.name==='forward');
 if(!forward)throw new Error('Stage light shafts require a forward pass');
 return {...material,passes:[forward] as const};
}

export async function installStageShafts(world:World,assets:AssetRegistry,guid:string) {
 const material = (await assets.load(assets.parseGuid(guid),'material')).unwrap();
 const shafts = [0,1].map(lane=>{
  const count = sides*2;
  const position = new Float32Array(count*3);
  const normal = new Float32Array(count*3);
  const tangent = new Float32Array(count*4);
  const uv = new Float32Array(count*2);
  const indices = new Uint16Array(sides*6);
  const tipRadius = .012;
  for(let s=0;s<sides;s++){
   const theta = s*2*Math.PI/sides;
   const x = Math.cos(theta), y = Math.sin(theta);
   for(let end=0;end<2;end++){
    const i = s + end*sides;
    const radius = end ? radiusAtEnd : tipRadius;
    position.set([radius*x,radius*y,-end],i*3);
    normal.set([x*Math.cos(outerAngle),y*Math.cos(outerAngle),Math.sin(outerAngle)],i*3);
    tangent.set([-y,x,0,1],i*4);
    uv.set([lane,end],i*2);
   }
   const next = (s+1)%sides;
   indices.set([s,s+sides,next+sides,s,next+sides,next],s*6);
  }
  const attributes = {position,normal,tangent,uv,uv1:uv};
  const vertices = packInterleavedVertexAttributes(attributes,count).unwrap().vertices;
  const mesh = assets.create({kind:'mesh',attributes,vertices,indices,
   aabb:new Float32Array([-radiusAtEnd,-radiusAtEnd,-1,radiusAtEnd,radiusAtEnd,0]),
   submeshes:[{indexOffset:0,indexCount:indices.length,vertexCount:count,topology:'triangle-list',materialSlot:0}],
   materialSlots:[{slotName:'Stage shaft scatter',defaultMaterial:material}],
  }).unwrap();
  const entity = world.spawn({component:Name,data:{value:'PDR/STAGE_SHAFT/'+lane}},
   {component:Transform,data:{scale:[0,0,0]}},{component:MeshFilter,data:{assetHandle:mesh}},
   {component:MeshRenderer,data:{materials:[material]}},
   {component:ShadowParticipation,data:{cast:false,receive:false}},
   {component:Visibility,data:{state:VisibilityStateValue.inherited}}).unwrap();
  return {entity,mesh,visible:false};
 });
 return {
  update(lane:number,origin:number[],direction:number[],rotation:number[],visible:boolean){
   const shaft=shafts[lane];
   if(!visible){
    if(shaft.visible){
     world.set(shaft.entity,Transform,{scale:[0,0,0]}).unwrap();
     shaft.visible=false;
    }
    return;
   }
   shaft.visible=true;
   const length=(origin[1]-stageDeck)/Math.max(.1,-direction[1]);
   world.set(shaft.entity,Transform,{pos:origin,quat:rotation,scale:[length,length,length]}).unwrap();
  },
  dispose(){
   for(const {entity,mesh} of shafts){world.despawn(entity).unwrap();assets.release(mesh).unwrap();}
   assets.release(material).unwrap();
  },
 };
}
