import {Materials} from '@forgeax/engine/render';
import {RenderQueue} from '@forgeax/engine/types';
import {nativeFloorGuid} from './pdr-native-floor-assets';

// Original colour, packed roughness/metalness and detail normal maps for each finish.
const channels: Record<string, readonly [string,string,string]> = {
  'Inner | Anodised graphite': ['01a21108-aa95-7b0b-97eb-9f098750ac36', '01a21108-aa95-7b0b-97eb-9f0a175893bf', '01a21108-aa95-7b0b-97eb-9f0874d6d02f'],
  'Inner | Champagne bronze': ['01a21108-aa95-7b0b-97eb-9f0c4b123a96', '01a21108-aa95-7b0b-97eb-9f0d26e69411', '01a21108-aa95-7b0b-97eb-9f0b0fed69a5'],
  'Inner | Polished bevel': ['01a21108-aa95-7b0b-97eb-9f0fe7b4c7d1', '01a21108-aa95-7b0b-97eb-9f10801c45bb', '01a21108-aa95-7b0b-97eb-9f0e75abc718'],
  'Inner | Shoe plate': ['01a21108-aa95-7b0b-97eb-9f1585809cf8', '01a21108-aa95-7b0b-97eb-9f16d4cb775b', '01a21108-aa95-7b0b-97eb-9f14ca62d9bf'],
  'Inner | Smoke laminate': ['01a21108-aa95-7b0b-97eb-9f129fef6a69', '01a21108-aa95-7b0b-97eb-9f13d5db352b', '01a21108-aa95-7b0b-97eb-9f11176744df'],
};
const sampler = '01a21108-aa95-7b0b-97eb-9f1af162d7de';
const key = (slot: string) => 'material/inner-door/' + slot.slice(8).toLowerCase().replaceAll(' ','-');
export const innerFinishRefs = () => Object.fromEntries(Object.keys(channels).map(slot => [slot,{$asset:nativeFloorGuid(key(slot))}]));

export function innerFinishAssets() {
  const binding = (texture:string) => ({texture,sampler,coordinates:{set:0 as const}});
  return Object.fromEntries(Object.entries(channels).map(([slot,[base,orm,normal]]) => {
    const glass = slot === 'Inner | Smoke laminate';
    const material = Materials.standard({
      surfaceModule: glass ? 'cyberpunk_pdr::inner_door_glass' : 'cyberpunk_pdr::inner_door_metal',
      parameters:[
        {name:'baseColor',type:'color',colorSpace:'linear'}, {name:'roughness',type:'f32'},
        {name:'metallic',type:'f32'}, {name:'ior',type:'f32'}, {name:'specular',type:'f32'},
        {name:'normalScale',type:'vec2'}, {name:'baseColorTexture',type:'texture'},
        {name:'metallicRoughnessTexture',type:'texture'}, {name:'normalTexture',type:'texture'},
      ],
      values:{baseColor:[1,1,1,1],roughness:1,metallic:1,ior:1.53,specular:1,
        normalScale:[.75,.75],baseColorTexture:binding(base),metallicRoughnessTexture:binding(orm),normalTexture:binding(normal)},
      ...(glass ? {queue:RenderQueue.Transparent,renderState:{cullMode:'back' as const,depthWriteEnabled:false,blend:{
        color:{srcFactor:'src-alpha' as const,dstFactor:'one-minus-src-alpha' as const,operation:'add' as const},
        alpha:{srcFactor:'one' as const,dstFactor:'one-minus-src-alpha' as const,operation:'add' as const},
      }}} : {}),
    });
    return [key(slot),glass ? {...material,passes:material.passes!.filter(p=>p.name==='forward')} : material];
  }));
}
