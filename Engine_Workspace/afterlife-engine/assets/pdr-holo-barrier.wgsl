#define_import_path cyberpunk_pdr::holo_barrier_v2
#import forgeax_material::surface_v1::{SurfaceInput, SurfaceData}
#import forgeax_material::parameters::{material}

fn holo_hash2(p: vec2<f32>) -> f32 {
  let q = fract(p * vec2<f32>(127.1, 311.7));
  let d = dot(q, q + 45.32);
  return fract((q.x + d) * (q.y + d));
}

// Exact equilateral hexagon metric for lattice vectors r = (1.0, sqrt(3)):
// Midpoints to the 6 nearest neighbor centers lie at |x| = 0.5 and |x|*0.5 + |y|*sqrt(3)/2 = 0.5.
fn hex_metric(p: vec2<f32>) -> f32 {
  let q = abs(p);
  return max(q.x, q.x * 0.5 + q.y * 0.8660254);
}

// Returns vec4(edgeDist in [0..0.5], cornerDist, cellIntX, cellIntY)
fn eval_hex_lattice(uv_m: vec2<f32>, freq: f32) -> vec4<f32> {
  let r = vec2<f32>(1.0, 1.7320508);
  let h = r * 0.5;
  let p = uv_m * freq;
  let a = (p - r * floor(p / r)) - h;
  let b = ((p - h) - r * floor((p - h) / r)) - h;
  let useA = dot(a, a) < dot(b, b);
  let gv = select(b, a, useA);
  let center = p - gv;
  // Map discrete hex center (n*0.5, m*sqrt(3)/2) to exact uniform integer IDs across the entire cell!
  let cellId = floor(center * vec2<f32>(2.0, 1.1547005) + vec2<f32>(0.5, 0.5));
  let edgeDist = max(0.0, 0.5 - hex_metric(gv));
  let cornerDist = abs(length(gv) - 0.5773503);
  return vec4<f32>(edgeDist, cornerDist, cellId.x, cellId.y);
}

