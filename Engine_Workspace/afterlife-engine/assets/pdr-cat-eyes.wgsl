#define_import_path cyberpunk_pdr::cat_hologram_eyes
#import forgeax_material::surface_v1::{SurfaceInput, SurfaceData, surfaceEmissionOnly}

// Each almond-shaped opening has one planar outward-facing lens. Its constant
// normal follows the head pose. Where the viewer looks across the bridge of the
// nose, the far lens retreats behind the skull even through the scan gaps.
fn evaluate_surface(input: SurfaceInput) -> SurfaceData {
  let axis = normalize(input.vertexNormalWS);
  let incidence = dot(axis, normalize(input.viewDirectionWS));
  let exposure = smoothstep(0.22, 0.57, incidence);
  let uv = input.uv0 * 2.0 - vec2<f32>(1.0);
  let irisCoord = uv * vec2<f32>(1.90, 1.0);
  let radial = length(irisCoord);
  let aa = clamp(fwidth(radial), 0.008, 0.24);
  let iris = 1.0 - smoothstep(0.79-aa, 0.82+aa, radial);
  let irisBody = 1.0 - smoothstep(0.63-aa, 0.74+aa, radial);
  let pupilWidth = 0.063 * sqrt(max(0.0, 1.0 - uv.y * uv.y * 1.95));
  let pupilEdge = clamp(fwidth(uv.x) * 0.52, 0.005, 0.12);
  let pupil = (1.0 - smoothstep(pupilWidth-pupilEdge, pupilWidth+pupilEdge, abs(uv.x)))
            * (1.0 - smoothstep(0.65-aa, 0.73+aa, abs(uv.y)));
  // UV0.v increases downward in glTF. The upper lid casts a soft shadow;
  // subdued radial fibres catch light chiefly in the lower iris.
  let lidLight = smoothstep(-0.73, 0.72, uv.y);
  let unitIris = irisCoord / max(radial, 0.06);
  let fibre = 0.5 + 0.5 * sin(unitIris.x * 28.0 + unitIris.y * 37.0 + radial * 8.0);
  let resolved = 1.0 - smoothstep(0.046, 0.17, aa);
  let jade = vec3<f32>(0.010,0.109,0.079)
           + vec3<f32>(0.022,0.206,0.143) * lidLight
           + vec3<f32>(0.007,0.039,0.023) * fibre * resolved * lidLight;
  let irisLight = mix(vec3<f32>(0.004,0.035,0.034), jade, irisBody);
  var light = mix(vec3<f32>(0.004,0.016,0.018), irisLight, iris);
  light = mix(light, vec3<f32>(0.002,0.007,0.010), pupil * iris);
  let glint = irisCoord - vec2<f32>(-0.20,-0.23);
  let glintRadius = 0.055;
  let filterWidth = clamp(max(fwidth(irisCoord.x), fwidth(irisCoord.y)) * 0.48, 0.010, 0.40);
  let spread = max(glintRadius, filterWidth);
  let catchLight = (1.0 - smoothstep(max(0.0, glintRadius-filterWidth), spread+filterWidth, length(glint)))
                 * glintRadius * glintRadius / (spread * spread);
  light += vec3<f32>(0.34,0.52,0.46) * catchLight * smoothstep(0.36, 0.81, incidence);
  return surfaceEmissionOnly(input, light, exposure * 0.94);
}
