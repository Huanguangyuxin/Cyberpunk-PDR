import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {MeshFilter, RectAreaLight, ReflectionProbe, REFLECTION_PROBE_UPDATE_ONCE} from '@forgeax/engine/render';
import {Name, Transform, worldDespawnScene} from '@forgeax/engine/scene';
import layout from './pdr-main-hall-layout.json';

export const mainHallSolids = layout.solids;

export function readMainHallLights(world: World) {
  return Array.from(world.query({read:[Name, Transform, RectAreaLight]}).unwrap(), row=>({
      name:row.get(Name).value,
      position:Array.from(row.get(Transform).pos),
      rotation:Array.from(row.get(Transform).quat),
      ...row.get(RectAreaLight),
    })).filter(light=>light.name.startsWith('AH light/'));
}

export async function mountMainHall(world: World, assets: AssetRegistry, guid: string) {
  const scene = (await assets.load(assets.parseGuid(guid), 'scene')).unwrap();
  let disposeScene: (() => void) | undefined;
  try {
    const root = assets.instantiate(scene, world).unwrap();
    disposeScene = () => worldDespawnScene(world,root).unwrap();
    const mounted = Array.from(world.query({read:[Name,MeshFilter]}).unwrap(),row=>({name:row.get(Name).value,entity:row.entity}));
    const visible = new Set(mounted.filter(item=>item.name.startsWith('AH/')).map(item=>item.name));
    for (const name of layout.solids) {
      if(!visible.has(name))throw Error(`Main hall collider source is absent from imported scene: ${name}`);
    }
    return {
      read:()=>({meshNodes:visible.size,colliders:layout.solids.length,fixtures:layout.lights.length}),
      dispose:()=>{
        disposeScene?.();
        assets.release(scene).unwrap();
      },
    };
  } catch(error) {
    disposeScene?.();
    assets.release(scene).unwrap();
    throw error;
  }
}

export function mountMainHallLighting(world: World) {
  const fixtures:EntityHandle[]=[];
  const dims = (values:number[]) => values as [number,number,number];
  const quarterTurnComponent = Math.SQRT1_2;
  const rotations: Record<string, [number,number,number,number]> = {
    down: [quarterTurnComponent,0,0,quarterTurnComponent],
    up: [-quarterTurnComponent,0,0,quarterTurnComponent],
    front: [0,0,0,1],
    east: [0,quarterTurnComponent,0,quarterTurnComponent],
    west: [0,-quarterTurnComponent,0,quarterTurnComponent],
  };
  function mount(layoutLight:typeof layout.lights[number]) {
    const {name,pos,width,height,intensity,color,range,orientation}=layoutLight;
    fixtures.push(world.spawn(
      {component:Name,data:{value:name}},
      {component:Transform,data:{pos:dims(pos),quat:rotations[orientation],scale:[1,1,1]}},
      {component:RectAreaLight,data:{width,height,intensity,color:dims(color),range}},
    ).unwrap());
  }
  const restore=()=>{
    for(const id of fixtures.reverse())world.despawn(id).unwrap();
  };
  try {
    for(const light of layout.lights)mount(light);
    fixtures.push(world.spawn(
      {component:Name,data:{value:'AH/foyer-local-reflection'}},
      {component:Transform,data:{pos:[0,2.1,-8.9]}},
      {component:ReflectionProbe,data:{
        halfExtents:[4.8,3.8,8.1],priority:10,resolution:64,
        updateIntent:REFLECTION_PROBE_UPDATE_ONCE,intensity:.60,boxProjection:true,
      }},
    ).unwrap());
    fixtures.push(world.spawn(
      {component:Name,data:{value:'AH/stage-local-reflection'}},
      {component:Transform,data:{pos:[0,2.75,-40.55]}},
      {component:ReflectionProbe,data:{
        halfExtents:[7.5,3.8,6.8],priority:14,resolution:64,
        updateIntent:REFLECTION_PROBE_UPDATE_ONCE,intensity:.72,boxProjection:true,
      }},
    ).unwrap());
    fixtures.push(world.spawn(
      {component:Name,data:{value:'AH/dance-local-reflection'}},
      {component:Transform,data:{pos:[0,3.35,-31.1]}},
      {component:ReflectionProbe,data:{
        halfExtents:[8.05,5.05,9.35],priority:9,resolution:64,
        updateIntent:REFLECTION_PROBE_UPDATE_ONCE,intensity:.57,boxProjection:true,
      }},
    ).unwrap());
    return restore;
  } catch(error) {
    restore();
    throw error;
  }
}
