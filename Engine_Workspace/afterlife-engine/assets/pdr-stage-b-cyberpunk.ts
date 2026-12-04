import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {Materials, MeshFilter, MeshRenderer, PointLight, RectAreaLight} from '@forgeax/engine/render';
import {Name, Transform, worldDespawnScene} from '@forgeax/engine/scene';
import type {AssetHandle, MaterialRootAsset} from '@forgeax/engine/types';

function eulerXYZToQuat(rx: number, ry: number, rz: number): [number, number, number, number] {
  const cx = Math.cos(rx * 0.5), sx = Math.sin(rx * 0.5);
  const cy = Math.cos(ry * 0.5), sy = Math.sin(ry * 0.5);
  const cz = Math.cos(rz * 0.5), sz = Math.sin(rz * 0.5);
  return [
    sx * cy * cz + cx * sy * sz,
    cx * sy * cz - sx * cy * sz,
    cx * cy * sz + sx * sy * cz,
    cx * cy * cz - sx * sy * sz,
  ];
}

export const STAGE_B_HIGHPOLY_SCENE_GUID = '01a2364b-3ba6-757e-ba18-a088b5843ddf';
export const STAGE_B_SAMPLER_GUID = '01a2364b-3ba6-757e-ba18-a08bc0079d77';

/**
 * Authentic 3D Fresnel + world-space scanline + glitch holographic projection material
 * (additive forward pass, driven natively by GPU `input.frameTime` -> zero RenderGraph rebuilds).
 */
export function stageBHoloMaterial(variant: 'cyan' | 'magenta') {
  const accent: [number, number, number, number] =
    variant === 'cyan' ? [.08, .86, 1.0, 1] : [1.0, .20, .64, 1];
  const secondary: [number, number, number, number] =
    variant === 'cyan' ? [.56, .34, 1.0, 1] : [1.0, .64, .22, 1];
  const material = Materials.standard({
    surfaceModule: 'cyberpunk_pdr::stage_b_holo',
    parameters: [
      {name: 'phase', type: 'f32'},
      {name: 'accent', type: 'color', colorSpace: 'linear'},
      {name: 'secondary', type: 'color', colorSpace: 'linear'},
    ],
    values: {
      phase: 0,
      accent,
      secondary,
      alphaMode: 0,
    },
    renderState: {
      cullMode: 'none',
      depthWriteEnabled: false,
      blend: {
        color: {srcFactor: 'one', dstFactor: 'one', operation: 'add'},
        alpha: {srcFactor: 'zero', dstFactor: 'one', operation: 'add'},
      },
    },
  });
  const forward = material.passes!.find(pass => pass.name === 'forward');
  if (!forward) throw new Error('Stage B holographic projection requires a forward pass');
  return {...material, passes: [forward] as const};
}

interface RotatingHoloPart {
  entity: EntityHandle;
  speedY: number;
  tiltX: number;
  tiltZ: number;
  phaseOffset: number;
}

// Unify unreplaced pale-grey / iron-red / bright-silver floor & 2F strip materials in D189-Hall-Fittings & WB018
const UNIFIED_MATERIAL_OVERRIDES: Readonly<Record<string, NonNullable<MaterialRootAsset['values']>>> = {
  'Hall staggered mineral flags': {
    baseColor: [0.105, 0.112, 0.132, 1],
    roughness: 0.36,
    specular: 0.70,
  },
  'End running bond': {
    baseColor: [0.092, 0.096, 0.114, 1],
    roughness: 0.36,
    specular: 0.70,
  },
  'Running bond side paving': {
    baseColor: [0.102, 0.106, 0.122, 1],
    roughness: 0.38,
    specular: 0.70,
  },
  'Gallery honed walkway flags': {
    baseColor: [0.128, 0.132, 0.148, 1],
    roughness: 0.36,
    specular: 0.72,
  },
  'Basin coping': {
    baseColor: [0.088, 0.094, 0.112, 1],
    roughness: 0.34,
    specular: 0.70,
  },
  'Basin middle tread': {
    baseColor: [0.088, 0.094, 0.112, 1],
    roughness: 0.36,
    specular: 0.70,
  },
  'Basin lower landing': {
    baseColor: [0.082, 0.088, 0.106, 1],
    roughness: 0.34,
    specular: 0.70,
  },
  'Threshold stainless pan': {
    baseColor: [0.14, 0.132, 0.124, 1],
    metallic: 0.84,
    roughness: 0.34,
  },
  'Threshold milled edge': {
    baseColor: [0.18, 0.155, 0.128, 1],
    metallic: 0.86,
    roughness: 0.32,
  },
  'Raised chequer lugs': {
    baseColor: [0.14, 0.132, 0.124, 1],
    metallic: 0.84,
    roughness: 0.36,
  },
  'Coping metal nosing': {
    baseColor: [0.16, 0.145, 0.125, 1],
    metallic: 0.86,
    roughness: 0.32,
  },
  'Middle metal nosing': {
    baseColor: [0.16, 0.145, 0.125, 1],
    metallic: 0.86,
    roughness: 0.32,
  },
  'Hall inset service covers': {
    baseColor: [0.11, 0.115, 0.13, 1],
    roughness: 0.32,
  },
  'Hall nickel movement joints': {
    baseColor: [0.22, 0.185, 0.135, 1],
    metallic: 0.86,
    roughness: 0.30,
  },
  'Gallery grazer diffuser': {
    baseColor: [0.76, 0.56, 0.32, 1],
    emissive: [1.0, 0.68, 0.34],
    emissiveIntensity: 0.80,
  },
  'Gallery return light': {
    baseColor: [0.76, 0.56, 0.32, 1],
    emissive: [1.0, 0.68, 0.34],
    emissiveIntensity: 0.78,
  },
};

