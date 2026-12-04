#define_import_path cyberpunk_pdr::baccarat_holo_field_v2
#import forgeax_material::surface_v1::{SurfaceInput, SurfaceData}
#import forgeax_material::parameters::{material}

fn sq(x: f32) -> f32 {
  return x * x;
}

fn safe_pow(x: f32, p: f32) -> f32 {
  return pow(max(x, 1e-6), p);
}

fn hash21(p_in: vec2<f32>) -> f32 {
  var p3 = fract(vec3<f32>(p_in.xyx) * 0.1031);
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.x + p3.y) * p3.z);
}

// Black Sapphire Multi-Layer 3D Holographic Card & Gem Scan-Field Shader:
// - Inspired by CDPR Black Sapphire `hologram_v2` (250/m micro-scanlines + subpixel point-cloud + Fresnel rim)
// - Band-limited via `fwidth()` for zero moire; ~84% optically transparent so background remains clearly visible!
fn evaluate_surface(input: SurfaceInput) -> SurfaceData {
  let rawN = normalize(input.vertexNormalWS);
  let vDir = normalize(input.viewDirectionWS);
  let n = select(-rawN, rawN, dot(rawN, vDir) >= 0.0);
  let t = input.frameTime;

  let uv = clamp(input.uv0, vec2<f32>(0.0), vec2<f32>(1.0));
  let ndotv = clamp(abs(dot(rawN, vDir)), 0.0, 1.0);
  let fresnel = safe_pow(1.0 - ndotv, 2.6);

  // 1. Upward-drifting fine optical scanlines (`fwidth` anti-aliased)
  let fwY = max(fwidth(input.positionWS.y), 0.0002);
  let scanKeep = 1.0 - smoothstep(0.0018, 0.0065, fwY);
  let rawScan = 0.5 + 0.5 * sin(input.positionWS.y * 240.0 - t * 6.8);
  let scanLine = mix(0.55, 0.28 + 0.72 * rawScan, scanKeep);

  // 2. Crisp holographic point-cloud micro-matrix inside the card plane
  let gridScale = vec2<f32>(34.0, 50.0);
  let gCoord = uv * gridScale;
  let fwG = max(fwidth(gCoord.x), fwidth(gCoord.y));
  let dotKeep = 1.0 - smoothstep(0.22, 0.65, fwG);
  let cellFrac = fract(gCoord) - vec2<f32>(0.5);
  let cellId = floor(gCoord);
  let rnd = hash21(cellId);
  let dotMask = (1.0 - smoothstep(0.14, 0.28 + fwG * 0.4, length(cellFrac))) * (0.45 + 0.55 * sin(t * 2.8 + rnd * 6.28318));
  let pointCloud = mix(0.12, dotMask, dotKeep);

  // 3. Traveling diagonal holographic data-refresh sweep + subtle security guilloche wave
  let sweepPhase = fract(uv.y * 0.85 + uv.x * 0.22 - t * 0.38);
  let refreshBand = exp(-sq((sweepPhase - 0.5) * 8.5));
  let guilloche = 0.5 + 0.5 * sin(uv.x * 18.8495 + sin(uv.y * 12.566 + t * 1.1) * 1.6);

  // 4. Perimeter border framing glow inside card UV [0..1]
  let edgeDist = min(min(uv.x, 1.0 - uv.x), min(uv.y, 1.0 - uv.y));
  let borderGlow = exp(-edgeDist * 28.0) * 0.85 + exp(-abs(edgeDist - 0.055) * 75.0) * 0.45;

  let primaryTint = material.accent.rgb;
  let secondaryTint = material.secondary.rgb;
  let colorMix = clamp(refreshBand * 0.55 + fresnel * 0.35 + guilloche * 0.15, 0.0, 1.0);
  let holoTint = mix(primaryTint, secondaryTint, colorMix * 0.48);

  let energy = (
    0.16 * scanLine
    + 0.42 * pointCloud * (0.45 + 0.55 * refreshBand)
    + 0.38 * refreshBand * scanLine
    + 0.52 * borderGlow
    + 0.34 * fresnel
  );

  let emissive = holoTint * energy * 1.35;
  let alpha = clamp(0.06 + borderGlow * 0.20 + refreshBand * 0.08 + fresnel * 0.14 + pointCloud * 0.06, 0.06, 0.34);

  return SurfaceData(vec3<f32>(0.0), n, 0.0, 1.0, emissive, 0.0, alpha, 0.0, 0.80);
}
