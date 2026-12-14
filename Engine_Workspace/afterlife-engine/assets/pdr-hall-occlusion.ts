import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle,World} from '@forgeax/engine/ecs';
import {Collider,RigidBody} from '@forgeax/engine/physics';
import {MeshFilter,MeshRenderer,Visibility,VisibilityStateValue} from '@forgeax/engine/render';
import {GlobalTransform,Name,Transform} from '@forgeax/engine/scene';

export type Footprint = readonly [number,number,number,number]; // min/max X, min/max Z
const sideOpenings = [[-22.4,-20.0],[-16.6,-13.8]] as const;
const sideOpeningsWithStairArch = [[-22.4,-20.0],[-16.6,-13.8],[-12.4,-9.0]] as const;
const entrance = [[-1.12,1.12]] as const;
const solidRearOpenings: readonly (readonly [number,number])[] = [];

// Project the entire footprint onto the separating wall. Keep both storeys'
// portals, all wall ends, and a guard band around every opening.
function behindSolidWall(eye:number,along:number,near:number,far:number,
  start:number,end:number,plane:number,wallStart:number,wallEnd:number,openings:readonly (readonly [number,number])[]) {
  if(!(near>plane && eye<plane))return false;
  const t0=(plane-eye)/(near-eye),t1=(plane-eye)/(far-eye);
  const a=start-along,b=end-along;
  const lo=along+Math.min(t0*a,t1*a),hi=along+Math.max(t0*b,t1*b);
  const guard=.85;
  return lo>wallStart+guard && hi<wallEnd-guard
    && openings.every(([p,q])=>hi<p-guard || lo>q+guard);
}

export function hiddenFromHall(x:number,y:number,z:number,b:Footprint) {
  if(Math.abs(x)>=13.3 || z>=-.7 || z<=-43 || y<.1 || y>7.2)return false;
  return behindSolidWall(x,z,b[0],b[1],b[2],b[3],14,-44,0,sideOpenings)
    || behindSolidWall(-x,z,-b[1],-b[0],b[2],b[3],14,-44,0,sideOpenings)
    || behindSolidWall(z,x,b[2],b[3],b[0],b[1],0,-14,14,entrance)
    || behindSolidWall(-z,x,-b[3],-b[2],b[0],b[1],44,-14,14,solidRearOpenings);
}

/**
 * Bidirectional conservative solid-wall occlusion:
 * - Inside Main Hall: hides outer-ring & VIP suite assets blocked by all 4 hall walls.
 * - Inside East / West 1F Ring Corridors: hides opposite-wing assets whose sightlines
 *   miss every hall portal/stairwell opening on the near separating wall.
 * - Inside Rear 1F Ring Corridor (behind solid windowless stage wall `Z = -44`):
 *   hides Front-wing & inner bays blocked by `Z = -44, X ∈ [-14, +14]`.
 */
export function hiddenByArchitecture(x:number,y:number,z:number,b:Footprint) {
  if (hiddenFromHall(x,y,z,b)) return true;
  if (y < 0.1 || y > 3.55) return false;
  // East Corridor (`X >= 14.55`) looking across toward West Wing (`maxX <= -14.25`)
  if (x >= 14.55 && z <= -0.5 && z >= -43.5 && b[1] <= -14.25) {
    if (behindSolidWall(-x,z,-b[1],-b[0],b[2],b[3],-14,-44,0,sideOpeningsWithStairArch)) return true;
  }
  // West Corridor (`X <= -14.55`) looking across toward East Wing (`minX >= 14.25`)
  if (x <= -14.55 && z <= -0.5 && z >= -43.5 && b[0] >= 14.25) {
    if (behindSolidWall(x,z,b[0],b[1],b[2],b[3],-14,-44,0,sideOpeningsWithStairArch)) return true;
  }
  // Rear Corridor (`Z <= -44.55`, behind solid stage backdrop `Z = -44`) toward Front/Mid assets (`minZ >= -43.0`)
  if (z <= -44.55 && Math.abs(x) <= 13.4 && b[2] >= -43.0) {
    if (behindSolidWall(z,x,b[2],b[3],b[0],b[1],-44,-14,14,solidRearOpenings)) return true;
  }
  return false;
}

function isOccludableOuterAssetName(name:string):boolean {
  if (name.startsWith('PDR/P2R_VIP_')) {
    return !/_LEAF_[01]|_CAT_|_PROJECTED_CHIP_/.test(name);
  }
  if (name.startsWith('PDR/STEP8_BOTANICAL/')) {
    return !name.includes('2F_VIP_');
  }
  if (
    /^S6_SUITE_(?:INTERIOR_FURNITURE|MEDIA_CONSOLES|PORTAL_ARCHITRAVES)(?:__WING_|\/wing-)/.test(name) ||
    /^S(?:9|10)_RING_.*(?:__WING_REAR|\/wing-REAR)$/.test(name)
  ) {
    return true;
  }
  return false;
}

