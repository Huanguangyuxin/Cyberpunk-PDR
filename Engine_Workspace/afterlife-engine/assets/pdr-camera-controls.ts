import {allowsNativeSsr} from './pdr-native-resolution';
import {resolveWindowsStartupProfile} from './pdr-windows-platform';
import type {Component, ComponentSchema, EntityHandle, InputShapeOf, World} from '@forgeax/engine/ecs';
import {Name} from '@forgeax/engine/scene';
import {
  ANTIALIAS_FXAA, ANTIALIAS_MSAA, ANTIALIAS_NONE, ANTIALIAS_SMAA, ANTIALIAS_TAA, ANTIALIAS_TSR,
  Atmosphere, BarrelDistortion, Camera, CAMERA_EXPOSURE_MODE_AUTO, DepthOfField, DepthOfFieldQualityValue,
  DirectionalLight, DynamicResolution, Fog, LensEffects, LensFlare, MotionBlur, PlanarReflection, PointLight, RectAreaLight, ScreenSpaceReflection, SpotLight,
  StereoCamera, StereoLayoutValue, TONEMAP_ACES_FILMIC, TONEMAP_AGX, TONEMAP_LINEAR,
  TONEMAP_NEUTRAL, TONEMAP_NONE, TONEMAP_REINHARD, TRANSPARENCY_WEIGHTED_BLENDED,
  resolveDiffuseGiTier, type CameraData, type Renderer,
} from '@forgeax/engine/render';
import {nextHistoryVersion} from './pdr-post-profile-wb017';
import {CAMERA_CONTROLS, type AntialiasMode, type CameraControl, type RenderSwitch, type Tonemap} from './pdr-render-controls-protocol';

export const aaModes = {none:ANTIALIAS_NONE,fxaa:ANTIALIAS_FXAA,smaa:ANTIALIAS_SMAA,taa:ANTIALIAS_TAA,tsr:ANTIALIAS_TSR,msaa:ANTIALIAS_MSAA};
const toneModes = {aces:TONEMAP_ACES_FILMIC,agx:TONEMAP_AGX,neutral:TONEMAP_NEUTRAL,reinhard:TONEMAP_REINHARD,linear:TONEMAP_LINEAR,none:TONEMAP_NONE};
// ForgeaX 0.5.1 physically halves the specified tile width. At 1080p the 16 lane
// gives 240×135×64 froxels with eight lighting samples in the high profile.
export const fogProfiles = {low:{quality:'low',depth:48,tileSize:16},high:{quality:'high',depth:64,tileSize:16}} as const;
const giScene = {
  maxDistance:28, environment:[.025,.025,.045],
  region:{grid:{origin:[-16,-1,-46],dimensions:[64,24,96],spacing:.5,maxDistance:5,coverageDistance:1},
    maxInstances:1024,maxFieldBytes:96*1024*1024,maxSteps:56},
  probeSpacing:2,maxCaptureBytes:48*1024*1024,
} as const;
const optionalEffects = {
  planar:false, contactShadows:false, diffuseGi:false, tracedReflections:false, lensFlare:false,
  depthOfField:false, motionBlur:false, autoExposure:false, weightedTransparency:false,
  dynamicResolution:false, stereo:false, vignette:false, chromaticAberration:false,
  filmGrain:false, barrelDistortion:false,
};
type Effect = keyof typeof optionalEffects;

const presentationEffects: readonly Effect[] = ['planar','contactShadows','lensFlare','depthOfField','motionBlur',
  'autoExposure','weightedTransparency','vignette','chromaticAberration','filmGrain','barrelDistortion'];

// The engine converts the metered target with 2^EV. Keep each graded camera within ±0.16 stop.
export function gradedAutoExposure(exposure:number) {
  const ev=Math.log2(exposure);
  return {compensationEv:ev,rangeEv:new Float32Array([ev-.16,ev+.16]),rates:new Float32Array([.65,.9])};
}

