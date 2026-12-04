#define_import_path cyberpunk_pdr::mimetic_water_curtain_v10
#import forgeax_material::surface_v1::{SurfaceInput, SurfaceData}
#import forgeax_material::parameters::{material, baseColorTexture, baseColorTexture_sampler, normalTexture, normalTexture_sampler}
#import forgeax_material::surface_sampling::{sampleSurfaceTexture, surfaceTextureFootprint}
#import forgeax_pbr::tbn::{decodeTangentSpaceNormalRg, applyTBN}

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

fn vnoise2(p: vec2<f32>) -> f32 {
  let i = floor(p);
  let f = fract(p);
  let u = f * f * (3.0 - 2.0 * f);
  let a = hash21(i);
  let b = hash21(i + vec2<f32>(1.0, 0.0));
  let c = hash21(i + vec2<f32>(0.0, 1.0));
  let d = hash21(i + vec2<f32>(1.0, 1.0));
  return a + (b - a) * u.x + (c - a) * u.y + (a - b - c + d) * u.x * u.y;
}

fn fbm2(p: vec2<f32>) -> f32 {
  return vnoise2(p) * 0.58
       + vnoise2(p * vec2<f32>(2.05, 2.03) + vec2<f32>(13.7, 7.1)) * 0.28
       + vnoise2(p * vec2<f32>(4.11, 4.07) + vec2<f32>(29.3, 19.9)) * 0.14;
}

// Smooth, shallow asymmetric Kapitza sheet ripple (gentle 2-3 ripples per 62cm height, never stepped stairs!)
fn soft_kapitza(pw_in: f32) -> f32 {
  let pw = fract(pw_in);
  return (1.0 - exp(-(1.0 - pw) * 9.5)) * safe_pow(pw, 3.2) * 2.1;
}

fn blend_rnm(n1: vec3<f32>, n2: vec3<f32>) -> vec3<f32> {
  let t = n1 + vec3<f32>(0.0, 0.0, 1.0);
  let u = n2 * vec3<f32>(-1.0, -1.0, 1.0);
  return normalize(t * dot(t, u) - u * t.z);
}

// Exact distance to nearest vertical bronze mullion in world meters `u_m` -> damps oblique screen-space refraction smear!
fn mullion_edge_damp(u_m: f32) -> f32 {
  var d = abs(u_m - 0.0);
  d = min(d, abs(u_m - 1.5769));
  d = min(d, abs(u_m - 3.1539));
  d = min(d, abs(u_m - 4.7308));
  d = min(d, abs(u_m - 6.3078));
  d = min(d, abs(u_m - 7.8847));
  d = min(d, abs(u_m - 9.4617));
  d = min(d, abs(u_m - 10.0304));
  d = min(d, abs(u_m - 11.4754));
  d = min(d, abs(u_m - 12.9204));
  return smoothstep(0.016, 0.056, d);
}

// Flute-Guided Vertical Laminar/Rivulet Flow (85% vertical dominance + 15% sparse soft crescent ripples):
fn eval_liquid_thickness(u: f32, fg: f32, t: f32) -> vec2<f32> {
  // 1. Irregular weir-fed vertical water cords guided along 26mm basalt flutes (30:1 vertical stretch!)
  let weirFeed = vnoise2(vec2<f32>(u * 11.5 + 1.7, fg * 0.18 - t * 0.15)) * 0.60
               + vnoise2(vec2<f32>(u * 25.0 + 9.1, fg * 0.30 - t * 0.24)) * 0.40;
  // Sub-millimeter liquid wander (+/- 3mm) so streams stay vertical and never chop the flutes!
  let uWand = u + (vnoise2(vec2<f32>(u * 14.0, fg * 1.4 - t * 0.72)) - 0.5) * 0.0055;

  let fluteGuide = 0.5 + 0.5 * cos((uWand / 0.026) * 6.2831853);
  let cordMask = smoothstep(0.36, 0.74, weirFeed) * (0.62 + 0.38 * fluteGuide);

  // Fast downward-streaming elongated vertical liquid pulses
  let vStreamA = fbm2(vec2<f32>(uWand * 36.0, fg * 1.15 - t * 1.38));
  let vStreamB = fbm2(vec2<f32>(uWand * 74.0 + 9.4, fg * 1.95 - t * 2.05));
  let cordSwell = cordMask * (0.42 + 0.86 * vStreamA) * (0.48 + 0.76 * vStreamB);

  // 2. SPARSE, GENTLE Crescent Sheet Ripples (~2.3 waves per 62cm height, gated to ~35% coverage!)
  let cellBlend = clamp((vnoise2(vec2<f32>(uWand * 5.8 + 3.4, fg * 0.9 - t * 0.36)) - 0.28) / 0.44, 0.0, 1.0);
  let bowA = (vnoise2(vec2<f32>(uWand * 4.8, fg * 1.1 - t * 0.42)) - 0.5) * 0.48 + cordMask * 0.22;
  let bowB = (vnoise2(vec2<f32>(uWand * 5.6 + 17.3, fg * 1.2 - t * 0.48)) - 0.5) * 0.48 + cordMask * 0.18;

  let gateA = smoothstep(0.46, 0.84, vnoise2(vec2<f32>(uWand * 6.5 + 1.1, fg * 1.5 - t * 0.58)));
  let gateB = smoothstep(0.48, 0.86, vnoise2(vec2<f32>(uWand * 7.4 + 8.7, fg * 1.7 - t * 0.64)));
  let kapA = soft_kapitza(fg * 2.35 - t * 0.92 + bowA) * gateA;
  let kapB = soft_kapitza(fg * 3.10 - t * 1.14 + bowB + 0.47) * gateB;
  let sparseRipple = mix(kapB, kapA, cellBlend) * 0.30;

  let h = cordSwell * 0.92 + sparseRipple;
  return vec2<f32>(h, cordSwell);
}

