/**
 * Step 4 High-Poly Mimetic Architectural Water Curtain Wall & Sealed Protective Glass Enclosure:
 *
 * Implements a true 2-stage native physical refraction chain (`RefractionLayer: '0'` -> `'1'`):
 *  - Opaque Stage: Sculpted 26mm wet obsidian-basalt flutes (`BW_FLUTED_STONE_BACKING`), slotted
 *    overflow weir & catch trough (`BW_WEIR_AND_TROUGH`), stepped champagne-bronze mullions,
 *    EPDM waterproof gaskets & 36 CNC corner pressure clamps (`BW_BRONZE_MULLIONS`).
 *  - `RefractionLayer: '0'` (Inner Liquid Stage, `IOR = 1.333`, `transmission = 1`):
 *    Crystal-clear `BW_MIMETIC_WATER_CURTAIN` (zero fake white vertical stripes — bends & lenses the
 *    sculpted basalt flutes via Snell's law) + `BW_PLUNGE_POOL` (turbulent basin & strike micro-foam).
 *  - `RefractionLayer: '1'` (Outer Sealed Enclosure Stage, `IOR = 1.52`, `transmission = 1`):
 *    9-bay 8.5mm 45-deg beveled tempered low-iron glass (`BW_PROTECTIVE_GLASS_ENCLOSURE`) with
 *    bar-stool/hall Fresnel reflections, lower-1/3 splashed convex water droplets, humid bottom
 *    condensation mist, and gravity-sliding teardrop beads that genuinely refract the water curtain!
 *
 * Editable Blender source:
 *   `art-source/pdr-step4-bar-waterfall/build_bar_waterfall.py`
 *   -> `art-source/pdr-step4-bar-waterfall/PDR-Step4-Bar-Waterfall.blend`
 *   -> `assets/PDR-Step4-Bar-Waterfall.glb` (`98,746` tris, UASTC + mipmaps)
 */
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {Layer, Materials, MeshFilter, MeshRenderer, RectAreaLight, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform, worldDespawnScene} from '@forgeax/engine/scene';
import type {AssetHandle, MaterialValue} from '@forgeax/engine/types';

export const STEP4_BAR_WATERFALL_SCENE_GUID = '01a2383b-9e40-7f52-b335-2f03740ebd81';
export const STEP4_WATER_MACRO_NORMAL_GUID = '01a2383b-9e41-7292-807d-29bcbb2abf3e';
export const STEP4_WATER_HYDRO_PACK_GUID = '01a2383b-9e41-7292-807d-29bda9e7809c';
export const STEP4_SAMPLER_GUID = '01a2383b-9e41-7292-807d-29be01e00f99';

export const STEP4_RETIRED_BAR_VISUALS: readonly string[] = [
  'Cobalt kiln cast modules',
  'Y-layer flowing water',
  'Y-layer clear glazing',
  'PDR/Bar/Full water cassettes and bottom aerators',
  'Y-layer glazing retainers',
  'X-facing cobalt edge lenses',
];

function buildTransmissiveWaterMaterial(
  surfaceModule: string,
  thickness: number,
  attenuationColor: [number, number, number],
  attenuationDistance: number,
) {
  const binding = (texture: string) => ({
    texture,
    sampler: STEP4_SAMPLER_GUID,
    coordinates: {set: 0} as const,
  });

  const reference = Materials.standard({
    baseColor: [1, 1, 1, 1],
    metallic: 0,
    roughness: 0.020,
    specular: 1,
    ior: 1.333,
    transmission: 1,
    thickness,
    attenuationColor,
    attenuationDistance,
    normalScale: [1.0, 1.0],
    baseColorTexture: binding(STEP4_WATER_HYDRO_PACK_GUID),
    normalTexture: binding(STEP4_WATER_MACRO_NORMAL_GUID),
  });

  if (!reference.parameters || !reference.values) {
    throw new Error(`Step 4 ${surfaceModule} requires Standard transmission parameters`);
  }

  const nonNullValues = Object.fromEntries(
    Object.entries(reference.values).filter((entry): entry is [string, MaterialValue] => entry[1] !== null),
  );
  // Mark populated transmission & texture parameters non-optional so `standardCustom` enables `TRANSMISSION_AVAILABLE`!
  const activeParameters = reference.parameters
    .filter(p => Object.hasOwn(nonNullValues, p.name))
    .map(p => ({...p, optional: false}));

  const material = Materials.standard({
    surfaceModule,
    colorSpace: 'linear',
    parameters: activeParameters,
    values: nonNullValues,
    renderState: {
      cullMode: 'none',
      depthWriteEnabled: false,
    },
  });
  const forward = material.passes!.find(pass => pass.name === 'forward');
  if (!forward) throw new Error(`Step 4 ${surfaceModule} requires a forward pass`);
  return {...material, passes: [forward] as const};
}

