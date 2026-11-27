#define_import_path cyberpunk_pdr::inner_door_glass
#import forgeax_material::surface_v1::{SurfaceInput, SurfaceData}
#import forgeax_material::parameters::{material, baseColorTexture, baseColorTexture_sampler, normalTexture, normalTexture_sampler, metallicRoughnessTexture, metallicRoughnessTexture_sampler}
#import forgeax_material::surface_sampling::{sampleSurfaceTexture, surfaceTextureFootprint}
#import forgeax_pbr::tbn::{decodeTangentSpaceNormalRg, scaleTangentSpaceNormal, applyTBN}
#import cyberpunk_pdr::inner_door_radiance::{innerDoorRadiance}

fn evaluate_surface(input: SurfaceInput) -> SurfaceData {
    let uv = input.uv0;
    let footprint = surfaceTextureFootprint(input,material.baseColorTextureCoordinatesTransform,material.baseColorTextureCoordinatesMetadata);
    let laminate = sampleSurfaceTexture(baseColorTexture,baseColorTexture_sampler,uv,footprint);
    let rough = sampleSurfaceTexture(metallicRoughnessTexture,metallicRoughnessTexture_sampler,uv,footprint).g;
    let rg = sampleSurfaceTexture(normalTexture,normalTexture_sampler,uv,footprint).rg;
    let normal = normalize(applyTBN(input.vertexNormalWS,input.tangentWS,
        scaleTangentSpaceNormal(decodeTangentSpaceNormalRg(rg),vec2<f32>(.62))));
    let v = normalize(input.viewDirectionWS);
    let n = faceForward(normal,-v,normal);
    let cosine = max(dot(n,v),.02);
    let f = .047 + .953 * pow(1.-cosine,5.);
    let absorption = 1.-exp(-(.25 + .75*laminate.a) / max(.32,cosine));
    let alpha = clamp(absorption + (1.-absorption)*f,.04,.95);
    let reflected = innerDoorRadiance(input.positionWS,reflect(-v,n),max(.065,.62*rough));
    let tint = mix(vec3<f32>(.012,.051,.054),laminate.rgb,.22);
    return SurfaceData(tint,n,0.,max(.065,rough),reflected*f/alpha,1.,alpha,0.,0.);
}
