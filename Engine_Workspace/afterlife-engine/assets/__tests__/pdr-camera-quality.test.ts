import {expect,it} from 'vitest';
import {World} from '@forgeax/engine/ecs';
import {ANTIALIAS_SMAA, Camera, DepthOfField, DirectionalLight, LensEffects, MotionBlur,
  PlanarReflection, RectAreaLight, type Renderer} from '@forgeax/engine/render';
import {fogProfiles,gradedAutoExposure,installCameraControls} from '../pdr-camera-controls';
import {GTAO} from '../pdr-post-profile-wb017';

it('enables compatible high effects and restores them on every camera with the authored exposure',()=>{
  const world=new World();
  const cameras=[0,1].map(()=>world.spawn({component:Camera,data:{antialias:ANTIALIAS_SMAA,exposure:.56}}).unwrap());
  world.spawn({component:RectAreaLight,data:{intensity:2}}).unwrap();
  const renderer={
    inspect:()=>({profile:{renderPath:'auto',volumetricFog:fogProfiles.high},
      capabilities:{compute:true,storageBuffer:true,rgba16floatRenderable:true,maxColorAttachments:8,
        backendKind:'webgpu',rayQuery:{supported:false}},limits:{maxColorAttachmentBytesPerSample:64}}),
    setProfile:()=>({ok:true})
  } as unknown as Renderer;
  const controls=installCameraControls(world,cameras,renderer,()=>{},()=>true,()=>({width:1920,height:1080}));
  const high=controls.read();
  expect(high.antialias).toBe('smaa');
  expect(high.fogQuality).toBe('high');
  expect(GTAO).toMatchObject({enabled:true,quality:100});
  expect(high.effects).toMatchObject({planar:true,contactShadows:true,autoExposure:true,lensFlare:false,
    motionBlur:false,weightedTransparency:true,depthOfField:false,stereo:false,dynamicResolution:false,diffuseGi:false,tracedReflections:false});
  expect(high.unavailable.diffuseGi).toBeTruthy();
  controls.setAA('taa');
  controls.setEffect('dynamicResolution',true);
  controls.setEffect('contactShadows',false);
  controls.setEffect('depthOfField',true);
  controls.setFocusDistance(cameras[0],1.25);
  expect(world.get(cameras[0],DepthOfField).unwrap().focusDistance).toBe(1.25);
  controls.setEffect('depthOfField',false);
  controls.setFocusDistance(cameras[0],.75);
  expect(world.hasComponent(cameras[0],DepthOfField)).toBe(false);
  controls.setCamera('exposure',1.2);
  for(const camera of cameras)expect(Array.from(world.get(camera,Camera).unwrap().rangeEv)).toEqual(Array.from(gradedAutoExposure(1.2).rangeEv));
  controls.reset();
  expect(controls.read().effects).toEqual(high.effects);
  expect(world.hasComponent(cameras[0],DepthOfField)).toBe(false);
  controls.setEffect('depthOfField',true);
  expect(world.get(cameras[0],DepthOfField).unwrap()).toMatchObject({focusDistance:.75,fStop:8});
  expect(world.get(cameras[1],DepthOfField).unwrap().focusDistance).toBe(7);
  expect(Array.from(world.query({read:[DirectionalLight]}).unwrap())).toHaveLength(1);
  for(const camera of cameras) {
    const lens=world.get(camera,Camera).unwrap();
    expect(lens.antialias).toBe(ANTIALIAS_SMAA);
    expect(lens.exposure).toBeCloseTo(.56);
    expect(2**lens.rangeEv[0]).toBeCloseTo(.501,2);
    expect(2**lens.rangeEv[1]).toBeCloseTo(.626,2);
    for(const component of [DepthOfField,LensEffects,PlanarReflection])expect(world.hasComponent(camera,component)).toBe(true);
    expect(world.hasComponent(camera,MotionBlur)).toBe(false);
  }
  controls.dispose();
  expect(Array.from(world.query({read:[DirectionalLight]}).unwrap())).toHaveLength(0);
});
