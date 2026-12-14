import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {MeshFilter, MeshRenderer, ShadowParticipation} from '@forgeax/engine/render';
import {GlobalTransform, Name} from '@forgeax/engine/scene';

const FLAT_CARPET_RE = /^(?:D113|D115)_CARPET_/;
const OUTER_STATIC_NAME_RE =
  /^(?:S6_V61_|S6_STREET_VESTIBULE_SHELL|S6_SUITE_|AB_TEA_|S9_RING_.*\/wing-|S10_RING_.*\/wing-|PDR\/P2R_|PDR\/STEP8_BOTANICAL\/|PDR\/HP3\/STAIRWELL_ARCH\/wing-)/;

function worldFootprint(
  aabb: ArrayLike<number>,
  m: ArrayLike<number>,
): readonly [number, number, number, number, number, number] {
  let minX = Infinity;
  let maxX = -Infinity;
  let minY = Infinity;
  let maxY = -Infinity;
  let minZ = Infinity;
  let maxZ = -Infinity;
  for (const x of [aabb[0], aabb[3]]) {
    for (const y of [aabb[1], aabb[4]]) {
      for (const z of [aabb[2], aabb[5]]) {
        const wx = m[0] * x + m[4] * y + m[8] * z + m[12];
        const wy = m[1] * x + m[5] * y + m[9] * z + m[13];
        const wz = m[2] * x + m[6] * y + m[10] * z + m[14];
        if (wx < minX) minX = wx;
        if (wx > maxX) maxX = wx;
        if (wy < minY) minY = wy;
        if (wy > maxY) maxY = wy;
        if (wz < minZ) minZ = wz;
        if (wz > maxZ) maxZ = wz;
      }
    }
  }
  return [minX, maxX, minY, maxY, minZ, maxZ];
}

/**
 * Excludes flat floor carpets and outer-ring entities physically outside the solid
 * Main Hall perimeter walls from spotlight shadow-map rasterization (`cast: false`),
 * while preserving shadow reception (`receive: true`) and existing channel masks.
 */
export function excludeOuterAndFloorShadowCasters(
  world: World,
  assets: AssetRegistry,
  ownMasks: ReadonlyMap<EntityHandle, number>,
): {excluded: number; restore: () => void} {
  const restoreCallbacks: Array<() => void> = [];
  let excluded = 0;

  const rows = Array.from(
    world.query({read: [Name, GlobalTransform, MeshFilter, MeshRenderer]}).unwrap(),
    row => ({
      entity: row.entity,
      name: row.get(Name).value,
      worldMatrix: Array.from(row.get(GlobalTransform).world),
      meshHandle: row.get(MeshFilter).assetHandle,
    }),
  );

  for (const row of rows) {
    if (ownMasks.has(row.entity)) continue;
    const name = row.name;
    const isFlatCarpet = FLAT_CARPET_RE.test(name);
    let isOuterStatic = false;
    if (!isFlatCarpet) {
      if (!OUTER_STATIC_NAME_RE.test(name)) continue;
      if (name === 'PDR/P2R_RING_FLOOR') {
        isOuterStatic = true;
      } else {
        const mesh = assets.read(row.meshHandle);
        if (!mesh.ok || mesh.value.kind !== 'mesh' || !mesh.value.aabb) continue;
        const [minX, maxX, _minY, _maxY, minZ, maxZ] = worldFootprint(
          mesh.value.aabb,
          row.worldMatrix,
        );
        // Strictly outside the 4 solid Main Hall perimeter walls (`|x| = 14, z = [-44, 0]`)
        isOuterStatic = minX >= 14.25 || maxX <= -14.25 || minZ >= 0.25 || maxZ <= -44.25;
      }
    }
    if (!isFlatCarpet && !isOuterStatic) continue;

    const prior = world.get(row.entity, ShadowParticipation);
    if (prior.ok && prior.value.cast === false) continue;

    if (prior.ok) {
      const saved = {...prior.value};
      world.set(row.entity, ShadowParticipation, {cast: false, receive: true}).unwrap();
      restoreCallbacks.push(() => {
        if (world.hasComponent(row.entity, ShadowParticipation)) {
          world.set(row.entity, ShadowParticipation, saved).unwrap();
        }
      });
    } else {
      world
        .addComponent(row.entity, {
          component: ShadowParticipation,
          data: {cast: false, receive: true},
        })
        .unwrap();
      restoreCallbacks.push(() => {
        if (world.hasComponent(row.entity, ShadowParticipation)) {
          world.removeComponent(row.entity, ShadowParticipation).unwrap();
        }
      });
    }
    excluded++;
  }

  return {
    excluded,
    restore: () => {
      for (const fn of restoreCallbacks) fn();
    },
  };
}