export function installCameraControls(world: World, cameras: readonly EntityHandle[], renderer: Renderer | undefined,
  bindPlanarFloor: (enabled:boolean)=>void, volumeFogEnabled:()=>boolean, drawingBuffer:()=>{width:number;height:number}|undefined) {
  const originals = cameras.map(entity=>({entity,camera:{...world.get(entity,Camera).unwrap()}}));
  const baseline = originals[0].camera;
  // A bookmark may change while the user has turned DoF off in the panel.
  const focusDistances = new Map<EntityHandle, number>();
  const setFocusDistance = (entity:EntityHandle, metres:number) => {
    if (!Number.isFinite(metres) || metres <= 0) return;
    focusDistances.set(entity, metres);
    if (world.hasComponent(entity, DepthOfField)) {
      world.set(entity, DepthOfField, {focusDistance:metres}).unwrap();
    }
  };
  const originalProfile = renderer?.inspect({fields:['profile']}).profile;
  const defaultAA = (Object.keys(aaModes) as AntialiasMode[]).find(mode=>aaModes[mode]===baseline.antialias) ?? 'smaa';
  const defaultTone = (Object.keys(toneModes) as Tonemap[]).find(mode=>toneModes[mode]===baseline.tonemap) ?? 'aces';
  const defaultFog = originalProfile?.volumetricFog?.quality ?? 'high';
  const enabled={...optionalEffects};
  let contactLight: EntityHandle | undefined;
  let sceneLightsOn=true;
  let giFailure='';
  let aa=defaultAA,tone=defaultTone,fogQuality=defaultFog;

  const patchCamera = (data:Partial<CameraData>, resetHistory=false) => {
    for (const entity of cameras) {
      const historyVersion=world.get(entity,Camera).unwrap().historyVersion;
      world.set(entity,Camera,{...data,...resetHistory?{historyVersion:nextHistoryVersion(historyVersion)}:{}}).unwrap();
    }
  };
  const companion = <S extends ComponentSchema>(component:Component<string,S>,data:Partial<InputShapeOf<S>>,on:boolean) => {
    for (const entity of cameras) {
      const exists=world.hasComponent(entity,component);
      if(on&&exists)world.set(entity,component,data).unwrap();
      else if(on)world.addComponent(entity,{component,data}).unwrap();
      else if(exists)world.removeComponent(entity,component).unwrap();
    }
  };
  const support = () => {
    const device=renderer?.inspect({fields:['capabilities','limits']});
    const caps=device?.capabilities;
    const disabled:Partial<Record<RenderSwitch|AntialiasMode,string>>={};
    if(!caps?.compute||!caps.storageBuffer) {
      disabled.diffuseGi='当前后端缺少 GPU 计算或存储缓冲区';
      disabled.tracedReflections=disabled.diffuseGi;
      disabled.autoExposure=disabled.diffuseGi;
    }
    const canDefer=caps?.storageBuffer===true&&caps.maxColorAttachments>=6&&
      (device?.limits?.maxColorAttachmentBytesPerSample??32)>=36;
    if(!canDefer){
      disabled.contactShadows='需要延迟渲染';
      disabled.diffuseGi=disabled.diffuseGi??'需要延迟渲染';
      disabled.tracedReflections=disabled.diffuseGi;
    }
    if(Array.from(world.query({read:[RectAreaLight]}).unwrap()).length){
      disabled.diffuseGi='请先关闭酒吧里的矩形面光源';
      disabled.tracedReflections=disabled.diffuseGi;
    } else if ([PointLight,SpotLight,DirectionalLight].reduce((count, light) =>
      count + Array.from(world.query({read:[light]}).unwrap()).length, 0) > 32) {
      disabled.diffuseGi='实时 GI 最多接受 32 个直射光源。请先暂停补光';
      disabled.tracedReflections=disabled.diffuseGi;
    }
    if(!caps?.rgba16floatRenderable)disabled.lensFlare='需要浮点 HDR 渲染目标';
    if(!(caps?.compute&&caps.storageTexture) && (device?.limits?.maxColorAttachments??0)<3)disabled.tsr='当前后端缺少 TSR 所需的渲染能力';
    if(aa!=='taa'&&aa!=='tsr')disabled.dynamicResolution='动态分辨率需要开启 TAA 或 TSR';
    if(!caps||!['webgpu','wgpu-native'].includes(caps.backendKind))disabled.msaa='此预览的后端无法启用该 MSAA 配置';
    if(volumeFogEnabled())disabled.msaa='请先关闭体积雾';
    if(Array.from(world.query({read:[Fog]}).unwrap()).length||Array.from(world.query({read:[Atmosphere]}).unwrap()).length){
      disabled.msaa='当前大气效果需要单采样深度';
    }
    if(world.hasComponent(cameras[0],ScreenSpaceReflection))disabled.msaa='请先关闭屏幕空间反射';
    if(enabled.diffuseGi||enabled.tracedReflections||enabled.contactShadows)disabled.msaa='GI、光追反射和接触阴影使用延迟渲染';
    if(aa==='msaa') {
      disabled.ssr='请先切换抗锯齿模式。SSR 会启用延迟渲染';
      disabled.fog='请先切换抗锯齿模式。体积雾需要单采样深度';
      disabled.diffuseGi='请先切换到 TAA 或 TSR';
      disabled.tracedReflections=disabled.diffuseGi;
      disabled.contactShadows=disabled.diffuseGi;
    }
    if(enabled.stereo)disabled.planar='立体相机与平面反射不能同时开启';
    if(enabled.planar)disabled.stereo='请先关闭平面反射';
    if(!allowsNativeSsr(drawingBuffer()))disabled.ssr='当前视口超过 SSR 的 320 MiB 预算，使用局部反射探针';
    return {disabled,hardwareRayQuery:caps?.rayQuery.supported===true};
  };
  const changeProfile = (mode:AntialiasMode, next:typeof enabled, fog:typeof fogQuality) => {
    if(!renderer||!originalProfile)throw Error('渲染器不可用');
    const {diffuseGi:_,...base}=originalProfile;
    const gi=next.diffuseGi||next.tracedReflections;
    const renderPath=mode==='msaa'?'forward':gi||next.contactShadows?'deferred':originalProfile.renderPath;
    if(gi){
      const {capabilities}=renderer.inspect({fields:['capabilities']});
      const {profile}=resolveDiffuseGiTier('medium',giScene,capabilities).unwrap();
      if(!profile.diffuseGi)throw Error('当前设备未通过实时 GI 能力检查');
      const diffuseGi={...profile.diffuseGi,...next.tracedReflections?{reflections:{maxRoughnessToTrace:.4,roughnessFadeLength:.1}}:{}};
      const result=renderer.setProfile({...base,renderPath,ibl:false,volumetricFog:fogProfiles[fog],diffuseGi});
      if(!result.ok)throw result.error;
    }else {
      const result=renderer.setProfile({...base,renderPath,volumetricFog:fog===defaultFog?base.volumetricFog:fogProfiles[fog]});
      if(!result.ok)throw result.error;
    }
  };
  const setEffect = (id:Effect,on:boolean) => {
    if(enabled[id]===on)return;
    if(on&&support().disabled[id])throw Error(support().disabled[id]);
    const next={...enabled,[id]:on};
    if(id==='tracedReflections'&&on)next.diffuseGi=true;
    if(id==='diffuseGi'&&!on)next.tracedReflections=false;
    if(id==='diffuseGi'||id==='tracedReflections'||id==='contactShadows')changeProfile(aa,next,fogQuality);
    if((id==='diffuseGi'||id==='tracedReflections')&&on)giFailure='';
    switch(id){
      case 'depthOfField':
        // Keep a deep field for architectural sightlines; close views focus on their authored subject.
        companion(DepthOfField,{focusDistance:7,fStop:8,maxRadiusPixels:2.5,quality:DepthOfFieldQualityValue.high},on);
        if(on)for(const [entity, metres] of focusDistances)world.set(entity, DepthOfField, {focusDistance:metres}).unwrap();
        break;
      case 'motionBlur': companion(MotionBlur,{shutterAngle:50,maxRadiusPixels:3,sampleCount:8},on);break;
      case 'lensFlare': companion(LensFlare,{intensity:.12,threshold:3.5,bokehSize:3},on);break;
      case 'barrelDistortion': companion(BarrelDistortion,{strength:.012},on);break;
      case 'autoExposure':
        for(const {entity,camera} of originals) {
          const authored=on?gradedAutoExposure(world.get(entity,Camera).unwrap().exposure):camera;
          world.set(entity,Camera,{exposureMode:on?CAMERA_EXPOSURE_MODE_AUTO:camera.exposureMode,
            compensationEv:authored.compensationEv,rangeEv:authored.rangeEv,rates:authored.rates}).unwrap();
        }
        break;
      case 'weightedTransparency': for(const {entity,camera} of originals)world.set(entity,Camera,{transparency:on?TRANSPARENCY_WEIGHTED_BLENDED:camera.transparency}).unwrap();break;
      case 'dynamicResolution': companion(DynamicResolution,{minScale:0.72,maxScale:1.0,targetGpuMs:22},on);patchCamera({},true);break;
      case 'stereo': companion(StereoCamera,{eyeSeparation:.064,convergence:4,layout:StereoLayoutValue['side-by-side']},on);break;
      case 'planar':
        companion(PlanarReflection,{normal:[0,1,0],distance:.30,clipBias:.002,distortion:.15,resolutionScale:.5,updateIntervalFrames:2,generateMipmaps:true},on);
        bindPlanarFloor(on);
        break;
      case 'contactShadows':
        if(on) contactLight=world.spawn({component:Name,data:{value:'PDR/接触阴影测试光'}},
          {component:DirectionalLight,data:{direction:[-.4,-1,-.25],color:[1,1,1],intensity:sceneLightsOn ? .12 : 0,castShadow:false,contactShadowLength:.22}}).unwrap();
        else if(contactLight!==undefined){world.despawn(contactLight).unwrap();contactLight=undefined;}
        break;
      case 'vignette': case 'chromaticAberration': case 'filmGrain': {
        companion(LensEffects,{vignetteIntensity:next.vignette ? .14 : 0,chromaticAberration:next.chromaticAberration ? .24 : 0,
          grainIntensity:next.filmGrain ? .018 : 0},next.vignette||next.chromaticAberration||next.filmGrain);
        break;
      }
    }
    Object.assign(enabled,next);
  };
  const setAA = (mode:AntialiasMode) => {
    if(mode===aa)return;
    const reason=support().disabled[mode];if(reason)throw Error(reason);
    if(aa==='msaa'||mode==='msaa')changeProfile(mode,enabled,fogQuality);
    if(mode!=='taa'&&mode!=='tsr')setEffect('dynamicResolution',false);
    patchCamera({antialias:aaModes[mode]},true);
    aa=mode;
  };
  const setTone = (mode:Tonemap) => {patchCamera({tonemap:toneModes[mode]});tone=mode;};
  const setFogQuality = (mode:typeof fogQuality) => {
    if(mode!==fogQuality){changeProfile(aa,enabled,mode);fogQuality=mode;}
  };
  const setExposure = (exposure:number) => patchCamera({exposure,...enabled.autoExposure?gradedAutoExposure(exposure):{}});
  const setCamera = (id:CameraControl,value:number) => {
    const {min,max}=CAMERA_CONTROLS[id];
    if(!Number.isFinite(value)||value<min||value>max)return;
    if(id==='exposure')setExposure(value);
    else patchCamera({[id]:value});
  };
  const reset = () => {
    for(const id of Object.keys(enabled) as Effect[])if(!presentationEffects.includes(id))setEffect(id,false);
    setAA(defaultAA);setFogQuality(defaultFog);setTone(defaultTone);giFailure='';
    for (const {entity,camera} of originals){
      const {exposure,temperature,tint,bloomIntensity}=camera;
      world.set(entity,Camera,{exposure,temperature,tint,bloomIntensity,...enabled.autoExposure?gradedAutoExposure(exposure):{}}).unwrap();
    }
    const {disabled}=support();
    for(const id of presentationEffects)setEffect(id,!disabled[id]);
  };
  const dispose = () => {
    for(const id of Object.keys(enabled) as Effect[])setEffect(id,false);
  };
  reset();
  const inspectGi = () => {
    if(!enabled.diffuseGi)return;
    const gi=renderer?.inspect({fields:['diffuseGi']}).diffuseGi;
    if(gi?.state==='failed'){
      setEffect('diffuseGi',false);
      giFailure='实时 GI / 光追初始化失败，已恢复常规渲染';
    }
    return gi;
  };
  const read = () => {
    const {exposure,temperature,tint,bloomIntensity}=world.get(cameras[0],Camera).unwrap();
    const gi=inspectGi();
    const s=support();
    const giState=enabled.diffuseGi
      ? gi?.state==='ready'?'实时 GI 已就绪':'实时 GI 正在准备'
      : giFailure;
    const snapshot=renderer?.inspect({fields:['views','limits','temporalTarget','temporal','deviceInfo']});
    const adapterInfo=snapshot?.deviceInfo?.adapterInfo??null;
    const hwProfile=resolveWindowsStartupProfile({
      userAgent:typeof navigator!=='undefined'?navigator.userAgent:'',
      platform:typeof navigator!=='undefined'?navigator.platform:'',
      adapterInfo,
      maxBufferSize:snapshot?.limits?.maxBufferSize,
    });
    const tierLabel={discrete:'独显档',integrated:'核显档',software:'软件回退档'}[hwProfile.gpuTier];
    const backendSuffix=adapterInfo?.nativeBackend?` / ${adapterInfo.nativeBackend}`:'';
    const adapterSummary=`当前显卡：${hwProfile.adapterLabel}（${tierLabel}${backendSuffix}）`;
    const view=snapshot?.views?.find(v=>v.output==='screen' && v.renderedFrames>0 && v.width>0 && v.height>0);
    const extent=view?.dynamicResolution?.extent;
    // A single display camera can use the primary recorder; it need not appear in views[].
    const target=snapshot?.temporalTarget?.descriptor;
    const history=view?.temporal??snapshot?.temporal;
    const buffer=drawingBuffer();
    const width=buffer?Math.min(buffer.width,Math.round(buffer.height*16/9)):0;
    const height=buffer?Math.min(buffer.height,Math.round(buffer.width*9/16)):0;
    const pixels={viewWidth:view?.width??width,viewHeight:view?.height??height,
      internalWidth:extent?.internalWidth??target?.width??view?.width??width,
      internalHeight:extent?.internalHeight??target?.height??view?.height??height,
      source:extent||target?'attachment' as const:view?'view' as const:'camera' as const,
      maxDimension:snapshot?.limits?.maxTextureDimension2D??0,separateEyes:view?.eye!==undefined};
    const temporal=history && (history.mode==='taa' || history.mode==='tsr')
      ? {mode:history.mode.toUpperCase(),valid:history.historyValid} : undefined;
    return {effects:{...enabled},antialias:aa,tonemap:tone,fogQuality,renderScale:1,pixels,temporal,
      camera:{exposure,temperature,tint,bloomIntensity},unavailable:s.disabled,hardwareRayQuery:s.hardwareRayQuery,giState,
      adapterSummary,
      ...(hwProfile.windowsDualGpuHint?{windowsDualGpuHint:hwProfile.windowsDualGpuHint}:{})};
  };
  return {
    read,inspectGi,setEffect,setAA,setTone,setFogQuality,setCamera,setExposure,setFocusDistance,reset,dispose,ownsEffect:(id:string):id is Effect=>Object.hasOwn(enabled,id),
    setSceneLightsOn:(on:boolean)=>{
      if(on===sceneLightsOn)return;
      sceneLightsOn=on;
      if(contactLight!==undefined)world.set(contactLight,DirectionalLight,{intensity:on ? .12 : 0}).unwrap();
    },
    setScale:(value:number)=>{if(value!==1)throw Error('项目锁定显示像素，渲染比例为 100%');},
  };
}
