#define_import_path cyberpunk_pdr::inner_door_radiance
#import cyberpunk_pdr::street_fixture_reflections::{streetFixtureRadiance}

// The front glazing looks back at the two illuminated street vestibule frames.
// The reverse looks into the blue stage wash. The direction changes with the leaf.
fn innerDoorRadiance(p: vec3<f32>, ray: vec3<f32>, roughness: f32) -> vec3<f32> {
    let vestibule = smoothstep(-.40,.45,ray.z);
    let wall = .35 + .65 * (1.-abs(ray.y));
    let wash = mix(vec3<f32>(.26,.33,.44),vec3<f32>(.79,.53,.32),vestibule) * wall;
    let shafts = streetFixtureRadiance(p,ray,roughness);
    return wash + shafts;
}
