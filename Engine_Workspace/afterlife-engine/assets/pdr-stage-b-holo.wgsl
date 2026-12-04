#define_import_path cyberpunk_pdr::stage_b_holo
#import forgeax_material::surface_v1::{SurfaceInput, SurfaceData}
#import forgeax_material::parameters::{material}

fn holo_hash(n: f32) -> f32 {
  return fract(sin(n * 127.1 + 311.7) * 43758.5453);
}

// Authentic real-time 3D Cyberpunk hologram shader (additive forward pass):
// - View-dependent Fresnel rim lighting (bright glowing edges, transparent interior)
// - World-space flowing horizontal scanlines driven natively by `input.frameTime` (zero JS uniform updates!)
// - Occasional horizontal digital glitch slices & subtle high-frequency flicker
fn evaluate_surface(input: SurfaceInput) -> SurfaceData {
  let n = normalize(input.vertexNormalWS);
  let v = normalize(input.viewDirectionWS);
  let t = input.frameTime;
  let wy = input.positionWS.y;

  // 1. Fresnel rim: edges glow intensely while facing interior remains nearly transparent
  let ndotv = clamp(abs(dot(n, v)), 0.0, 1.0);
  let fresnel = pow(1.0 - ndotv, 2.75);
  let silhouette = clamp(fresnel * 1.15 + 0.055, 0.0, 1.0);

  // 2. World-space moving horizontal scanlines (consistent across all 3D sculptural meshes & rings)
  let fineScan = 0.45 + 0.55 * (0.5 + 0.5 * sin(wy * 96.0 - t * 6.5));
  let bandWave = exp(-pow(fract(wy * 0.65 - t * 0.28) - 0.5, 2.0) * 75.0);

  // 3. Slice-based horizontal digital glitch pulse
  let timeSlice = floor(t * 7.5);
  let sliceId = floor(wy * 11.0 + timeSlice);
  let glitch = step(0.92, holo_hash(sliceId)) * 0.85;

  // 4. Subtle electronic flicker
  let flicker = 0.88 + 0.12 * holo_hash(floor(t * 24.0));

  // Primary electric color on Fresnel body, secondary hot accent on sharp rim & glitch slices
  let tint = mix(material.accent.rgb, material.secondary.rgb, clamp(fresnel * 0.75 + glitch * 0.6, 0.0, 1.0));
  let energy = (silhouette * fineScan + bandWave * 0.35 + glitch * 0.45) * flicker * 1.45;
  let emissive = tint * energy;

  // Pure additive light emission (baseColor = 0, no opaque milky card!)
  return SurfaceData(vec3<f32>(0.0), n, 0.0, 1.0, emissive, 1.0, 1.0, 0.0, 0.0);
}
