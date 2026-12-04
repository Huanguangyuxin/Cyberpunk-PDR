import type {World,EntityHandle} from '@forgeax/engine/ecs';
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import {Name,Transform} from '@forgeax/engine/scene';
import {MeshFilter,MeshRenderer} from '@forgeax/engine/render';
import type {AssetHandle} from '@forgeax/engine/types';
import {BODY} from './pdr-physical-navigation';
import {meshPositions} from './pdr-mesh-channels';

type Box = {x0:number; x1:number; z0:number; z1:number};
type LeafPart = {entity:EntityHandle; base:number[]; quat?:[number,number,number,number]};
type Leaf = {sign:number; box:Box; parts:LeafPart[]};
type Suite = {id:string; x:number; z:number; half:number; travel:number; fraction:number; target:boolean; holdSeconds:number; leaves:Leaf[]};
export type SuiteDoorReadout = {
  label:string; automatic:true; mounted:boolean; target:boolean; open:boolean; settled:boolean;
  nearby:boolean; closingObstructed:boolean; fraction:number;
};
const radius=BODY.radius+BODY.skin;
const onFloor=(p:ArrayLike<number>)=>p[1]>-.05 && p[1]<2.7;
const overlapsHeight=(p:ArrayLike<number>)=>{
  const halfHeight=BODY.halfHeight+BODY.radius;
  return p[1]+halfHeight>=.016 && p[1]-halfHeight<=2.316;
};
const emptyBox=():Box=>({x0:Infinity,x1:-Infinity,z0:Infinity,z1:-Infinity});
const clip=(value:number,lo:number,hi:number)=>Math.max(lo,Math.min(hi,value));
function movingBox(leaf:Leaf,travel:number,fraction:number):Box {
  const dz=leaf.sign*travel*fraction;
  return {...leaf.box,z0:leaf.box.z0+dz,z1:leaf.box.z1+dz};
}
function distanceToBox(p:ArrayLike<number>,b:Box) {
  return Math.hypot(p[0]-clip(p[0],b.x0,b.x1),p[2]-clip(p[2],b.z0,b.z1));
}
function occupied(s:Suite,p:ArrayLike<number>) {
  return overlapsHeight(p) && Math.abs(p[0]-s.x)<radius+.05 && Math.abs(p[2]-s.z)<s.half+radius;
}
function applyPose(world:World,s:Suite) {
  for(const leaf of s.leaves)for(const part of leaf.parts) {
    const [x,y,z]=part.base;
    if(part.quat){
      world.set(part.entity,Transform,{pos:[x,y,z+leaf.sign*s.travel*s.fraction],quat:part.quat,scale:[1,1,1]}).unwrap();
    }else{
      world.set(part.entity,Transform,{pos:[x,y,z+leaf.sign*s.travel*s.fraction]}).unwrap();
    }
  }
}

type Contact={t:number; nx:number; nz:number};
/** Sweep the circular horizontal section of the player capsule against one
 * closed leaf rectangle. The four corner arcs keep the pocket mouth walkable. */
function firstContact(x:number,z:number,dx:number,dz:number,b:Box):Contact|undefined {
  let best:Contact|undefined;
  function hit(t:number,nx:number,nz:number) {
    if(t>=-1e-8 && t<=1 && dx*nx+dz*nz< -1e-10 && (!best || t<best.t))
      best={t:Math.max(0,t),nx,nz};
  }
  const ox=x-clip(x,b.x0,b.x1),oz=z-clip(z,b.z0,b.z1),dist=Math.hypot(ox,oz);
  if(dist<radius-1e-7){
    if(dist>1e-8)hit(0,ox/dist,oz/dist);
    else {
      const faces=[[x-b.x0,-1,0],[b.x1-x,1,0],[z-b.z0,0,-1],[b.z1-z,0,1]];
      const face=faces.reduce((a,c)=>a[0]<c[0]?a:c);
      hit(0,face[1],face[2]);
    }
    return best;
  }
  if(Math.abs(dx)>1e-10)for(const [edge,n] of [[b.x0,-1],[b.x1,1]]){
    const t=(edge+n*radius-x)/dx,along=z+t*dz;
    if(along>=b.z0 && along<=b.z1)hit(t,n,0);
  }
  if(Math.abs(dz)>1e-10)for(const [edge,n] of [[b.z0,-1],[b.z1,1]]){
    const t=(edge+n*radius-z)/dz,along=x+t*dx;
    if(along>=b.x0 && along<=b.x1)hit(t,0,n);
  }
  const speed2=dx*dx+dz*dz;
  if(speed2>1e-14)for(const [cx,sx] of [[b.x0,-1],[b.x1,1]])for(const [cz,sz] of [[b.z0,-1],[b.z1,1]]){
    const rx=x-cx,rz=z-cz,radial=rx*dx+rz*dz;
    const disc=radial*radial-speed2*(rx*rx+rz*rz-radius*radius);
    if(disc<0)continue;
    const t=(-radial-Math.sqrt(disc))/speed2,nx=(rx+t*dx)/radius,nz=(rz+t*dz)/radius;
    if(nx*sx>=-1e-7 && nz*sz>=-1e-7)hit(t,nx,nz);
  }
  return best;
}

