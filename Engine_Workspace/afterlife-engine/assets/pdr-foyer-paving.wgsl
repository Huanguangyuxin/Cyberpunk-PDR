#define_import_path cyberpunk_pdr::foyer_stone_paving
#import forgeax_material::surface_v1::{SurfaceInput, SurfaceData}
#import forgeax_material::parameters::{material, baseColorTexture, baseColorTexture_sampler, normalTexture, normalTexture_sampler, metallicRoughnessTexture, metallicRoughnessTexture_sampler}
#import forgeax_material::surface_sampling::{sampleSurfaceTexture, surfaceTextureFootprint}
#import forgeax_pbr::tbn::{decodeTangentSpaceNormalRg, scaleTangentSpaceNormal, applyTBN}

// Integrate a periodic stripe over the pixel, including footprints wider than one tile.
fn stripeIntegral(x: f32, pitch: f32, width: f32) -> f32 {
  return floor(x/pitch)*width + min(fract(x/pitch)*pitch,width);
}
fn stripes(x: f32, pitch: f32, width: f32, pixel: f32) -> f32 {
  return clamp((stripeIntegral(x+.5*pixel,pitch,width)-stripeIntegral(x-.5*pixel,pitch,width))/pixel,0.,1.);
}
fn boundary(x: f32,width: f32,pixel: f32) -> f32 {
  return max(0.,min(x+.5*pixel,.5*width)-max(x-.5*pixel,-.5*width))/pixel;
}
fn evaluate_surface(input: SurfaceInput) -> SurfaceData {
  let uv = input.uv0;
  let footprint = surfaceTextureFootprint(input,material.baseColorTextureCoordinatesTransform,
    material.baseColorTextureCoordinatesMetadata);
  let color = sampleSurfaceTexture(baseColorTexture,baseColorTexture_sampler,uv,footprint).rgb;
  let orm = sampleSurfaceTexture(metallicRoughnessTexture,metallicRoughnessTexture_sampler,uv,footprint);
  let detail = sampleSurfaceTexture(normalTexture,normalTexture_sampler,uv,footprint).rg;
  let metres = vec2<f32>(input.positionWS.x,-input.positionWS.z);
#ifdef RAY_SURFACE_CONTEXT
  let pixel = vec2<f32>(max(.0005,input.uvFootprint0.y*material.textureMetres));
#else
  let pixel = max(vec2<f32>(.0005),fwidth(metres));
#endif
  var joint = 0.;
  // The raised ordering ribbon shares the basalt material with the floor. Only
  // the 2.9 mm field and 4.8 mm rectangular door landing carry a tiled pattern.
  if(abs(input.positionWS.y-.0029)<.00025 && input.vertexNormalWS.y>.95) {
    let west = metres.x < -7.;
    let east = metres.x >= 7.;
    let origin = select(select(-7.,-14.,west),7.,east);
    let pitch = select(select(1.,.50,west),1.05,east);
    let depth = 19.8/select(select(20.,60.,west),21.,east);
    let horizontal = stripes(metres.y+.003,depth,.006,pixel.y);
    let even = stripes(metres.y,2.*depth,depth,pixel.y);
    let x = metres.x-origin+.003;
    let upright = mix(stripes(x-.5*pitch,pitch,.006,pixel.x),stripes(x,pitch,.006,pixel.x),even);
    let sideJoint = max(boundary(abs(metres.x)-7.,.006,pixel.x),boundary(abs(metres.x)-14.,.006,pixel.x));
    joint = horizontal + (1.-horizontal)*max(upright,sideJoint);
  } else if(abs(input.positionWS.y-.0048)<.0002 && abs(metres.x)<1.737 &&
       metres.y>=.10 && metres.y<=1.95 && input.vertexNormalWS.y>.95) {
    let column=stripes(metres.x+1.74+.0035,.58,.007,pixel.x);
    let row=stripes(metres.y-.0975+.0035,.265,.007,pixel.y);
    joint=row+(1.-row)*column;
  }
  let raw = color*material.baseColor.rgb*input.vertexColor.rgb;
  let base = mix(raw,vec3<f32>(.012,.012,.016),joint);
  let normal = normalize(applyTBN(input.vertexNormalWS,input.tangentWS,
    scaleTangentSpaceNormal(decodeTangentSpaceNormalRg(detail),material.normalScale*(1.-joint))));
  return SurfaceData(base,normal,0.,mix(clamp(material.roughness*orm.g,.04,1.),.92,joint),
    vec3<f32>(0.),1.,1.,0.,0.);
}