export async function installStageBCyberpunk(
  world: World,
  assets: AssetRegistry,
  sceneGuid: string,
  holoCyanGuid: string,
  holoMagentaGuid: string,
) {
  const sceneAsset = (await assets.load(assets.parseGuid(sceneGuid), 'scene')).unwrap();
  const cyanMat = (await assets.load(assets.parseGuid(holoCyanGuid), 'material')).unwrap();
  const magentaMat = (await assets.load(assets.parseGuid(holoMagentaGuid), 'material')).unwrap();

  let rootEntity: EntityHandle | undefined;
  let stageBEntityCount = 0;
  let holoMeshesBound = 0;
  const rotatingParts: RotatingHoloPart[] = [];
  const lightEntities: EntityHandle[] = [];
  const clonedMaterials: AssetHandle<'material'>[] = [];
  const savedRenderers: {entity: EntityHandle; materials: AssetHandle<'material'>[]}[] = [];
  let samplerHandle: AssetHandle<'sampler'> | undefined;

  const dispose = () => {
    for (const light of lightEntities) world.despawn(light).unwrap();
    lightEntities.length = 0;
    for (const saved of savedRenderers.reverse()) {
      if (world.hasComponent(saved.entity, MeshRenderer)) {
        world.set(saved.entity, MeshRenderer, {materials: saved.materials}).unwrap();
      }
    }
    savedRenderers.length = 0;
    for (const handle of clonedMaterials) assets.release(handle).unwrap();
    clonedMaterials.length = 0;
    if (samplerHandle !== undefined) {
      assets.release(samplerHandle).unwrap();
      samplerHandle = undefined;
    }
    if (rootEntity !== undefined) {
      worldDespawnScene(world, rootEntity).unwrap();
      rootEntity = undefined;
    }
    stageBEntityCount = 0;
    rotatingParts.length = 0;
    assets.release(cyanMat).unwrap();
    assets.release(magentaMat).unwrap();
    assets.release(sceneAsset).unwrap();
  };

  try {
    // 1. Upgrade Stage B fluted-glass texture sampler to trilinear + 16x anisotropy
    const loadedSampler = await assets.load(assets.parseGuid(STAGE_B_SAMPLER_GUID), 'sampler');
    if (loadedSampler.ok) {
      samplerHandle = loadedSampler.value;
      assets.update(samplerHandle, {
        minFilter: 'linear',
        magFilter: 'linear',
        mipmapFilter: 'linear',
        maxAnisotropy: 16,
      }).unwrap();
    }

    // 2. Instantiate high-poly sconces, cantilevered holo armrests, 2F bronze coves, and 05 floor inlay
    rootEntity = assets.instantiate(sceneAsset, world).unwrap();

    // 3. Bind 3D Fresnel holographic WGSL shader to the 6 seat-integrated booth ordering armrests
    const rows = Array.from(world.query({read: [Name, MeshFilter, MeshRenderer]}).unwrap(), row => ({
      entity: row.entity,
      name: row.get(Name).value,
      mesh: row.get(MeshFilter).assetHandle,
      materials: Array.from(row.get(MeshRenderer).materials),
    }));

    const overrideCache = new Map<string, AssetHandle<'material'>>();

    for (const row of rows) {
      const {name} = row;
      if (name.startsWith('STAGEB_')) stageBEntityCount++;

      if (name.startsWith('STAGEB_BoothHolo_')) {
        const isDrinkArc = name.endsWith('_DrinkArc');
        const isEast = name.includes('_DE');
        savedRenderers.push({entity: row.entity, materials: row.materials});
        world.set(row.entity, MeshRenderer, {materials: [isDrinkArc ? magentaMat : cyanMat]}).unwrap();
        holoMeshesBound++;

        if (name.endsWith('_MainRing')) {
          const sideSign = isEast ? 1.0 : -1.0;
          const bayOffset = name.includes('3_') ? 1.1 : name.includes('5_') ? 2.2 : 0.0;
          rotatingParts.push({
            entity: row.entity,
            speedY: isEast ? -0.52 : 0.52,
            tiltX: 0.18,
            tiltZ: -sideSign * 0.42,
            phaseOffset: bayOffset + (isEast ? 0.7 : 0.0),
          });
        }
        continue;
      }

      // 4. Unify unreplaced pale-grey / red-clay floor tiles & 2F strip diffusers
      const override = UNIFIED_MATERIAL_OVERRIDES[name];
      const isWb018UnderGalleryStrip = name === 'WB018_ROOF_LIGHT_BANDS_COOL';
      if (!override && !isWb018UnderGalleryStrip) continue;

      const meshRead = assets.read(row.mesh);
      if (!meshRead.ok || meshRead.value.kind !== 'mesh') continue;
      const slots = meshRead.value.materialSlots;
      const nextMats = slots.map((_, idx) => (row.materials[idx] ?? 0) as AssetHandle<'material'>);
      let changed = false;

      for (const [idx, slot] of slots.entries()) {
        if (isWb018UnderGalleryStrip && slot.slotName !== 'M18_BAND_COOL_DIM') continue;
        const patch: NonNullable<MaterialRootAsset['values']> = isWb018UnderGalleryStrip
          ? {baseColor: [0.76, 0.56, 0.32, 1], emissive: [1.0, 0.68, 0.34], emissiveIntensity: 0.95}
          : override!;
        const ref = nextMats[idx] || slot.defaultMaterial;
        if (!ref) continue;
        const cacheKey = `${name}:${slot.slotName}:${String(ref)}`;
        let cloned = overrideCache.get(cacheKey);
        if (cloned === undefined) {
          const isGuid = typeof ref === 'string';
          const donor = isGuid
            ? (await assets.load(assets.parseGuid(ref), 'material')).unwrap()
            : (ref as AssetHandle<'material'>);
          try {
            const matData = assets.read(donor);
            if (!matData.ok || matData.value.kind !== 'material') continue;
            cloned = assets.copy(donor).unwrap();
            clonedMaterials.push(cloned);
            assets.update(cloned, {values: {...matData.value.values, ...patch}}).unwrap();
            overrideCache.set(cacheKey, cloned);
          } finally {
            if (isGuid) assets.release(donor).unwrap();
          }
        }
        nextMats[idx] = cloned;
        changed = true;
      }

      if (changed) {
        savedRenderers.push({entity: row.entity, materials: row.materials});
        world.set(row.entity, MeshRenderer, {materials: nextMats}).unwrap();
      }
    }

    // 5. Mount calibrated 2700K warm architectural sconce lights + middle-bay longitudinal soffit grazers (Codex H!)
    // Under downQuat = Rx(+90 deg), local X (width) = World X, local Y (height) = World Z!
    const downQuat: [number, number, number, number] = [Math.SQRT1_2, 0, 0, Math.SQRT1_2];
    for (const [tag, xPos] of [['DW3', -12.15], ['DE3', 12.15]] as const) {
      lightEntities.push(world.spawn(
        {component: Name, data: {value: `STAGEB_BOOTH_SOFFIT_${tag}`}},
        {component: Transform, data: {pos: [xPos, 3.32, -29.70], quat: downQuat, scale: [1, 1, 1]}},
        {component: RectAreaLight, data: {width: 0.28, height: 3.60, intensity: 42, color: [1.0, 0.68, 0.36], range: 7.2}},
      ).unwrap());
    }

    // 12 gentle local warm 2700K fluted-glass sconce pools (low intensity prevents mid-air fog bokeh blobs!)
    const sconceZs = [
      [-23.12, 'B1S'], [-26.56, 'B1N'],
      [-27.24, 'B2S'], [-32.16, 'B2N'],
      [-32.84, 'B3S'], [-37.76, 'B3N'],
    ] as const;
    for (const [sideTag, xCol] of [['W', -10.50], ['E', 10.50]] as const) {
      for (const [zPos, bayTag] of sconceZs) {
        lightEntities.push(world.spawn(
          {component: Name, data: {value: `STAGEB_SCONCE_LIGHT_${sideTag}_${bayTag}`}},
          {component: Transform, data: {pos: [xCol, 2.02, zPos]}},
          {component: PointLight, data: {color: [1.0, 0.68, 0.35], intensity: 1.85, range: 3.2}},
        ).unwrap());
      }
    }
  } catch (error) {
    dispose();
    throw error;
  }

  return {
    tick(elapsedSeconds: number) {
      // Pure Transform rotation only — ZERO material uniform mutations -> guaranteed graphs = 1!
      for (const part of rotatingParts) {
        const yaw = elapsedSeconds * part.speedY + part.phaseOffset;
        const q = eulerXYZToQuat(part.tiltX, yaw, part.tiltZ);
        world.set(part.entity, Transform, {quat: q}).unwrap();
      }
    },
    read: () => ({
      entities: stageBEntityCount,
      holoBladesBound: holoMeshesBound,
      rotatingParts: rotatingParts.length,
      sconceLights: lightEntities.length,
      unifiedMaterialEntities: savedRenderers.length - holoMeshesBound,
      source: 'art-source/stage-b-cyber/PDR-StageB-HighPoly.blend -> assets/PDR-StageB-HighPoly.glb',
    }),
    dispose,
  };
}
