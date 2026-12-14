import {installServiceStage} from './pdr-service-stage';
import {serviceStageIds} from './pdr-service-stage-anchors';
import {installRouletteSettlement} from './pdr-roulette-settlement';
import {installSapphireFiveFixes} from './pdr-sapphire-five-fixes';
import {detachRetiredHallRenderers, fitBarStools, installStep1HighPoly} from './pdr-step1-highpoly';
import {installStep2SapphireFoyer, SAPPHIRE_FOYER_SAMPLER_GUID, SAPPHIRE_FOYER_SCENE_GUID} from './pdr-step2-sapphire-foyer';
import {installHallGrade} from './pdr-sapphire-hall-grade';
import {installStageBCyberpunk, STAGE_B_HIGHPOLY_SCENE_GUID, STAGE_B_SAMPLER_GUID, stageBHoloMaterial} from './pdr-stage-b-cyberpunk';
import {holoBarrierMaterial, installStep3HighPolyAndHolo, STEP3_MESH_GUIDS, STEP3_SAMPLER_GUID} from './pdr-step3-highpoly';
import {barOuterGlazingMaterial, barWaterfallCausticsMaterial, installStep4BarWaterfall, mimeticPlungePoolMaterial, mimeticWaterCurtainMaterial, STEP4_BAR_WATERFALL_SCENE_GUID, STEP4_SAMPLER_GUID} from './pdr-step4-bar-waterfall';
import {baccaratHoloBeamMaterial, baccaratHoloFieldMaterial, installStep5BaccaratTable, STEP5_BACCARAT_SCENE_GUID, STEP5_SAMPLER_GUID} from './pdr-step5-baccarat-table';
import {installStep6ArchitecturalProps, STEP6_MIRROR_MOUNT_STAGE_GUID, STEP6_MIRROR_MOUNT_VIP_GUID, STEP6_SAMPLER_GUID, STEP6_SCENE_GUID} from './pdr-step6-architectural-props';
import {installBotanicalMotion, STEP8_SAMPLER_GUID, step8BotanicalAssetRefs, type Step8BotanicalGuidConfig} from './pdr-botanical-motion';
import {installStep9ObsidianCeiling, STEP9_OBSIDIAN_CEILING_SAMPLER_GUID, STEP9_OBSIDIAN_CEILING_SCENE_GUID} from './pdr-step9-obsidian-ceiling';
import {installStep10RingWalls, STEP10_PIETRA_RETURN_MATERIAL_GUID, STEP10_RING_WALLS_SAMPLER_GUIDS, STEP10_RING_WALLS_SCENE_GUID, STEP10_SMOKED_BRONZE_MATERIAL_GUID} from './pdr-step10-ring-walls';
import {clubAudioAssetRefs, type ClubAudioGuidConfig, installClubAudio} from './pdr-club-audio';
import {innerFinishAssets,innerFinishRefs} from './pdr-inner-door-finishes';
import {installStreetFinishes,streetFinishAssets,streetMaterialRefs} from './pdr-street-finishes';
import {mountClubProjection} from './pdr-club-projection';
import {catOpticalMaterial, installCatOptics} from './pdr-cat-optics';
import {installGalleryLight} from './pdr-gallery-light';
import {installHallCeilingLighting} from './pdr-hall-ceiling-lighting';
import {installClubLighting} from './pdr-club-lighting';
import {installSuiteHqLights} from './pdr-suite-corridor-hq-lights';
import {installHallOcclusion} from './pdr-hall-occlusion';
import {installDynamicLod} from './pdr-dynamic-lod';
import {nativeViewport} from './pdr-native-resolution';
import {resolveWindowsStartupProfile} from './pdr-windows-platform';
import {installFixedLighting, fixedShadowNumbers} from './pdr-local-light-budget';
import {completeRetiredSlots} from './pdr-imported-material-slots';
import {installWallResponse} from './pdr-wall-response';
import {foyerPavingAssets,foyerPavingRefs} from './pdr-foyer-paving';
import {nativeFloorAssets,nativeFloorGuid,nativeFloorMaterialKey} from './pdr-native-floor-assets';
import {installDisplayHierarchy} from './pdr-display-hierarchy';
import {installElevationAndSoffitLights} from './pdr-elevation-and-soffit-lights';
import type {AssetHandle} from '@forgeax/engine/types';
import {installFoyerRefit} from './pdr-foyer-refit';
import {installMirrorBalls} from './pdr-mirror-balls';
import {heroRefractiveMaterial} from './pdr-hero-refractive-material';
import {causticTextureAsset,installBarCaustic} from './pdr-bar-caustics';
import {CAMERA_BLOOM,GTAO,nextHistoryVersion,validatePostProfile} from './pdr-post-profile-wb017';
import {liquidOpticalAssets,liquidOpticalGuid,liquidOpticalKeys} from './pdr-liquid-optical-materials';
import {drinkShellMaterial} from './pdr-drink-shell-material';
import {installMovingHeads} from './pdr-fixtures-d051';
import {installStageShafts,stageShaftMaterial} from './pdr-stage-light-shafts';
import {installPlantRepair} from './pdr-plant-repair';
import {installGlassGuards} from './pdr-glass-guards';
import {installOtherScreens} from './pdr-other-screens';
import {installDanceFloorMist} from './pdr-dance-floor-mist';
import {installWetFloor} from './pdr-wet-floor';
import {installFinishes} from './pdr-installed-finishes';
import {installHallFitoutClearance} from './pdr-hall-fitout-clearance';
import {installWallRenewal} from './pdr-wall-renewal';
import {architecturalFinishGuids,INSTALLED_FINISH_SCENE,INSTALLED_FLOOR_TRIM,type ArchitecturalFinish} from './pdr-installed-finish-ids';
import {installLiquidMotion, LIQUIDS_RESOURCE} from './pdr-liquid-motion';
import {meshPositions} from './pdr-mesh-channels';
import {tuneNewLayout} from './pdr-newlayout-lighting';
import {installPracticalLights} from './pdr-practical-lights';
import {applyFurnitureClearance} from './pdr-furniture-clearance';
import {arrangeGroundSeating} from './pdr-ground-seating';
import {brandAmbient, installForgeAxBrandLighting} from './pdr-forgeax-brand-lighting';
import {readDrinkOptics} from './pdr-optics-inspection';
/** Full club candidate. Imported R8 ground + WorkBuddy015 upper; Codex native FX/observation; no gameplay. */
import {NAV_CHANNEL} from './pdr-navigation-status';
import {RENDER_CONTROL_CHANNEL} from './pdr-render-controls-protocol';
import {installRenderControls} from './pdr-render-controls';
import {installCameraControls, fogProfiles} from './pdr-camera-controls';
import {installPhase2Ring, isRetiredStairVisual, PHASE2_SOLID_NAMES, PHASE2_RETIRED_COLLIDERS} from './pdr-phase2-ring';
const ENTRY={eye:[0,1.64,-1.1] as const,yaw:0,pitch:0};
const GLASS_GUID=AssetGuid.format(AssetGuid.derive(definePackageId('61898430-9733-4d13-820b-2c3599a8cab6'),'material/drink-shell-d052'));
const floorRefs=(installed:boolean,planar:boolean)=>['M_FLOOR_TILE','M_DANCE_TILE'].map(slot=>({
  $asset:nativeFloorGuid(nativeFloorMaterialKey(slot,installed)+(planar?'/planar':'')),
}));
import {OBSERVATION_BOOKMARKS as BOOKMARKS} from './pdr-observation-bookmarks';
import {installUpperGalleryFitout} from './pdr-upper-gallery-fitout';
import {excludeOuterAndFloorShadowCasters} from './pdr-outer-shadow-cull';
import {collisionSourceNames} from './pdr-newlayout-collision-names';
import {BODY, installPhysicalNavigation, isSolidMesh, shouldMouseLook} from './pdr-physical-navigation';
import rapier3d from '@forgeax/engine/physics-rapier3d';
import {Collider, ColliderShapeValue, PhysicsWorldResource, RigidBody, RigidBodyTypeValue} from '@forgeax/engine/physics';
import { AssetGuid, definePack, definePackageId } from '@forgeax/engine/pack/source';
import { ok } from '@forgeax/engine/types';
import type { Plugin } from '@forgeax/engine/plugin';
import type { EntityHandle } from '@forgeax/engine/ecs';
import type { MeshAsset } from '@forgeax/engine/types';
import { defineResource, defineSystem, Time, Update } from '@forgeax/engine/ecs';
import { INPUT_SNAPSHOT_RESOURCE_KEY, type InputSnapshot } from '@forgeax/engine/input';
import { euler, quat } from '@forgeax/engine/math';
import { getActiveCamera, setActiveCamera, AmbientOcclusion, ANTIALIAS_SMAA, ANTIALIAS_NONE, TONEMAP_ACES_FILMIC, Camera, CameraView, Skylight, ReflectionProbe, REFLECTION_PROBE_UPDATE_ONCE, MeshFilter, MeshRenderer, PointLight, RectAreaLight, SpotLight, ShadowParticipation, Visibility, VisibilityStateValue } from '@forgeax/engine/render';
import { Name, Transform, GlobalTransform, Children, ChildOf, worldDespawnScene } from '@forgeax/engine/scene';
const CALIBRATION_RESOURCE = defineResource<Record<string, (...args: any[]) => any>>('cyberpunk.scale.calibration');

const CAMERA_NAMES = ["CAM01_ENTRANCE", "CAM05_DEEP_REVERSE", "CAM02_BAR", "CAM03_BOOTHS", "CAM06_GALLERY_WEST", "CAM07_GALLERY_EAST", "CAM04B_DEEP_UNDER_BRIDGE", "CAM09_CUTAWAY", "CAM08_BOTTLES", "FP_STAND_BAR", "FP_SIT_BOOTH", "THIRD_BAR", "THIRD_BOOTH", "FP_AISLE", "FP_STAIR_BOTTOM", "FP_STAIR_MID", "FP_STAIR_UPPER", "FP_SIT_TABLE_DETAIL", "FP_GALLERY_EXIT", "CAM04_DEEP_FORWARD"] as const;

