import {Materials} from '@forgeax/engine/render';
import {nativeFloorGuid} from './pdr-native-floor-assets';

// Formally imported Rear terrazzo/basalt maps. UV0 and the authored grain scale
// are shared with the Blender source; the shader shades only the paving joints.
const finishes = [
  {slot:'Rear terrazzo',key:'terrazzo',color:[.26,.245,.225,1],roughness:.77,normalScale:.26,repeat:1.6,
    albedo:'01a1f2e9-bfb6-74b1-bdd7-e5f5d6b9f0bf',normal:'01a1f2e9-bfb6-74b1-bdd7-e5f4b8d55529',orm:'01a1f2e9-bfb6-74b1-bdd7-e5f67aa9ed18'},
  {slot:'Rear basalt',key:'basalt',color:[.32,.30,.285,1],roughness:.72,normalScale:.34,repeat:.70,
    albedo:'01a1f2e9-bfb6-74b1-bdd7-e5f8bcc382aa',normal:'01a1f2e9-bfb6-74b1-bdd7-e5f7e4c1d5ad',orm:'01a1f2e9-bfb6-74b1-bdd7-e5f9e9ac5a47'},
];
const assetKey=(key:string)=>'material/foyer-paving/'+key;
export const foyerPavingRefs=()=>Object.fromEntries(finishes.map(f=>[f.slot,{$asset:nativeFloorGuid(assetKey(f.key))}]));
export function foyerPavingAssets(){
  const binding=(texture:string)=>({texture,sampler:nativeFloorGuid('sampler/native-floor-d186'),coordinates:{set:0}});
  return Object.fromEntries(finishes.map(f=>[assetKey(f.key),Materials.standard({
    surfaceModule:'cyberpunk_pdr::foyer_stone_paving',
    parameters:[
      {name:'baseColor',type:'color',colorSpace:'linear'},{name:'roughness',type:'f32'},
      {name:'ior',type:'f32'},{name:'specular',type:'f32'},{name:'normalScale',type:'vec2'},
      {name:'textureMetres',type:'f32'},{name:'baseColorTexture',type:'texture'},
      {name:'normalTexture',type:'texture'},{name:'metallicRoughnessTexture',type:'texture'},
    ],
    values:{baseColor:f.color,roughness:f.roughness,normalScale:[f.normalScale,f.normalScale],ior:1.5,specular:.5,
      textureMetres:f.repeat,baseColorTexture:binding(f.albedo),normalTexture:binding(f.normal),
      metallicRoughnessTexture:binding(f.orm)},
  })]));
}
