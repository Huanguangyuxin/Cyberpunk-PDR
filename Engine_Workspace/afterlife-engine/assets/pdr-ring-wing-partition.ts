/**
 * Per-Wing Mesh Partitioner for 4-Sided Ring Corridor & Outer Suite Assemblies:
 *
 * Root cause resolved (`2026-12-07`):
 *   ForgeaX's `selectReflectionProbe` assigns ONE `ReflectionProbe` per `MeshRenderer`
 *   entity by testing the entity's 3D world AABB center (`centerOf(entity)`) against all
 *   active `ReflectionProbe` boxes. When a 4-wing Ring Corridor mesh (`S9_RING_*`,
 *   `S10_RING_*`, `S6_SUITE_*`, `S6_PERIMETER_WALL_CLOSURES`, `S6_SIDE_PORTAL_FRAMES`,
 *   or `PDR/HP3/STAIRWELL_ARCH`) is mounted as a single combined entity spanning
 *   `X ∈ [-17.7, +17.7], Z ∈ [-47.7, +3.7]`, its 3D AABB center lands at `[0, y, -22]`
 *   inside the Main Hall's `PDR/wet-floor-deep-hall-reflection-fallback` (`pos = [0, 3.85, -32]`),
 *   causing the crimson-red stage LED cubemap to flood the Ring Corridor ceiling, walls,
 *   and suite doorway architraves once incremental PMREM filtering settles (~12–16 s).
 *
 * Solution:
 *   Partition multi-wing Ring Corridor visual meshes along the exact 45° corner miter
 *   planes through `(±14.3, +0.3)` and `(±14.3, -44.3)` into tight, vertex-compacted
 *   per-wing visual entities (`WEST`, `EAST`, `FRONT`, `REAR`), while keeping the original
 *   entity (hidden visually, `MeshFilter` intact) so all `256/256` Rapier static trimesh
 *   colliders and named-bounds queries remain 100% unchanged.
 */
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {Layer, MeshFilter, MeshRenderer, ShadowParticipation, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {GlobalTransform, Name, Transform} from '@forgeax/engine/scene';
import type {AssetHandle, MeshAsset} from '@forgeax/engine/types';
import {readableMesh} from './pdr-mesh-channels';

export type RingWingId = 'WEST' | 'EAST' | 'FRONT' | 'REAR';

export const RING_WINGS: readonly RingWingId[] = ['WEST', 'EAST', 'FRONT', 'REAR'] as const;

/**
 * Classifies a world-space point `(wx, wz)` into one of the 4 Ring Corridor wings
 * separated by the exact 45° corner miter lines through `(±14.3, +0.3)` and `(±14.3, -44.3)`.
 */
export function classifyRingCorridorWing(wx: number, wz: number): RingWingId {
  const scoreW = -14.3 - wx;
  const scoreE = wx - 14.3;
  const scoreF = wz - 0.3;
  const scoreR = -44.3 - wz;
  if (scoreW >= scoreE && scoreW >= scoreF && scoreW >= scoreR) return 'WEST';
  if (scoreE >= scoreW && scoreE >= scoreF && scoreE >= scoreR) return 'EAST';
  if (scoreF >= scoreR) return 'FRONT';
  return 'REAR';
}

function rotateVec3ByQuat(
  vx: number,
  vy: number,
  vz: number,
  q: readonly [number, number, number, number],
): [number, number, number] {
  const [qx, qy, qz, qw] = q;
  const tx = 2 * (qy * vz - qz * vy);
  const ty = 2 * (qz * vx - qx * vz);
  const tz = 2 * (qx * vy - qy * vx);
  return [
    vx + qw * tx + (qy * tz - qz * ty),
    vy + qw * ty + (qz * tx - qx * tz),
    vz + qw * tz + (qx * ty - qy * tx),
  ];
}

function computeTightAabb(pos: Float32Array): [number, number, number, number, number, number] {
  let minX = Infinity, minY = Infinity, minZ = Infinity;
  let maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;
  for (let i = 0; i < pos.length; i += 3) {
    const x = pos[i], y = pos[i + 1], z = pos[i + 2];
    if (x < minX) minX = x;
    if (y < minY) minY = y;
    if (z < minZ) minZ = z;
    if (x > maxX) maxX = x;
    if (y > maxY) maxY = y;
    if (z > maxZ) maxZ = z;
  }
  return [minX, minY, minZ, maxX, maxY, maxZ];
}

export interface WingPartitionedSlice {
  readonly bucket: string;
  readonly wing: RingWingId;
  readonly mesh: MeshAsset;
  readonly triangleCount: number;
  readonly localAabb: readonly [number, number, number, number, number, number];
}

export interface PartitionMeshOptions {
  readonly pos?: readonly [number, number, number];
  readonly quat?: readonly [number, number, number, number];
  readonly scale?: readonly [number, number, number];
  /** Optional Y threshold (e.g. `3.30` m) to separate 1F vs 2F geometry into distinct probe buckets. */
  readonly splitStoreyAboveY?: number;
  /** Keep triangles inside the Main Hall interior (`|wx| <= 14.12 && wz ∈ [-44.12, +0.12]`) in a separate `'HALL'` bucket. Default `true`. */
  readonly separateInnerHall?: boolean;
}

/**
 * Pure geometry helper: partitions `rawSource` into vertex-compacted per-wing `MeshAsset`s.
 * Returns `null` if the mesh has fewer than 2 non-empty wing buckets (already localized to a single wing).
 */
export function partitionMeshByRingWings(
  rawSource: MeshAsset,
  options: PartitionMeshOptions = {},
): WingPartitionedSlice[] | null {
  const readable = readableMesh(rawSource);
  const pos0 = readable.attributes.position as Float32Array | undefined;
  const idx0 = readable.indices;
  if (!pos0 || !idx0 || pos0.length < 9 || idx0.length < 6) return null;

  const srcVertCount = Math.floor(pos0.length / 3);
  const [ox, oy, oz] = options.pos ?? [0, 0, 0];
  const quat = options.quat ?? [0, 0, 0, 1];
  const [sx, sy, sz] = options.scale ?? [1, 1, 1];
  const storeySplitY = options.splitStoreyAboveY;
  const separateInnerHall = options.separateInnerHall ?? true;

  // Collect attribute channel metadata once (preserving exact channel key insertion order for GPU layout digest)
  const attrEntries: Array<{key: string; data: Float32Array; stride: number}> = [];
  for (const [key, val] of Object.entries(readable.attributes)) {
    if (ArrayBuffer.isView(val) && (val as Float32Array).length > 0) {
      const arr = val as Float32Array;
      const stride = Math.round(arr.length / srcVertCount);
      if (stride >= 1 && stride * srcVertCount === arr.length) {
        attrEntries.push({key, data: arr, stride});
      }
    }
  }
  if (!attrEntries.some(a => a.key === 'position' && a.stride === 3)) return null;

  // Map bucket -> per-submesh triangle index lists
  const bucketMap = new Map<string, {wing: RingWingId; submeshTris: number[][]}>();
  const subCount = readable.submeshes.length;

  for (let si = 0; si < subCount; si++) {
    const sm = readable.submeshes[si];
    if (sm.topology !== 'triangle-list') return null;
    const end = sm.indexOffset + sm.indexCount;
    for (let k = sm.indexOffset; k + 2 < end; k += 3) {
      const a = idx0[k], b = idx0[k + 1], c = idx0[k + 2];
      const i0 = a * 3, i1 = b * 3, i2 = c * 3;
      const lx = ((pos0[i0] + pos0[i1] + pos0[i2]) / 3) * sx;
      const ly = ((pos0[i0 + 1] + pos0[i1 + 1] + pos0[i2 + 1]) / 3) * sy;
      const lz = ((pos0[i0 + 2] + pos0[i1 + 2] + pos0[i2 + 2]) / 3) * sz;
      const [rx, ry, rz] = rotateVec3ByQuat(lx, ly, lz, quat);
      const wx = rx + ox;
      const wy = ry + oy;
      const wz = rz + oz;
      const inInnerHall =
        separateInnerHall && Math.abs(wx) <= 14.12 && wz >= -44.12 && wz <= 0.12;
      const wing = classifyRingCorridorWing(wx, wz);
      const bucket = inInnerHall
        ? 'HALL'
        : storeySplitY !== undefined
          ? `${wing}-${wy >= storeySplitY ? '2F' : '1F'}`
          : wing;
      let entry = bucketMap.get(bucket);
      if (!entry) {
        entry = {wing, submeshTris: Array.from({length: subCount}, () => [])};
        bucketMap.set(bucket, entry);
      }
      entry.submeshTris[si].push(a, b, c);
    }
  }

  if (bucketMap.size < 2) return null;

  const remap = new Int32Array(srcVertCount);
  const slices: WingPartitionedSlice[] = [];

  for (const [bucket, {wing, submeshTris}] of bucketMap.entries()) {
    remap.fill(-1);
    const usedOldVerts: number[] = [];
    const outIndices: number[] = [];
    const outSubmeshes: MeshAsset['submeshes'][number][] = [];

    for (let si = 0; si < subCount; si++) {
      const tris = submeshTris[si];
      if (tris.length === 0) continue;
      const outStart = outIndices.length;
      for (let t = 0; t < tris.length; t++) {
        const oldVi = tris[t];
        let newVi = remap[oldVi];
        if (newVi < 0) {
          newVi = usedOldVerts.length;
          remap[oldVi] = newVi;
          usedOldVerts.push(oldVi);
        }
        outIndices.push(newVi);
      }
      outSubmeshes.push({
        ...readable.submeshes[si],
        indexOffset: outStart,
        indexCount: tris.length,
        vertexCount: 0, // patched below once total compacted vertexCount is known
      });
    }

    const outVertCount = usedOldVerts.length;
    if (outVertCount < 3 || outIndices.length < 3 || outSubmeshes.length === 0) continue;
    for (const sm of outSubmeshes) {
      (sm as {vertexCount: number}).vertexCount = outVertCount;
    }

    const outAttrs: Record<string, Float32Array> = {};
    for (const {key, data, stride} of attrEntries) {
      const dst = new Float32Array(outVertCount * stride);
      for (let nv = 0; nv < outVertCount; nv++) {
        const srcBase = usedOldVerts[nv] * stride;
        const dstBase = nv * stride;
        for (let c = 0; c < stride; c++) {
          dst[dstBase + c] = data[srcBase + c];
        }
      }
      outAttrs[key] = dst;
    }

    const localAabb = computeTightAabb(outAttrs.position);
    const packed = packInterleavedVertexAttributes(
      outAttrs as MeshAsset['attributes'],
      outVertCount,
    ).unwrap();
    const idxTyped = outVertCount > 65535 ? new Uint32Array(outIndices) : new Uint16Array(outIndices);

    slices.push({
      bucket,
      wing,
      triangleCount: Math.floor(outIndices.length / 3),
      localAabb,
      mesh: {
        kind: 'mesh',
        attributes: outAttrs as MeshAsset['attributes'],
        vertices: packed.vertices,
        indices: idxTyped,
        aabb: new Float32Array(localAabb),
        submeshes: outSubmeshes,
        materialSlots: readable.materialSlots.map(slot => ({...slot})),
      },
    });
  }

  return slices.length >= 2 ? slices : null;
}

export interface PartitionedEntityResult {
  readonly wingEntities: EntityHandle[];
  readonly createdMeshes: AssetHandle<'mesh'>[];
  readonly buckets: string[];
  readonly restore: () => void;
}

/**
 * Splits a live ECS `MeshRenderer` entity into per-wing visual entities on Layer 0 while
 * hiding the original entity (keeping its `Name`, `Transform`, and `MeshFilter` intact for
 * Rapier static trimesh collision and bounds inspection).
 */
export function partitionEntityIntoRingWings(
  world: World,
  assets: AssetRegistry,
  entity: EntityHandle,
  options: {splitStoreyAboveY?: number} = {},
): PartitionedEntityResult | null {
  if (
    !world.hasComponent(entity, Name) ||
    !world.hasComponent(entity, Transform) ||
    !world.hasComponent(entity, MeshFilter) ||
    !world.hasComponent(entity, MeshRenderer)
  ) {
    return null;
  }

  const name = world.get(entity, Name).unwrap().value;
  const tr = world.get(entity, Transform).unwrap();
  const pos = Array.from(tr.pos) as [number, number, number];
  const quat = Array.from(tr.quat) as [number, number, number, number];
  const scale = Array.from(tr.scale) as [number, number, number];
  const meshHandle = world.get(entity, MeshFilter).unwrap().assetHandle;
  const materials = Array.from(world.get(entity, MeshRenderer).unwrap().materials);

  const mRead = assets.read(meshHandle);
  if (!mRead.ok || mRead.value.kind !== 'mesh') return null;

  const slices = partitionMeshByRingWings(mRead.value, {
    pos,
    quat,
    scale,
    splitStoreyAboveY: options.splitStoreyAboveY,
  });
  if (!slices) return null;

  const prevVis = world.get(entity, Visibility);
  const savedVisState = prevVis.ok ? prevVis.value.state : undefined;
  const layerValue = world.hasComponent(entity, Layer) ? world.get(entity, Layer).unwrap().value : 0;
  const shadowPart = world.get(entity, ShadowParticipation);
  const savedShadow = shadowPart.ok ? {...shadowPart.value} : null;

  const createdMeshes: AssetHandle<'mesh'>[] = [];
  const wingEntities: EntityHandle[] = [];
  const buckets: string[] = [];

  try {
    for (const slice of slices) {
      const wingMesh = assets.create(slice.mesh).unwrap();
      createdMeshes.push(wingMesh);

      const wingEntity = world.spawn(
        {component: Name, data: {value: `${name}/wing-${slice.bucket}`}},
        {component: Transform, data: {pos: [...pos], quat: [...quat], scale: [...scale]}},
        {component: GlobalTransform, data: {}},
        {component: MeshFilter, data: {assetHandle: wingMesh}},
        {component: MeshRenderer, data: {materials: [...materials]}},
        {component: Layer, data: {value: layerValue}},
        {component: Visibility, data: {state: VisibilityStateValue.inherited}},
        ...(savedShadow ? [{component: ShadowParticipation, data: savedShadow}] : []),
      ).unwrap();
      wingEntities.push(wingEntity);
      buckets.push(slice.bucket);
    }

    if (prevVis.ok) {
      world.set(entity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
    } else {
      world.addComponent(entity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
    }

    return {
      wingEntities,
      createdMeshes,
      buckets,
      restore: () => {
        for (const we of wingEntities) {
          if (world.hasComponent(we, Name)) world.despawn(we).unwrap();
        }
        if (world.hasComponent(entity, Name)) {
          if (savedVisState !== undefined) {
            world.set(entity, Visibility, {state: savedVisState}).unwrap();
          } else if (world.hasComponent(entity, Visibility)) {
            world.removeComponent(entity, Visibility).unwrap();
          }
        }
        for (const mh of createdMeshes) {
          assets.release(mh).unwrap();
        }
      },
    };
  } catch (err) {
    for (const we of wingEntities) {
      if (world.hasComponent(we, Name)) world.despawn(we).unwrap();
    }
    for (const mh of createdMeshes) {
      assets.release(mh).unwrap();
    }
    throw err;
  }
}