fn evaluate_surface(input: SurfaceInput) -> SurfaceData {
  let t = input.frameTime;
  let uvBase = input.uv0;
  let u_m = uvBase.x * 0.520;
  let vDir = normalize(input.viewDirectionWS);
  let rawGeoN = normalize(input.vertexNormalWS);
  let geoN = select(-rawGeoN, rawGeoN, dot(rawGeoN, vDir) >= 0.0);

  let footprint = surfaceTextureFootprint(
    input,
    material.baseColorTextureCoordinatesTransform,
    material.baseColorTextureCoordinatesMetadata,
  );

  let fall = clamp((0.911 - input.positionWS.y) / (0.911 - 0.293), 0.0, 1.0);
  let fg = safe_pow(fall + 0.04, 0.78);
  let waveGrowth = smoothstep(0.004, 0.055, fall) * mullion_edge_damp(u_m);

  let fwU = max(fwidth(uvBase.x), 0.0004);
  let fwV = max(fwidth(uvBase.y), 0.0004);
  let detailKeep = 1.0 - smoothstep(0.030, 0.100, max(fwU, fwV));

  // Vertically stretched hydrodynamic texture sampling (anisotropically suppress baked horizontal ridges `.y * 0.10`!)
  let uvTexA = vec2<f32>(uvBase.x * 0.95, fg * 0.46 - t * 0.86);
  let uvTexB = vec2<f32>(uvBase.x * 1.55 + 0.33, fg * 0.78 - t * 1.42);
  let nTexA = decodeTangentSpaceNormalRg(sampleSurfaceTexture(normalTexture, normalTexture_sampler, uvTexA, footprint).rg);
  let nTexB = decodeTangentSpaceNormalRg(sampleSurfaceTexture(normalTexture, normalTexture_sampler, uvTexB, footprint).rg);
  let hydroDyn = sampleSurfaceTexture(baseColorTexture, baseColorTexture_sampler, uvTexA, footprint);

  let du = 0.0024;
  let df = 0.0045;
  let c0 = eval_liquid_thickness(u_m, fg, t);
  let cx = eval_liquid_thickness(u_m + du, fg, t).x;
  let cy = eval_liquid_thickness(u_m, safe_pow(fall + df + 0.04, 0.78), t).x;

  // Vertical cord cylindrical slopes (`nxField` up to +/-0.46) dominate over gentle horizontal ripples (`nyField` <= +/-0.24)!
  let nxField = clamp(-(cx - c0.x) / du * 0.052, -0.48, 0.48) * detailKeep * waveGrowth;
  let nyField = clamp(-(cy - c0.x) / df * 0.058, -0.25, 0.25) * detailKeep * waveGrowth;

  let texStrength = (0.30 + 0.42 * clamp(c0.y, 0.0, 1.0)) * waveGrowth;
  let nTex = blend_rnm(
    normalize(vec3<f32>(nTexA.x * texStrength, nTexA.y * texStrength * 0.12, nTexA.z)),
    normalize(vec3<f32>(nTexB.x * texStrength * 0.60, nTexB.y * texStrength * 0.08, nTexB.z)),
  );
  let tsNormal = blend_rnm(nTex, normalize(vec3<f32>(nxField, nyField, 1.0)));

  let nWS = normalize(applyTBN(geoN, input.tangentWS, tsNormal));
  let nFinal = select(-nWS, nWS, dot(nWS, vDir) >= 0.0);

  // Subtle razor-thin specular glints along vertical water-cord menisci & sparse crescent ripples
  let topPipe = 0.26 + 0.74 * exp(-fall * 1.45);
  let botPipe = exp(-(1.0 - fall) * 4.0);
  let sideMeniscus = safe_pow(clamp(abs(tsNormal.x) - 0.16, 0.0, 1.0), 3.0);
  let rippleNoseDown = safe_pow(clamp(-tsNormal.y, 0.0, 1.0), 3.6);
  let rippleNoseUp = safe_pow(clamp(tsNormal.y, 0.0, 1.0), 3.8);
  let weirLip = exp(-fall * 48.0) * 0.26;

  // Aerated micro-bubbles ONLY in bottom 3.8 cm (`fall > 0.94`) right at plunge impact
  let plungeBand = exp(-sq((1.0 - fall) / 0.036));
  let fineSpray = vnoise2(vec2<f32>(u_m * 290.0, fall * 125.0 + t * 7.5)) * 0.60 + hydroDyn.a * 0.40;
  let strikeFoam = plungeBand * (0.28 + 0.90 * clamp(c0.y, 0.0, 1.0)) * smoothstep(0.46, 0.84, fineSpray) * detailKeep;

  let emissiveGlint =
    vec3<f32>(0.42, 0.89, 1.00) * topPipe * (sideMeniscus * 0.62 + rippleNoseDown * 0.75 + weirLip)
    + vec3<f32>(1.00, 0.72, 0.34) * botPipe * (sideMeniscus * 0.40 + rippleNoseUp * 0.60)
    + vec3<f32>(0.78, 0.91, 0.96) * strikeFoam * 0.38;

  let clearTint = mix(vec3<f32>(0.975, 0.996, 1.00), vec3<f32>(0.88, 0.95, 0.98), strikeFoam);
  let roughness = mix(0.018, 0.20, strikeFoam);

  return SurfaceData(
    clearTint,
    nFinal,
    0.0,
    roughness,
    emissiveGlint,
    1.0,
    1.0,
    0.0,
    0.0,
  );
}
