#define_import_path cyberpunk_pdr::street_solid_finish
#import forgeax_material::surface_v1::{SurfaceInput, SurfaceData}
#import forgeax_material::parameters::{material, baseColorTexture, baseColorTexture_sampler, normalTexture, normalTexture_sampler, metallicRoughnessTexture, metallicRoughnessTexture_sampler}
#import forgeax_material::surface_sampling::{sampleSurfaceTexture, surfaceTextureFootprint}
#import forgeax_pbr::tbn::{decodeTangentSpaceNormalRg, scaleTangentSpaceNormal, applyTBN}
#import cyberpunk_pdr::street_fixture_reflections::{streetFixtureRadiance}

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
    var incoming = streetFixtureRadiance(input.positionWS, ray, roughness);
    if (metallic < .10) {
        // The rubbed basalt has two microfacet populations. The polish resolves
        // the tube, while the less polished grains retain a wider, fainter tail.
        // Calibrated to the white-hot glass rods on the existing jambs at EV .56.
        let broad = streetFixtureRadiance(input.positionWS, ray, min(.51,roughness + .21));
        incoming = 3.8 * mix(incoming,broad,.24);
    }
    let reflection = fresnel * incoming * orm.r;
    return SurfaceData(base,n,metallic,roughness,reflection,orm.r,1.,0.,0.);
}
