#define_import_path cyberpunk_pdr::baccarat_holo_beam_v2
#import forgeax_material::surface_v1::{SurfaceInput, SurfaceData}
#import forgeax_material::parameters::{material}

fn sq(x: f32) -> f32 {
  return x * x;
}

fn safe_pow(x: f32, p: f32) -> f32 {
  return pow(max(x, 1e-6), p);
}

// Coaxial 12-Petal Optical Projector Curtain Shader (`UV.x = petal width [0..1], UV.y = height [0..1]`):
// Concentrates luminous plasma at the recessed glass lens (`v -> 0`) and dissolves smoothly into air (`v -> 1`),
// matching the Black Sapphire warm rose-amber + cool spectral filament aesthetic!
fn evaluate_surface(input: SurfaceInput) -> SurfaceData {
  let rawN = normalize(input.vertexNormalWS);
  let vDir = normalize(input.viewDirectionWS);
  let n = select(-rawN, rawN, dot(rawN, vDir) >= 0.0);
  let t = input.frameTime;

  let u = clamp(input.uv0.x, 0.0, 1.0);
  let v = clamp(input.uv0.y, 0.0, 1.0);

  // Soft lateral Gaussian fade across each petal (`u = 0.5` center -> `0` at petal edges) + top/bottom fade
  let sideEnv = exp(-sq((u - 0.5) / 0.28)) * smoothstep(0.0, 0.12, u) * smoothstep(1.0, 0.88, u);
  let vertEnv = smoothstep(0.0, 0.06, v) * safe_pow(1.0 - v, 1.55);

  // Upward-streaming optical rays & cool spectral core filament
  let drift = sin(v * 8.5 - t * 3.4 + u * 4.2) * 0.08;
  let centerRay = exp(-sq((u - 0.5 - drift) / 0.11));
  let shimmer = 0.72 + 0.28 * sin(v * 22.0 - t * 5.2 + u * 9.0);

  // Avoid harsh silhouette edges at extreme grazing angle
  let grazingSoft = 0.35 + 0.65 * clamp(abs(dot(rawN, vDir)), 0.0, 1.0);

  let warmTint = material.accent.rgb;
  let coolTint = material.secondary.rgb;
  let beamColor = mix(warmTint, coolTint, clamp(centerRay * 0.68 * (1.0 - v * 0.5), 0.0, 1.0));

  let intensity = sideEnv * vertEnv * shimmer * grazingSoft;
  let emissive = beamColor * intensity * 0.58;

  return SurfaceData(vec3<f32>(0.0), n, 0.0, 1.0, emissive, 0.0, 1.0, 0.0, 0.80);
}
