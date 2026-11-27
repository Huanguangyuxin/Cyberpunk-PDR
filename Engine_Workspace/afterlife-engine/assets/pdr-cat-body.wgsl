#define_import_path cyberpunk_pdr::cat_hologram_body
#import forgeax_material::surface_v1::{SurfaceInput, SurfaceData, surfaceEmissionOnly}

// One repeatable emitter in some cells of a metre-scaled object-space volume.
// Traversing cells along the eye ray gives interior points real parallax; each
// visible sheet of the cat supplies its own authored transverse thickness.
fn catHash(cell: vec3<i32>) -> vec3<f32> {
  var s = bitcast<vec3<u32>>(cell);
  s = s * vec3<u32>(1664525u) + vec3<u32>(1013904223u);
  s.x += s.y * s.z;
  s.y += s.z * s.x;
  s.z += s.x * s.y;
  s ^= s >> vec3<u32>(16u);
  s.x += s.y * s.z;
  s.y += s.z * s.x;
  s.z += s.x * s.y;
  return vec3<f32>(s >> vec3<u32>(8u)) * (1.0 / 16777216.0);
}

fn catInteriorCloud(origin: vec3<f32>, direction: vec3<f32>, depth: f32, pixelWidth: f32, time: f32) -> f32 {
  let density = 23.5;
  let start = origin * density + vec3<f32>(17.29, 3.13, 7.81);
  var cell = vec3<i32>(floor(start));
  let step = vec3<i32>(sign(direction));
  let reciprocal = 1.0 / max(abs(direction), vec3<f32>(0.00001));
  let corner = select(fract(start), vec3<f32>(1.0) - fract(start), direction > vec3<f32>(0.0));
  var boundary = corner * reciprocal;
  let reach = depth * density;
  let aa = clamp(pixelWidth * density * 0.48, 0.012, 0.42);
  var light = 0.0;
  for (var i = 0u; i < 36u; i++) {
    let noise = catHash(cell);
    let centre = vec3<f32>(cell) + vec3<f32>(0.24) + noise * 0.52;
    let rayToDot = centre - start;
    let along = dot(rayToDot, direction);
    let sep = length(rayToDot - direction * along);
    let radius = 0.065 + 0.024 * noise.y;
    // Conserve projected area when the emitter is smaller than a pixel.
    let footprint = max(radius, aa);
    let spot = 1.0 - smoothstep(max(0.0, radius - aa), footprint + aa, sep);
    let energy = radius * radius / (footprint * footprint);
    let visible = along >= 0.0 && along <= reach && noise.x > 0.57;
    let glint = 0.84 + 0.16 * sin(time * 1.7 + noise.y * 27.0);
    light = max(light, select(0.0, spot * energy * glint * exp(-0.047 * max(along, 0.0)), visible));
    let next = min(boundary.x, min(boundary.y, boundary.z));
    if (next > reach) { break; }
    let crossed = boundary <= vec3<f32>(next);
    cell += select(vec3<i32>(0), step, crossed);
    boundary += select(vec3<f32>(0.0), reciprocal, crossed);
  }
  return light;
}

// Principal curvatures in inverse metres. The same physical ridge receives the
// same response at different camera distances and after the neck has bent.
fn catCurvature(p: vec3<f32>, n: vec3<f32>) -> vec2<f32> {
  let x = dpdx(p);
  let y = dpdy(p);
  let nx = dpdx(n);
  let ny = dpdy(n);
  let e = dot(x,x);
  let f = dot(x,y);
  let g = dot(y,y);
  let det = max(e*g-f*f, max(1e-18,e*g*0.00001));
  let l = dot(nx,x);
  let m = 0.5*(dot(nx,y)+dot(ny,x));
  let k = dot(ny,y);
  let mean = 0.5*(g*l-2.0*f*m+e*k)/det;
  let variance = max(0.0, mean*mean-(l*k-m*m)/det);
  let spread = sqrt(variance);
  return clamp(vec2<f32>(mean+spread, mean-spread), vec2<f32>(-90.0), vec2<f32>(90.0));
}

