#define_import_path cyberpunk_pdr::bar_protective_glass_v6
#import forgeax_material::surface_v1::{SurfaceInput, SurfaceData}
#import forgeax_pbr::tbn::{applyTBN}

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

fn hash22(p_in: vec2<f32>) -> vec2<f32> {
  var p3 = fract(vec3<f32>(p_in.xyx) * vec3<f32>(0.1031, 0.1030, 0.0973));
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.xx + p3.yz) * p3.zy);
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

struct DropletSample {
  nx: f32,
  ny: f32,
  inside: f32,
  darkRim: f32,
  pinpointGlint: f32,
}

// Domain-warped organic droplet cells (eliminates regular grid feel; zero glowing white polka-dot fill!)
fn eval_splashed_droplet_grid(
  pos_m: vec2<f32>,
  cell_size: f32,
  zone_prob: f32,
  t: f32,
  seed_off: f32,
) -> DropletSample {
  // Organic domain warp breaks up rectangular cell rows completely!
  let warp = vec2<f32>(
    vnoise2(pos_m * 42.0 + vec2<f32>(seed_off, 3.1)) - 0.5,
    vnoise2(pos_m * 42.0 + vec2<f32>(9.7, seed_off)) - 0.5,
  ) * (cell_size * 0.55);

  let g = (pos_m + warp) / cell_size;
  let cell = floor(g);
  let local = fract(g) - vec2<f32>(0.5);

  let rnd = hash22(cell + vec2<f32>(seed_off, seed_off * 1.73));
  let rnd2 = hash21(cell * 1.91 + vec2<f32>(13.7, seed_off));

  let life = fract(t * (0.12 + 0.10 * rnd2) + rnd.x * 7.13);
  let popScale = smoothstep(0.0, 0.05, life) * (1.0 - smoothstep(0.75, 1.0, life));
  let dropAlive = step(rnd.y, zone_prob) * step(0.02, popScale);

  let center = (rnd - vec2<f32>(0.5)) * 0.56;
  // Varied droplet sizes (tiny specks to plump droplets)
  let radius = (0.11 + 0.24 * safe_pow(rnd2, 1.6)) * (0.65 + 0.35 * popScale);
  let dVec = (local - center) / max(radius, 0.01);

  let dySag = dVec.y * select(1.20, 0.84, dVec.y > 0.0);
  let r = sqrt(dVec.x * dVec.x + dySag * dySag);

  let inside = (1.0 - smoothstep(0.82, 1.02, r)) * dropAlive;
  let nx = -dVec.x * 1.15 * inside;
  let ny = (-dySag * 1.15 - 0.22 * inside) * inside;

  // Transparent water bead: ONLY a crisp dark TIR meniscus ring (`r ~ 0.86`) + razor-tiny specular pinpoint!
  // NOTE: Use `sq(x)` instead of `pow(x, 2.0)` because WGSL `pow(negative, y)` produces IEEE NaN on Metal (`powr`)!
  let darkRim = exp(-sq((r - 0.86) / 0.12)) * inside;
  let pinpointGlint = exp(-(dVec.x * dVec.x * 14.0 + sq(dySag + 0.48) * 16.0)) * inside;
  return DropletSample(nx, ny, inside, darkRim, pinpointGlint);
}