// The imported glTF is already Y-up; apply no additional axis/scale conversion.
export const scene: Plugin.Object<{ readonly scene: string; readonly carpetScene:string;
  readonly rearFinishesScene:string; readonly hallFittingsScene:string; readonly installedFinishScene:string; readonly floorTrim:string;
  readonly finishSamplers:readonly string[]; readonly boothHall:string; readonly boothVip:string; readonly boothStageTable:string;
  readonly mirrorBallMeshes:readonly string[];
  readonly foyerPaving:Readonly<Record<string,string>>;
  readonly architecturalFinishes:Readonly<Record<ArchitecturalFinish,string>>;
  readonly originalFloor:{readonly standard:readonly string[];readonly planar:readonly string[]};
  readonly installedFloor:{readonly standard:readonly string[];readonly planar:readonly string[]};
  readonly wb018Decor: string; readonly stageSign: string; readonly liquidTemplates: readonly string[];
  readonly serviceStageMeshes: readonly string[];
  readonly headMeshes: readonly string[];
  readonly barStoolMesh: string;
  readonly rouletteSettlementMeshes:readonly string[];
  readonly step1HighPolyMeshes: readonly string[];
  readonly step2SapphireFoyerScene: string;
  readonly stageShaftMaterial:string;
  readonly stageBHighPolyScene:string;
  readonly stageBHoloCyan:string;
  readonly stageBHoloMagenta:string;
  readonly step3HighPolyMeshes:readonly string[];
  readonly holoBarrierMaterial:string;
  readonly step4WaterfallScene:string;
  readonly step4WaterMaterial:string;
  readonly step4PoolMaterial:string;
  readonly step4OuterGlazingMaterial:string;
  readonly step4CausticsMaterial:string;
  readonly step5BaccaratScene:string;
  readonly step5HoloFieldCyan:string;
  readonly step5HoloFieldCoral:string;
  readonly step5HoloBeamCyan:string;
  readonly step5HoloBeamGold:string;
  readonly step5HoloBeamCoral:string;
  readonly step6ArchitecturalScene:string;
  readonly step8Botanicals:Step8BotanicalGuidConfig;
  readonly step9ObsidianCeilingScene:string;
  readonly step10RingWallsScene:string;
  readonly step10PietraReturnMaterial:string;
  readonly step10SmokedBronzeMaterial:string;
  readonly clubAudioClips:ClubAudioGuidConfig;
  readonly catBodyMaterial:string; readonly catEyeMaterial:string; readonly catSkinMaterial:string;
  readonly innerDoorFinishes:Readonly<Record<string,string>>;
  readonly streetFinishes:readonly string[];
  readonly phase2RingScene:string; readonly phase2InnerDoorScene:string;
  readonly glassMaterial: string; readonly heroGlassMeshes: readonly string[]; readonly liquidMaterials: readonly string[];
  readonly barCaustic:string; readonly heroRefractiveMaterial:string }> = {
  name: 'cyberpunk/newlayout-observer',
  inject: ['world', 'assets', 'gameHost'],
  async apply(ctx, config) {
    await ctx.plugin(rapier3d);
    const { world } = ctx;
    const assets = ctx.assets!;
    const loaded = await assets.load(assets.parseGuid(config.scene), 'scene');
    if (!loaded.ok) throw loaded.error;
const readScaleBounds = (rootNames: readonly string[]) => {
  const world = ctx.world;
  const assets = ctx.assets!;
  const entities = Array.from(world.query({ read: [Name] }).unwrap(), row => row.entity);
  return rootNames.map(name => {
    const matches = entities.filter(e => world.get(e, Name).unwrap().value === name);
    if (matches.length !== 1) return { name, status: matches.length ? 'ambiguous-name' : 'missing-root' };
    const root = matches[0];
    const min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity];
    const pending = [root], seen = new Set<number>();
    let meshCount = 0, vertexCount = 0, aabbFallbackCount = 0;
    const errors: { entity: number; error: string }[] = [];
    while (pending.length) {
      const entity = pending.pop()!;
      if (seen.has(entity)) continue;
      seen.add(entity);
      const children = world.get(entity, Children);
      if (children.ok) for (const child of children.value.entities) pending.push(child as EntityHandle);
      const filter = world.get(entity, MeshFilter);
      if (!filter.ok || filter.value.assetHandle === 0) continue;
      const transform = world.get(entity, GlobalTransform);
      const content = assets.read(filter.value.assetHandle);
      if (!transform.ok || !content.ok) { errors.push({ entity, error: !transform.ok ? transform.error.code : !content.ok ? content.error.code : 'unknown' }); continue; }
      const mesh = content.value as MeshAsset;
      const m = transform.value.world; // column-major, parent-inclusive; DO NOT multiply parent again.
      let positions: Float32Array | undefined = meshPositions(mesh);
      if (!positions && mesh.aabb?.length === 6) {
        // Packed meshes may omit CPU positions. This is conservative, not exact shape bounds.
        const b = mesh.aabb, corners: number[] = [];
        for (const x of [b[0], b[3]]) for (const y of [b[1], b[4]]) for (const z of [b[2], b[5]]) corners.push(x, y, z);
        positions = new Float32Array(corners); aabbFallbackCount++;
      }
      if (!positions) { errors.push({ entity, error: 'mesh-positions-and-aabb-unavailable' }); continue; }
      meshCount++;
      for (let i = 0; i + 2 < positions.length; i += 3) {
        const x = positions[i], y = positions[i + 1], z = positions[i + 2];
        const p = [m[0]*x+m[4]*y+m[8]*z+m[12], m[1]*x+m[5]*y+m[9]*z+m[13], m[2]*x+m[6]*y+m[10]*z+m[14]];
        if (!p.every(Number.isFinite)) { errors.push({ entity, error: 'nonfinite-world-position' }); continue; }
        vertexCount++;
        for (let axis = 0; axis < 3; axis++) { min[axis] = Math.min(min[axis], p[axis]); max[axis] = Math.max(max[axis], p[axis]); }
      }
    }
    const global = world.get(root, GlobalTransform);
    const transform = world.get(root, Transform);
    const ancestors = []; let ancestor = root;
    const visited = new Set<number>();
    while (!visited.has(ancestor)) {
      visited.add(ancestor);
      const relation = world.get(ancestor, ChildOf);
      if (!relation.ok || relation.value.parent === null) break;
      ancestor = relation.value.parent;
      const parentName = world.get(ancestor, Name), parentLocal = world.get(ancestor, Transform), parentWorld = world.get(ancestor, GlobalTransform);
      ancestors.push({ entity: ancestor, name: parentName.ok ? parentName.value.value : null, localScale: parentLocal.ok ? Array.from(parentLocal.value.scale) : null, worldMatrix: parentWorld.ok ? Array.from(parentWorld.value.world) : null });
    }
    return { name, entity: root, status: errors.length ? 'incomplete' : vertexCount ? 'measured' : 'no-mesh-data',
      basis: 'Engine-native Y-up meters', method: aabbFallbackCount ? 'mixed positions and conservative transformed local AABB corners' : 'all actual CPU mesh POSITION vertices through GlobalTransform.world',
      meshCount, vertexCount, aabbFallbackCount, min: vertexCount ? min : null, max: vertexCount ? max : null,
      dimensions: vertexCount ? max.map((value, axis) => value-min[axis]) : null,
      localScale: transform.ok ? Array.from(transform.value.scale) : null, rootWorldMatrix: global.ok ? Array.from(global.value.world) : null,
      ancestors, errors };
  });
};

    await ctx.effect(async function* () {
      yield () => assets.release(loaded.value).unwrap();
      // These glTF libraries have dedicated finish samplers. Preserve their
      // addressing and mip chains when increasing detail at grazing angles.
      for (const guid of config.finishSamplers) {
        const sampler = (await assets.load(assets.parseGuid(guid), 'sampler')).unwrap();
        yield () => assets.release(sampler).unwrap();
        const original = assets.read(sampler).unwrap();
        const previous = {
          minFilter:original.minFilter ?? 'nearest', magFilter:original.magFilter ?? 'nearest',
          mipmapFilter:original.mipmapFilter ?? 'nearest', maxAnisotropy:original.maxAnisotropy ?? 1,
        };
        assets.update(sampler, {minFilter:'linear',magFilter:'linear',mipmapFilter:'linear',maxAnisotropy:16}).unwrap();
        yield () => assets.update(sampler, previous).unwrap();
      }
      const root = assets.instantiate(loaded.value, world).unwrap();
      // Set authored poses before registering furniture collision and table lamps.
      arrangeGroundSeating(world);
      yield applyFurnitureClearance(world);
      const fittingsAsset=(await assets.load(assets.parseGuid(config.hallFittingsScene),'scene')).unwrap();
      yield ()=>assets.release(fittingsAsset).unwrap();
      const fittings=assets.instantiate(fittingsAsset,world).unwrap();
      yield ()=>worldDespawnScene(world,fittings).unwrap();
      const rearAsset = (await assets.load(assets.parseGuid(config.rearFinishesScene), 'scene')).unwrap();
      yield () => assets.release(rearAsset).unwrap();
      const rear = assets.instantiate(rearAsset, world).unwrap();
      yield () => worldDespawnScene(world, rear).unwrap();
      // WB018 selected-object candidate: official asset/GUID import, no full-scene replacement.
      const decorLoaded=(await assets.load(assets.parseGuid(config.wb018Decor),'scene')).unwrap();
      yield ()=>assets.release(decorLoaded).unwrap();
      const decorRoot=assets.instantiate(decorLoaded,world).unwrap();
      yield ()=>worldDespawnScene(world,decorRoot).unwrap();
      const ledLoaded=(await assets.load(assets.parseGuid(config.stageSign),'scene')).unwrap();
      yield ()=>assets.release(ledLoaded).unwrap();
      const ledRoot=assets.instantiate(ledLoaded,world).unwrap();
      yield ()=>worldDespawnScene(world,ledRoot).unwrap();
      // D113: separate formally imported floor finishes; original scene stays intact.
      // GLB already uses final deck Y=3.65; its D113_CARPET prefix is deliberately
      // outside the existing elevation/collision/ground-wetness owners.
      const carpetLoaded=(await assets.load(assets.parseGuid(config.carpetScene),'scene')).unwrap();
      yield ()=>assets.release(carpetLoaded).unwrap();
      const carpetRoot=assets.instantiate(carpetLoaded,world).unwrap();
      yield ()=>worldDespawnScene(world,carpetRoot).unwrap();
      // D189 phase 2: the four-sided ring, street entrance, level former-stair
      // portals, two outside stair pockets and +3.65 m connectors.  Instantiated
      // before the display hierarchy so every new mesh gets a native Layer.
      const phase2=await installPhase2Ring(world,assets,config.phase2RingScene,config.phase2InnerDoorScene,config.innerDoorFinishes);
      yield ()=>phase2.dispose();
      yield await installStreetFinishes(world,assets,config.streetFinishes);
      const mountedFixtures = new Map(Array.from(world.query({read:[Name]}).unwrap(),row=>[row.get(Name).value,row.entity] as const));
      {
        const name = 'BAR_CANOPY';
        const fixture=mountedFixtures.get(name);
        if(fixture===undefined)throw new Error('Missing replaced fixture '+name);
        const prior=world.get(fixture,Visibility);
        const oldState=prior.ok?prior.value.state:VisibilityStateValue.inherited;
        if(prior.ok)world.set(fixture,Visibility,{state:VisibilityStateValue.hidden}).unwrap();
        else world.addComponent(fixture,{component:Visibility,data:{state:VisibilityStateValue.hidden}}).unwrap();
        yield ()=>world.set(fixture,Visibility,{state:oldState}).unwrap();
      }
      // Retain imported slot IDs for authored overrides and repair only unused,
      // default-less slots. The loaded scene owns the original material handles.
      const importedMeshes=new Set(Array.from(world.query({read:[MeshFilter]}).unwrap(),row=>row.get(MeshFilter).assetHandle));
      for(const handle of importedMeshes){
        const mesh=assets.read(handle).unwrap();
        const materialSlots=completeRetiredSlots(mesh);
        if(!materialSlots)continue;
        assets.update(handle,{materialSlots}).unwrap();
        yield ()=>assets.update(handle,{materialSlots:mesh.materialSlots}).unwrap();
      }
      ctx.gameHost?.setPointerLockAllowed?.(true);
      yield () => ctx.gameHost?.setPointerLockAllowed?.(false);
      yield () => worldDespawnScene(world, root).unwrap();
      // Temporary diffuse-only geometry inspection fill, not the art lighting design.
      // No equirect, no probe/specular claim, no extra PointLight/SpotLight.
      const inspectionIrradiance = [1.5, 1.8, 2.4];
      const artAmbient = brandAmbient.irradiance;
      let inspectionFill = false;
      const inspectionLight = world.spawn(
        { component: Name, data: { value: 'DIAGNOSTIC/geometry-inspection-not-art-lighting' } },
        { component: Skylight, data: { intensity: 0.30, color: brandAmbient.sky, ambientIrradiance: artAmbient } },
      ).unwrap();
      yield () => { if (world.get(inspectionLight, Skylight).ok) world.despawn(inspectionLight).unwrap(); };
      const roomProbe=world.spawn(
        {component:Name,data:{value:'PDR/new-layout-front-hall-reflection-probe'}},
        {component:Transform,data:{pos:[0,3.85,-10]}},
        {component:ReflectionProbe,data:{halfExtents:[14.4,4.45,12.2],resolution:128,updateIntent:REFLECTION_PROBE_UPDATE_ONCE,intensity:.92,boxProjection:true}},
      ).unwrap();
      yield ()=>world.despawn(roomProbe).unwrap();
      // D059: capture actual nearby fixtures above the hero drinks. A small
      // local domain avoids using the distant hall-centre cubemap at the bar.
      // Renderer owns cube capture, PMREM, Fresnel and selection; not RT.
      const barDrinkProbe=world.spawn(
        {component:Name,data:{value:'PDR/bar-drinks-local-reflection-D059'}},
        {component:Transform,data:{pos:[10.86,2.02,-8.90]}},
        {component:ReflectionProbe,data:{halfExtents:[3.10,2.42,5.80],priority:20,resolution:128,
          updateIntent:REFLECTION_PROBE_UPDATE_ONCE,intensity:1.34,boxProjection:true}},
      ).unwrap();
      yield ()=>world.despawn(barDrinkProbe).unwrap();
      const plantRepair=installPlantRepair(world,assets);
      yield ()=>plantRepair.dispose();
      const otherScreens=await installOtherScreens(world,assets,config.boothHall,config.boothVip,config.boothStageTable);
      yield ()=>otherScreens.dispose();
      const imported = Array.from(world.query({ read: [Name, Camera, Transform] }).unwrap(), row => row.entity);
      for(const entity of imported){if(world.get(entity,CameraView).ok)world.set(entity,CameraView,{enabled:false}).unwrap();}
      const cameras = CAMERA_NAMES.map(name => {
        const entity = imported.find(e => world.get(e, Name).unwrap().value === name);
        if (entity === undefined) throw new Error(`PDR v2 imported camera missing: ${name}`);
        const t = world.get(entity, Transform).unwrap();
        const c = world.get(entity, Camera).unwrap();
        const saved = { pos: Array.from(t.pos), quat: Array.from(t.quat) };
        const horizontalFov = 2 * Math.atan(Math.tan(c.fov / 2) * c.aspect);
        if (!world.get(entity, CameraView).ok) {
          world.addComponent(entity, { component: CameraView, data: { enabled: false } }).unwrap();
        } else world.set(entity, CameraView, { enabled: false }).unwrap();
        // The player and authored cameras share the same hall grade, including the reset baseline.
        world.set(entity, Camera, { autoAspect: false, aspect: 16 / 9, tonemap: TONEMAP_ACES_FILMIC, antialias: ANTIALIAS_SMAA, exposureMode: 0, exposure: 1.04,
          whitePoint: 4, ...CAMERA_BLOOM }).unwrap();
        if(world.hasComponent(entity,AmbientOcclusion))world.set(entity,AmbientOcclusion,GTAO).unwrap();
        else world.addComponent(entity,{component:AmbientOcclusion,data:GTAO}).unwrap();
        return { entity, name, saved, horizontalFov };
      });
      const cutaway = Array.from(world.query({ read: [Name] }).unwrap(), row => row.entity)
        .filter(entity => {
          const name = world.get(entity, Name).unwrap().value;
          return name === 'ARCH_ROOF_SLAB' || name === 'ARCH_WALL_SOUTH';
        }).map(entity => {
          const original = world.get(entity, Visibility);
          const state = original.ok ? original.value.state : VisibilityStateValue.inherited;
          if (!original.ok) world.addComponent(entity, { component: Visibility, data: { state } }).unwrap();
          return { entity, state };
        });
      const previousActiveCamera = getActiveCamera(world);
      yield () => {
        if (previousActiveCamera) setActiveCamera(world, previousActiveCamera.entity);
      };
      const calibrationMeshes = Array.from(world.query({ read: [Name] }).unwrap(), row => row.entity)
        .filter(e => world.get(e, Name).unwrap().value.startsWith('CALIB'));
      for (const e of calibrationMeshes) {
        if (!world.get(e, Visibility).ok) world.addComponent(e, {component: Visibility, data: {state: VisibilityStateValue.inherited}}).unwrap();
      }
      let humansVisible = false;
      for (const e of calibrationMeshes) world.set(e, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
      let freeMove = false;
      let selected = 13;
      let keyboardAllowed=false;
      let physical: ReturnType<typeof installPhysicalNavigation> | null = null;
      let queuedJump = false;
      const keyCodes = ['Digit1','Digit2','Digit3','Digit4','Digit5','Digit6','Digit7','Digit8','Digit9',
        'F1','F2','F3','F4','F5','F6','F7','F8','F9','F10','F11'];
      const eyeHeight = () => cameras[selected].name.startsWith('FP_SIT_') ? 1.20 : 1.64;
      let yaw = 0, pitch = 0, roll = 0;
      let mouseLookCaptured=false;
      let lastPointerLocked=false;
      const keys = new Map<string, boolean>();
      let step9ObsidianCeiling: Awaited<ReturnType<typeof installStep9ObsidianCeiling>> | null = null;
      const select = (index: number, subjectDistance?:number) => {
        selected = index;
        mouseLookCaptured=false;
        freeMove = cameras[index].name.startsWith('FP_');
        physical?.reset(cameras[index].saved.pos, eyeHeight());
        queuedJump = false;
        for (let i = 0; i < cameras.length; i++) {
          world.set(cameras[i].entity, CameraView, { enabled: i === index }).unwrap();
        }
        const camera = cameras[index];
        // A standing visitor looks between nearby furniture and the room; a composed shot has a known subject.
        quality.setFocusDistance(camera.entity, subjectDistance ?? (freeMove ? 3 : 7));
        // Native observation/editor selection must match the enabled render view.
        setActiveCamera(world, camera.entity);
        for (const item of cutaway) world.set(item.entity, Visibility, {
          state: index === 7 ? VisibilityStateValue.hidden : item.state,
        }).unwrap();
        step9ObsidianCeiling?.setCutawayHidden(index === 7);
        // Number keys restore the frozen authored viewpoint, including after free flight.
        world.set(camera.entity, Transform, camera.saved).unwrap();
        // WB017: cut only after a discrete camera jump, retain history during walking.
        world.set(camera.entity, Camera, {historyVersion:nextHistoryVersion(world.get(camera.entity,Camera).unwrap().historyVersion)}).unwrap();
        const rotation = euler.fromQuat(euler.create(), camera.saved.quat, 'YXZ');
        yaw = rotation.y; pitch = rotation.x; roll = rotation.z;
      };
      const enterEntrance=()=>{
        select(13);yaw=ENTRY.yaw;pitch=ENTRY.pitch;roll=0;
        const pose={pos:[...ENTRY.eye],quat:Array.from(quat.fromEuler(quat.create(),pitch,yaw,roll,'YXZ'))};
        world.set(cameras[13].entity,Transform,pose).unwrap();physical?.reset(ENTRY.eye,1.64);
      };
      const hallCollisionSources=new Map<number,AssetHandle<'mesh'>>();
      const collisionRoster: {name:string;entity:number;mesh:number}[]=[];
      const collisionPending=new Set(collisionSourceNames.filter(name=>isSolidMesh(name)&&!/^(?:BOOTH_D[EW][24]|SSB_TABLE_D[EW][24]|BOOTH_F[12][123]|SSB_TABLE_F1[123])$/.test(name)&&!plantRepair.removedNames.has(name)));
      // D189 phase 2: the old internal flights and the closed entrance-door
      // collider would plug the new level portals and the retained AFTERIMAGE
      // inner door. Register the 24 new solid ring meshes on the same native
      // Rapier3D trimesh roster; the original 130-object admission is untouched.
      for (const name of PHASE2_RETIRED_COLLIDERS) collisionPending.delete(name);
      for (const name of PHASE2_SOLID_NAMES) collisionPending.add(name);
      const collisionExcluded=collisionSourceNames.filter(name=>!collisionPending.has(name));
      // These original fittings project beyond the existing pier and stage wall colliders.
      for (const name of ['Bridge portal pier','Portal lintel','Stage steel uprights','Stage lattice','Stage wing acoustic backing','Folded pewter guest counter','Portrait lounge plinth','Basin coping','Basin middle tread','Basin lower landing']) collisionPending.add(name);
      let collisionExpected=collisionPending.size;
      const attached=new Set<number>();
      let collisionReady=false;
      let fitoutReady=false;
      const attachCollisionSystem=defineSystem({name:'cyberpunk-attach-loaded-collision',queries:[],fn:()=>{
        if(collisionReady||!fitoutReady)return;
        // Imported mesh components/refs become available after instantiate; discover on the live timeline.
        for(const row of Array.from(world.query({read:[Name,MeshFilter,Transform]}).unwrap(),row=>({
          name:row.get(Name).value,entity:row.entity,handle:row.get(MeshFilter).assetHandle}))){
          const {name,entity}=row;
          const handle=hallCollisionSources.get(entity)??row.handle;
          if(attached.has(entity)||!collisionPending.has(name)||!handle||!assets.read(handle).ok)continue;
          world.addComponent(entity,{component:RigidBody,data:{type:RigidBodyTypeValue.static}}).unwrap();
          world.addComponent(entity,{component:Collider,data:{shape:ColliderShapeValue.trimesh,mesh:handle}}).unwrap();
          collisionRoster.push({name,entity,mesh:handle});attached.add(entity);collisionPending.delete(name);
        }
        if(!collisionPending.size){const pw=world.getResource(PhysicsWorldResource);
          collisionReady=collisionRoster.every(x=>pw.hasBody(x.entity));}
      }});
      world.addSystem(Update,attachCollisionSystem).unwrap();
      yield ()=>world.removeSystem(Update,attachCollisionSystem).unwrap();
      physical=installPhysicalNavigation(world,ENTRY.eye,()=>({
        active:collisionReady&&freeMove&&cameras[selected].name.startsWith('FP_'),yaw,eyeHeight:eyeHeight(),camera:cameras[selected].entity,
        // D189 phase 2: the closed AFTERIMAGE leaves are visual-only meshes,
        // so the controller enforces the door plane at z=0.15 (DOOR_HINGE_Z)
        // inside the real 2.2 m wall opening. Open door -> null -> walkable.
        suiteConstraint:phase2.suites.constrain,
        entranceDoorAngle:()=>phase2.readEntranceDoor().angle,
        doorBarrier:phase2.readEntranceDoor().blocking
          ? {z:0.15,halfWidth:1.15,clearance:BODY.radius+0.02}
          : null,
      }));
      yield () => physical?.dispose();
      const port=ctx.gameHost?.port;
      if(!port)throw new Error('Navigation source requires the App-owned message port');
      let lastStatusTime=-1,lastKey='',liquidDiagnosticsRequested=false,renderDiagnosticsRequested=false;
      let readLiquidDiagnostics:(()=>unknown)|null=null;
      let readRenderDiagnostics:(()=>unknown)|null=null,diagnosticShadowState:boolean|null=null,bloomOverride:boolean|null=null,bloomApplied:boolean|null=null,isolationMode:string|null=null,isolationApplied=false,headTestMode:string|null=null,headTestApplied=false;
      let pendingBookmark:keyof typeof BOOKMARKS|null=null,activeObservationBookmark:keyof typeof BOOKMARKS|null=null,overlapOrbit=false;
      let chooseShadowLights:()=>void=()=>{};
      const applyBookmark = (view: keyof typeof BOOKMARKS) => {
        activeObservationBookmark = view;
        overlapOrbit = view === 'overlap-drinks';
        const {eye, target} = BOOKMARKS[view];
        const dx = target[0] - eye[0], dy = target[1] - eye[1], dz = target[2] - eye[2];
        const walking = view.startsWith('walk-');
        select(walking ? 13 : 0, walking ? undefined : Math.hypot(dx, dy, dz));
        yaw = Math.atan2(-dx, -dz);
        pitch = Math.atan2(dy, Math.hypot(dx, dz));
        roll = 0;
        if (walking) physical!.reset(eye, eyeHeight());
        if (view === 'walk-inner-door') phase2.setEntranceDoor(false);
        world.set(cameras[selected].entity, Transform, {
          pos: Array.from(eye), quat: Array.from(quat.fromEuler(quat.create(), pitch, yaw, roll, 'YXZ')),
        }).unwrap();
      };
      const publishHud=()=>{
        const p=physical!.read();
        const firstPerson=cameras[selected].name.startsWith('FP_');
        port.postMessage({channel:NAV_CHANNEL,kind:'status',collisionReady,
          admitted:collisionReady?collisionExpected:collisionRoster.filter(x=>world.getResource(PhysicsWorldResource).hasBody(x.entity)).length,
          total:collisionExpected,firstPerson,freeMove,
          focusAcknowledged:keyboardAllowed,keyboardAllowed,mouseLook:mouseLookCaptured,
          mouseLocked:lastPointerLocked,grounded:p.grounded,position:p.position,lastKey,
          entranceDoor:(firstPerson&&freeMove&&collisionReady ? phase2.suites.nearby(p.position) : undefined) ?? phase2.readEntranceDoor(firstPerson&&freeMove&&collisionReady ? p.position : undefined),
          ...(renderDiagnosticsRequested?{renderDiagnostics:readRenderDiagnostics?.()??null}:{}),
          ...(liquidDiagnosticsRequested?{liquidDiagnostics:readLiquidDiagnostics?.()??null}:{})});
      };
      let controls:ReturnType<typeof installRenderControls>|undefined;
      let requestedControls=false;
      let loadingScreenVisible=true;
      let syncClubAudioEntered:(()=>void)|null=null;
      const publishControls=()=>{
        if(controls)port.postMessage({channel:RENDER_CONTROL_CHANNEL,kind:'status',state:controls.read()});
      };
      const receiveHud=(event:MessageEvent)=>{
        const m=event.data;
        if(m?.channel===RENDER_CONTROL_CHANNEL&&(m.kind==='request'||m.kind==='command')){
          if(m.kind==='command'&&controls){controls.command(m);shadowZone='';chooseShadowLights();}
          if(controls)publishControls();else requestedControls=true;
          return;
        }
        if(m?.channel!==NAV_CHANNEL)return;
        if(m.kind==='render-diagnostic'&&['vip-direct-off','vip-emission-off','wall-specular-off','front-strips-baseline','fog-off','ssr-off','gtao-off','taa-off','bands-off','plaque-baseline'].includes(m.mode))isolationMode=m.mode;
        if(m.kind==='render-diagnostic'&&['bloom-on','bloom-off'].includes(m.mode))bloomOverride=m.mode==='bloom-on';
        if(m.kind==='startup-occlusion' && m.enabled===false){
          for(const {entity} of cameras)if(world.hasComponent(entity,AmbientOcclusion))world.removeComponent(entity,AmbientOcclusion).unwrap();
        }
        if(m.kind==='render-diagnostic'&&['shadow-on','shadow-off'].includes(m.mode))diagnosticShadowState=m.mode==='shadow-on';
        if(m.kind==='render-diagnostic'&&['head-left-lit','head-left-clear','head-right-lit','head-right-clear','head-sweep','head-sweep-no-taa'].includes(m.mode)){headTestMode=m.mode;diagnosticShadowState=!m.mode.endsWith('-clear');}
        if(m.kind==='inspect'){liquidDiagnosticsRequested=m.liquidDiagnostics===true;renderDiagnosticsRequested=m.renderDiagnostics===true;}
        if(m.kind==='bookmark'&&typeof m.view==='string'&&Object.hasOwn(BOOKMARKS,m.view))pendingBookmark=m.view as keyof typeof BOOKMARKS;
        if(m.kind==='loading-screen'&&typeof m.visible==='boolean'){
          loadingScreenVisible=m.visible;
          syncClubAudioEntered?.();
        }
        if((m.kind==='focus'||m.kind==='capture')&&typeof m.focused==='boolean'){
          keyboardAllowed=m.focused;if(!keyboardAllowed){physical!.clearInput();mouseLookCaptured=false;}
          else if(m.kind==='capture')mouseLookCaptured=true;
        }
        if(['focus','capture','inspect'].includes(m.kind))publishHud();
      };
      port.addEventListener('message',receiveHud);port.start();
      yield ()=>port.removeEventListener('message',receiveHud);
      // New-layout lights are authored by the imported R8 scene. No old BS/SF overrides.
      const lighting=tuneNewLayout(world);
      const stageMist=installDanceFloorMist(world,assets);
      yield ()=>stageMist.dispose();
      const cameraEntities=cameras.map(c=>c.entity);
      const wetFloor=await installWetFloor(world,assets,cameraEntities,config.originalFloor,config.installedFloor,config.floorTrim,()=>ctx.gameHost?.drawingBufferSize?.());
      yield ()=>wetFloor.dispose();
      const liquidMotion=await installLiquidMotion(world,assets,config.liquidTemplates,config.glassMaterial,config.heroGlassMeshes,config.liquidMaterials,config.heroRefractiveMaterial);
      yield ()=>liquidMotion.dispose();
      // Physical caustic cookie is disabled while validating the new layer owner.
      // It requires receiver-only lighting, not self-projection on the liquid.
      readLiquidDiagnostics=liquidMotion.read;
      const stageShafts=await installStageShafts(world,assets,config.stageShaftMaterial);
      yield stageShafts.dispose;
      const movingHeads=await installMovingHeads(world,assets,config.headMeshes,
        (lane,origin,direction,rotation,lit)=>stageShafts.update(lane,origin,direction,rotation,lit&&stageMist.isAttached()));
      yield ()=>movingHeads.dispose();
      const brandLighting = await installForgeAxBrandLighting(world, assets);
      yield () => brandLighting.dispose();
      const mirrorBalls = await installMirrorBalls(world,assets,config.mirrorBallMeshes);
      yield mirrorBalls.dispose;
      const hierarchy=installDisplayHierarchy(world,assets);
      yield ()=>hierarchy.dispose();
      const elevationAndSoffit=installElevationAndSoffitLights(world,assets,brandLighting.materials);
      yield ()=>elevationAndSoffit.dispose();
      const practicalLights=installPracticalLights(world,assets);
      yield practicalLights.dispose;
      const wallResponse=await installWallResponse(world,assets);
      yield ()=>wallResponse.dispose();
      const finishes=await installFinishes(world,assets,config.installedFinishScene,config.architecturalFinishes,config.foyerPaving);
      yield finishes.dispose;
      const wallRenewal = await installWallRenewal(world,assets);
      yield wallRenewal.dispose;
      const hallClearance=installHallFitoutClearance(world,assets,hallCollisionSources);
      yield hallClearance.dispose;
      const foyerRefit=installFoyerRefit(world,assets);
      yield foyerRefit.dispose;
      for(const name of foyerRefit.emptyNodes){
        if(collisionPending.delete(name)){
          collisionExcluded.push(name);
          collisionExpected--;
        }
      }
      const step4BarWaterfall = await installStep4BarWaterfall(world, assets, {
        sceneGuid: config.step4WaterfallScene,
        waterMaterialGuid: config.step4WaterMaterial,
        poolMaterialGuid: config.step4PoolMaterial,
        outerGlazingMaterialGuid: config.step4OuterGlazingMaterial,
        causticsMaterialGuid: config.step4CausticsMaterial,
      });
      yield step4BarWaterfall.dispose;
      // D189 phase 2: installElevationAndSoffitLights spawns
      // PDR/STAIR_SOLID_STEP_* / PDR/STAIR_SUPPORT_* strips for the retired
      // internal flights AFTER installPhase2Ring ran. Re-run the hide pass once
      // every fitout owner is mounted, or the old red perforated flight still
      // stands in front of the two level portals (visual only, never a collider).
      phase2.hideRetiredVisuals();
      // The four wall openings are authored in the mesh. Fit the two landing thresholds.
      phase2.cutUpperOpenings();
      // D189 phase 2: the retained AFTERIMAGE inner door must read as OPEN, not
      // as a closed pane the player silently walks through. Split its two glass
      // leaves out of the imported mesh and swing them onto the jambs; `F`
      // toggles them in first person. Mounted last so no later finish owner
      // can swap the frame mesh back or hide the new leaf entities. `F`
      // toggles them in first person.
      phase2.mountEntranceDoors();
      // Box-projected fixture reflections on the ring's four straight runs.
      const galleryProbes = [
        {name:'front', pos:[0,1.48,1.95],half:[17.85,1.65,1.88]},
        {name:'street',pos:[0,1.49,5.45],half:[3.01,1.58,1.94]},
        {name:'rear', pos:[0,1.48,-45.95],half:[17.85,1.65,1.88]},
        {name:'east', pos:[15.95,1.48,-22],half:[2.12,1.65,22.60]},
        {name:'west', pos:[-15.95,1.48,-22],half:[2.12,1.65,22.60]},
      ].map(({name,pos,half})=>world.spawn(
        {component:Name,data:{value:'PDR/ring-reflection/'+name}},
        {component:Transform,data:{pos}},
        {component:ReflectionProbe,data:{halfExtents:half,resolution:64,priority:8,
          updateIntent:REFLECTION_PROBE_UPDATE_ONCE,intensity:1.05,boxProjection:true}},
      ).unwrap());
      yield ()=>{for(const probe of galleryProbes)world.despawn(probe).unwrap();};
      const sapphireFoyer = await installStep2SapphireFoyer(world, assets, config.step2SapphireFoyerScene, hallCollisionSources);
      yield sapphireFoyer.dispose;
      for (const name of sapphireFoyer.retiredColliderNames) {
        if (collisionPending.delete(name)) {
          collisionExcluded.push(name);
          collisionExpected--;
        }
      }
      for (const name of sapphireFoyer.solidColliderNames) {
        if (!collisionPending.has(name)) {
          collisionPending.add(name);
          collisionExpected++;
        }
      }
      yield await fitBarStools(world, assets, config.barStoolMesh, hallCollisionSources);

      const carpetNames=Array.from(world.query({read:[Name,MeshFilter]}).unwrap(),r=>r.get(Name).value).filter(n=>n.startsWith('D113_CARPET_')||n.startsWith('D115_CARPET_'));
      const carpetRugs=new Set(carpetNames.map(n=>n.split('/')[0]));
      if(carpetNames.length!==12||carpetRugs.size!==6)throw new Error('D115 expected2 continuous ground wings plus4 VIP carpet body/edge pairs');
      const carpetSummary={meshNodes:carpetNames.length,rugs:carpetRugs.size,dryTextile:true,wetFloorMaterialBound:false,nativeFloorCollisionOwnerUnchanged:true,source:'D115 continuous ground wings including bar interior /669.014sqm /4 unchanged VIP rugs / native Standard sheen nonmetal textile'};
      let viewportKey="";
      const readLightRefinement=lighting.read;
      const readBarLighting=()=>({
        status:'source-authored new-layout lights, no old bar override',
        surfaces:finishes.readBarSurfaces(),
        reflectors:Array.from(world.query({read:[Name,Transform,SpotLight]}).unwrap(),row=>({
          name:row.get(Name).value,position:row.get(Transform).pos,light:row.get(SpotLight),
        })).filter(row=>row.name.startsWith('PDR/bar local reflector/')),
        localProbe:world.get(barDrinkProbe,ReflectionProbe).unwrap(),
      });
      const setBarLightScale=(_scale:number)=>{throw new Error('Old-layout light override not available');};
      // Engine-specific lens bloom control. Manual exposure and the 32 source light intensities stay unchanged.
      if(validatePostProfile().length)throw new Error('WB017 post profile outside native parameter range');
      const artPost = {...CAMERA_BLOOM};
      const setArtPost = (intensity: number, threshold: number) => {
        if (!Number.isFinite(intensity) || intensity < 0 || intensity > 2 || !Number.isFinite(threshold) || threshold < 0 || threshold > 10) throw new Error('Invalid bloom authoring values');
        for (const c of cameras) world.set(c.entity, Camera, {bloomIntensity: intensity, bloomThreshold: threshold, bloomSmoothWidth: artPost.bloomSmoothWidth, bloomRadius: artPost.bloomRadius}).unwrap();
        return cameras.map(c => ({name: c.name, bloom: world.get(c.entity, Camera).unwrap().bloom, intensity: world.get(c.entity, Camera).unwrap().bloomIntensity, threshold: world.get(c.entity, Camera).unwrap().bloomThreshold}));
      };
      setArtPost(artPost.bloomIntensity, artPost.bloomThreshold);
      const renderer=ctx.get('renderer',false)??ctx.gameHost?.renderer;
      const localLights=installFixedLighting(world);
      yield localLights.restore;
      const clubLighting=installClubLighting(world);
      yield clubLighting.dispose;
      const galleryLight=installGalleryLight(world);
      yield galleryLight.dispose;
      let windowsStartupProfile = resolveWindowsStartupProfile({
        userAgent: typeof navigator !== 'undefined' ? navigator.userAgent : '',
        platform: typeof navigator !== 'undefined' ? navigator.platform : '',
      });
      if(renderer){
        const inspected=renderer.inspect({fields:['profile','deviceInfo','limits']});
        const {profile}=inspected;
        windowsStartupProfile = resolveWindowsStartupProfile({
          userAgent: typeof navigator !== 'undefined' ? navigator.userAgent : '',
          platform: typeof navigator !== 'undefined' ? navigator.platform : '',
          adapterInfo: inspected.deviceInfo?.adapterInfo ?? null,
          maxBufferSize: inspected.limits?.maxBufferSize,
        });
        const useLowTier = windowsStartupProfile.autoPerformancePreset;
        if (useLowTier) {
          wetFloor.setSSR(true);
          for (const c of cameras) {
            if (world.hasComponent(c.entity, AmbientOcclusion)) {
              world.set(c.entity, AmbientOcclusion, { quality: 45 }).unwrap();
            }
          }
        }
        // Native clustered lighting supports 256 simultaneous local lights (ForgeaX 0.5.1/0.6.0).
        // Keep full 1080p SSR resolutionScale=1 on discrete GPUs; trim raymarch & fog slices on Windows iGPUs.
        const result=renderer.setProfile({
          ...profile,
          renderPath:'auto',
          lightCount:256,
          volumetricFog:useLowTier ? fogProfiles.low : fogProfiles.high,
          ...(profile.quality ? {
            quality:{
              ...profile.quality,
              ssr:{
                ...profile.quality.ssr,
                quality:useLowTier ? 'medium' : 'high',
                resolutionScale:1,
                hizIterations:useLowTier ? 32 : 48,
                linearIterations:useLowTier ? 64 : 128,
                refineSteps:useLowTier ? 3 : 4,
              },
            },
          } : {}),
        });
        if(!result.ok)throw result.error;
      }
      const hqLights=installSuiteHqLights(world);
      yield hqLights.dispose;
      // The original hall has its own 32-light roster. Add the stair pockets and Step 2 sapphire foyer accents after selecting the 256-light clustered profile.
      const sapphireFixes = await installSapphireFiveFixes(world, assets);
      yield sapphireFixes.dispose;
      sapphireFoyer.mountLights();
      step4BarWaterfall.mountLights();
      step9ObsidianCeiling = await installStep9ObsidianCeiling(world, assets, {
        sceneGuid: config.step9ObsidianCeilingScene,
        hallCollisionSources,
      });
      yield () => {
        step9ObsidianCeiling?.dispose();
        step9ObsidianCeiling = null;
      };
      const hallCeilingLighting = await installHallCeilingLighting(world,assets);
      yield hallCeilingLighting.dispose;
      const rouletteSettlement = await installRouletteSettlement(world,assets,config.rouletteSettlementMeshes);
      yield rouletteSettlement.dispose;
      const step5BaccaratTable = await installStep5BaccaratTable(world, assets, {
        sceneGuid: config.step5BaccaratScene,
        holoFieldCyanGuid: config.step5HoloFieldCyan,
        holoFieldCoralGuid: config.step5HoloFieldCoral,
        holoBeamCyanGuid: config.step5HoloBeamCyan,
        holoBeamGoldGuid: config.step5HoloBeamGold,
        holoBeamCoralGuid: config.step5HoloBeamCoral,
        hallCollisionSources,
      });
      yield step5BaccaratTable.dispose;
      for (const name of step5BaccaratTable.retiredColliderNames) {
        if (collisionPending.delete(name)) {
          collisionExcluded.push(name);
          collisionExpected--;
        }
      }
      for (const name of step5BaccaratTable.solidColliderNames) {
        if (!collisionPending.has(name)) {
          collisionPending.add(name);
          collisionExpected++;
        }
      }
      const step6Props = await installStep6ArchitecturalProps(world, assets, {
        sceneGuid: config.step6ArchitecturalScene,
        suites: phase2.suites,
      });
      yield step6Props.dispose;
      for (const name of step6Props.retiredColliderNames) {
        if (collisionPending.delete(name)) {
          collisionExcluded.push(name);
          collisionExpected--;
        }
      }
      for (const name of step6Props.solidColliderNames) {
        if (!collisionPending.has(name)) {
          collisionPending.add(name);
          collisionExpected++;
        }
      }
      const step1HighPoly = await installStep1HighPoly(world, assets, config.step1HighPolyMeshes);
      yield step1HighPoly.dispose;
      const quality=installCameraControls(world,cameraEntities,renderer,wetFloor.setPlanar,()=>stageMist.read().enabled,()=>ctx.gameHost?.drawingBufferSize?.());
      yield quality.dispose;
      const hallGrade = installHallGrade(world,assets);
      yield hallGrade.dispose;
      const stageBCyberpunk = await installStageBCyberpunk(world,assets,config.stageBHighPolyScene,config.stageBHoloCyan,config.stageBHoloMagenta);
      yield stageBCyberpunk.dispose;
      const step3HighPoly = await installStep3HighPolyAndHolo(world,assets,config.step3HighPolyMeshes,config.holoBarrierMaterial,config.headMeshes);
      yield step3HighPoly.dispose;
      // Leave dynamicResolution off by default: changing renderExtent triggers a Render Graph rebuild in 0.5.1.
      // Users can still toggle it on demand from the Render Controls panel.
      controls=installRenderControls(world,cameraEntities,{
        installedFinishesEnabled:()=>finishes.read().enabled,
        setInstalledFinishes:(on)=>{
          if (!on) {
            hallClearance.setEnabled(false);
            wallRenewal.setEnabled(false);
          }
          finishes.setEnabled(on);
          wetFloor.setInstalled(on);
          if (on) {
            wallRenewal.setEnabled(true);
            hallClearance.setEnabled(true);
          }
        },
        setSSR:wetFloor.setSSR,setFog:stageMist.setEnabled,fogEnabled:()=>stageMist.read().enabled,
        setFogMotion:stageMist.setAnimate,fogMotion:()=>stageMist.read().animate,
        setPracticalEmission:(on)=>{brandLighting.setPracticalEmission(on);hallCeilingLighting.setEmission(on);},
        tableLights:practicalLights.controls,
      },quality);
      const catOptics=await installCatOptics(world,assets,config.catBodyMaterial,config.catEyeMaterial,config.catSkinMaterial);
      yield catOptics.dispose;
      const retiredHall = detachRetiredHallRenderers(world, new Set([
        ...step1HighPoly.read().replaced.map(row => row.legacy),
        ...step3HighPoly.retiredLegacyNames,
        ...sapphireFoyer.retiredRenderers,
        ...step5BaccaratTable.retiredColliderNames,
        ...step6Props.retiredRendererNames,
        'BAR_CANOPY', 'STAGE_MOVING_HEAD_3', 'STAGE_MOVING_HEAD_4',
      ]), isRetiredStairVisual);
      yield retiredHall.dispose;
      const guards=await installGlassGuards(world,assets,config.glassMaterial);
      yield ()=>guards.dispose();
      const upperGallery = installUpperGalleryFitout(world, assets);
      yield upperGallery.dispose;
      step9ObsidianCeiling?.finalizeContinuity();
      const botanicalMotion = await installBotanicalMotion(world, assets, config.step8Botanicals);
      yield botanicalMotion.dispose;
      const step10RingWalls = await installStep10RingWalls(world, assets, {
        sceneGuid: config.step10RingWallsScene,
        pietraReturnMaterialGuid: config.step10PietraReturnMaterial,
        smokedBronzeMaterialGuid: config.step10SmokedBronzeMaterial,
      });
      yield step10RingWalls.dispose;
      const serviceStage=await installServiceStage(world,assets,config.serviceStageMeshes,config.glassMaterial,config.liquidMaterials[2]);
      yield serviceStage.dispose;
      // Register native collision after the final bridge, gallery and stair geometry is in place.
      // Camera resets also need the final landing positions.
      for (const camera of cameras) camera.saved.pos = Array.from(world.get(camera.entity, Transform).unwrap().pos);
      fitoutReady = true;
      const hallOcclusion=installHallOcclusion(world,assets);
      yield hallOcclusion.dispose;
      const dynamicLod=installDynamicLod(world,assets);
      yield dynamicLod.dispose;
      const clubAudio=await installClubAudio(world,assets,config.clubAudioClips);
      yield clubAudio.dispose;
      syncClubAudioEntered=()=>clubAudio.setSceneEntered(!loadingScreenVisible&&collisionReady);
      syncClubAudioEntered();
      const projection=mountClubProjection(world,assets);
      if(requestedControls)publishControls();
      enterEntrance();
      const observerSystem = defineSystem({
        name: 'cyberpunk-pdr-v2-observer', queries: [],
        fn: () => {
          const dt = Math.min(0.05, Math.max(0, world.getResource(Time).delta));
          const doorFirstPerson = cameras[selected].name.startsWith('FP_');
          const activeCamTransform=world.get(cameras[selected].entity,Transform).unwrap();
          const eye=activeCamTransform.pos;
          hallOcclusion.update(eye,selected===7);
          projection.update(dt,eye);
          rouletteSettlement.tick();
          const sceneElapsed=world.getResource(Time).elapsed;
          step5BaccaratTable.tick(sceneElapsed);
          step6Props.updateReader(sceneElapsed,eye);
          botanicalMotion.tick(sceneElapsed, selected === 7 ? undefined : eye);
          phase2.suites.advance(world.getResource(Time).delta,collisionReady&&doorFirstPerson ? physical!.position() : undefined);
          phase2.tickEntranceDoor(dt, collisionReady && doorFirstPerson ? physical!.position() : undefined);
          const physSnapshot=doorFirstPerson&&physical?physical.motionSnapshot():null;
          const entranceDoorInfo=phase2.readEntranceDoor();
          clubAudio.tick({
            dt,
            elapsed:sceneElapsed,
            rouletteElapsed:rouletteSettlement.elapsedSeconds(),
            cameraPos:eye,
            cameraQuat:activeCamTransform.quat,
            firstPersonActive:doorFirstPerson,
            sceneEntered:!loadingScreenVisible&&collisionReady,
            capsulePos:physSnapshot?.position,
            capsuleFeetY:physSnapshot?.feetY,
            capsuleGrounded:physSnapshot?.grounded,
            capsuleJumps:physSnapshot?.jumps,
            capsuleLandings:physSnapshot?.landings,
            capsuleLandingSpeed:physSnapshot?.lastLandingSpeed,
            sprint:Boolean(physSnapshot?.sprint),
            entranceDoorAngle:entranceDoorInfo.angle,
            entranceDoorTargetOpen:entranceDoorInfo.target,
            suites:phase2.suites.read(),
          });
          wetFloor.syncSSR();
          if(isolationMode&&!isolationApplied){
            if(isolationMode==='vip-direct-off')brandLighting.muteVipLights();
            if(isolationMode==='vip-emission-off')brandLighting.muteVipEmission();
            if(isolationMode==='wall-specular-off')wallResponse.setDiffuseOnly(true);
            if(isolationMode==='front-strips-baseline')brandLighting.setFrontStripBaseline();
            if(isolationMode==='fog-off')stageMist.setEnabled(false);
            if(isolationMode==='bands-off')brandLighting.muteHouseBands();
            if(isolationMode==='plaque-baseline')brandLighting.resetPlaqueGlow();
            if(isolationMode==='ssr-off')wetFloor.setSSR(false);
            if(isolationMode==='gtao-off')for(const c of cameras)if(world.hasComponent(c.entity,AmbientOcclusion))world.removeComponent(c.entity,AmbientOcclusion).unwrap();
            if(isolationMode==='taa-off')for(const c of cameras)world.set(c.entity,Camera,{antialias:ANTIALIAS_NONE}).unwrap();
            isolationApplied=true;
          }
          if(bloomOverride!==null&&bloomOverride!==bloomApplied){for(const c of cameras)world.set(c.entity,Camera,{bloom:bloomOverride?1:0}).unwrap();bloomApplied=bloomOverride;}
          // Closed D068 verification only. Use the real scene, real two lamps
          // and unchanged physical materials; remove mist/ambient/other source
          // light contamination so a moving cast shadow is actually observable.
          if(headTestMode&&!headTestApplied){
            stageMist.setEnabled(false);
            const points=Array.from(world.query({read:[PointLight]}).unwrap(),row=>row.entity);
            for(const entity of points)world.set(entity,PointLight,{intensity:0}).unwrap();
            for(const row of world.query({read:[RectAreaLight]}).unwrap())world.set(row.entity,RectAreaLight,{intensity:0}).unwrap();
            const spots=Array.from(world.query({read:[Name,SpotLight]}).unwrap(),row=>({entity:row.entity,name:row.get(Name).value}));
            for(const row of spots)if(!['L24_STAGE_HEAD_3','L25_STAGE_HEAD_4'].includes(row.name))world.set(row.entity,SpotLight,{intensity:0}).unwrap();
            world.set(inspectionLight,Skylight,{intensity:0}).unwrap();
            for(const c of cameras)world.set(c.entity,Camera,{bloom:0,...(headTestMode==='head-sweep-no-taa'?{antialias:ANTIALIAS_NONE}:{})}).unwrap();
            headTestApplied=true;
          }
          quality.inspectGi();
          chooseShadowLights();
          if(overlapOrbit){const t=world.getResource(Time).elapsed,eye=[10.22+.12*Math.sin(t*.55),1.38+.025*Math.sin(t*.23),-9.45+.10*Math.cos(t*.55)],target=[10.65,1.25,-8.98],d=target.map((v,a)=>v-eye[a]);yaw=Math.atan2(-d[0],-d[2]);pitch=Math.atan2(d[1],Math.hypot(d[0],d[2]));world.set(cameras[0].entity,Transform,{pos:eye,quat:Array.from(quat.fromEuler(quat.create(),pitch,yaw,0,'YXZ'))}).unwrap();}
          if(pendingBookmark){const view=pendingBookmark;pendingBookmark=null;applyBookmark(view);}
          hallGrade.update(cameras[selected].entity,world.getResource(Time).delta);
          movingHeads.tick(diagnosticShadowState!==null&&!headTestMode,headTestMode?(headTestMode.startsWith('head-sweep')?'sweep':headTestMode.startsWith('head-left')?'left':'right'):undefined,entity=>controls?.isMuted(entity)??false);
          mirrorBalls.tick();
          stageMist.tick();
          stageBCyberpunk.tick(world.getResource(Time).elapsed);
          liquidMotion.tick();
          if (!world.hasResource(INPUT_SNAPSHOT_RESOURCE_KEY)) return;
          const input = world.getResource<InputSnapshot>(INPUT_SNAPSHOT_RESOURCE_KEY);
          const elapsed=world.getResource(Time).elapsed;
          if(elapsed-lastStatusTime>.1){publishHud();lastStatusTime=elapsed;}
          const hotKey = (code:string)=>keyboardAllowed&&(input.keyboard.downCode(code)||input.keyboard.justPressedCode(code));
          const disturb=hotKey('KeyJ');if(disturb&&!keys.get('KeyJ'))world.getResource(LIQUIDS_RESOURCE).disturb(1.5);keys.set('KeyJ',disturb);
          for(const code of ['KeyW','KeyA','KeyS','KeyD','Space'])if(hotKey(code))lastKey=code.replace('Key','');
          lastPointerLocked=input.mouse.pointerLocked;
          if(keyboardAllowed&&input.mouse.justPressed(0))mouseLookCaptured=true;
          if(hotKey('Escape'))mouseLookCaptured=false;
          {
            const down = hotKey('KeyH');
            if (down && !keys.get('KeyH')) {
              humansVisible = !humansVisible;
              for (const e of calibrationMeshes) {
                world.set(e, Visibility, { state: humansVisible ? VisibilityStateValue.inherited : VisibilityStateValue.hidden }).unwrap();
              }
            }
            keys.set('KeyH', down);
          }
          for (const code of ['KeyP', 'KeyR']) {
            const down = hotKey(code);
            if (down && !keys.get(code)) enterEntrance();
            keys.set(code, down);
          }
          const fillDown = hotKey('KeyL');
          if (fillDown && !keys.get('KeyL')) {
            inspectionFill = !inspectionFill;
            world.set(inspectionLight, Skylight, {
              intensity: 0.18, ambientIrradiance: inspectionFill ? inspectionIrradiance : artAmbient,
            }).unwrap();
          }
          keys.set('KeyL', fillDown);
          const muteDown = hotKey('KeyK');
          if (muteDown && !keys.get('KeyK')) clubAudio.toggleMute();
          keys.set('KeyK', muteDown);
          for (let i = 0; i < cameras.length; i++) {
            const code = keyCodes[i];
            const down = hotKey(code) || (i >= 9 && hotKey(['KeyZ','KeyX','KeyC','KeyV','KeyB','KeyN','KeyM','KeyT','KeyY','KeyU'][i-9]));
            if (down && !keys.get(code)) select(i);
            keys.set(code, down);
          }
          // D189 phase 2: F swings the AFTERIMAGE inner door open / closed.
          // F belongs exclusively to this interaction; the former free-move
          // toggle was moved to G above, so there is no input collision.
          const doorDown = hotKey('KeyF');
          if (doorDown && !keys.get('KeyF') && collisionReady && freeMove && doorFirstPerson) {
            const door = phase2.readEntranceDoor(physical!.position());
            if (door.nearby && (!door.target || !door.closingObstructed)) {
              phase2.setEntranceDoor(!door.target);
            }
          }
          keys.set('KeyF', doorDown);
          const camera = cameras[selected];
          const lens = world.get(camera.entity, Camera).unwrap();
          const size = ctx.gameHost?.drawingBufferSize?.();
          // Fit a genuine 16:9 viewport inside any window without stretching.
          const nextViewportKey=camera.entity+":"+(size?.width??0)+":"+(size?.height??0)+":"+camera.horizontalFov;
          if(nextViewportKey!==viewportKey){
            world.set(camera.entity,CameraView,nativeViewport(size?.width??16,size?.height??9)).unwrap();
            world.set(camera.entity, Camera, { autoAspect: false, aspect: 16 / 9,
              fov: 2 * Math.atan(Math.tan(camera.horizontalFov / 2) / (16 / 9)) }).unwrap();
            viewportKey=nextViewportKey;
          }
          if (!freeMove) return;
          const key = (code: string) => Number(keyboardAllowed&&input.keyboard.downCode(code));
          let turnX = (key('ArrowLeft') - key('ArrowRight')) * 1.5 * dt;
          let turnY = (key('ArrowUp') - key('ArrowDown')) * 1.5 * dt;
          if (keyboardAllowed&&(shouldMouseLook(input.mouse) || mouseLookCaptured)) {
            turnX -= input.mouse.movementDelta.x * 0.003;
            turnY -= input.mouse.movementDelta.y * 0.003;
          }
          if (turnX || turnY) {
            yaw += turnX;
            pitch = Math.max(-Math.PI / 2 + 0.01, Math.min(Math.PI / 2 - 0.01, pitch + turnY));
            world.set(camera.entity, Transform, { quat: Array.from(quat.fromEuler(quat.create(), pitch, yaw, roll, 'YXZ')) }).unwrap();
          }
          const right = key('KeyD') - key('KeyA');
          const forward = key('KeyW') - key('KeyS');
          const firstPerson = cameras[selected].name.startsWith('FP_');
          if (firstPerson) {
            if(keyboardAllowed)physical!.sample(input);else physical!.clearInput();
            if(queuedJump){physical!.requestJump();queuedJump=false;}
            return;
          }
          const up = key('KeyE') - key('KeyQ');
          const length = Math.hypot(right, forward, up);
          if (length) {
            const accelerated = input.keyboard.downCode('ShiftLeft') || input.keyboard.downCode('ShiftRight');
            const speed = firstPerson ? (accelerated ? BODY.runSpeed : BODY.speed) : (accelerated ? 11 : 4.5);
            const step = speed * dt / Math.max(1, length);
            const p = world.get(camera.entity, Transform).unwrap().pos;
            const next = [
              p[0] + (Math.cos(yaw) * right - Math.sin(yaw) * Math.cos(pitch) * forward) * step,
              p[1] + (up + Math.sin(pitch) * forward) * step,
              p[2] + (-Math.sin(yaw) * right - Math.cos(yaw) * Math.cos(pitch) * forward) * step,
            ];
            world.set(camera.entity, Transform, { pos: next }).unwrap();
          }
        },
      });
      world.addSystem(Update, observerSystem).unwrap();
      yield () => world.removeSystem(Update, observerSystem).unwrap();
      // The two dance-floor downlights and two moving heads own the four shadow maps.
      const allSpots=Array.from(world.query({read:[Name,SpotLight]}).unwrap(),r=>({entity:r.entity,name:r.get(Name).value}));
      // Exact names come from the live32-light roster, not guessed IDs.
      const pick=(numbers:readonly number[])=>numbers.map(n=>{const l=allSpots.find(r=>Number(r.name.slice(1,3))===n);if(!l)throw Error('D063 shadow Spot missing '+n);return l;});
      const fixedShadowLights=pick(fixedShadowNumbers);
      // A point source inside its own opaque lens/housing must not black out
      // its entire cone. Native caster channels exclude only that lamp's own
      // assembly; it remains visible and casts for every other light.
      const fixtures=Array.from(world.query({read:[Name,MeshRenderer]}).unwrap(),r=>({entity:r.entity,name:r.get(Name).value}));
      const sourceLinks=[{number:18,bit:15,names:['WB018_ROOF_LIGHT_BANDS_COOL','ARCH_UPPER_DECK','ARCH_DECK_BEAMS_FASCIA'],prefix:'PDR/SOFFIT_'},...Array.from({length:6},(_,i)=>({number:22+i,bit:i,names:i===1||i===4?['WB018_ROOF_LIGHT_BANDS_COOL']:['STAGE_MOVING_HEAD_'+(i+1)],prefix:i===2?'PDR/MOVING_HEAD_0/':i===3?'PDR/MOVING_HEAD_1/':'PDR/SOFFIT_'})),
        ...[12,13,14,19,20,21].map((number,i)=>({number,bit:6+i,names:number<=14?['WB018_CEIL_BAND_FRONT','CEIL_L_01','CEIL_L_02','CEIL_L_03','BAR_CANOPY']:['CEIL_L_0'+(i+1),'WB018_ROOF_LIGHT_BANDS_COOL'],prefix:'PDR/SOFFIT_'})),
        ...[1,2,3].map((number,i)=>({number,bit:12+i,names:['BAR_CANOPY'],prefix:'PDR/SOFFIT_'}))];
      const ownMasks=new Map<EntityHandle,number>();
      for(const link of sourceLinks){const light=allSpots.find(r=>Number(r.name.slice(1,3))===link.number);if(!light)continue;
        world.set(light.entity,SpotLight,{shadowCasterChannels:2**link.bit}).unwrap();
        for(const f of fixtures)if(link.names.includes(f.name)||(link.prefix!==null&&f.name.startsWith(link.prefix)))ownMasks.set(f.entity,((ownMasks.get(f.entity)??0xffffffff)&~(2**link.bit))>>>0);
      }
      for(const [entity,channels] of ownMasks){if(world.hasComponent(entity,ShadowParticipation))world.set(entity,ShadowParticipation,{channels}).unwrap();else world.addComponent(entity,{component:ShadowParticipation,data:{channels,cast:true,receive:true}}).unwrap();}
      const outerShadowCull=excludeOuterAndFloorShadowCasters(world,assets,ownMasks);
      yield outerShadowCull.restore;
      let shadowRequests:EntityHandle[]=[],shadowZone='',shadowState:boolean|null=null;
      chooseShadowLights=()=>{
        const zone='fixed';
        if(zone===shadowZone&&shadowState===diagnosticShadowState)return;
        const selected=fixedShadowLights,set=new Set(selected.map(r=>r.entity));
        for(const row of allSpots){
          const n=Number(row.name.slice(1,3)),wide=[12,13,14,19,20,21].includes(n);
          // Wide ceiling cones need a world-space bias comparable to a map
          // texel, not the millimetre-scale bias of a close bar light.
          world.set(row.entity,SpotLight,{castShadow:(controls?.shadowsEnabled()??true)&&!controls?.isMuted(row.entity)&&set.has(row.entity)&&diagnosticShadowState!==false,mapSize:1024,normalBias:wide?.045:n<=3?.003:.012,depthBias:wide?.000025:.00001,pcfKernelSize:3,nearPlane:.1,shadowIntensity:wide?.68:1}).unwrap();
        }
        shadowRequests=selected.map(r=>r.entity);shadowZone=zone;shadowState=diagnosticShadowState;
      };chooseShadowLights();
      readRenderDiagnostics=()=>{const h=hierarchy.read();return {observationBookmark:activeObservationBookmark,headTest:headTestMode?{mode:headTestMode,fog:false,bloom:false,onlyLights:['L24_STAGE_HEAD_3','L25_STAGE_HEAD_4'],...movingHeads.read()}:null,shadowMode:headTestMode?'head-interaction-test':diagnosticShadowState===null?'normal':diagnosticShadowState?'frozen-on':'frozen-off',shadowZone,isolationMode,bloom:headTestMode?false:bloomOverride??true,frozenHeadDirections:diagnosticShadowState===null?null:movingHeads.read().fixtures.map(f=>f.direction),sourceHousingLinks:ownMasks.size,shadowLights:shadowRequests.map(e=>({name:world.get(e,Name).unwrap().value,castShadow:world.get(e,SpotLight).unwrap().castShadow,intensity:world.get(e,SpotLight).unwrap().intensity,direction:Array.from(world.get(e,SpotLight).unwrap().direction)})),hierarchy:{objects:h.objects,layers:h.transparentLayers,deduplicatedMeshTemplates:h.deduplicated.length,reducedPrints:h.reducedPrints},carpets:carpetSummary,wallResponse:wallResponse.read(),finishes:finishes.read(),wallRenewal:wallRenewal.read(),hallClearance:hallClearance.read(),foyerRefit:foyerRefit.removed,wetFloor:wetFloor.read(),ceilingBands:brandLighting.read(),vipRoof:elevationAndSoffit.read().vipRoof,vipBalls:mirrorBalls.readVip(),stageMirrorBall:mirrorBalls.readStage(),stageCues:movingHeads.readCues(),plants:plantRepair.read(),botanicalMotion:botanicalMotion.read(),step6Props:step6Props.read(),step10RingWalls:step10RingWalls.read(),stageLed:'ForgeAX official plaque / native emissive + Bloom; old8cd bounce slots31/32 now matched VIP1 ceiling emitters'};};
      const measurementNames = [...collisionSourceNames];
      world.insertResource(CALIBRATION_RESOURCE, {
        inspectAsset: (eye:readonly number[],target:readonly number[]) => {
          if(eye.length!==3||target.length!==3||![...eye,...target].every(Number.isFinite))throw new Error('Finite inspection pose required');
          const dx=target[0]-eye[0],dy=target[1]-eye[1],dz=target[2]-eye[2];
          if(Math.hypot(dx,dy,dz)<.01)throw new Error('Inspection eye and target must differ');
          select(0,Math.hypot(dx,dy,dz));yaw=Math.atan2(-dx,-dz);pitch=Math.atan2(dy,Math.hypot(dx,dz));roll=0;
          world.set(cameras[0].entity,Transform,{pos:Array.from(eye),quat:Array.from(quat.fromEuler(quat.create(),pitch,yaw,0,'YXZ'))}).unwrap();
          return {method:'Source-owned fixed inspection pose on the enabled CameraView; saved camera unchanged',eye:Array.from(eye),target:Array.from(target),camera:cameras[0].name};
        },
        enterFirstPerson: () => {enterEntrance();return cameras[selected].name;},
        requestJump: () => {if (!freeMove || !cameras[selected].name.startsWith('FP_')) return false;queuedJump = true;return true;},
        readRouletteSettlement: rouletteSettlement.read,
        readUpperGallery: upperGallery.read,
        readNavigation: () => ({mode:cameras[selected].name.startsWith('FP_') ? 'first-person' : 'showcase',
          freeMove, camera:cameras[selected].name, eyeHeightM:eyeHeight(), spawn:[...ENTRY.eye], keyboardAllowed, mouseLookCaptured,mouseLocked:lastPointerLocked,yaw,pitch, 
          gravity:BODY.gravity,jumpSpeed:BODY.jumpSpeed,physical:physical!.read()}),
        readCollision: () => ({ready:collisionReady,expected:collisionExpected,pending:collisionPending.size,pendingNames:[...collisionPending],roster:collisionRoster.map(x=>({...x})),excluded:[...collisionExcluded],
          admitted:collisionRoster.filter(x=>world.getResource(PhysicsWorldResource).hasBody(x.entity)).length,
          controller:physical!.read()}),
        testPhysical: (right:number,forward:number,ticks:number,jump=false,sprint=false)=>{physical!.diagnostic(right,forward,ticks,jump,sprint);return 'engine-diagnostic intent';},
        resetPhysical: (position:readonly number[],testYaw=0)=>{select(13);yaw=testYaw;pitch=0;roll=0;
          world.set(cameras[13].entity,Transform,{quat:Array.from(quat.fromEuler(quat.create(),0,yaw,0,'YXZ'))}).unwrap();
          physical!.reset(position,1.64);physical!.clearTrace();return 'engine-diagnostic teleport';},
        setHumans: (visible: boolean) => {
          humansVisible = visible;
          for (const e of calibrationMeshes) world.set(e, Visibility, {state: visible ? VisibilityStateValue.inherited : VisibilityStateValue.hidden}).unwrap();
          return humansVisible;
        },
        readNamedBounds: (names: readonly string[]) => JSON.parse(JSON.stringify(readScaleBounds(names))),
        readAllBounds: () => JSON.parse(JSON.stringify(readScaleBounds(Array.from(world.query({read: [Name]}).unwrap(), row => world.get(row.entity, Name).unwrap().value)))),
        setBarLightScale: (scale: number) => setBarLightScale(scale),
        readBarLighting: () => readBarLighting(),
        readHallCeiling: () => {
          const {exposure,exposureMode,rangeEv,tonemap,bloomIntensity,bloomThreshold} = world.get(cameras[selected].entity,Camera).unwrap();
          return {...hallCeilingLighting.read(),step9ObsidianCeiling:step9ObsidianCeiling?.read()??null,camera:{exposure,exposureMode,rangeEv:Array.from(rangeEv),tonemap,bloomIntensity,bloomThreshold}};
        },
        readLightRefinement: () => readLightRefinement(),
        tuneLight: (name:string,data:any) => lighting.set(name,data),
        setEnvironment: (intensity:number) => {world.set(inspectionLight,Skylight,{intensity}).unwrap();return intensity;},
        setProbe: (intensity:number) => {world.set(roomProbe,ReflectionProbe,{intensity}).unwrap();return intensity;},
        setExposure: (exposure:number) => {if(!Number.isFinite(exposure)||exposure<=0)throw new Error('positive exposure required');quality.setExposure(exposure);return exposure;},
        setAmbient: (rgb:number[]) => {if(rgb.length!==3||!rgb.every(x=>Number.isFinite(x)&&x>=0))throw new Error('finite irradiance required');world.set(inspectionLight,Skylight,{ambientIrradiance:rgb}).unwrap();return rgb;},
        readHallSurfaces: () => ({retired: retiredHall.read(), replacements: step1HighPoly.read().replaced, step3HighPoly: step3HighPoly.read(), sapphireFoyer: sapphireFoyer.read(), hierarchy: hierarchy.read()}),
        readGlassGuards: () => guards.read(),
        readServiceStage: serviceStage.read,
        readHallOcclusion: () => hallOcclusion.read(),
        readOtherScreens: () => otherScreens.read(),
        readPlants: () => plantRepair.read(),
        readStageMist: () => stageMist.read(),
        readPhase2: () => ({...phase2.read(),projection:projection.read(),catSkins:projection.readSkins(renderer),
          skinPaletteUploadBytes:renderer?.inspect({fields:['renderScene']}).renderScene.gpuDriven.paletteUploadBytes,
          catOptics:catOptics.read(),clubLighting:clubLighting.read(),hqLights:hqLights.read(),dynamicLod:dynamicLod.read(),galleryOptics:galleryLight.read(),galleryProbes:galleryProbes.map(e=>world.get(e,ReflectionProbe).unwrap()),solidNames:[...PHASE2_SOLID_NAMES],
          retiredColliders:[...PHASE2_RETIRED_COLLIDERS],
          wallBounds:readScaleBounds(['ARCH_WALLS_WEN']),
          ringBounds:readScaleBounds(PHASE2_SOLID_NAMES)}),
        // D189 phase 2 door verification: read the live swing state or drive it
        // without a keyboard, so a headless Chrome run can assert both states.
        readSuiteDoors: () => phase2.suites.read(),
        readEntranceDoor: () => phase2.readEntranceDoor(physical!.read().position),
        setEntranceDoor: (open:boolean) => phase2.setEntranceDoor(open),
        readCarpets: () => ({...carpetSummary,bounds:readScaleBounds(carpetNames)}),
        readWetFloor: () => wetFloor.read(),
        setWetFloor: (enabled:boolean) => wetFloor.setWet(enabled),
        setFloorSSR: (enabled:boolean) => wetFloor.setSSR(enabled),
        setStageMist: (enabled:boolean) => {stageMist.setEnabled(enabled);return stageMist.read();},
        setStageMistLights: (enabled:boolean) => {stageMist.setLights(enabled);return stageMist.read();},
        setStageMistAnimate: (enabled:boolean) => {stageMist.setAnimate(enabled);return stageMist.read();},
        readDrinkOptics: () => readDrinkOptics(world,assets),
        setPost: (intensity: number, threshold: number) => setArtPost(intensity, threshold),
        readFault: () => ({status: 'old fault fixture removed with old layout'}),
        readLighting: () => ({ localLights:{...localLights.read(),profile:renderer?.inspect({fields:['profile']}).profile?.lightCount,tables:practicalLights.read()}, shadowRequests: shadowRequests.map(e => ({name: world.get(e, Name).unwrap().value, light: JSON.parse(JSON.stringify(world.get(e, SpotLight).unwrap()))})),
          inspectionFill, ambientIrradiance: inspectionFill ? inspectionIrradiance : artAmbient, hasHDR: false, hasReflectionProbe: true }),
        readBounds: () => JSON.parse(JSON.stringify(readScaleBounds(measurementNames))),
        readProbes: () => Array.from(world.query({read:[Name, MeshFilter, GlobalTransform]}).unwrap(), row => {
          const name = row.get(Name).value;
          if (!name.startsWith('CALIB')) return null;
          const mesh = assets.read(row.get(MeshFilter).assetHandle).unwrap() as MeshAsset;
          const p = meshPositions(mesh);
          const positions = p ? Array.from(p) : null;
          return { name, positions, indices: mesh.indices ? Array.from(mesh.indices) : null,
            worldMatrix: Array.from(row.get(GlobalTransform).world) };
        }).filter(row => row !== null),
        select: (index: number) => { if (index < 0 || index >= cameras.length) throw new Error('camera index'); select(index); return cameras[selected].name; },
        readSceneRepairs: sapphireFixes.read,
        // Inspect the submitted view when comparing walking AA with the selected camera.
        readAntialias: () => {
          const snapshot=renderer?.inspect({fields:['views','temporal']});
          const view=snapshot?.views?.find(v=>v.output==='screen' && v.renderedFrames>0);
          const history=view?.temporal??snapshot?.temporal;
          return {camera:cameras[selected].name, mode:history?.mode, historyValid:history?.historyValid,
            resetReason:history?.resetReason, frameIndex:history?.frameIndex, coverage:history?.coverage,
            internal:view?.dynamicResolution?.extent, passes:view?.passes.filter(p=>/taa|tsr|smaa|fxaa/i.test(p))};
        },
        readHallGrade: () => ({...hallGrade.read(),output:renderer?.inspect({fields:['output']}).output?.standardLut}),
        readCamera: () => ({name: cameras[selected].name, freeMove, humansVisible,
          depthOfField:renderer?.inspect({fields:['depthOfField']}).depthOfField,
          position: Array.from(world.get(cameras[selected].entity, Transform).unwrap().pos),
          lens: JSON.parse(JSON.stringify(world.get(cameras[selected].entity, Camera).unwrap())),
          view: JSON.parse(JSON.stringify(world.get(cameras[selected].entity, CameraView).unwrap()))}),
        readStep5Baccarat: () => step5BaccaratTable.read(),
        readStep6ArchitecturalProps: () => step6Props.read(),
        readStep10RingWalls: () => step10RingWalls.read(),
        readClubAudio: () => clubAudio.read(),
        readBotanicals: () => botanicalMotion.read(),
        readWindowsOptimization: () => ({
          startupProfile: windowsStartupProfile,
          occlusion: hallOcclusion.read(),
          botanicals: botanicalMotion.read(),
        }),
        setAudioMuted: (muted:boolean) => clubAudio.setMuted(muted),
        triggerFootstep: (surface:'stone'|'carpet'|'glass'|'metal'|'wood'='stone') => clubAudio.triggerDiagnosticStep(surface),
        triggerCasinoDeal: () => clubAudio.triggerDiagnosticCasinoDeal(),
      });
      yield () => world.removeResource(CALIBRATION_RESOURCE);
      // D189 stage-side verification facade: the same source-owned calibration
      // resource the HUD reads, reachable from the browser devtools projection
      // so a real Chrome session can reset the capsule, run native diagnostic
      // intents and read back collision/trace without teleporting per step.
      if (ctx.gameHost?.gameProjection) yield ctx.gameHost.gameProjection.registerRead({
        id: 'cyberpunk.d189.calibration', title: 'D189 source-owned calibration facade',
        description: 'Read-only registration; returns the live scene calibration resource for browser verification.',
        read: () => world.getResource(CALIBRATION_RESOURCE) as never,
      });
      // A static preview host exposes an inert gameProjection: registerRead
      // never produces a readable entry (its list() stays empty), and the pack
      // can run in a worker realm where globalThis is not the page window.
      // Publish the same source-owned facade through two realm-independent
      // channels so real Chrome verification works on the standalone package.
      const host = globalThis as typeof globalThis & {__pdrD189Calibration?: unknown};
      host.__pdrD189Calibration = world.getResource(CALIBRATION_RESOURCE);
      yield () => { delete host.__pdrD189Calibration; };
      const calibrationPort = ctx.gameHost?.port;
      if (calibrationPort) {
        const onCalibrationCall = (ev: MessageEvent) => {
          const message = ev.data as {channel?:string; kind?:string; id?:number; method?:string; args?:unknown[]} | null;
          if (!message || message.channel !== 'cyberpunk/d189-calibration/v1' || message.kind !== 'call') return;
          const facade = world.getResource(CALIBRATION_RESOURCE);
          try {
            const fn = facade?.[message.method ?? ''];
            if (typeof fn !== 'function') throw new Error('unknown calibration method ' + message.method);
            // Structured-clone-safe: drop functions and keep plain read data.
            const result = JSON.parse(JSON.stringify(fn.apply(facade, message.args ?? []) ?? null));
            calibrationPort.postMessage({channel:message.channel, kind:'result', id:message.id, result});
          } catch (error) {
            calibrationPort.postMessage({channel:message.channel, kind:'result', id:message.id, error:String(error)});
          }
        };
        calibrationPort.addEventListener('message', onCalibrationCall);
        yield () => calibrationPort.removeEventListener('message', onCalibrationCall);
      }
      if (ctx.gameHost?.gameProjection) yield ctx.gameHost.gameProjection.registerRead({
        id: 'cyberpunk.scale-calibration.bounds', title: 'Actual imported mesh world dimensions',
        description: 'Read actual CPU positions through Engine GlobalTransform. Y-up metres.',
        read: () => JSON.parse(JSON.stringify(readScaleBounds(measurementNames))),
      });
      if (ctx.gameHost?.gameProjection) yield ctx.gameHost.gameProjection.registerRead({
        id: 'cyberpunk.scale-calibration.observer', title: 'Underground v3 candidate observer',
        description: 'Default first-person WASD/Space jump; P/R reset, RMB look, Shift sprint; 1–9 original cameras; F1–F8 calibration views; VIP suite doors open on approach; F operates the AFTERIMAGE entrance; H reference humans; L diagnostic fill. Native capsule / triangle-mesh collision, stair autostep and ground snap; click to lock mouse, Esc releases.',
        read: () => ({ selected: selected + 1, camera: cameras[selected].name, cameraCount: cameras.length, freeMove, humansVisible, units: 'metres', calibrationEyeHeightM: eyeHeight(), viewportAspect: 16 / 9,
          horizontalFovDeg: cameras[selected].horizontalFov * 180 / Math.PI, verticalFovDeg: world.get(cameras[selected].entity, Camera).unwrap().fov * 180 / Math.PI,
          cameras: cameras.map(c => ({ name: c.name, enabled: world.get(c.entity, CameraView).unwrap().enabled })),
          position: Array.from(world.get(cameras[selected].entity, Transform).unwrap().pos),
          cutawayHidden: selected === 7 ? cutaway.map(c => world.get(c.entity, Name).unwrap().value) : [],
          inspectionFill, inspectionFillKind: 'temporary diffuse-only geometry inspection; not art lighting',
          inspectionAmbientIrradiance: inspectionFill ? inspectionIrradiance : artAmbient,
          inspectionFillHasEquirectOrSpecularProbe: false, previewGradeCalibrated: false, sceneGuid: config.scene, status: 'newlayout-runtime-not-art-accepted' }),
      });
    }, 'cyberpunk/newlayout-observer');
  },
};

