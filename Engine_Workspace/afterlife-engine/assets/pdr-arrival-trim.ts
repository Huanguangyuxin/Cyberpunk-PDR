import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle,World} from '@forgeax/engine/ecs';
import {packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {Materials,MeshFilter,MeshRenderer} from '@forgeax/engine/render';
import {Name,Transform} from '@forgeax/engine/scene';
import type {AssetHandle} from '@forgeax/engine/types';

type Vec2=[number,number];
type Vec3=[number,number,number];
type Finish='bronze'|'lacquer'|'flute';
type Batch={position:number[];normal:number[];uv:number[];tangent:number[];indices:number[]};
const finishes:Finish[]=['lacquer','bronze','flute'];
const empty=():Batch=>({position:[],normal:[],uv:[],tangent:[],indices:[]});
const sub=(a:Vec3,b:Vec3):Vec3=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
const dot=(a:Vec3,b:Vec3)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const cross=(a:Vec3,b:Vec3):Vec3=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const unit=(p:Vec3):Vec3=>{const length=Math.hypot(...p);return [p[0]/length,p[1]/length,p[2]/length];};

/** All sections below are convex. Split caps and edges to preserve hard sheet-metal folds. */
function extrude(batch:Batch,outline:Vec2[],map:(a:number,b:number,t:number)=>Vec3){
  const rings=[0,1].map(t=>outline.map(p=>map(p[0],p[1],t)));
  const center:Vec3=[0,0,0];
  for(const p of rings.flat())for(let k=0;k<3;k++)center[k]+=p[k]/(outline.length*2);
  function face(points:Vec3[]){
    let normal=cross(sub(points[1],points[0]),sub(points[2],points[0]));
    if(dot(normal,sub(points[0],center))<0){points=points.slice().reverse();normal=cross(sub(points[1],points[0]),sub(points[2],points[0]));}
    normal=unit(normal);
    const tangent=unit(sub(points[1],points[0])),bitangent=cross(normal,tangent);
    const first=batch.position.length/3;
    for(const p of points){
      batch.position.push(...p);batch.normal.push(...normal);batch.tangent.push(...tangent,1);
      batch.uv.push(dot(p,tangent),dot(p,bitangent));
    }
    for(let i=1;i<points.length-1;i++)batch.indices.push(first,first+i,first+i+1);
  }
  for(const ring of rings)face(ring);
  for(let i=0;i<outline.length;i++){
    const next=(i+1)%outline.length;
    face([rings[0][i],rings[0][next],rings[1][next],rings[1][i]]);
  }
}

function arrivalGeometry(){
  const b:Record<Finish,Batch>={bronze:empty(),lacquer:empty(),flute:empty()};
  const relief=(finish:Finish,profile:Vec2[],z:number,depth:number,side:number)=>
    extrude(b[finish],profile,(x,y,t)=>[side*x,y,z+t*depth]);
  // The street portal owns these side casings. The inner doorway has a separately authored double-sided frame.
  {
    const z=3.884, inner=1.69, w=.72, head=2.936;
    for(const s of [-1,1]){
      relief('lacquer',[[inner,.029],[inner+w,.029],[inner+w,head-.25],[inner+w-.26,head+.075],
        [inner,head+.075]],z,.080,s);
      relief('bronze',[[inner+.032,.035],[inner+.155,.035],[inner+.155,head-.21],[inner+.032,head-.05]],z+.080,.041,s);
      relief('flute',[[inner+.174,.221],[inner+w-.069,.221],[inner+w-.069,head-.33],
        [inner+.174,head-.16]],z+.082,.027,s);
      // Shallow splayed reeds change width and where they end as the visitor walks past.
      for(let j=0;j<3;j++){
        const a=inner+.215+j*.088,top=head-.32-j*.101;
        relief('bronze',[[a,.282],[a+.033,.305],[a+.033,top-.05],[a,top]],z+.111,.018,s);
      }
      relief('bronze',[[inner+.011,.031],[inner+w-.010,.031],[inner+w-.010,.139],[inner+.011,.176]],z+.083,.032,s);
      relief('lacquer',[[0,head+.015],[inner,head+.015],[inner+.25,head+.136],[0,head+.136]],z,.085,s);
      relief('bronze',[[0,head+.04],[inner-.042,head+.04],[inner+.011,head+.072],[0,head+.072]],z+.086,.022,s);
    }
  }
  // A six-metre vestibule has two walls at x=±3.0. The fan folds sit above its existing low guide lights.
  for(const side of [-1,1]){
    for(let j=0;j<4;j++){
      const start=4.12+j*.618,end=start+.599,peak=2.41+j*.085;
      const panel:Vec2[]=[[start,.35],[end,.35],[end,peak+.11],[start+.16,peak+.11],[start,peak-.09]];
      extrude(b.lacquer,panel,(z,y,t)=>[side*(2.998-.049*t),y,z]);
      const blade:Vec2[]=[[start+.035,.47],[start+.255,.57],[end-.03,peak-.045],[end-.23,peak-.045]];
      extrude(b[j%2?'bronze':'flute'],blade,(z,y,t)=>[side*(2.947-.043*t),y,z]);
    }
  }
  // Floor diagonal marquetry ribbons removed (R6 bugfix: eliminated stray cyan/gold
  // diagonal floor stripe across the foyer basalt stone floor).
  return b;
}

export function mountArrivalTrim(world:World,assets:AssetRegistry){
  const owned:AssetHandle<'mesh'|'material'>[]=[],entities:EntityHandle[]=[];
  const meshes=arrivalGeometry();
  const palette:Record<Finish,Parameters<typeof Materials.standard>[0]>={
    lacquer:{baseColor:[.055,.028,.033,1],metallic:.30,roughness:.38,emissive:[.015,.006,.008],emissiveIntensity:.44},
    bronze:{baseColor:[.44,.265,.12,1],metallic:.76,roughness:.29,emissive:[.08,.045,.021],emissiveIntensity:.47},
    flute:{baseColor:[.13,.12,.102,1],metallic:.69,roughness:.36,emissive:[.026,.022,.019],emissiveIntensity:.54},
  };
  let triangles=0;
  const dispose=()=>{while(entities.length)world.despawn(entities.pop()!).unwrap();while(owned.length)assets.release(owned.pop()!).unwrap();};
  try{
    for(const finish of finishes){
      const src=meshes[finish],vertexCount=src.position.length/3;
      if(!vertexCount||!src.indices.length)continue;
      const aabb=new Float32Array([Infinity,Infinity,Infinity,-Infinity,-Infinity,-Infinity]);
      for(let i=0;i<src.position.length;i++){
        const axis=i%3,p=src.position[i];aabb[axis]=Math.min(aabb[axis],p);aabb[axis+3]=Math.max(aabb[axis+3],p);
      }
      const attributes={position:Float32Array.from(src.position),normal:Float32Array.from(src.normal),
        tangent:Float32Array.from(src.tangent),uv:Float32Array.from(src.uv),uv1:new Float32Array(vertexCount*2)};
      const {vertices}=packInterleavedVertexAttributes(attributes,vertexCount).unwrap();
      const material=assets.create(Materials.standard(palette[finish])).unwrap();owned.push(material);
      const mesh=assets.create({kind:'mesh',attributes,vertices,indices:Uint32Array.from(src.indices),aabb,
        submeshes:[{indexOffset:0,indexCount:src.indices.length,vertexCount,topology:'triangle-list',materialSlot:0}],
        materialSlots:[{slotName:'Arrival '+finish,defaultMaterial:material}]}).unwrap();owned.push(mesh);
      entities.push(world.spawn({component:Name,data:{value:'PDR/Arrival/'+finish}},
        {component:Transform,data:{}},{component:MeshFilter,data:{assetHandle:mesh}},
        {component:MeshRenderer,data:{materials:[material]}}).unwrap());
      triangles+=src.indices.length/3;
    }
  }catch(error){dispose();throw error;}
  return {read:()=>({groups:entities.length,triangles,innerDoorClearM:2.20,streetDoorClearM:3.18,westInlayEnd:[-9.75,-4.65]}),dispose};
}