fn evaluate_surface(input: SurfaceInput) -> SurfaceData {
  let n = normalize(input.vertexNormalWS);
  let v = normalize(input.viewDirectionWS);
  let mu = clamp(abs(dot(n, v)), 0.0, 1.0);
  let lightDirection = normalize(vec3<f32>(-0.31, 0.89, 0.34));
  let key = smoothstep(-0.50, 0.93, dot(n, lightDirection));
  let curve = catCurvature(input.positionWS,n);
  let rounded = smoothstep(3.5,10.5,curve.x)*smoothstep(-0.3,2.6,curve.y);
  let ridge = smoothstep(8.0,26.0,curve.x)*smoothstep(-5.0,0.0,curve.y);
  let recess = smoothstep(1.8,9.0,-curve.y);
  // Grazing fill stays on the cheek, chin and ear rims. Re-entrant surfaces
  // under the throat and the flatter neck planes get very little of it.
  let slope = smoothstep(-0.99,-0.38,n.y)*(1.0-smoothstep(0.39,0.92,n.y));
  let cheek = max(rounded,ridge*0.70)*slope*(1.0-0.80*recess);
  let cut = cheek*(0.38+0.62*pow(1.0-mu,2.5));
  let thickness = clamp(input.uv1.x, 0.015, 0.86);
  let rim = pow(1.0 - mu, 5.2) * mix(0.55, 1.0, smoothstep(0.015, 0.25, thickness));
  let t = input.frameTime;
  let flow = input.positionWS.y * 34.5 + t * 0.87;
  let phase = abs(fract(flow + 0.5) - 0.5);
  let footprint = min(fwidth(flow), 1.0);
  let edge = max(0.014, 0.48 * footprint);
  let litWidth = mix(0.088, 0.141, key);
  let line = mix(1.0 - smoothstep(litWidth-edge, litWidth+edge, phase),
                 litWidth * 2.0, smoothstep(0.42, 1.0, footprint));
  // A soft travelling refresh pulse crosses the face independently of the raster.
  let sweepCoord = abs(fract(input.positionWS.y * 0.44 - t * 0.19) - 0.5);
  let refresh = 0.90 + 0.16 * (1.0 - smoothstep(0.012, 0.074, sweepCoord));
  let objectBasis = mat3x3<f32>(normalize(input.objectToWorld[0]),
                                normalize(input.objectToWorld[1]),
                                normalize(input.objectToWorld[2]));
  let rayOS = normalize(transpose(objectBasis) * -v);
  let pixel = max(length(dpdx(input.positionOS)), length(dpdy(input.positionOS)));
  // Chord length tends to zero at the silhouette, avoiding an edge halo of dots.
  let cloud = catInteriorCloud(input.positionOS, rayOS, thickness * (0.04 + 0.79 * mu), pixel, t);
  let shadedCloud = cloud * mix(0.055, 0.87, pow(1.0 - key, 1.28))*(1.0-0.37*cheek);
  let aqua = mix(vec3<f32>(0.008,0.12,0.18), vec3<f32>(0.022,1.07,0.66), key);
  let back = mix(vec3<f32>(0.010,0.023,0.075), vec3<f32>(0.013,0.16,0.115), key);
  let light = back + aqua * line * refresh
            + vec3<f32>(0.048,0.46,0.33) * rim * (0.23 + 0.77 * line)
            + vec3<f32>(0.018,0.70,0.47) * cut * (0.62+0.38*line)
            + vec3<f32>(1.21,0.012,0.52) * shadedCloud;
  let opacity = clamp(0.085 + 0.065 * key + line * (0.36 + 0.32 * key) + rim * 0.15
                    + cut*0.34 + shadedCloud*0.47, 0.0, 0.89);
  // Pigment is painted on the lids, nose and lip by the sculptor in TEXCOORD_1.y.
  // Its dark coverage holds those forms together through gaps in the scan.
  let ink = smoothstep(0.02, 0.96, input.uv1.y);
  let inkEdge = ridge*smoothstep(0.12,0.82,n.y)*(1.0-0.78*recess);
  let pigment = vec3<f32>(0.006,0.021,0.025) + vec3<f32>(0.012,0.070,0.050) * (key + 0.3 * rim)
              + vec3<f32>(0.015,0.148,0.097)*inkEdge;
  return surfaceEmissionOnly(input, mix(light, pigment, 0.96 * ink), mix(opacity, 0.84, ink));
}
