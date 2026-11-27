/** D049: continuous public-space optical density transported in three dimensions.
 * World-space advection/eddies are a realtime visual approximation, not a fluid solver.
 */
import {defineResource,Time,type World} from '@forgeax/engine/ecs';
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import {Name} from '@forgeax/engine/scene';
import {SpotLight,VolumetricFog,VolumetricFogSamplingValue} from '@forgeax/engine/render';
import {eased,unit} from './pdr-atmosphere-domain';
import {stageWingWash,wingWashCone} from './pdr-stage-wing-wash';
const MIST_TUNING_RESOURCE = defineResource<unknown>('cyberpunk.mist.tuning');
const W=20,H=14,D=28;
const zones=stageWingWash.map(wash=>({
  name:wash.slot===19?'L19_CEIL_L_04':'L20_CEIL_L_05',
  min:[wash.side===1?4.8:-9.1,-.04,-40.05],
  max:[wash.side===1?9.1:-4.8,4.55,-35.65],
  wash,
}));
function hash3(x:number,y:number,z:number){let h=Math.imul(x,374761393)^Math.imul(y,668265263)^Math.imul(z,2147483647);h=Math.imul(h^(h>>>13),1274126177);return ((h^(h>>>16))>>>0)/4294967295;}
function mix(a:number,b:number,t:number){return a+(b-a)*t;}
function noise3(x:number,y:number,z:number){
 const ix=Math.floor(x),iy=Math.floor(y),iz=Math.floor(z),fx=x-ix,fy=y-iy,fz=z-iz;
 const u=fx*fx*(3-2*fx),v=fy*fy*(3-2*fy),w=fz*fz*(3-2*fz);
 return mix(mix(mix(hash3(ix,iy,iz),hash3(ix+1,iy,iz),u),mix(hash3(ix,iy+1,iz),hash3(ix+1,iy+1,iz),u),v),mix(mix(hash3(ix,iy,iz+1),hash3(ix+1,iy,iz+1),u),mix(hash3(ix,iy+1,iz+1),hash3(ix+1,iy+1,iz+1),u),v),w);
}
const fields=zones.map(zone=>{
 const field=new Float32Array(W*H*D*4);
 const active:number[]=[];
 for(let z=0;z<D;z++)for(let y=0;y<H;y++)for(let x=0;x<W;x++){
  const X=zone.min[0]+(x+.5)/W*(zone.max[0]-zone.min[0]),Y=zone.min[1]+(y+.5)/H*(zone.max[1]-zone.min[1]),Z=zone.min[2]+(z+.5)/D*(zone.max[2]-zone.min[2]);
  const {position,direction}=zone.wash;
  const dx=X-position[0],dy=Y-position[1],dz=Z-position[2];
  const along=dx*direction[0]+dy*direction[1]+dz*direction[2];
  const radial=Math.sqrt(Math.max(0,dx*dx+dy*dy+dz*dz-along*along));
  const radius=.13+Math.max(0,along)*Math.tan(wingWashCone[1]*Math.PI/180);
  const mask=eased(-.04,.19,along)*(1-eased(.52*radius,radius,radial))*
    (1-eased(5.0,5.8,along))*eased(-.04,.09,Y);
  const idx=x+W*(y+H*z);
  const i=idx*4;field.set([X,Y,Z,mask],i);
  if(mask>0)active.push(idx);
 }return {field,active:new Uint32Array(active)};
});
export function danceFloorDensity(t:number,k:number,flowSpeed=1,background=.14,cloudGain=.23,a=new Uint8Array(W*H*D)){
 const {field,active}=fields[k],T=t*flowSpeed;
 for(let n=0;n<active.length;n++){
  const i=active[n],j=i*4,X=field[j],Y=field[j+1],Z=field[j+2],mask=field[j+3];
  const u=X-.68*T+1.4*Math.sin(.31*Z-.24*T)+.65*Math.sin(.6*Y+.24*Z+.31*T);
  const v=Z-.88*T+1.15*Math.sin(.43*X+.34*Y-.29*T);
  const w=Y-.24*T+.8*Math.sin(.57*X+.22*Z-.46*T);
  const broad=noise3(u*.48,w*.48,v*.48),fine=noise3(u*1.05+13,w*1.05-7,v*1.05+3);
  const cloud=eased(.40,.70,.77*broad+.23*fine),filament=eased(.36,.58,broad)*eased(.46,.68,fine);
  const roomMist=background+cloudGain*(.72*cloud+.28*filament);
  a[i]=Math.round(255*unit(roomMist*mask));
 }return a;
}
export function installDanceFloorMist(world:World,assets:AssetRegistry){
 const defaults={flowSpeed:1.05,background:.14,cloudGain:.23,extinction:.021};
 const tuning={...defaults};
 // The volume samples the same broad downlights that light the floor and
 // structure. The room wash owns their intensity; the fog never retunes it.
 const lights=Array.from(world.query({read:[Name,SpotLight]}).unwrap(),r=>({name:r.get(Name).value,entity:r.entity}));
 const densityBuffers=zones.map(()=>new Uint8Array(W*H*D));
 const pairs=zones.map((zone,k)=>{
  const l=lights.find(l=>l.name===zone.name);if(!l)throw new Error('Missing stage wing wash source '+zone.name);
  const texture=assets.create({kind:'texture',shape:{viewDimension:'3d',extent:{width:W,height:H,depth:D}},format:'r8unorm',data:danceFloorDensity(0,k,tuning.flowSpeed,tuning.background,tuning.cloudGain),colorSpace:'linear',mips:{kind:'none'}}).unwrap();
  const data={light:l.entity,density:texture,boundsMin:Array.from(zone.min),boundsMax:Array.from(zone.max),extinction:[tuning.extinction,tuning.extinction,tuning.extinction],albedo:[.95,.95,.98],emission:[0,0,0],anisotropy:.24,maxDistance:36,sampling:VolumetricFogSamplingValue.density};
  const entity=world.spawn({component:Name,data:{value:'PDR/PUBLIC_AIR/advected-mist-'+k}},{component:VolumetricFog,data}).unwrap();return {entity,data,texture,l};
 });
 let enabled=true,animate=true,lightsOn=true,attached=true,ticks=0,lastUpdate=-1,nextZone=0,error:unknown=null;
 const syncVolume=()=>{
  const next=enabled&&lightsOn; if(next===attached)return;
  for(const p of pairs){
   if(next)world.addComponent(p.entity,{component:VolumetricFog,data:p.data}).unwrap();
   else world.removeComponent(p.entity,VolumetricFog).unwrap();
  }
  attached=next;
 };
 const setTuning=(patch:Partial<typeof defaults>)=>{
  for(const key of Object.keys(patch) as (keyof typeof defaults)[]){const v=patch[key];if(!(key in defaults)||typeof v!=='number'||!Number.isFinite(v)||v<0||v>(key==='flowSpeed'?3:1))throw new Error('Invalid fog tuning '+key);}
  Object.assign(tuning,patch);
  for(const p of pairs){p.data.extinction=[tuning.extinction,tuning.extinction,tuning.extinction];if(attached)world.set(p.entity,VolumetricFog,{extinction:p.data.extinction}).unwrap();}return {...tuning};
 };
 world.insertResource(MIST_TUNING_RESOURCE,{read:()=>({...tuning}),set:setTuning,reset:()=>setTuning(defaults)});
 const setEnabled=(v:boolean)=>{enabled=v;syncVolume();};
 return {setEnabled,isAttached:()=>attached,setAnimate:(v:boolean)=>{animate=v;},setLights:(v:boolean)=>{lightsOn=v;syncVolume();},
  tick:()=>{if(!attached||!animate||error)return;const t=world.getResource(Time).elapsed;if(t-lastUpdate<1/12)return;lastUpdate=t;ticks++;const k=nextZone;nextZone=(nextZone+1)%pairs.length;const r=assets.update(pairs[k].texture,{data:danceFloorDensity(t,k,tuning.flowSpeed,tuning.background,tuning.cloudGain,densityBuffers[k])});if(!r.ok){error={code:r.error.code,message:r.error.message};}},
  read:()=>({enabled,animate,lightsOn,attached,ticks,lastUpdate,error,tuning:{...tuning},basis:'Two bounded optical volumes follow the stage truss lenses to the outer floor marks',classification:'Realtime world-space advected 3D optical density, lateral and vertical eddies; not fluid CFD',transportMps:tuning.flowSpeed,transportDirection:'+X transverse, +Z toward entrance, +Y rise with 3D rolling warp',shape:[W,H,D],zones:zones.map(z=>({light:z.name,boundsMin:z.min,boundsMax:z.max})),emission:[0,0,0],newNativeLights:0,artAcceptance:'not independently accepted; user requested direct production'}),
  dispose:()=>{world.removeResource(MIST_TUNING_RESOURCE);for(const p of pairs){world.despawn(p.entity).unwrap();assets.release(p.texture).unwrap();}}};
}
