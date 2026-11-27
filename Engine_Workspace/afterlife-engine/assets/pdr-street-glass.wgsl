#define_import_path cyberpunk_pdr::street_smoked_glass
#import forgeax_material::surface_v1::{SurfaceInput, SurfaceData}
#import cyberpunk_pdr::street_fixture_reflections::{streetFixtureRadiance}

fn evaluate_surface(input: SurfaceInput) -> SurfaceData {
    let v = normalize(input.viewDirectionWS);
    let n = faceForward(normalize(input.vertexNormalWS), -v, normalize(input.vertexNormalWS));
    let cosine = clamp(dot(n,v), 0.0, 1.0);
    let fresnel = .044 + .956 * pow(1.0 - cosine, 5.);
    let reflected = streetFixtureRadiance(input.positionWS, reflect(-v,n), .095);
    // A thin smoked laminate transmits the real, recessed frame. Its path
    // length increases at oblique incidence. Use straight-alpha compositing.
    let absorption = 1.0 - exp(-.27 / max(.4,cosine));
    let alpha = clamp(absorption + (1.-absorption)*fresnel,.04,.90);
    let reflectedLight = reflected * (fresnel / alpha);
    return SurfaceData(vec3<f32>(.028,.037,.040),n,.0,.105,reflectedLight,1.,alpha,0.,0.);
}
