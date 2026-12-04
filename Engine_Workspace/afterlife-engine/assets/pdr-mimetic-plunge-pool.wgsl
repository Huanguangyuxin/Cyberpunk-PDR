#define_import_path cyberpunk_pdr::mimetic_plunge_pool_v6
#import forgeax_material::surface_v1::{SurfaceInput, SurfaceData}
#import forgeax_material::parameters::{material, baseColorTexture, baseColorTexture_sampler, normalTexture, normalTexture_sampler}
#import forgeax_material::surface_sampling::{sampleSurfaceTexture, surfaceTextureFootprint}
#import forgeax_pbr::tbn::{decodeTangentSpaceNormalRg, applyTBN}

fn sq(x: f32) -> f32 {
  return x * x;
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
  return smoothstep(0.015, 0.050, d);
}

fn eval_stream_strike(u_m: f32, t: f32) -> f32 {
  let fgBot = 1.03106;
  let weirFeed = vnoise2(vec2<f32>(u_m * 11.5 + 1.7, fgBot * 0.18 - t * 0.15)) * 0.60
               + vnoise2(vec2<f32>(u_m * 25.0 + 9.1, fgBot * 0.30 - t * 0.24)) * 0.40;
  return smoothstep(0.36, 0.74, weirFeed);
}

fn evaluate_surface(input: SurfaceInput) -> SurfaceData {
  let t = input.frameTime;
  let uvBase = input.uv0;
  let u_m = uvBase.x * 0.520;
  let vt = clamp(1.0 - uvBase.y, 0.0, 1.0);
  let vDir = normalize(input.viewDirectionWS);
  let rawGeoN = normalize(input.vertexNormalWS);
  let geoN = select(-rawGeoN, rawGeoN, dot(rawGeoN, vDir) >= 0.0);

  let footprint = surfaceTextureFootprint(
    input,
    material.baseColorTextureCoordinatesTransform,
    material.baseColorTextureCoordinatesMetadata,
  );

  let fwVt = max(fwidth(vt), 0.002);
  let rippleKeep = (1.0 - smoothstep(0.038, 0.13, fwVt)) * mullion_edge_damp(u_m);

  let uvPoolA = vec2<f32>(uvBase.x * 1.25 + t * 0.12, vt * 1.7 + t * 0.55);
  let uvPoolB = vec2<f32>(uvBase.x * 1.90 - t * 0.15 + 0.31, vt * 2.4 + t * 0.82 + 0.47);
  let nTexA = decodeTangentSpaceNormalRg(sampleSurfaceTexture(normalTexture, normalTexture_sampler, uvPoolA, footprint).rg);
  let nTexB = decodeTangentSpaceNormalRg(sampleSurfaceTexture(normalTexture, normalTexture_sampler, uvPoolB, footprint).rg);
  let hydroA = sampleSurfaceTexture(baseColorTexture, baseColorTexture_sampler, uvPoolA, footprint);
  let hydroB = sampleSurfaceTexture(baseColorTexture, baseColorTexture_sampler, uvPoolB, footprint);

  let streamHit = eval_stream_strike(u_m, t);
  let impactDist = abs(vt - 0.83);

  let ring1 = sin(impactDist * 72.0 - t * 11.5 + u_m * 14.0) * exp(-impactDist * 2.8) * rippleKeep;
  let ring2 = cos(impactDist * 46.0 - t * 8.4 - u_m * 23.0) * exp(-impactDist * 2.2) * rippleKeep;
  let isTopSurface = smoothstep(0.24, 0.34, vt);

  let tsNormal = normalize(vec3<f32>(
    (nTexA.x * 0.38 + nTexB.x * 0.28 + ring2 * 0.38 * (0.40 + 0.60 * streamHit)) * (0.25 + 0.75 * isTopSurface) * mullion_edge_damp(u_m),
    (nTexA.y * 0.38 + nTexB.y * 0.28 + ring1 * 0.52 * (0.38 + 0.62 * streamHit)) * (0.25 + 0.75 * isTopSurface),
    1.0,
  ));

  let nWS = normalize(applyTBN(geoN, input.tangentWS, tsNormal));
  let nFinal = select(-nWS, nWS, dot(nWS, vDir) >= 0.0);

  let slosh = (vnoise2(vec2<f32>(u_m * 11.0, t * 1.6)) - 0.5) * 0.042 + 0.014 * sin(u_m * 22.0 - t * 4.2);
  let meniscusLine = exp(-sq((vt - (0.30 + slosh)) / 0.020));

  let fineBubbles = vnoise2(vec2<f32>(u_m * 185.0 + t * 2.2, vt * 58.0 - t * 4.8)) * 0.58
                  + (hydroA.a * 0.5 + hydroB.a * 0.5) * 0.42;
  let bubbleLace = smoothstep(0.44, 0.80, fineBubbles);
  let strikeBand = exp(-impactDist * 6.8) * (0.32 + 0.85 * streamHit);
  let frontDrift = exp(-abs(vt - (0.36 + slosh * 0.6)) * 12.0) * bubbleLace * (0.18 + 0.38 * streamHit);
  let lacyFoam = clamp(strikeBand * (0.26 + 0.74 * bubbleLace) + frontDrift, 0.0, 0.82) * isTopSurface;

  let emissiveFoam =
    vec3<f32>(0.50, 0.88, 1.00) * meniscusLine * 0.26
    + mix(vec3<f32>(0.72, 0.90, 0.98), vec3<f32>(0.98, 0.82, 0.58), 0.36) * lacyFoam * 0.42;

  let baseTint = mix(vec3<f32>(0.86, 0.96, 0.99), vec3<f32>(0.90, 0.95, 0.98), lacyFoam);
  let roughness = mix(0.018, 0.25, lacyFoam);

  return SurfaceData(
    baseTint,
    nFinal,
    0.0,
    roughness,
    emissiveFoam,
    1.0,
    1.0,
    0.0,
    0.0,
  );
}