export default definePack({
  schemaVersion: '2.0.0', plugins: true,
  packageId: definePackageId('61898430-9733-4d13-820b-2c3599a8cab6'),
  build: () => ok({
    ...nativeFloorAssets(),
    ...foyerPavingAssets(),
    ...streetFinishAssets(),
    ...innerFinishAssets(),
    'material/stage-shaft':stageShaftMaterial(),
    'material/stage-b-holo-cyan':stageBHoloMaterial('cyan'),
    'material/stage-b-holo-magenta':stageBHoloMaterial('magenta'),
    'material/holo-barrier':holoBarrierMaterial(),
    'material/bar-mimetic-water-curtain':mimeticWaterCurtainMaterial(),
    'material/bar-mimetic-plunge-pool':mimeticPlungePoolMaterial(),
    'material/bar-outer-glazing':barOuterGlazingMaterial(),
    'material/bar-waterfall-caustics':barWaterfallCausticsMaterial(),
    'material/baccarat-holo-field-cyan':baccaratHoloFieldMaterial('cyan'),
    'material/baccarat-holo-field-coral':baccaratHoloFieldMaterial('coral'),
    'material/baccarat-holo-beam-cyan':baccaratHoloBeamMaterial('cyan'),
    'material/baccarat-holo-beam-gold':baccaratHoloBeamMaterial('gold'),
    'material/baccarat-holo-beam-coral':baccaratHoloBeamMaterial('coral'),
    'material/cat-body':catOpticalMaterial('body'),
    'material/cat-eyes':catOpticalMaterial('eyes'),
    'material/cat-skinned-body':catOpticalMaterial('skinned-body'),
    'material/drink-shell-d052': drinkShellMaterial(),
    'texture/bar-caustic-d061':causticTextureAsset(),
    'material/hero-refractive-019':heroRefractiveMaterial(),
    ...liquidOpticalAssets(),
    'plugin/build': {kind:'plugin',module:{specifier:'./pdr-build-options.ts',export:'buildOptions'},
      config:{assetBudgetBytes:6*1024**3}},
    'plugin/hud': {kind:'plugin',module:{specifier:'./pdr-navigation-hud.ts',export:'default'},config:{hud:{$asset:'01cf39db-5c41-4350-ba15-165fa6f1705e'}}},
    'plugin/scene': { kind: 'plugin', module: { specifier: './pdr-newlayout.pack.ts', export: 'scene' },
      config: {
        stageShaftMaterial: {$asset:nativeFloorGuid('material/stage-shaft')},
        stageBHighPolyScene: {$asset:STAGE_B_HIGHPOLY_SCENE_GUID},
        stageBHoloCyan: {$asset:nativeFloorGuid('material/stage-b-holo-cyan')},
        stageBHoloMagenta: {$asset:nativeFloorGuid('material/stage-b-holo-magenta')},
        step3HighPolyMeshes: STEP3_MESH_GUIDS.map(guid => ({$asset: guid})),
        holoBarrierMaterial: {$asset:nativeFloorGuid('material/holo-barrier')},
        step4WaterfallScene: {$asset:STEP4_BAR_WATERFALL_SCENE_GUID},
        step4WaterMaterial: {$asset:nativeFloorGuid('material/bar-mimetic-water-curtain')},
        step4PoolMaterial: {$asset:nativeFloorGuid('material/bar-mimetic-plunge-pool')},
        step4OuterGlazingMaterial: {$asset:nativeFloorGuid('material/bar-outer-glazing')},
        step4CausticsMaterial: {$asset:nativeFloorGuid('material/bar-waterfall-caustics')},
        step5BaccaratScene: {$asset:STEP5_BACCARAT_SCENE_GUID},
        step5HoloFieldCyan: {$asset:nativeFloorGuid('material/baccarat-holo-field-cyan')},
        step5HoloFieldCoral: {$asset:nativeFloorGuid('material/baccarat-holo-field-coral')},
        step5HoloBeamCyan: {$asset:nativeFloorGuid('material/baccarat-holo-beam-cyan')},
        step5HoloBeamGold: {$asset:nativeFloorGuid('material/baccarat-holo-beam-gold')},
        step5HoloBeamCoral: {$asset:nativeFloorGuid('material/baccarat-holo-beam-coral')},
        serviceStageMeshes:serviceStageIds.map(id=>({$asset:id})),
        step6ArchitecturalScene: {$asset:STEP6_SCENE_GUID},
        step8Botanicals: step8BotanicalAssetRefs(),
        step9ObsidianCeilingScene: {$asset:STEP9_OBSIDIAN_CEILING_SCENE_GUID},
        step10RingWallsScene: {$asset:STEP10_RING_WALLS_SCENE_GUID},
        step10PietraReturnMaterial: {$asset:STEP10_PIETRA_RETURN_MATERIAL_GUID},
        step10SmokedBronzeMaterial: {$asset:STEP10_SMOKED_BRONZE_MATERIAL_GUID},
        clubAudioClips: clubAudioAssetRefs(),
        catBodyMaterial: {$asset:nativeFloorGuid('material/cat-body')},
        catEyeMaterial: {$asset:nativeFloorGuid('material/cat-eyes')},
        catSkinMaterial: {$asset:nativeFloorGuid('material/cat-skinned-body')},
        finishSamplers: [
          {$asset:'3dcce482-4212-5a60-afd5-ec70d5d21ba4'}, // Optical touchscreens, clamp addressing
          {$asset:'01a2067f-8d28-70c7-9157-9e309d0fbe6d'}, // Phase-two suites, foyer and gallery
          {$asset:'01a1f2e9-bfb6-74b1-bdd7-e5fe2c99d754'}, // D189-Rear-Finishes
          {$asset:'01a1f2e9-c89e-79d5-aab1-95024f8254d1'}, // D189-Hall-Fittings
          {$asset:'01a1e111-cbad-7225-8995-f9acd6cb3bf1'}, // PDR-D181-Wall-Finishes
          {$asset:'01a1e0f1-0b81-7437-aab4-5bdd2bc84fe7'}, // PDR-D180-Installed-Finishes
          {$asset:'01a1e1aa-9c13-78a7-bb8e-26220ccb2b02'}, // PDR-D186-Floor-Detail
          {$asset:'01a218e5-b63f-7669-aea6-70d4af41a52a'}, // PDR-Step1-HighPoly
          {$asset:SAPPHIRE_FOYER_SAMPLER_GUID}, // PDR-Step2-Sapphire-Foyer
          {$asset:STAGE_B_SAMPLER_GUID}, // PDR-StageB-HighPoly fluted warm glass
          {$asset:STEP3_SAMPLER_GUID}, // PDR-Step3-Props-Stairs high-poly textures
          {$asset:STEP4_SAMPLER_GUID}, // PDR-Step4-Bar-Waterfall high-poly slate & hydrodynamic maps
          {$asset:STEP5_SAMPLER_GUID}, // PDR-Step5-Baccarat-Table Punto Banco layout & OLED scoreboard
          {$asset:STEP6_SAMPLER_GUID}, // PDR-Step6-Architectural-Props brushed metal & vertical reeded glass
          {$asset:STEP8_SAMPLER_GUID}, // PDR-Step8-Botanicals 4-species PBR venation & volcanic moss substrate
          {$asset:STEP9_OBSIDIAN_CEILING_SAMPLER_GUID}, // PDR-Step9-Obsidian-Ceiling brushed titanium/brass & obsidian mirror
          ...STEP10_RING_WALLS_SAMPLER_GUIDS.map(guid => ({$asset: guid})), // PDR-Step10-Ring-Walls 2K Pietra stone & 2700K cove wash
        ],
        rouletteSettlementMeshes: [{$asset:'01a21e55-f2c5-7622-8f77-190458e4e1e6'}, {$asset:'01a21e55-f2c5-7622-8f77-19054ebd35e1'}, {$asset:'01a21e55-f2c5-7622-8f77-1906023ebf7a'}, {$asset:'01a21eb4-5a10-71e5-a065-54e7f39c7f67'}],
        barStoolMesh: {$asset:'01a21ddf-afab-7c88-8884-0e73696a28ea'},
        rearFinishesScene: {$asset:'01a1f1e6-7408-7160-9905-6beed420cf57'},
        // D189 stage-side refit v3: one reusable U-shaped module covers all
        // Ten dance-floor bays use this donor. The foyer uses two electronic display terminals.
        boothHall: {$asset:'01a20441-ef87-7ab0-a9b6-7cc3f86ef8c0'},
        boothStageTable: {$asset:'01a20441-ef88-765d-95f6-75749ae16277'},
        boothVip: {$asset:'01a1f2e3-ee3b-7fd0-99df-25f9d8c8c051'},
        hallFittingsScene: {$asset:'01a1eef9-abd7-7b12-8e6a-22ab8af23940'}, installedFinishScene: {$asset:INSTALLED_FINISH_SCENE}, floorTrim: {$asset:INSTALLED_FLOOR_TRIM},
        mirrorBallMeshes:[{$asset:'01a1e1f9-4c7e-7345-a5b5-9c5d8f1d8101'},{$asset:STEP6_MIRROR_MOUNT_STAGE_GUID},{$asset:STEP6_MIRROR_MOUNT_VIP_GUID}],
        foyerPaving:foyerPavingRefs(),
        architecturalFinishes: Object.fromEntries(Object.entries(architecturalFinishGuids).map(([finish,guid])=>[finish,{$asset:guid}])),
        originalFloor:{standard:floorRefs(false,false),planar:floorRefs(false,true)},
        installedFloor:{standard:floorRefs(true,false),planar:floorRefs(true,true)},
        carpetScene: {$asset:'01a1bf45-9bff-7c0d-8252-4118f704fe14'},
        streetFinishes:streetMaterialRefs(),
        innerDoorFinishes:innerFinishRefs(),
        phase2InnerDoorScene: {$asset:'01a21108-aa95-7b0b-97eb-9f0704013056'},
        phase2RingScene: {$asset:'01a2067f-8d28-70c7-9157-9e2dbc1e9531'},
        scene: { $asset: '01a18cc0-f159-7553-a50c-527de6f6d645' }, wb018Decor: {$asset:'01a19ac5-5ad3-745b-a280-3f341ab888de'}, stageSign: {$asset:'01a19fd2-3fe1-706c-8d9f-456c597a27b3'}, liquidTemplates: [{$asset:'01a19004-fd33-7799-af85-7f526edf0b11'},{$asset:'01a19004-fd34-74bc-a0d4-c9ef090e01ff'},{$asset:'01a19004-fd34-74bc-a0d4-c9f0e787a828'},{$asset:'01a19004-fd34-74bc-a0d4-c9f116fd16e7'},{$asset:'01a19004-fd34-74bc-a0d4-c9f2485cabaf'}], glassMaterial:{$asset:GLASS_GUID}, liquidMaterials:liquidOpticalKeys.map(key=>({$asset:liquidOpticalGuid(key)})), barCaustic:{$asset:liquidOpticalGuid('texture/bar-caustic-d061')},heroRefractiveMaterial:{$asset:liquidOpticalGuid('material/hero-refractive-019')}, heroGlassMeshes:[{$asset:'01a19072-2965-797d-9284-3beb445d93b5'},{$asset:'01a19072-2965-797d-9284-3bedd366bfa0'},{$asset:'01a19072-2965-797d-9284-3beae95930bc'},{$asset:'01a19072-2965-797d-9284-3bec88871603'},{$asset:'01a19072-2965-797d-9284-3bee013ae40b'}], headMeshes:[{$asset:'01a19043-06fe-7abd-bee2-3bbe2acfb9a9'},{$asset:'01a19043-06fe-7abd-bee2-3bbf12acefd4'},{$asset:'01a19043-06fe-7abd-bee2-3bbdc32f9c5c'}], step1HighPolyMeshes:[{$asset:'01a218e5-b63f-7669-aea6-70c024ffbd65'},{$asset:'01a218e5-b63f-7669-aea6-70bf092b652b'},{$asset:'01a218e5-b63f-7669-aea6-70be8934ea0e'}], step2SapphireFoyerScene:{$asset:SAPPHIRE_FOYER_SCENE_GUID} } },
  }),
});
