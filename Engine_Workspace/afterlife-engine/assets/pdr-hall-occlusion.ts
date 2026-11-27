import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle,World} from '@forgeax/engine/ecs';
import {MeshFilter,MeshRenderer,Visibility,VisibilityStateValue} from '@forgeax/engine/render';
import {GlobalTransform,Name} from '@forgeax/engine/scene';

type Footprint = readonly [number,number,number,number]; // min/max X, min/max Z
const sideOpenings = [[-22.4,-20.0],[-16.6,-13.8]] as const;
const entrance = [[-1.12,1.12]] as const;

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
    || behindSolidWall(z,x,b[2],b[3],b[0],b[1],0,-14,14,entrance);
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
  type Row={entity:EntityHandle; box:Footprint; prior:number|undefined; hidden:boolean};
  const rows:Row[]=[];
  let ready=false,lastX=Infinity,lastY=Infinity,lastZ=Infinity;
  function collect(){
    for(const r of world.query({read:[Name,GlobalTransform,MeshFilter,MeshRenderer]}).unwrap()){
      // Only static fitout geometry. Moving leaves and rigs keep their native culling.
      const name=r.get(Name).value;
      if(!name.startsWith('PDR/P2R_VIP_') || /_LEAF_[01]|_CAT_|_PROJECTED_CHIP_/.test(name))continue;
      const mesh=assets.read(r.get(MeshFilter).assetHandle);
      if(!mesh.ok || !mesh.value.aabb)continue;
      const old=world.get(r.entity,Visibility);
      if(old.ok && old.value.state===VisibilityStateValue.hidden)continue;
      const box=footprint(mesh.value.aabb,r.get(GlobalTransform).world);
      if(box[0]<=14 && box[1]>=-14 && box[2]<=0)continue;
      rows.push({entity:r.entity,box,prior:old.ok?old.value.state:undefined,hidden:false});
    }
    ready=true;
  }
  function show(row:Row) {
    if(row.prior===undefined)world.removeComponent(row.entity,Visibility).unwrap();
    else world.set(row.entity,Visibility,{state:row.prior}).unwrap();
    row.hidden=false;
  }
  return {
    update(pos:ArrayLike<number>,cutaway:boolean){
      if(!ready)collect();
      const [x,y,z]=[pos[0],cutaway?100:pos[1],pos[2]];
      if(x===lastX && y===lastY && z===lastZ)return;
      lastX=x;lastY=y;lastZ=z;
      for(const row of rows){
        const hidden=hiddenFromHall(x,y,z,row.box);
        if(hidden===row.hidden)continue;
        if(!hidden){show(row);continue;}
        const data={state:VisibilityStateValue.hidden};
        if(row.prior===undefined)world.addComponent(row.entity,{component:Visibility,data}).unwrap();
        else world.set(row.entity,Visibility,data).unwrap();
        row.hidden=true;
      }
    },
    read:()=>({candidates:rows.length,hidden:rows.filter(row=>row.hidden).length}),
    dispose:()=>{for(const row of rows)if(row.hidden)show(row);},
  };
}
