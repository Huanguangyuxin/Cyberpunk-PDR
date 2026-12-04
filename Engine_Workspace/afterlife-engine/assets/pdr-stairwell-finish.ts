import {UPPER_DECK_RISE} from './pdr-upper-level';
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {
  Materials,
  MeshFilter,
  MeshRenderer,
  SpotLight,
  Visibility,
  VisibilityStateValue,
} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import type {AssetHandle} from '@forgeax/engine/types';

/**
 * D189 enclosed stairwell nosing lens upgrade & wall-hugging warm lighting.
 * High-poly 3D stairwell sconces, tubular rails, pilasters, and parabolic ceiling
 * baffles are provided by Blender `PDR-Step3-Props-Stairs.glb` (`pdr-step3-highpoly.ts`) —
 * zero procedural box/extrusion meshes are generated here.
 */

type Vec3 = [number, number, number];

const deckHeight = 3.65 + UPPER_DECK_RISE;
const stepCount = 24;

export const STAIR_CONTRACT = {
  innerWallAbsX: 17.85,
  outerWallAbsX: 20.95,
  pocketCeilingY: 6.40,
  deckY: deckHeight,
  nSteps: stepCount,
  treadDepth: 0.29,
  riserHeight: deckHeight / stepCount,
  stepZ0: -12.82,
  landingBottomZMax: -9.50,
  landingTopZMin: -22.40,
} as const;

const unit = (v: Vec3): Vec3 => {
  const len = Math.hypot(v[0], v[1], v[2]) || 1;
  return [v[0] / len, v[1] / len, v[2] / len];
};

export interface StairLightSpec {
  readonly name: string;
  readonly pos: Vec3;
  readonly direction: Vec3;
  readonly color: Vec3;
  readonly intensity: number;
  readonly range: number;
  readonly innerConeDeg: number;
  readonly outerConeDeg: number;
}

export function buildStairwellLights(): StairLightSpec[] {
  const lights: StairLightSpec[] = [];
  const warmWall: Vec3 = [1.0, 0.68, 0.36];
  const warmLanding: Vec3 = [1.0, 0.72, 0.42];
  const {nSteps, treadDepth, riserHeight, stepZ0} = STAIR_CONTRACT;

  for (const side of [-1, 1] as const) {
    const tag = side < 0 ? 'W' : 'E';
    for (const [idx, step] of [4, 11, 18].entries()) {
      const z = stepZ0 - step * treadDepth;
      const treadY = (step + 1) * riserHeight;
      lights.push({
        name: `PDR/Stair/${tag}/WallGraze_${idx}`,
        pos: [side * 20.68, treadY + 1.48, z],
        direction: unit([-side * 0.56, -0.58, -0.59]),
        color: warmWall,
        intensity: 22,
        range: 4.35,
        innerConeDeg: 38,
        outerConeDeg: 74,
      });
    }

    lights.push({
      name: `PDR/Stair/${tag}/LandingBottom`,
      pos: [side * 19.40, 2.95, -11.15],
      direction: unit([0, -0.96, -0.28]),
      color: warmLanding,
      intensity: 30,
      range: 3.8,
      innerConeDeg: 30,
      outerConeDeg: 54,
    });

    lights.push({
      name: `PDR/Stair/${tag}/LandingTop`,
      pos: [side * 19.40, 6.18, -20.85],
      direction: unit([0, -0.98, 0.18]),
      color: warmLanding,
      intensity: 32,
      range: 3.9,
      innerConeDeg: 30,
      outerConeDeg: 54,
    });

    lights.push({
      name: `PDR/Stair/${tag}/UpperConnector`,
      pos: [side * 16.25, 6.18, -21.20],
      direction: [0, -1, 0],
      color: warmLanding,
      intensity: 24,
      range: 3.25,
      innerConeDeg: 22,
      outerConeDeg: 38,
    });

    void nSteps;
  }

  return lights;
}

export function installStairwellFinish(world: World, assets: AssetRegistry) {
  const hiddenRawStrips: {entity: EntityHandle; previous: number | undefined}[] = [];
  const reboundNosings: {entity: EntityHandle; original: AssetHandle<'material'>[]}[] = [];
  const spawned: EntityHandle[] = [];
  const ownedAssets: AssetHandle<'material'>[] = [];

  const dispose = () => {
    while (spawned.length) {
      const e = spawned.pop()!;
      if (world.hasComponent(e, Name)) world.despawn(e).unwrap();
    }
    while (reboundNosings.length) {
      const item = reboundNosings.pop()!;
      if (world.hasComponent(item.entity, MeshRenderer)) {
        world.set(item.entity, MeshRenderer, {materials: item.original}).unwrap();
      }
    }
    while (ownedAssets.length) assets.release(ownedAssets.pop()!).unwrap();
    while (hiddenRawStrips.length) {
      const item = hiddenRawStrips.pop()!;
      if (!world.hasComponent(item.entity, Name)) continue;
      if (item.previous !== undefined) {
        world.set(item.entity, Visibility, {state: item.previous}).unwrap();
      } else if (world.hasComponent(item.entity, Visibility)) {
        world.removeComponent(item.entity, Visibility).unwrap();
      }
    }
  };

  let lightCount = 0;
  try {
    const nosingGlowMaterial = assets.create(Materials.standard({
      baseColor: [0.46, 0.27, 0.11, 1],
      metallic: 0.0,
      roughness: 0.42,
      emissive: [1.0, 0.68, 0.34],
      emissiveIntensity: 1.45,
    })).unwrap();
    ownedAssets.push(nosingGlowMaterial);

    // 1. Hide abrupt raw ceiling strips and upgrade existing step nosing lenses.
    const originals = Array.from(world.query({read: [Name, MeshFilter, MeshRenderer]}).unwrap(), row => ({
      entity: row.entity, name: row.get(Name).value.replace(/^PDR\//, ''),
    })).filter(part => /^P2R_STAIR_[WE]_/.test(part.name));
    for (const {entity, name} of originals) {
      if (/^P2R_STAIR_[WE]_LIGHT_(?:DIFFUSERS|HOUSINGS)$/.test(name)) {
        const prev = world.get(entity, Visibility);
        hiddenRawStrips.push({entity, previous: prev.ok ? prev.value.state : undefined});
        if (prev.ok) world.set(entity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
        else world.addComponent(entity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
      } else if (/^P2R_STAIR_[WE]_NOSING_LENSES$/.test(name)) {
        const original = Array.from(world.get(entity, MeshRenderer).unwrap().materials);
        reboundNosings.push({entity, original});
        world.set(entity, MeshRenderer, {materials: [nosingGlowMaterial]}).unwrap();
      }
    }

    // 2. Spawn strictly pocket-bounded warm wall-hugging spotlights.
    for (const spec of buildStairwellLights()) {
      spawned.push(world.spawn(
        {component: Name, data: {value: spec.name}},
        {component: Transform, data: {pos: [...spec.pos], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
        {component: SpotLight, data: {
          color: [...spec.color],
          intensity: spec.intensity,
          range: spec.range,
          direction: [...spec.direction],
          innerConeDeg: spec.innerConeDeg,
          outerConeDeg: spec.outerConeDeg,
          castShadow: false,
        }},
      ).unwrap());
      lightCount++;
    }
  } catch (error) {
    dispose();
    throw error;
  }

  return {
    read: () => ({
      hiddenRawCeilingStrips: hiddenRawStrips.length,
      upgradedNosingLenses: reboundNosings.length,
      mountedGroups: 0,
      triangles: 0,
      localWarmLights: lightCount,
    }),
    dispose,
  };
}