fn eval_sliding_beads(u_m: f32, y_above_pool: f32, t: f32) -> vec4<f32> {
  let colW = 0.078;
  let colIdx = floor(u_m / colW);
  let localU = (fract(u_m / colW) - 0.5) * colW;

  let h0 = hash21(vec2<f32>(colIdx, 3.7));
  let h1 = hash21(vec2<f32>(colIdx, 19.3));
  let laneAlive = step(0.62, h0);

  let cycle = fract(t * (0.20 + 0.15 * h1) + h0 * 5.3);
  let startH = 0.12 + 0.14 * h1;
  // Slides down to `y_above_pool = 0.0` (merges directly into the plunge pool waterline!)
  let beadH = startH * (1.0 - safe_pow(cycle, 1.68));
  let alive = smoothstep(0.0, 0.06, cycle) * (1.0 - smoothstep(0.90, 0.99, cycle)) * laneAlive;

  let wiggle = sin(y_above_pool * 58.0 + colIdx * 3.1) * 0.0020 + cos(y_above_pool * 27.0 - colIdx * 1.7) * 0.0012;
  let dx = localU - wiggle;
  let dy = y_above_pool - beadH;

  let headR = 0.0028;
  let dyHead = dy * select(1.25, 0.70, dy > 0.0);
  let rHead = length(vec2<f32>(dx, dyHead)) / headR;
  let headMask = (1.0 - smoothstep(0.78, 1.05, rHead)) * alive;

  let trailLen = 0.088;
  let trailAlong = clamp(dy / trailLen, 0.0, 1.0);
  let trailHalfW = 0.0012 * (1.0 - 0.58 * trailAlong);
  let rTrailX = abs(dx) / max(trailHalfW, 0.0002);
  let inTrailY = step(0.0, dy) * (1.0 - smoothstep(0.65, 1.0, trailAlong));
  let trailMask = (1.0 - smoothstep(0.65, 1.05, rTrailX)) * inTrailY * (1.0 - headMask) * alive;

  let nx = (-clamp(dx / headR, -1.0, 1.0) * 1.18 * headMask) + (-clamp(dx / max(trailHalfW, 0.0003), -1.0, 1.0) * 0.68 * trailMask);
  let ny = (-clamp(dyHead / headR, -1.0, 1.0) * 1.18 - 0.22) * headMask;
  return vec4<f32>(nx, ny, headMask, trailMask);
}

