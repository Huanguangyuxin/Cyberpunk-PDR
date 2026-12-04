#define_import_path cyberpunk_pdr::bar_waterfall_caustics_v4
#import forgeax_material::surface_v1::{SurfaceInput, SurfaceData}

fn safe_pow(x: f32, p: f32) -> f32 {
  return pow(max(x, 1e-6), p);
}

// Smooth, broad refracted water-curtain caustic wash projected gently onto the dark floor
// (`d = 0.072 .. 0.480 m`) — feathered smoothly away from the kickplate so zero grainy dots appear!
fn soft_caustic_wave(p: vec2<f32>) -> f32 {
  let w1 = clamp(0.5 + 0.5 * sin(p.x * 2.8 + sin(p.y * 2.3) * 1.1), 0.0, 1.0);
  let w2 = clamp(0.5 + 0.5 * cos(p.x * 4.1 - p.y * 3.1 + cos(p.x * 1.7) * 0.9), 0.0, 1.0);
  return safe_pow(w1 * w2, 1.8);
}

fn evaluate_surface(input: SurfaceInput) -> SurfaceData {
  let t = input.frameTime;
  let u_m = input.uv0.x;
  let outFrac = clamp(input.uv0.y, 0.0, 1.0);

  // Soft 10cm inner feather (`0.06 .. 0.30`) avoids tight orange dots along the base of the copper plinth!
  let envIn = smoothstep(0.06, 0.30, outFrac);
  let envOut = safe_pow(1.0 - smoothstep(0.22, 1.0, outFrac), 1.8);
  let endFade = smoothstep(0.0, 0.45, u_m) * smoothstep(12.92, 12.45, u_m);
  let bayWave = 0.75 + 0.25 * sin(u_m * 3.98);

  let p1 = vec2<f32>(u_m * 2.2, outFrac * 2.4 - t * 0.48);
  let p2 = vec2<f32>(u_m * 3.1 + 1.9, outFrac * 2.9 - t * 0.36 + 0.7);
  let cSmooth = soft_caustic_wave(p1) * 0.55 + soft_caustic_wave(p2) * 0.45;

  let warmAmber = vec3<f32>(1.00, 0.72, 0.34);
  let coolCyan = vec3<f32>(0.32, 0.86, 1.00);
  let tint = mix(warmAmber, coolCyan, smoothstep(0.12, 0.55, outFrac));

  let energy = tint * cSmooth * envIn * envOut * endFade * bayWave * 0.13;
  let n = normalize(input.vertexNormalWS);
  return SurfaceData(vec3<f32>(0.0), n, 0.0, 1.0, energy, 1.0, 1.0, 0.0, 0.80);
}
