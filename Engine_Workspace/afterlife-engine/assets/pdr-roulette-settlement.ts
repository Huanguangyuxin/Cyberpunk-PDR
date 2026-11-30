import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {quat} from '@forgeax/engine/math';
import type {AssetHandle} from '@forgeax/engine/types';
import {MeshFilter, MeshRenderer, ShadowParticipation, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import {loadFixtureMeshes} from './pdr-fixtures-d051';
import {CHIP_COUNT, CHIP_PITCH, DENOMINATION, sampleSettlement} from './pdr-roulette-cycle';
import {installRouletteOptics} from './pdr-roulette-optics';
import {installRouletteDigits} from './pdr-roulette-digits';

const TABLES = [
  {index:0, name:'entrance', z:-3.35},
  {index:1, name:'stage-side', z:-10.25},
] as const;
const TABLE_X = -9.55;
const FELT_Y = 1.005;

export async function installRouletteSettlement(world:World, assets:AssetRegistry, guids:readonly string[]) {
  if (guids.length!==4) throw new Error('Roulette settlement needs chip, dock screen and projection fan meshes');
  const loaded = await loadFixtureMeshes(assets, guids);
  const [chipMesh,dockMesh,screenMesh,fanMesh] = loaded.rows;
  const entities:EntityHandle[] = [];
  const opticalMaterials:AssetHandle<'material'>[]=[];
  const initialCredits = TABLES.map(t=>sampleSettlement(0,t.index).displayedCredit);
  let digits: ReturnType<typeof installRouletteDigits> | undefined;
  let projection:ReturnType<typeof installRouletteOptics>|undefined;
  function place(id:string,row:typeof chipMesh,pos:number[],hidden=false,tilt=0) {
    const entity = world.spawn(
      {component:Name,data:{value:'PDR/FOYER_SETTLEMENT/'+id}},
      {component:Transform,data:{pos,quat:Array.from(quat.fromEuler(quat.create(),tilt,0,0,'YXZ'))}},
      {component:Visibility,data:{state:hidden?VisibilityStateValue.hidden:VisibilityStateValue.inherited}},
      {component:MeshFilter,data:{assetHandle:row.handle}},
      {component:MeshRenderer,data:{materials:row.materials}},
      {component:ShadowParticipation,data:{cast:false,receive:true}},
    ).unwrap();
    entities.push(entity);
    return entity;
  }
  function dispose() {
    for (const entity of entities) world.despawn(entity).unwrap();
    digits?.dispose();
    projection?.dispose();
    for (const material of opticalMaterials) assets.release(material).unwrap();
    loaded.dispose();
  }
  try {
    const optics=projection=installRouletteOptics(assets,chipMesh,fanMesh);
    const chipSurface={...chipMesh,materials:optics.chipMaterials};
    const displays = digits = installRouletteDigits(world,assets,[initialCredits[0],initialCredits[1]]);
    const arcSlot = dockMesh.mesh.materialSlots.findIndex(slot=>slot.slotName==='RS_Receiver_Cyan_Arc');
    const glassSlot=dockMesh.mesh.materialSlots.findIndex(slot=>slot.slotName==='RS_Smoked_optical_glass');
    function opticalSurface(slot:number, strength:number, color:number[]) {
      const copy=assets.copy(dockMesh.materials[slot]).unwrap();
      opticalMaterials.push(copy);
      const {values}=assets.read(copy).unwrap();
      assets.update(copy,{values:{...values,emissive:color,emissiveIntensity:strength}}).unwrap();
      return copy;
    }
    // These are contact-light bakes on the smoked lens, in addition to its PBR
    // reflections. A scene light here also scatters into the hall's stage fog.
    const arcs=arcSlot<0?[]:[.16,2.6].map(gain=>opticalSurface(arcSlot,gain,[.015,.84,.78]));
    const glass=glassSlot<0?[]:[0,.80,1.1,1.45,1.7,1.95].map(gain=>opticalSurface(glassSlot,gain,[1,1,1]));
    const dockSurfaces=Array.from({length:CHIP_COUNT+2},(_,level)=>{
      const materials=[...dockMesh.materials];
      if (arcSlot>=0) materials[arcSlot]=arcs[Number(level>0)];
      if (glassSlot>=0) materials[glassSlot]=glass[Math.max(0,level-1)];
      return materials;
    });
    const stations = TABLES.map(table=>{
      const s=table.index===0?1:-1;
      const field=(u:number,v:number)=>[TABLE_X+s*u,FELT_Y,table.z+s*v];
      const dockX=TABLE_X+.47, dockZ=table.z+s*.44;
      const dock=place(table.name+'/optical-dock',{...dockMesh,materials:dockSurfaces[0]},[dockX,FELT_Y,dockZ]);
      const source=[dockX,FELT_Y+.030,dockZ+.057];
      const fan=place(table.name+'/fan',{...fanMesh,materials:optics.fanMaterials},source);
      const nearCoin=place(table.name+'/projected-rim-1',chipSurface,[dockX-.023,FELT_Y+.147,source[2]-.023],false,-.22);
      const farCoin=place(table.name+'/projected-rim-2',chipSurface,[dockX+.021,FELT_Y+.155,source[2]+.026],false,.30);
      place(table.name+'/register',screenMesh,[-9.55+.626,.900,table.z]);
      function stack(label:string,u:number,v:number,count:number) {
        const [x,y,z]=field(u,v);
        for(let i=0;i<count;i++)place(table.name+'/'+label+'/'+i,chipSurface,[x,y+.006+i*CHIP_PITCH,z]);
        displays.project(table.name+'/'+label,count*DENOMINATION[table.index],[x,y+.059+count*CHIP_PITCH,z],true);
      }
      stack('outside',-.32,.67,3);
      // A corner bet leaves all four printed cell centres readable from above.
      stack('inside',.0575,.234,1);
      const target=field(.32,.08);
      const showAmount=displays.project(table.name+'/transfer',CHIP_COUNT*DENOMINATION[table.index],
        [target[0]+s*.054,FELT_Y+.144,target[2]-s*.095],false);
      const chips = Array.from({length:CHIP_COUNT},(_,i)=>({
        entity:place(table.name+'/chip-'+(i+1),chipSurface,source,true),
        shown:false,progress:-1,
      }));
      return {...table,dock,source,target,showAmount,chips,fan,nearCoin,farCoin,fanMotion:0,optics:0,frame:sampleSettlement(0,table.index)};
    });
    const start = performance.now();
    let elapsed = 0;
    function tick() {
      elapsed = (performance.now()-start)/1000;
      optics.tick(elapsed);
      for (const station of stations) {
        const frame = sampleSettlement(elapsed, station.index);
        if (frame.displayedCredit!==station.frame.displayedCredit) displays.update(station.index,frame.displayedCredit);
        const motion=elapsed*1.41+station.index*2.7;
        const sweep=Math.sin(motion);
        const [sx,sy,sz]=station.source;
        station.fanMotion=sweep;
        // All optical geometry pivots around the actual lens; the room lights are independent.
        world.set(station.fan,Transform,{pos:station.source,
          scale:[1+.055*sweep,1+.038*Math.sin(motion*.72),1-.045*sweep],
          quat:Array.from(quat.fromEuler(quat.create(),.055*sweep,.22*Math.sin(motion*.68),0,'YXZ'))}).unwrap();
        for(const [index,coin] of [station.nearCoin,station.farCoin].entries()) {
          const direction=index===0?-1:1;
          const phase=motion+index*2.1;
          world.set(coin,Transform,{pos:[sx+direction*.022,sy+.12+.008*Math.sin(phase),sz+direction*.027],
            quat:Array.from(quat.fromEuler(quat.create(),direction*.31+.18*Math.sin(phase),.57*Math.sin(phase*.66),0,'YXZ'))}).unwrap();
        }
        const optics=frame.visible ? 1+frame.landed : 0;
        if (optics!==station.optics) {
          world.set(station.dock,MeshRenderer,{materials:dockSurfaces[optics]}).unwrap();
          station.optics=optics;
        }
        station.showAmount(frame.phase==='posted');
        station.frame=frame;
        frame.chips.forEach((pose,i)=>{
          const chip = station.chips[i];
          if (pose.shown && (!chip.shown || pose.progress!==chip.progress)) {
            world.set(chip.entity,Transform,{pos:[station.source[0]+(station.target[0]-station.source[0])*pose.travel+pose.side,
              FELT_Y+pose.y,station.source[2]+(station.target[2]-station.source[2])*pose.travel],
              scale:[pose.scale,pose.scale,pose.scale],
              quat:Array.from(quat.fromEuler(quat.create(),pose.tilt,pose.yaw,0,'YXZ'))}).unwrap();
          }
          if (chip.shown!==pose.shown) {
            world.set(chip.entity,Visibility,{state:pose.shown?VisibilityStateValue.inherited:VisibilityStateValue.hidden}).unwrap();
          }
          chip.progress=pose.progress;
          chip.shown=pose.shown;
        });
      }
    }
    function read() {
      return {elapsed,receiverArcSlot:arcSlot,glassSlot,localLight:0,displays:displays.read(),stations:stations.map(({name,frame,chips,optics,source,target,fanMotion})=>({
        name,source,target,fanMotion,staticStackHeights:[3,1],receiverLevel:optics,phase:frame.phase,localSeconds:frame.localSeconds,displayedCredit:frame.displayedCredit,
        landed:frame.landed,visible:frame.visible,completed:frame.completed,
        geometry:chips.map(({entity},i)=>({stage:frame.chips[i].stage,scale:frame.chips[i].scale,tilt:frame.chips[i].tilt,yaw:frame.chips[i].yaw,position:Array.from(world.get(entity,Transform).unwrap().pos),
          visible:world.get(entity,Visibility).unwrap().state!==VisibilityStateValue.hidden})),
      }))};
    }
    return {tick,read,dispose};
  } catch (error) {
    dispose();
    throw error;
  }
}