export function constrainSuitePanels(p:ArrayLike<number>,delta:[number,number,number],boxes:Box[]) {
  let x=p[0],z=p[2],dx=delta[0],dz=delta[2];
  for(let pass=0;pass<3;++pass) {
    let first:Contact|undefined;
    for(const box of boxes){
      const hit=firstContact(x,z,dx,dz,box);
      if(hit && (!first || hit.t<first.t))first=hit;
    }
    if(!first){x+=dx;z+=dz;break;}
    const {t,nx,nz}=first;
    x+=dx*t;z+=dz*t;dx*=1-t;dz*=1-t;
    const inward=dx*nx+dz*nz;
    dx-=inward*nx;dz-=inward*nz;
    if(Math.hypot(dx,dz)<1e-8)break;
  }
  delta[0]=x-p[0];delta[2]=z-p[2];
}

/** Read each moving part's real Blender bounds, in its closed imported pose. */
export function mountSuiteDoors(world:World,assets:AssetRegistry) {
  const rooms=new Map<string,Suite>();
  for(const row of world.query({read:[Name,Transform,MeshFilter]}).unwrap()) {
    const match=/^PDR\/P2R_VIP_[WE]_([WE]0[1-4])_LEAF_([01])(_LOWER_INSERT|_PANEL_SEAM)?$/.exec(row.get(Name).value);
    if(!match)continue;
    const [,id,index]=match;
    const suite=rooms.get(id)??{id,x:0,z:0,half:0,travel:0,fraction:0,target:false,holdSeconds:0,
      leaves:[1,-1].map(sign=>({sign,box:emptyBox(),parts:[]}))} as Suite;
    rooms.set(id,suite);
    const leaf=suite.leaves[Number(index)],base=Array.from(row.get(Transform).pos);
    leaf.parts.push({entity:row.entity,base});
    const pos=meshPositions(assets.read(row.get(MeshFilter).assetHandle).unwrap());
    if(!(pos instanceof Float32Array)||!pos.length)throw new Error('Missing suite panel positions: '+id);
    for(let i=0;i<pos.length;i+=3){
      const x=base[0]+pos[i],z=base[2]+pos[i+2],b=leaf.box;
      b.x0=Math.min(b.x0,x);b.x1=Math.max(b.x1,x);b.z0=Math.min(b.z0,z);b.z1=Math.max(b.z1,z);
    }
  }
  if(rooms.size!==4 || ['W04','W01','E01','E04'].some(id=>!rooms.has(id)))throw new Error('Incomplete four-suite floor plan: '+[...rooms.keys()].join(', '));
  for(const s of rooms.values()) {
    const [a,b]=s.leaves.map(leaf=>leaf.box);
    s.x=(Math.min(a.x0,b.x0)+Math.max(a.x1,b.x1))*.5;
    s.z=(a.z1+b.z0)*.5;
    s.half=(a.z1-b.z0)*.5;
    s.travel=s.half+.031;
    if(s.leaves.some(leaf=>leaf.parts.length!==3)||Math.abs(s.x)<17||s.half<1||s.half>1.3)
      throw new Error('Incomplete sliding doorway '+s.id);
    applyPose(world,s);
  }
  function nearest(p:ArrayLike<number>) {
    if(!onFloor(p))return;
    let distance=Infinity,selected:Suite|undefined;
    for(const s of rooms.values()) {
      const across=Math.abs(p[0]-s.x),along=Math.abs(p[2]-s.z),d=Math.hypot(across,along);
      if(across<=2.85 && along<=s.half+.48 && d<distance){distance=d;selected=s;}
    }
    return selected;
  }
  function state(s:Suite,p?:ArrayLike<number>):SuiteDoorReadout {
    return {label:s.id+' 包厢门',automatic:true,mounted:true,target:s.target,open:s.fraction===1,
      settled:s.fraction===Number(s.target),nearby:!!p,closingObstructed:!!p&&occupied(s,p),fraction:s.fraction};
  }
  return {
    nearby(p?:ArrayLike<number>){const s=p&&nearest(p);return s?state(s,p):undefined;},
    read(){return Array.from(rooms.values(),s=>({...state(s),id:s.id,x:s.x,z:s.z}));},
    replaceLeafVisuals(leafMesh:AssetHandle<'mesh'>,leafMaterials:readonly AssetHandle<'material'>[]){
      let upgradedLeaves=0,despawnedSubParts=0;
      for(const s of rooms.values()){
        for(const [leafIdx,leaf] of s.leaves.entries()){
          const mainPart=leaf.parts.find(part=>/_LEAF_[01]$/.test(world.get(part.entity,Name).unwrap().value))??leaf.parts[0];
          for(const part of leaf.parts){
            if(part.entity===mainPart.entity)continue;
            world.despawn(part.entity).unwrap();
            despawnedSubParts++;
          }
          const cx=(leaf.box.x0+leaf.box.x1)*.5;
          const cy=1.166;
          const cz=(leaf.box.z0+leaf.box.z1)*.5;
          const rot:[number,number,number,number]=leafIdx===0?[0,0,0,1]:[0,1,0,0];
          leaf.parts=[{entity:mainPart.entity,base:[cx,cy,cz],quat:rot}];
          world.set(mainPart.entity,Transform,{
            pos:[cx,cy,cz+leaf.sign*s.travel*s.fraction],
            quat:rot,
            scale:[1,1,1],
          }).unwrap();
          world.set(mainPart.entity,MeshFilter,{assetHandle:leafMesh}).unwrap();
          world.set(mainPart.entity,MeshRenderer,{materials:[...leafMaterials]}).unwrap();
          upgradedLeaves++;
        }
      }
      return {upgradedLeaves,despawnedSubParts};
    },
    advance(dt:number,p?:ArrayLike<number>){
      if(!p)return;
      const elapsed=clip(dt,0,.25);
      const sensed=nearest(p);
      for(const s of rooms.values()) {
        if(s===sensed || occupied(s,p)){
          s.target=true;
          s.holdSeconds=1.2;
        }else{
          s.holdSeconds=Math.max(0,s.holdSeconds-elapsed);
          s.target=s.holdSeconds>0;
        }
        if(s.fraction===Number(s.target))continue;
        const step=elapsed*1.5;
        const next=clip(s.fraction+(s.target?step:-step),0,1);
        if(p&&overlapsHeight(p)&&s.leaves.some(leaf=>
          distanceToBox(p,movingBox(leaf,s.travel,next))<radius &&
          distanceToBox(p,movingBox(leaf,s.travel,next))<distanceToBox(p,movingBox(leaf,s.travel,s.fraction))-1e-6)){
          if(!s.target)s.target=true;
          continue;
        }
        s.fraction=next;applyPose(world,s);
      }
    },
    constrain(p:ArrayLike<number>,delta:[number,number,number]){
      if(!overlapsHeight(p))return;
      const boxes:Box[]=[];
      for(const s of rooms.values()){
        if(s.fraction===1 || Math.abs(p[0]-s.x)>radius+.06+Math.abs(delta[0]) ||
           Math.abs(p[2]-s.z)>s.half*2+radius+.10+Math.abs(delta[2]))continue;
        for(const leaf of s.leaves)boxes.push(movingBox(leaf,s.travel,s.fraction));
      }
      if(boxes.length)constrainSuitePanels(p,delta,boxes);
    },
  };
}
