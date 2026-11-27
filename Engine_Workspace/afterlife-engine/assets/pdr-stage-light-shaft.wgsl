#define_import_path cyberpunk_pdr::stage_light_shaft_d189
#import forgeax_material::surface_v1::{SurfaceInput, SurfaceData}

// Visible scattering for the two real L24/L25 moving heads. The cone follows
// each fixture's optical origin, aim quaternion and on/off state; it is not a
// per-fixture volumetric-fog volume (the room mist stays a shared effect).
fn evaluate_surface(input: SurfaceInput) -> SurfaceData {
  let n = normalize(input.vertexNormalWS);
  let facing = max(dot(n, normalize(input.viewDirectionWS)), 0.);
  let t = clamp(input.uv0.y, 0., 1.);
  let lane = input.uv0.x;
  // Bright narrow core plus a wide soft halo: reads as light suspended in air
  // instead of a flat coloured panel, and feathers the cone silhouette.
  let halo = pow(facing, 1.6);
  let core = pow(facing, 4.5);
  let radial = .30 * halo + .70 * core;

  // Feathered ignition at the lens, then a long fade into the stage deck.
  let start = smoothstep(0., .12, t);
  let tail = 1. - smoothstep(.58, 1., t);
  let falloff = .50 + .50 * exp(-2.6 * t);
  // Faint longitudinal variation from the room mist; avoids a flat ribbon.
  let scatter = .92 + .08 * sin(t * 23. + lane * 5.);

  let glow = radial * start * tail * falloff * scatter;
  // Match the native spot colours: cold blue on L24, magenta on L25. The
  // magenta keeps the right-hand shaft distinct from the warm backdrop.
  let tint = mix(vec3<f32>(.26,.48,1.), vec3<f32>(1.,.16,.56), lane);
  return SurfaceData(vec3<f32>(0.),n,0.,1.,tint*glow*1.38,1.,1.,0.,0.);
}
