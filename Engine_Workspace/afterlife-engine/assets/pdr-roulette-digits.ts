// Four-place segmented amount readouts on the two east-facing roulette readers.
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {Materials, MeshFilter, MeshRenderer, ShadowParticipation, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import type {AssetHandle, MeshAsset} from '@forgeax/engine/types';

type Table = 0 | 1;
type Endpoints = readonly [number,number,number,number];

// Coordinates are on the screen in metres. A–G are the conventional seven segments.
const h=.0175, w=.0105, gap=.0010, halfStroke=.00145;
const strokes: Record<string, Endpoints> = {
  A:[-w+gap,h,w-gap,h], B:[w,gap,w,h-gap], C:[w,-h+gap,w,-gap],
  D:[-w+gap,-h,w-gap,-h], E:[-w,-h+gap,-w,-gap], F:[-w,gap,-w,h-gap],
  G:[-w+gap,0,w-gap,0],
};
const numerals=['ABCDEF','BC','ABDEG','ABCDG','BCFG','ACDFG','ACDEFG','ABC','ABCDEFG','ABCDFG'];
const screenZ=[-3.35,-10.25] as const;
const digitPitch=.031;
const screenY=.938;
// The glass surface at -8.912 faces +X. Inlay the glyphs 1.5 mm above it.
const screenX=-8.912+.0015;

function glyph(active:string, material:AssetHandle<'material'>):MeshAsset {
  const positions:number[]=[], normals:number[]=[], tangents:number[]=[], uv:number[]=[], indices:number[]=[];
  for(const segment of active) {
    const [x0,y0,x1,y1]=strokes[segment];
    const length=Math.hypot(x1-x0,y1-y0);
    const ux=(x1-x0)/length, uy=(y1-y0)/length;
    const start=positions.length/3;
    // Six-point LED emitters with mitred tips leave a dark joint at each bend.
    const corners=[
      [0,0],[halfStroke,-halfStroke],[length-halfStroke,-halfStroke],
      [length,0],[length-halfStroke,halfStroke],[halfStroke,halfStroke],
    ];
    for(const [along,across] of corners) {
      const right=x0+ux*along-uy*across, up=y0+uy*along+ux*across;
      positions.push(0,up,-right);
      normals.push(1,0,0);
      tangents.push(0,0,-1,1);
      uv.push(right/.026+.5,up/.04+.5);
    }
    for(let i=1;i<corners.length-1;i++)indices.push(start,start+i,start+i+1);
  }
  const attributes={position:Float32Array.from(positions),normal:Float32Array.from(normals),
    tangent:Float32Array.from(tangents),uv:Float32Array.from(uv)};
  const vertexCount=positions.length/3;
  const {vertices}=packInterleavedVertexAttributes(attributes,vertexCount).unwrap();
  return {kind:'mesh',attributes,vertices,indices:Uint32Array.from(indices),
    aabb:Float32Array.from([-.0001,-h-halfStroke,-w-halfStroke,.0001,h+halfStroke,w+halfStroke]),
    submeshes:[{topology:'triangle-list',materialSlot:0,indexOffset:0,indexCount:indices.length,vertexCount}],
    materialSlots:[{slotName:'Amber settlement display',defaultMaterial:material}]};
}

function amountText(value:number):string {
  if(!Number.isInteger(value)||value<0||value>9999)throw new RangeError('Settlement display needs an integer from 0 to 9999');
  return String(value).padStart(4,'0');
}

export function installRouletteDigits(world:World,assets:AssetRegistry,initial:readonly [number,number]=[0,0]) {
  const amounts=initial.map(amountText);
  const projected:EntityHandle[]=[];
  const glyphs:AssetHandle<'mesh'>[]=[];
  const cells:[EntityHandle[],EntityHandle[]]=[[],[]];
  const material=assets.create(Materials.standard({baseColor:[.10,.047,.008,1],metallic:0,roughness:.65,
    specular:.12,emissive:[1,.52,.16],emissiveIntensity:1.7})).unwrap();
  let disposed=false;
  const dispose=()=>{
    if(disposed)return;
    disposed=true;
    for(const entity of projected)world.despawn(entity).unwrap();
    for(const row of cells)for(const entity of row)world.despawn(entity).unwrap();
    for(const mesh of glyphs)assets.release(mesh).unwrap();
    assets.release(material).unwrap();
  };
  try {
    for(const active of numerals)glyphs.push(assets.create(glyph(active,material)).unwrap());
    for(const table of [0,1] as const)for(let column=0;column<4;column++) {
      const z=screenZ[table]+(1.5-column)*digitPitch;
      const handle=glyphs[Number(amounts[table][column])];
      cells[table].push(world.spawn(
        {component:Name,data:{value:'PDR/RouletteAmount/'+(table+1)+'/'+(column+1)}},
        {component:Transform,data:{pos:[screenX,screenY,z]}},
        {component:MeshFilter,data:{assetHandle:handle}},
        {component:MeshRenderer,data:{materials:[material]}},
        {component:ShadowParticipation,data:{cast:false,receive:false}},
      ).unwrap());
    }
  } catch(error){dispose();throw error;}
  return {
    project:(name:string,value:number,centre:readonly number[],visible:boolean)=>{
      const text=String(value);
      const entities:EntityHandle[]=[];
      for(let i=0;i<text.length;i++) {
        const entity=world.spawn(
          {component:Name,data:{value:'PDR/RouletteAmount/'+name+'/'+i}},
          {component:Transform,data:{pos:[centre[0],centre[1],centre[2]+((text.length-1)/2-i)*digitPitch]}},
          {component:Visibility,data:{state:visible?VisibilityStateValue.inherited:VisibilityStateValue.hidden}},
          {component:MeshFilter,data:{assetHandle:glyphs[Number(text[i])]}},
          {component:MeshRenderer,data:{materials:[material]}},
          {component:ShadowParticipation,data:{cast:false,receive:false}},
        ).unwrap();
        projected.push(entity);
        entities.push(entity);
      }
      return (show:boolean)=>{
        if(show===visible)return;
        for(const entity of entities)world.set(entity,Visibility,{state:show?VisibilityStateValue.inherited:VisibilityStateValue.hidden}).unwrap();
        visible=show;
      };
    },
    update:(table:Table,value:number)=>{
      const next=amountText(value);
      if(next===amounts[table])return;
      for(let i=0;i<4;i++)if(next[i]!==amounts[table][i]){
        world.set(cells[table][i],MeshFilter,{assetHandle:glyphs[Number(next[i])]}).unwrap();
      }
      amounts[table]=next;
    },
    read:()=>({amounts:[...amounts],centres:screenZ.map(z=>[screenX,screenY,z]),glyphMeshes:glyphs.length}),
    dispose,
  };
}