export function mimeticWaterCurtainMaterial() {
  return buildTransmissiveWaterMaterial(
    'cyberpunk_pdr::mimetic_water_curtain_v10',
    0.042,
    [0.78, 0.95, 0.99],
    0.32,
  );
}

export function mimeticPlungePoolMaterial() {
  return buildTransmissiveWaterMaterial(
    'cyberpunk_pdr::mimetic_plunge_pool_v6',
    0.036,
    [0.72, 0.93, 0.98],
    0.24,
  );
}

export function barOuterGlazingMaterial() {
  const std = Materials.standard({baseColor: [0, 0, 0, 1], metallic: 0, roughness: 0.028, ior: 1.52, specular: 1});
  const material = Materials.standard({
    surfaceModule: 'cyberpunk_pdr::bar_protective_glass_v6',
    colorSpace: 'linear',
    parameters: std.parameters!,
    values: {...std.values, alphaMode: 0},
    renderState: {
      cullMode: 'back',
      depthWriteEnabled: false,
      blend: {
        color: {srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add'},
        alpha: {srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add'},
      },
    },
  });
  const forward = material.passes!.find(pass => pass.name === 'forward');
  if (!forward) throw new Error('Bar protective glass material requires a forward pass');
  return {...material, passes: [forward] as const};
}

export function barWaterfallCausticsMaterial() {
  const std = Materials.standard({baseColor: [0, 0, 0, 1], roughness: 1, specular: 0});
  const material = Materials.standard({
    surfaceModule: 'cyberpunk_pdr::bar_waterfall_caustics_v4',
    colorSpace: 'linear',
    parameters: std.parameters!,
    values: {...std.values, alphaMode: 0},
    renderState: {
      cullMode: 'back',
      depthWriteEnabled: false,
      blend: {
        color: {srcFactor: 'one', dstFactor: 'one', operation: 'add'},
        alpha: {srcFactor: 'zero', dstFactor: 'one', operation: 'add'},
      },
    },
  });
  const forward = material.passes!.find(pass => pass.name === 'forward');
  if (!forward) throw new Error('Bar waterfall caustics material requires a forward pass');
  return {...material, passes: [forward] as const};
}

export interface Step4BarWaterfallConfig {
  readonly sceneGuid: string;
  readonly waterMaterialGuid: string;
  readonly poolMaterialGuid: string;
  readonly outerGlazingMaterialGuid: string;
  readonly causticsMaterialGuid: string;
}

export async function installStep4BarWaterfall(
  world: World,
  assets: AssetRegistry,
  config: Step4BarWaterfallConfig,
) {
  const undo: Array<() => void> = [];
  const heldHandles: Array<AssetHandle<'scene' | 'material'>> = [];
  const lightEntities: EntityHandle[] = [];
  const retiredNames: string[] = [];
  let sceneRoot: EntityHandle | null = null;

  const dispose = () => {
    while (undo.length) undo.pop()!();
    for (const entity of lightEntities) {
      if (world.get(entity, Name).ok) world.despawn(entity).unwrap();
    }
    lightEntities.length = 0;
    if (sceneRoot !== null) {
      worldDespawnScene(world, sceneRoot).unwrap();
      sceneRoot = null;
    }
    while (heldHandles.length) {
      assets.release(heldHandles.pop()!).unwrap();
    }
  };

  try {
    // 1. Retire all legacy low-poly bar facing meshes (including 60-vert `Y-layer clear glazing`,
    //    replaced by our 5,984-tri 9-bay 45-deg beveled `BW_PROTECTIVE_GLASS_ENCLOSURE`!)
    const retireSet = new Set(STEP4_RETIRED_BAR_VISUALS);
    const snapshot = Array.from(world.query({read: [Name]}).unwrap(), row => ({
      entity: row.entity,
      name: row.get(Name).value,
    }));
    for (const {entity, name} of snapshot) {
      if (!retireSet.has(name)) continue;
      retiredNames.push(name);
      const prior = world.get(entity, Visibility);
      const prevState = prior.ok ? prior.value.state : VisibilityStateValue.inherited;
      if (prior.ok) {
        world.set(entity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
      } else {
        world.addComponent(entity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
      }
      undo.push(() => {
        if (world.get(entity, Visibility).ok) {
          world.set(entity, Visibility, {state: prevState}).unwrap();
        }
      });
    }

    // 2. Load cooked refractive water (`RefractionLayer: '0'`), protective glass (`RefractionLayer: '1'`),
    //    floor caustics, and the 98,746-tri Blender waterfall & sealed glass enclosure scene
    const waterMat = (await assets.load(assets.parseGuid(config.waterMaterialGuid), 'material')).unwrap();
    heldHandles.push(waterMat);
    const poolMat = (await assets.load(assets.parseGuid(config.poolMaterialGuid), 'material')).unwrap();
    heldHandles.push(poolMat);
    const outerGlazingMat = (await assets.load(assets.parseGuid(config.outerGlazingMaterialGuid), 'material')).unwrap();
    heldHandles.push(outerGlazingMat);
    const causticsMat = (await assets.load(assets.parseGuid(config.causticsMaterialGuid), 'material')).unwrap();
    heldHandles.push(causticsMat);
    const loadedScene = (await assets.load(assets.parseGuid(config.sceneGuid), 'scene')).unwrap();
    heldHandles.push(loadedScene);

    const inst = assets.instantiate(loadedScene, world);
    if (!inst.ok) throw inst.error;
    sceneRoot = inst.value;

    // 3. Bind physical layers & custom GPU shaders onto spawned Step 4 meshes:
    //    - `BW_MIMETIC_WATER_CURTAIN` -> Layer 10 (`RefractionLayer: '0'` clear IOR 1.333 water)
    //    - `BW_PLUNGE_POOL` -> Layer 11 (`RefractionLayer: '0'` turbulent plunge basin)
    //    - `BW_PROTECTIVE_GLASS_ENCLOSURE` -> Layer 20 (`RefractionLayer: '1'` beveled glass + splashed droplets & sliding beads)
    //    - `BW_CAUSTIC_SKIRT` -> Layer 12 (additive floor caustic projection)
    const bwRows = Array.from(world.query({read: [Name, MeshFilter, MeshRenderer]}).unwrap(), row => ({
      entity: row.entity,
      name: row.get(Name).value,
    })).filter(r => r.name.startsWith('BW_'));

    const setEntityLayer = (entity: EntityHandle, layerValue: number) => {
      if (world.get(entity, Layer).ok) {
        world.set(entity, Layer, {value: layerValue}).unwrap();
      } else {
        world.addComponent(entity, {component: Layer, data: {value: layerValue}}).unwrap();
      }
    };

    const mountedMeshes: string[] = [];
    for (const {entity, name} of bwRows) {
      mountedMeshes.push(name);
      if (name === 'BW_MIMETIC_WATER_CURTAIN') {
        setEntityLayer(entity, 10);
        world.set(entity, MeshRenderer, {materials: [waterMat]}).unwrap();
      } else if (name === 'BW_PLUNGE_POOL') {
        setEntityLayer(entity, 11);
        world.set(entity, MeshRenderer, {materials: [poolMat]}).unwrap();
      } else if (name === 'BW_PROTECTIVE_GLASS_ENCLOSURE') {
        setEntityLayer(entity, 20);
        world.set(entity, MeshRenderer, {materials: [outerGlazingMat]}).unwrap();
      } else if (name === 'BW_CAUSTIC_SKIRT') {
        setEntityLayer(entity, 12);
        world.set(entity, MeshRenderer, {materials: [causticsMat]}).unwrap();
      } else {
        setEntityLayer(entity, 0);
      }
    }

    // 4. Mount localized non-shadowing LTC `RectAreaLight` grazing strips inside the sealed cavity
    const mountLights = () => {
      if (lightEntities.length > 0) return;
      const seg0DownQuat: [number, number, number, number] = [0.689152, 0.111356, 0.158334, 0.698283];
      const seg0UpQuat: [number, number, number, number] = [-0.689152, 0.111356, -0.158334, 0.698283];
      const seg1DownQuat: [number, number, number, number] = [0.698283, 0.158334, 0.111356, 0.689152];
      const seg1UpQuat: [number, number, number, number] = [-0.698283, 0.158334, -0.111356, 0.689152];
      const retDownQuat: [number, number, number, number] = [0.829038, 0, 0, 0.559193];
      const retUpQuat: [number, number, number, number] = [-0.829038, 0, 0, 0.559193];

      const addRect = (
        name: string,
        pos: [number, number, number],
        width: number,
        height: number,
        intensity: number,
        color: [number, number, number],
        range: number,
        quat: [number, number, number, number],
      ) => {
        const e = world.spawn(
          {component: Name, data: {value: name}},
          {component: Transform, data: {pos, quat, scale: [1, 1, 1]}},
          {component: RectAreaLight, data: {width, height, intensity, color, range}},
        ).unwrap();
        lightEntities.push(e);
      };

      // Concealed top sapphire-cyan downward grazing weir lights (illuminates wet basalt flutes for true liquid refraction!)
      addRect('PDR/BW_WEIR_CYAN_GRAZE_N', [9.827, 0.902, -11.34], 0.05, 4.65, 24, [0.28, 0.86, 1.0], 4.40, seg0DownQuat);
      addRect('PDR/BW_WEIR_CYAN_GRAZE_S', [9.827, 0.902, -6.62], 0.05, 4.65, 24, [0.28, 0.86, 1.0], 4.40, seg1DownQuat);
      addRect('PDR/BW_WEIR_CYAN_GRAZE_RET', [11.785, 0.902, -3.732], 2.75, 0.05, 24, [0.28, 0.86, 1.0], 2.70, retDownQuat);

      // Submerged bottom warm champagne-amber upward grazing trough lights
      addRect('PDR/BW_TROUGH_WARM_GRAZE_N', [9.827, 0.286, -11.34], 0.05, 4.50, 9.5, [1.0, 0.68, 0.28], 4.00, seg0UpQuat);
      addRect('PDR/BW_TROUGH_WARM_GRAZE_S', [9.827, 0.286, -6.62], 0.05, 4.50, 9.5, [1.0, 0.68, 0.28], 4.00, seg1UpQuat);
      addRect('PDR/BW_TROUGH_WARM_GRAZE_RET', [11.785, 0.286, -3.732], 2.65, 0.05, 9.5, [1.0, 0.68, 0.28], 2.50, retUpQuat);
    };

    return {
      active: true,
      mountLights,
      read: () => ({
        active: true,
        source: 'art-source/pdr-step4-bar-waterfall/PDR-Step4-Bar-Waterfall.blend -> assets/PDR-Step4-Bar-Waterfall.glb',
        mountedMeshes: mountedMeshes.sort(),
        retiredLegacyBarVisuals: retiredNames.sort(),
        cavityLights: lightEntities.length,
        optics: '2-stage native transmission: RefractionLayer 0 clear IOR 1.333 water + RefractionLayer 1 beveled glass enclosure with splashed inner droplets & sliding beads',
      }),
      dispose,
    };
  } catch (err) {
    dispose();
    throw err;
  }
}
