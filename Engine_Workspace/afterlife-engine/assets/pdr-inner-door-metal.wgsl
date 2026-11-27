#define_import_path cyberpunk_pdr::inner_door_metal
#import forgeax_material::surface_v1::{SurfaceInput, SurfaceData}
#import forgeax_material::parameters::{material, baseColorTexture, baseColorTexture_sampler, normalTexture, normalTexture_sampler, metallicRoughnessTexture, metallicRoughnessTexture_sampler}
#import forgeax_material::surface_sampling::{sampleSurfaceTexture, surfaceTextureFootprint}
#import forgeax_pbr::tbn::{decodeTangentSpaceNormalRg, scaleTangentSpaceNormal, applyTBN}
#import cyberpunk_pdr::inner_door_radiance::{innerDoorRadiance}

fn evaluate_surface(input: SurfaceInput) -> SurfaceData {
    let uv = input.uv0;
    let footprint = surfaceTextureFootprint(input, material.baseColorTextureCoordinatesTransform,
        material.baseColorTextureCoordinatesMetadata);
    let base = sampleSurfaceTexture(baseColorTexture, baseColorTexture_sampler, uv, footprint).rgb
             * material.baseColor.rgb * input.vertexColor.rgb;
    let orm = sampleSurfaceTexture(metallicRoughnessTexture, metallicRoughnessTexture_sampler, uv, footprint);
    let detail = sampleSurfaceTexture(normalTexture, normalTexture_sampler, uv, footprint).rg;
    let n = normalize(applyTBN(input.vertexNormalWS, input.tangentWS,
        scaleTangentSpaceNormal(decodeTangentSpaceNormalRg(detail), material.normalScale)));
    let v = normalize(input.viewDirectionWS);
    let ray = reflect(-v, n);
    let roughness = clamp(orm.g * material.roughness, .09, .80);
    let metallic = orm.b * material.metallic;
    let f0 = mix(vec3<f32>(.043), base, metallic);
    let fresnel = f0 + (1.0 - f0) * pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 5.);
    let incoming = innerDoorRadiance(input.positionWS,ray,roughness);
    let reflection = fresnel * incoming * orm.r;
    return SurfaceData(base,n,metallic,roughness,reflection,orm.r,1.,0.,0.);
}
