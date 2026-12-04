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

export const CASINO_ROULETTE_TABLES = [
  {index: 0, name: 'entrance', origX: -9.55, origZ: -3.35, x: -9.18, z: -3.48, yaw: 0.20},
  {index: 1, name: 'stage-side', origX: -9.55, origZ: -10.25, x: -9.18, z: -10.12, yaw: -0.20},
] as const;

const FELT_Y = 1.005;

function tableWorld(table: (typeof CASINO_ROULETTE_TABLES)[number], lx: number, y: number, lz: number): [number, number, number] {
  const cy = Math.cos(table.yaw);
  const sy = Math.sin(table.yaw);
  return [table.x + lx * cy + lz * sy, y, table.z - lx * sy + lz * cy];
}

export async function installRouletteSettlement(world:World, assets:AssetRegistry, guids:readonly string[]) {
  if (guids.length!==4) throw new Error('Roulette settlement needs chip, dock screen and projection fan meshes');
  const loaded = await loadFixtureMeshes(assets, guids);
  const [chipMesh,dockMesh,screenMesh,fanMesh] = loaded.rows;
  const entities:EntityHandle[] = [];
  const opticalMaterials:AssetHandle<'material'>[]=[];
  const initialCredits = CASINO_ROULETTE_TABLES.map(t=>sampleSettlement(0,t.index).displayedCredit);
  let digits: Awaited<ReturnType<typeof installRouletteDigits>> | undefined;
  let projection:ReturnType<typeof installRouletteOptics>|undefined;
  function place(id:string,row:typeof chipMesh,pos:number[],hidden=false,tilt=0,yaw=0) {
    const entity = world.spawn(
      {component:Name,data:{value:'PDR/FOYER_SETTLEMENT/'+id}},
      {component:Transform,data:{pos,scale:hidden?[0,0,0]:[1,1,1],quat:Array.from(quat.fromEuler(quat.create(),tilt,yaw,0,'YXZ'))}},
      {component:Visibility,data:{state:VisibilityStateValue.inherited}},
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
    const displays = digits = await installRouletteDigits(
      world,
      assets,
      [initialCredits[0], initialCredits[1]],
      [CASINO_ROULETTE_TABLES[0], CASINO_ROULETTE_TABLES[1]],
    );
    const arcSlot = dockMesh.mesh.materialSlots.findIndex(slot=>slot.slotName==='RS_Receiver_Cyan_Arc');
    const glassSlot=dockMesh.mesh.materialSlots.findIndex(slot=>slot.slotName==='RS_Smoked_optical_glass');
    const glassGains=[0,.80,1.1,1.45,1.7,1.95] as const;
    function cloneOpticalSlot(slot:number, strength:number, color:number[]) {
      const copy=assets.copy(dockMesh.materials[slot]).unwrap();
      opticalMaterials.push(copy);
      const baseValues={...(assets.read(copy).unwrap().values??{})};
      const setStrength=(gain:number)=>{
        assets.update(copy,{values:{...baseValues,emissive:color,emissiveIntensity:gain}}).unwrap();
      };
      setStrength(strength);
      return {handle:copy,setStrength};
    }
    const stations = CASINO_ROULETTE_TABLES.map(table=>{
      const s=table.index===0?1:-1;
      const field=(u:number,v:number)=>tableWorld(table, s*u, FELT_Y, s*v);
      const dockPos=tableWorld(table, .47, FELT_Y, s*.44);
      // Keep MeshRenderer.materials fixed per station and update emissive uniform
      // values in place so sceneDataAdmission never rebuilds the RenderGraph.
      const arcControl=arcSlot<0?undefined:cloneOpticalSlot(arcSlot,.16,[.015,.84,.78]);
      const glassControl=glassSlot<0?undefined:cloneOpticalSlot(glassSlot,0,[1,1,1]);
      const dockMaterials=[...dockMesh.materials];
      if(arcSlot>=0&&arcControl)dockMaterials[arcSlot]=arcControl.handle;
      if(glassSlot>=0&&glassControl)dockMaterials[glassSlot]=glassControl.handle;
      const dock=place(table.name+'/optical-dock',{...dockMesh,materials:dockMaterials},dockPos,false,0,table.yaw);
      const source=tableWorld(table, .47, FELT_Y+.030, s*.44+.057);
      const fan=place(table.name+'/fan',{...fanMesh,materials:optics.fanMaterials},source,false,0,table.yaw);
      const nearCoin=place(table.name+'/projected-rim-1',chipSurface,tableWorld(table, .47-.023, FELT_Y+.147, s*.44+.057-.023),false,-.22,table.yaw);
      const farCoin=place(table.name+'/projected-rim-2',chipSurface,tableWorld(table, .47+.021, FELT_Y+.155, s*.44+.057+.026),false,.30,table.yaw);
      place(table.name+'/register',screenMesh,tableWorld(table, .626, .900, 0),false,0,table.yaw);
      function stack(label:string,u:number,v:number,count:number) {
        const [x,y,z]=field(u,v);
        for(let i=0;i<count;i++)place(table.name+'/'+label+'/'+i,chipSurface,[x,y+.006+i*CHIP_PITCH,z],false,0,table.yaw);
        displays.project(table.name+'/'+label,count*DENOMINATION[table.index],[x,y+.059+count*CHIP_PITCH,z],true,table.yaw);
      }
      stack('outside',-.32,.67,3);
      // A corner bet leaves all four printed cell centres readable from above.
      stack('inside',.0575,.234,1);
      const target=field(.32,.08);
      const showAmount=displays.project(
        table.name+'/transfer',
        CHIP_COUNT*DENOMINATION[table.index],
        tableWorld(table, s*(.32+.054), FELT_Y+.144, s*(.08-.095)),
        false,
        table.yaw,
      );
      const chips = Array.from({length:CHIP_COUNT},(_,i)=>({
        entity:place(table.name+'/chip-'+(i+1),chipSurface,source,true,0,table.yaw),
        shown:false,progress:-1,
      }));
      return {...table,dock,arcControl,glassControl,source,target,showAmount,chips,fan,nearCoin,farCoin,fanMotion:0,optics:0,frame:sampleSettlement(0,table.index)};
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
        const cy = Math.cos(station.yaw), syaw = Math.sin(station.yaw);
        station.fanMotion=sweep;
        // All optical geometry pivots around the actual lens; the room lights are independent.
        world.set(station.fan,Transform,{pos:station.source,
          scale:[1+.055*sweep,1+.038*Math.sin(motion*.72),1-.045*sweep],
          quat:Array.from(quat.fromEuler(quat.create(),.055*sweep,station.yaw+.22*Math.sin(motion*.68),0,'YXZ'))}).unwrap();
        for(const [index,coin] of [station.nearCoin,station.farCoin].entries()) {
          const direction=index===0?-1:1;
          const phase=motion+index*2.1;
          const dlx = direction * .022, dlz = direction * .027;
          world.set(coin,Transform,{pos:[sx+dlx*cy+dlz*syaw,sy+.12+.008*Math.sin(phase),sz-dlx*syaw+dlz*cy],
            quat:Array.from(quat.fromEuler(quat.create(),direction*.31+.18*Math.sin(phase),station.yaw+.57*Math.sin(phase*.66),0,'YXZ'))}).unwrap();
        }
        const optics=frame.visible ? 1+frame.landed : 0;
        if (optics!==station.optics) {
          station.arcControl?.setStrength(optics>0?2.6:.16);
          station.glassControl?.setStrength(glassGains[Math.max(0,optics-1)]);
          station.optics=optics;
        }
        station.showAmount(frame.phase==='posted');
        station.frame=frame;
        frame.chips.forEach((pose,i)=>{
          const chip = station.chips[i];
          if (pose.shown && (!chip.shown || pose.progress!==chip.progress)) {
            world.set(chip.entity,Transform,{pos:[station.source[0]+(station.target[0]-station.source[0])*pose.travel+pose.side*cy,
              FELT_Y+pose.y,station.source[2]+(station.target[2]-station.source[2])*pose.travel-pose.side*syaw],
              scale:[pose.scale,pose.scale,pose.scale],
              quat:Array.from(quat.fromEuler(quat.create(),pose.tilt,station.yaw+pose.yaw,0,'YXZ'))}).unwrap();
          } else if (!pose.shown && chip.shown) {
            world.set(chip.entity,Transform,{pos:station.source,scale:[0,0,0]}).unwrap();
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
        geometry:chips.map(({entity,shown},i)=>({stage:frame.chips[i].stage,scale:frame.chips[i].scale,tilt:frame.chips[i].tilt,yaw:frame.chips[i].yaw,position:Array.from(world.get(entity,Transform).unwrap().pos),
          visible:shown})),
      }))};
    }
    return {tick,elapsedSeconds:()=>elapsed,read,dispose};
  } catch (error) {
    dispose();
    throw error;
  }
}