function footprint(bounds:ArrayLike<number>,m:ArrayLike<number>):Footprint {
  let minX=Infinity,maxX=-Infinity,minZ=Infinity,maxZ=-Infinity;
  for(const x of [bounds[0],bounds[3]])for(const y of [bounds[1],bounds[4]])for(const z of [bounds[2],bounds[5]]){
    const X=m[0]*x+m[4]*y+m[8]*z+m[12],Z=m[2]*x+m[6]*y+m[10]*z+m[14];
    minX=Math.min(minX,X); maxX=Math.max(maxX,X); minZ=Math.min(minZ,Z); maxZ=Math.max(maxZ,Z);
  }
  return [minX,maxX,minZ,maxZ];
}

export function installHallOcclusion(world:World,assets:AssetRegistry) {
  type Row={entity:EntityHandle; box:Footprint; scale:[number,number,number]; hidden:boolean};
  const rows:Row[]=[];
  // Only new, purely visual wing groups. The upper VIP jambs are inside the main hall footprint.
  const finishes:{entity:EntityHandle; name:string; upper:boolean; hidden:boolean; initial:number}[]=[];
  let priorRing=true,priorGallery=true;
  let ready=false,lastX=Infinity,lastY=Infinity,lastZ=Infinity;
  function collect(){
    for(const r of world.query({read:[Name,GlobalTransform,Transform,MeshFilter,MeshRenderer]}).unwrap()){
      // Only static visual fitout geometry without physics colliders. Moving leaves and rigs keep their native culling.
      const name=r.get(Name).value;
      if(/^S6_V61_(VIP[12]|MEP|TRIM)__WING_(WEST|EAST|FRONT|REAR)$/.test(name) ||
         /^AB_TEA_[WE]0[14]__WING_(WEST|EAST)$/.test(name)){
        if(world.hasComponent(r.entity,Collider)||world.hasComponent(r.entity,RigidBody))throw Error('Visual-only finish has a body: '+name);
        const old=world.get(r.entity,Visibility);
        if(!old.ok)throw Error('Missing initialized finish visibility: '+name);
        const initial=old.ok?old.value.state:VisibilityStateValue.inherited;
        if(initial!==VisibilityStateValue.hidden)finishes.push({entity:r.entity,name,upper:name.startsWith('S6_V61_VIP2'),hidden:false,initial});
        continue;
      }
      if(!isOccludableOuterAssetName(name))continue;
      if(world.hasComponent(r.entity,Collider) || world.hasComponent(r.entity,RigidBody))continue;
      const mesh=assets.read(r.get(MeshFilter).assetHandle);
      if(!mesh.ok || !mesh.value.aabb)continue;
      const old=world.get(r.entity,Visibility);
      if(old.ok && old.value.state===VisibilityStateValue.hidden)continue;
      const box=footprint(mesh.value.aabb,r.get(GlobalTransform).world);
      if(box[0]<=14 && box[1]>=-14 && box[2]<=0 && box[3]>=-44)continue;
      const s=r.get(Transform).scale;
      const baseScale:[number,number,number]=s&&s.length>=3?[s[0],s[1],s[2]]:[1,1,1];
      rows.push({entity:r.entity,box,scale:baseScale,hidden:false});
    }
    ready=true;
  }
  function show(row:Row) {
    world.set(row.entity,Transform,{scale:row.scale}).unwrap();
    row.hidden=false;
  }
  return {
    update(pos:ArrayLike<number>,cutaway:boolean){
      if(!ready)collect();
      const [x,y,z]=[pos[0],cutaway?100:pos[1],pos[2]];
      const dx=x-lastX,dy=y-lastY,dz=z-lastZ;
      if(dx*dx+dy*dy+dz*dz<4e-4)return;
      lastX=x;lastY=y;lastZ=z;
      const ring=cutaway||Math.abs(x)>=13.6||z>=-.45||z<=-43.55;
      const gallery=cutaway||(y>3.6&&Math.abs(x)>6.8&&z< -18);
      if(ring!==priorRing||gallery!==priorGallery){
        priorRing=ring; priorGallery=gallery;
        for(const f of finishes){
          const hidden=!(f.upper?gallery:ring);
          if(f.hidden===hidden)continue;
          world.set(f.entity,Visibility,{state:hidden?VisibilityStateValue.hidden:f.initial}).unwrap();
          f.hidden=hidden;
        }
      }
      for(const row of rows){
        const hidden=hiddenByArchitecture(x,y,z,row.box);
        if(hidden===row.hidden)continue;
        if(!hidden){show(row);continue;}
        // Collapse scale to zero instead of mutating Visibility so sceneDataAdmission
        // stays constant and walking never triggers a RenderGraph rebuild.
        world.set(row.entity,Transform,{scale:[0,0,0]}).unwrap();
        row.hidden=true;
      }
    },
    read:()=>({finishCount:finishes.length,finishHidden:finishes.filter(f=>world.get(f.entity,Visibility).unwrap().state===VisibilityStateValue.hidden).length,candidates:rows.length,hidden:rows.filter(row=>row.hidden).length}),
    dispose:()=>{for(const f of finishes)if(f.hidden)world.set(f.entity,Visibility,{state:f.initial}).unwrap();for(const row of rows)if(row.hidden)show(row);},
  };
}