fn evaluate_surface(input: SurfaceInput) -> SurfaceData {
  let t = input.frameTime;
  let uvBase = input.uv0;
  let u_m = uvBase.x * 0.520;
  let yWS = input.positionWS.y;
  let h_m = clamp(yWS - 0.2808, 0.0, 0.6284);
  let h_frac = h_m / 0.6284;

  let vDir = normalize(input.viewDirectionWS);
  let rawGeoN = normalize(input.vertexNormalWS);
  let geoN = select(-rawGeoN, rawGeoN, dot(rawGeoN, vDir) >= 0.0);

  let fwH = max(fwidth(h_m), 0.0003);
  let dropDetail = 1.0 - smoothstep(0.0038, 0.0125, fwH);

  // Exact sloshing plunge-pool waterline height (`y ~ 0.304 m`):
  // STRICT PHYSICAL CUTOFF — zero air droplets exist below the water surface (`aboveWaterline = 0` for `y < waterlineY`)!
  let sloshM = (vnoise2(vec2<f32>(u_m * 11.0, t * 1.6)) - 0.5) * 0.0075 + 0.0025 * sin(u_m * 22.0 - t * 4.2);
  let waterlineY = 0.3042 + sloshM;
  let yAbovePool = max(yWS - waterlineY, 0.0);
  let aboveWaterline = smoothstep(0.0025, 0.0120, yWS - waterlineY);
  let waterlineMeniscus = exp(-sq((yWS - waterlineY) / 0.0028));

  // Non-uniform splash plume clustering above active plunge zones (organic bursts + clean gaps, zero uniform grid!)
  let plumeCluster = smoothstep(
    0.42,
    0.80,
    vnoise2(vec2<f32>(u_m * 6.2 + 1.9, yAbovePool * 5.2 - t * 0.09)) * 0.62
      + vnoise2(vec2<f32>(u_m * 16.5 + 7.3, yAbovePool * 12.0)) * 0.38,
  );
  let splashHeightEnv = exp(-safe_pow(yAbovePool / 0.145, 1.70));
  let strayEnv = exp(-safe_pow(yAbovePool / 0.270, 2.30)) * 0.14;

  let probMed = clamp((splashHeightEnv * 0.68 + strayEnv) * (0.22 + 0.95 * plumeCluster), 0.0, 0.72) * aboveWaterline;
  let probFine = clamp((splashHeightEnv * 0.85 + strayEnv * 1.2) * (0.25 + 0.92 * plumeCluster), 0.0, 0.84) * aboveWaterline;

  let posM = vec2<f32>(u_m, yAbovePool);
  let dropMed = eval_splashed_droplet_grid(posM, 0.0095, probMed, t, 1.7);
  let dropFine = eval_splashed_droplet_grid(posM + vec2<f32>(0.0037, 0.0021), 0.0048, probFine, t * 1.15, 9.3);
  let slide = eval_sliding_beads(u_m, yAbovePool, t) * aboveWaterline;

  let dropletCoverage = clamp(dropMed.inside + dropFine.inside * 0.85 + slide.z + slide.w * 0.75, 0.0, 1.0) * dropDetail;
  let nxDrops = clamp((dropMed.nx + dropFine.nx * 0.78 + slide.x) * dropDetail, -0.95, 0.95);
  let nyDrops = clamp((dropMed.ny + dropFine.ny * 0.78 + slide.y) * dropDetail, -0.95, 0.95);

  let tsNormal = normalize(vec3<f32>(nxDrops, nyDrops, 1.0));
  let nWS = normalize(applyTBN(geoN, input.tangentWS, tsNormal));
  let nFinal = select(-nWS, nWS, dot(nWS, vDir) >= 0.0);

  let noV = clamp(dot(nFinal, vDir), 0.0, 1.0);
  let f0 = 0.0426;
  let fresnel = f0 + (1.0 - f0) * safe_pow(1.0 - noV, 5.0);
  let bevelTilt = clamp(abs(rawGeoN.y) * 1.45, 0.0, 1.0);

  // Subtle humid vapor mist JUST above the waterline (`yAbovePool < 3 cm`), wiped clear along sliding trails!
  let mistNoise = 0.55 + 0.45 * vnoise2(posM * 85.0);
  let vaporMist = exp(-yAbovePool * 38.0) * aboveWaterline * mistNoise * (1.0 - clamp(slide.z + slide.w + dropMed.inside, 0.0, 1.0));

  // Pure glass-clear water droplets: crisp dark TIR contact ring + tiny razor-sharp specular pinpoint (ZERO white polka-dots!)
  let darkRim = clamp(dropMed.darkRim * 0.65 + dropFine.darkRim * 0.48 + slide.z * 0.32 + slide.w * 0.18, 0.0, 1.0) * dropDetail;
  let microPinpoint = clamp(dropMed.pinpointGlint * 0.85 + dropFine.pinpointGlint * 0.55 + slide.z * 0.50, 0.0, 1.0) * dropDetail;

  let diagCoord = fract((u_m * 0.36 + h_m * 0.64) * 0.52);
  let archSheen = smoothstep(0.43, 0.50, diagCoord) * (1.0 - smoothstep(0.50, 0.60, diagCoord)) * 0.024;
  let warmCoolMix = clamp(1.0 - h_frac * 2.6, 0.0, 1.0);
  let glintColor = mix(vec3<f32>(0.55, 0.90, 1.00), vec3<f32>(1.00, 0.78, 0.44), warmCoolMix);

  let emissive =
    vec3<f32>(0.78, 0.90, 0.98) * archSheen
    + glintColor * microPinpoint * 0.18
    + vec3<f32>(0.48, 0.86, 0.96) * waterlineMeniscus * 0.18
    + vec3<f32>(0.08, 0.24, 0.22) * bevelTilt;

  let alpha = clamp(
    fresnel * 0.95 + bevelTilt * 0.22 + darkRim * 0.30 + waterlineMeniscus * 0.20 + vaporMist * 0.09,
    0.038,
    0.85,
  );
  // Specular-AA curved droplet roughness prevents single-subpixel HDR fireflies while keeping droplets glassy!
  let dropSlope = length(vec2<f32>(nxDrops, nyDrops));
  let dropRough = 0.032 + 0.075 * clamp(dropSlope, 0.0, 1.0);
  let glassRough = mix(0.028, 0.14, vaporMist * 0.8);
  let roughness = clamp(mix(glassRough, dropRough, dropletCoverage), 0.028, 0.22);

  return SurfaceData(
    vec3<f32>(0.0),
    nFinal,
    0.0,
    roughness,
    emissive,
    1.0,
    alpha,
    0.0,
    0.0,
  );
}
