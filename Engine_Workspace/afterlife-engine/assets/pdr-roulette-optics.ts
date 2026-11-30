import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {AssetHandle, MaterialRootAsset} from '@forgeax/engine/types';
import type {loadFixtureMeshes} from './pdr-fixtures-d051';

type FixtureMesh = Awaited<ReturnType<typeof loadFixtureMeshes>>['rows'][number];
type RGB = readonly [number,number,number];
type OpticalField = (u:number,v:number,phase:number)=>RGB;
const TAU = 2*Math.PI;
const FRAME_COUNT = 32;
const UPDATE_HZ = 12;

// Source colours observed in the Black Sapphire chip material: a blue-violet shade
// plus a distinct cyan point cloud. Keep both visible inside the cooler perimeter.
function chipField(u:number,v:number,phase:number):RGB {
  const sweep=.5+.5*Math.cos(TAU*(v+.12*u-phase));
  const band=sweep**14;
  const scan=.5+.5*Math.cos(TAU*(7*v+.31*u-2*phase));
  const columns=.5+.5*Math.cos(TAU*(12*u+.17*Math.sin(TAU*9*v)));
  const rows=.5+.5*Math.cos(TAU*(10*v+.22*u));
  const dots=(columns*rows)**3*(.26+.74*band);
  const violet=.5+.5*Math.cos(TAU*(.71*u-.38*v+phase));
  return [
    .040+.145*violet+.048*band,
    .048+.11*scan+.36*band+.43*dots,
    .34+.23*violet+.17*scan+.22*dots,
  ];
}

// Each optical curtain already has UV0 and an authored alpha fade. Native glTF
// UVs put the aperture at v=1. A narrow cool filament crosses the warm body,
// and two drifting bands break up the red-orange light toward its upper end.
function fanField(u:number,v:number,phase:number):RGB {
  const h=1-v;
  const drift=Math.sin(TAU*(1.48*h+.68*u-phase));
  const grain=.5+.5*Math.sin(TAU*(3.7*h-.52*u-2*phase)+.82*drift);
  const filament=.5+.5*Math.cos(TAU*(u-.48-.11*drift));
  const cool=filament**15*(.28+.70*(.5+.5*Math.cos(TAU*(h*.82-phase)))) *
    (.40+.60*v);
  const peach=(.25+.75*grain)*(.35+.65*v);
  const level=.62+.21*grain+.15*(.5+.5*drift);
  return [
    level*(.91-.82*cool),
    level*(.060+.31*peach+.48*cool),
    level*(.022+.126*peach+.83*cool),
  ];
}

function bakeField(width:number,height:number,field:OpticalField) {
  return Array.from({length:FRAME_COUNT},(_,step)=>{
    const data=new Uint8Array(width*height*4);
    for(let y=0;y<height;y++)for(let x=0;x<width;x++){
      const rgb=field((x+.5)/width,(y+.5)/height,step/FRAME_COUNT);
      const i=4*(x+y*width);
      for(let k=0;k<3;k++)data[i+k]=Math.round(255*Math.min(1,Math.max(0,rgb[k])));
      data[i+3]=255;
    }
    return data;
  });
}

export function installRouletteOptics(assets:AssetRegistry,chipMesh:FixtureMesh,fanMesh:FixtureMesh){
  const materials:AssetHandle<'material'>[]=[];
  const textures:AssetHandle<'texture'>[]=[];
  let sampler:AssetHandle<'sampler'>|undefined;
  let disposed=false;
  function dispose(){
    if(disposed)return;
    disposed=true;
    for(const handle of materials)assets.release(handle).unwrap();
    for(const handle of textures)assets.release(handle).unwrap();
    if(sampler!==undefined)assets.release(sampler).unwrap();
  }
  try{
    sampler=assets.create({kind:'sampler',minFilter:'linear',magFilter:'linear',mipmapFilter:'linear',
      addressModeU:'clamp-to-edge',addressModeV:'clamp-to-edge'}).unwrap();
    function texture(width:number,height:number,field:OpticalField){
      const frames=bakeField(width,height,field);
      const handle=assets.create({kind:'texture',shape:{viewDimension:'2d',extent:{width,height}},
        format:'rgba8unorm',colorSpace:'linear',mips:{kind:'generate'},data:frames[0]}).unwrap();
      textures.push(handle);
      return {handle,frames,binding:{texture:handle,sampler,coordinates:{set:0 as const}}};
    }
    const chip=texture(64,64,chipField);
    const fan=texture(24,48,fanField);
    type Values=MaterialRootAsset['values'];
    const patches:Record<string,Values>={
      RS_Ice_White_Luminous_Silhouette:{
        baseColor:[.06,.21,.67,1],emissive:[.075,.39,1],emissiveIntensity:1.48,
      },
      RS_Blue_Spectral_Echo:{
        baseColor:[.12,.035,.64,.65],emissive:[.15,.054,.85],emissiveIntensity:1.32,
      },
      RS_Azure_Transmitted_Scan_Field:{
        baseColor:[.20,.14,.39,.81],emissive:[1,1,1],emissiveIntensity:2.02,emissiveTexture:chip.binding,
      },
      RS_Rose_Amber_Projector_Curtain:{
        baseColor:[.24,.21,.19,.94],emissive:[1,1,1],emissiveIntensity:2.72,emissiveTexture:fan.binding,
      },
    };
    const copies=new Map<AssetHandle<'material'>,AssetHandle<'material'>>();
    function bind(row:FixtureMesh){
      const result=[...row.materials];
      for(const index of new Set(row.mesh.submeshes.map(part=>part.materialSlot))){
        const name=row.mesh.materialSlots[index].slotName;
        const patch=patches[name];
        if(!patch)throw new Error('Unrecognised roulette optical surface '+name);
        const original=row.materials[index];
        let material=copies.get(original);
        if(material===undefined){
          material=assets.copy(original).unwrap();
          materials.push(material);
          assets.update(material,{values:{...assets.read(material).unwrap().values,...patch}}).unwrap();
          copies.set(original,material);
        }
        result[index]=material;
      }
      return result;
    }
    const chipMaterials=bind(chipMesh);
    const fanMaterials=bind(fanMesh);
    let last=0;
    function tick(elapsed:number){
      if(disposed||!Number.isFinite(elapsed))return;
      const next=Math.floor(Math.max(0,elapsed)*UPDATE_HZ)%FRAME_COUNT;
      if(next===last)return;
      for(const field of [chip,fan])assets.update(field.handle,{data:field.frames[next]}).unwrap();
      last=next;
    }
    return {chipMaterials,fanMaterials,tick,dispose};
  } catch(error){dispose();throw error;}
}