// High-Tech Cyberpunk x Black Sapphire Dynamic Holographic Force-Field Barrier:
// - Driven 100% by GPU `input.frameTime` (zero CPU uniform updates, graphs = 1)
// - Razor-crisp, crystal-transparent equilateral hexagonal energy wireframe + collimator emitter rims
// - Analytically band-limited with `fwidth()` so grazing side-gallery views have zero moire/aliasing
fn evaluate_surface(input: SurfaceInput) -> SurfaceData {
  let rawN = normalize(input.vertexNormalWS);
  let vDir = normalize(input.viewDirectionWS);
  let n = select(-rawN, rawN, dot(rawN, vDir) >= 0.0);
  let t = input.frameTime;

  let u = clamp(input.uv0.x, 0.0, 1.0);
  let v = clamp(input.uv0.y, 0.0, 1.0);

  // Uniform metric coordinates (metres) on both transverse bridge (|n.z|>0.5) & side galleries (|n.x|>0.5)
  let along = select(input.positionWS.z, input.positionWS.x, abs(rawN.z) > 0.5);
  let up = v * 0.872;
  let metricPos = vec2<f32>(along, up);

  // 1. Fresnel angle response: crystal-clear facing straight on, luminous force-field sheen at oblique angles
  let ndotv = clamp(abs(dot(rawN, vDir)), 0.0, 1.0);
  let fresnel = pow(1.0 - ndotv, 3.0);

  // 2. fwidth()-filtered thin sci-fi hexagonal wireframe lattice (freq = 7.5 cells/m -> ~13.3 cm hexes)
  let hexFreq = 7.5;
  let hex = eval_hex_lattice(metricPos, hexFreq);
  let fwHex = max(fwidth(metricPos.x), fwidth(metricPos.y)) * hexFreq;
  let aaHex = max(fwHex * 1.25, 0.010);
  let bandKeep = 1.0 - smoothstep(0.14, 0.34, fwHex);

  // Thin crisp glowing hex outline (half-width = 0.018 in cell space -> ~2.4 mm physical laser filament!)
  let rawHexLine = 1.0 - smoothstep(0.016 - aaHex * 0.35, 0.020 + aaHex * 0.85, hex.x);
  let rawHexNode = (1.0 - smoothstep(0.0, 0.042 + aaHex, hex.y)) * rawHexLine;
  // Crossfade to exact analytical mean line coverage (~0.075) beyond Nyquist -> zero grazing flicker!
  let hexLine = mix(0.075, rawHexLine, bandKeep);
  let hexNode = rawHexNode * bandKeep;

  // 3. Dynamic GPU energy waves, gliding laser scan-curtain & sparse quantum hex-cell shimmer
  let cellRand = holo_hash2(vec2<f32>(hex.z, hex.w));
  let travelWave = pow(0.5 + 0.5 * sin(along * 0.62 - up * 1.45 - t * 1.55), 5.0);
  let counterWave = pow(0.5 + 0.5 * sin(along * 0.31 + up * 1.05 + t * 0.92), 6.0);
  // Sparse 8% of hex cells softly shimmer with translucent interior energy as the wave passes
  let cellGate = step(0.88, cellRand);
  let cellShimmer = cellGate * smoothstep(0.55, 0.98, 0.5 + 0.5 * sin(t * 2.2 + cellRand * 6.28318 + along * 0.5)) * bandKeep;

  // Gliding vertical optical security scan-beam every ~5.5 m
  let scanPhase = fract(along * 0.18 - t * 0.12);
  let vertScan = exp(-pow((scanPhase - 0.5) * 18.0, 2.0));

  // Fine upward-drifting holographic micro-scanlines (auto-attenuated at distance via fwidth)
  let fwUp = fwidth(up);
  let scanKeep = 1.0 - smoothstep(0.003, 0.010, fwUp);
  let fineScan = mix(0.88, 0.72 + 0.28 * (0.5 + 0.5 * sin(up * 180.0 - t * 5.6)), scanKeep);

  // 4. Tightly focused top & bottom physical emitter plasma rims + collimator ticks (leaves center 90% crystal clear!)
  let edgeV = min(v, 1.0 - v);
  let edgeU = min(u, 1.0 - u);
  let railPlasma = exp(-edgeV * 32.0) * 0.95 + exp(-edgeV * 10.5) * 0.14;
  let postPlasma = exp(-edgeU * 38.0) * 0.52;

  // Precision collimator projector ticks shooting 5 cm into panel from emitter pods
  let tickFreq = 16.0;
  let fwTick = fwidth(along) * tickFreq;
  let tickKeep = 1.0 - smoothstep(0.15, 0.36, fwTick);
  let tickDist = abs(fract(along * tickFreq + 0.5) - 0.5);
  let rawTick = 1.0 - smoothstep(0.07, 0.16 + fwTick, tickDist);
  let nozzleTicks = mix(0.18, rawTick, tickKeep) * exp(-edgeV * 18.0) * 0.55;

  // Segmented sci-fi telemetry tick-bar along lower/upper emitter margin (v in [0.035..0.068])
  let teleBand = smoothstep(0.030, 0.040, edgeV) * (1.0 - smoothstep(0.062, 0.074, edgeV));
  let teleSegId = floor(along * 9.0);
  let teleActive = step(0.48, holo_hash2(vec2<f32>(teleSegId, floor(t * 2.2)))) * bandKeep;
  let teleGap = smoothstep(0.08, 0.15, min(fract(along * 9.0), 1.0 - fract(along * 9.0)));
  let telemetry = teleBand * teleActive * teleGap * 0.48;

  // 5. Dual-tone Black Sapphire Color Architecture:
  //    Warm champagne-gold (`secondary`) right at the bronze emitter rails,
  //    crisp electric sapphire-cyan (`accent`) across the thin hexagonal force-field wireframe!
  let cyanTint = material.accent.rgb;       // [0.07, 0.84, 1.00]
  let goldTint = material.secondary.rgb;    // [1.00, 0.66, 0.26]

  let warmMix = clamp(exp(-edgeV * 20.0) * 0.78 + exp(-edgeU * 26.0) * 0.60 + counterWave * 0.28, 0.0, 1.0);
  let wireColor = mix(cyanTint, goldTint, warmMix * 0.55);

  let wireEnergy = (hexLine * (0.36 + 0.78 * travelWave + 0.52 * vertScan)
                  + hexNode * (0.55 + 0.65 * travelWave)
                  + cellShimmer * 0.15
                  + telemetry) * fineScan;

  let rimEnergy = railPlasma + postPlasma + nozzleTicks + vertScan * 0.18 + fresnel * 0.30;
  let totalEmissive = wireColor * wireEnergy + mix(cyanTint, goldTint, warmMix) * rimEnergy;

  // Ultra-clear dark-sapphire smart-glass (~9% base opacity straight-on so stage & logo shine right through!)
  let alpha = clamp(0.085 + fresnel * 0.24 + clamp(wireEnergy * 0.35 + rimEnergy * 0.30, 0.0, 0.45), 0.085, 0.52);
  let glassBase = vec3<f32>(0.006, 0.016, 0.028) * alpha;

  return SurfaceData(glassBase, n, 0.0, 0.06, totalEmissive, 1.0, alpha, 0.0, 0.0);
}
