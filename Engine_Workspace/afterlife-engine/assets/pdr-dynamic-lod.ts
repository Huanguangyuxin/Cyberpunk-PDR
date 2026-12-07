/**
 * Native GPU-driven multi-level LOD generator ("远低模、近高模").
 *
 * Builds deterministic spatial-grid vertex-clustered LOD1 & LOD2 meshes at
 * startup for static rigid high-poly meshes (`>= minTriangles`) and attaches
 * them via ForgeaX 0.5.1's native `MeshAsset.lods` + `lodHysteresis`.
 *
 * At runtime, `@forgeax/engine-render`'s GPU-driven compute culling selects
 * LOD0 up close, crossfades through LOD1/LOD2 as projected screen height
 * shrinks, and uses `SHADOW_LOD_COARSEST` automatically for shadow passes.
 */
import type { World } from '@forgeax/engine/ecs';
import type { AssetRegistry } from '@forgeax/engine/assets-runtime';
import type { AssetHandle, MeshAsset } from '@forgeax/engine/types';
import { packInterleavedVertexAttributes } from '@forgeax/engine/geometry';
import { MeshFilter, MeshRenderer } from '@forgeax/engine/render';
import { Name } from '@forgeax/engine/scene';
import { readableMesh } from './pdr-mesh-channels';

export interface DynamicLodConfig {
  readonly minTriangles?: number;
  readonly lod1GridDivisions?: number;
  readonly lod2GridDivisions?: number;
  readonly lod1Coverage?: number;
  readonly lod2Coverage?: number;
  readonly hysteresis?: number;
  readonly minReductionRatio?: number;
  readonly maxMeshes?: number;
}

export interface SimplifiedMeshStats {
  readonly sourceTriangles: number;
  readonly targetTriangles: number;
  readonly ratio: number;
}

export interface DynamicLodSummary {
  readonly enabled: boolean;
  readonly candidateMeshes: number;
  readonly upgradedMeshes: number;
  readonly generatedLodHandles: number;
  readonly lod0Triangles: number;
  readonly lod1Triangles: number;
  readonly lod2Triangles: number;
  readonly elapsedMs: number;
}

const DEFAULT_CONFIG: Required<DynamicLodConfig> = {
  minTriangles: 8_000,
  lod1GridDivisions: 42,
  lod2GridDivisions: 20,
  lod1Coverage: 0.28,
  lod2Coverage: 0.11,
  hysteresis: 0.025,
  minReductionRatio: 0.72,
  maxMeshes: 48,
};

const SKIP_NAME_RE =
  /^(?:PDR\/)?(SF_BRIDGE_|BW_|BC_|S6_|S9_|S10_|HP3\/|BOOTH_|SSB_TABLE_|P2R_VIP_BATCH_|BOTANICAL_SWAY_|ARCH_ROOF_SLAB|DRINK_|Y-layer flowing water|ARCH_DANCE_FLOOR|ARCH_FLOOR_PATCHES|CALIB|P2R_VIP_.*_CAT_|PDR_HERO_|BAR_BOTTLE|FORGEAX_)/i;

function meshTriangleCount(mesh: MeshAsset): number {
  if (mesh.indices) return Math.floor(mesh.indices.length / 3);
  return mesh.submeshes.reduce((sum, sm) => sum + Math.floor(sm.vertexCount / 3), 0);
}

function isEligibleStaticRigidMesh(mesh: MeshAsset): boolean {
  if (!mesh.indices || mesh.indices.length < 9) return false;
  if (mesh.lods && mesh.lods.length > 0) return false;
  if (mesh.morphTargets && mesh.morphTargets.length > 0) return false;
  const attrs = mesh.attributes as Record<string, unknown>;
  if ('joints' in attrs || 'weights' in attrs || 'joints0' in attrs || 'weights0' in attrs) return false;
  if (!mesh.submeshes || mesh.submeshes.length === 0) return false;
  if (mesh.submeshes.some((sm) => sm.topology !== 'triangle-list')) return false;
  return true;
}

function computeAabb(pos: Float32Array): [number, number, number, number, number, number] {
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

/**
 * Deterministic spatial-grid vertex-clustering decimation that preserves:
 * - exact vertex attribute keys (matching LOD0's GPU-driven vertex layout digest)
 * - exact `submeshes.length` and `materialSlot` indices
 * - normalized finite normals and tangents
 * - non-empty submeshes (small submeshes fall back to untouched triangles)
 */
export function buildClusteredLodMesh(
  source: MeshAsset,
  gridDivisions: number,
): { mesh: MeshAsset; stats: SimplifiedMeshStats } | null {
  const readable = readableMesh(source);
  const pos = readable.attributes.position as Float32Array | undefined;
  const indices = readable.indices;
  if (!pos || !indices || pos.length < 9) return null;

  const srcVertCount = pos.length / 3;
  const aabb = readable.aabb && readable.aabb.length === 6 ? readable.aabb : computeAabb(pos);
  const spanX = Math.max(aabb[3] - aabb[0], 1e-4);
  const spanY = Math.max(aabb[4] - aabb[1], 1e-4);
  const spanZ = Math.max(aabb[5] - aabb[2], 1e-4);
  const cellSize = Math.max(spanX, spanY, spanZ) / Math.max(4, gridDivisions);
  const invCell = 1 / cellSize;

  const attrEntries = Object.entries(readable.attributes).filter(
    ([, v]) => ArrayBuffer.isView(v) && (v as Float32Array).length > 0,
  ) as [string, Float32Array][];

  const attrComponents = attrEntries.map(([name, arr]) => ({
    name,
    arr,
    stride: Math.round(arr.length / srcVertCount),
  }));
  if (attrComponents.some((a) => a.stride <= 0 || a.stride * srcVertCount !== a.arr.length)) {
    return null;
  }

  // Build vertex clusters per submesh so material/submesh boundaries never bleed.
  const clusterAccums: Float64Array[] = attrComponents.map(() => new Float64Array(0));
  const newIndicesList: number[] = [];
  const newSubmeshes: MeshAsset['submeshes'][number][] = [];
  const remapPerSubmesh: { oldIndices: number[]; map: Map<number, number> }[] = [];

  // Two-pass allocation: first collect clusters & indices, then pack Float32Arrays.
  const clusterCounts: number[] = [];
  const clusterSums: number[][] = attrComponents.map(() => []);

  let totalClusters = 0;

  const addVertexToCluster = (cellMap: Map<number, number>, vIdx: number): number => {
    const px = pos[vIdx * 3];
    const py = pos[vIdx * 3 + 1];
    const pz = pos[vIdx * 3 + 2];
    const gx = Math.max(0, Math.min(1023, Math.floor((px - aabb[0]) * invCell)));
    const gy = Math.max(0, Math.min(1023, Math.floor((py - aabb[1]) * invCell)));
    const gz = Math.max(0, Math.min(1023, Math.floor((pz - aabb[2]) * invCell)));
    const key = gx + (gy << 10) + gz * 1048576;
    let cid = cellMap.get(key);
    if (cid === undefined) {
      cid = totalClusters++;
      cellMap.set(key, cid);
      clusterCounts.push(0);
      for (let a = 0; a < attrComponents.length; a++) {
        const s = attrComponents[a].stride;
        const sums = clusterSums[a];
        for (let k = 0; k < s; k++) sums.push(0);
      }
    }
    clusterCounts[cid]++;
    for (let a = 0; a < attrComponents.length; a++) {
      const { arr, stride } = attrComponents[a];
      const sums = clusterSums[a];
      const dst = cid * stride;
      const src = vIdx * stride;
      for (let k = 0; k < stride; k++) sums[dst + k] += arr[src + k];
    }
    return cid;
  };

  for (const sm of readable.submeshes) {
    const start = sm.indexOffset;
    const end = start + sm.indexCount;
    const outStart = newIndicesList.length;
    const smTriCount = Math.floor(sm.indexCount / 3);

    if (smTriCount < 96) {
      // Preserve tiny submeshes verbatim so material details & submesh count stay intact.
      const localMap = new Map<number, number>();
      for (let i = start; i + 2 < end; i += 3) {
        const tri = [indices[i], indices[i + 1], indices[i + 2]];
        for (const vIdx of tri) {
          let cid = localMap.get(vIdx);
          if (cid === undefined) {
            cid = totalClusters++;
            localMap.set(vIdx, cid);
            clusterCounts.push(1);
            for (let a = 0; a < attrComponents.length; a++) {
              const { arr, stride } = attrComponents[a];
              const sums = clusterSums[a];
              const src = vIdx * stride;
              for (let k = 0; k < stride; k++) sums.push(arr[src + k]);
            }
          }
          newIndicesList.push(cid);
        }
      }
    } else {
      const cellMap = new Map<number, number>();
      const emittedFaces = new Set<string>();
      const localVertToCluster = new Int32Array(srcVertCount).fill(-1);
      const mapVert = (vIdx: number): number => {
        let cid = localVertToCluster[vIdx];
        if (cid < 0) {
          cid = addVertexToCluster(cellMap, vIdx);
          localVertToCluster[vIdx] = cid;
        }
        return cid;
      };

      for (let i = start; i + 2 < end; i += 3) {
        const a = mapVert(indices[i]);
        const b = mapVert(indices[i + 1]);
        const c = mapVert(indices[i + 2]);
        if (a === b || b === c || c === a) continue;
        // Different source triangles can land on the same three clusters.
        // Rotate the smallest index to the front, preserving the winding.
        let face: string;
        if (a < b && a < c) face = `${a},${b},${c}`;
        else if (b < c) face = `${b},${c},${a}`;
        else face = `${c},${a},${b}`;
        if (emittedFaces.has(face)) continue;
        emittedFaces.add(face);
        newIndicesList.push(a, b, c);
      }

      // Guard: if aggressive clustering collapsed every triangle in a thin submesh, keep first triangle.
      if (newIndicesList.length === outStart && end - start >= 3) {
        for (let k = 0; k < 3; k++) {
          const vIdx = indices[start + k];
          const cid = totalClusters++;
          clusterCounts.push(1);
          for (let a = 0; a < attrComponents.length; a++) {
            const { arr, stride } = attrComponents[a];
            const sums = clusterSums[a];
            const src = vIdx * stride;
            for (let j = 0; j < stride; j++) sums.push(arr[src + j]);
          }
          newIndicesList.push(cid);
        }
      }
    }

    const outCount = newIndicesList.length - outStart;
    newSubmeshes.push({
      indexOffset: outStart,
      indexCount: outCount,
      vertexCount: totalClusters,
      topology: 'triangle-list',
      materialSlot: sm.materialSlot,
    });
    remapPerSubmesh.push({ oldIndices: [], map: new Map() });
  }

  void clusterAccums;
  void remapPerSubmesh;

  if (totalClusters < 3 || newIndicesList.length < 3) return null;

  const outAttributes: Record<string, Float32Array> = {};
  for (let a = 0; a < attrComponents.length; a++) {
    const { name, stride } = attrComponents[a];
    const sums = clusterSums[a];
    const out = new Float32Array(totalClusters * stride);
    for (let cid = 0; cid < totalClusters; cid++) {
      const inv = 1 / Math.max(1, clusterCounts[cid]);
      const base = cid * stride;
      for (let k = 0; k < stride; k++) out[base + k] = sums[base + k] * inv;

      if (name === 'normal' && stride === 3) {
        const nx = out[base], ny = out[base + 1], nz = out[base + 2];
        const len = Math.hypot(nx, ny, nz);
        if (len > 1e-6) {
          out[base] = nx / len;
          out[base + 1] = ny / len;
          out[base + 2] = nz / len;
        } else {
          out[base] = 0;
          out[base + 1] = 1;
          out[base + 2] = 0;
        }
      } else if (name === 'tangent' && stride === 4) {
        const tx = out[base], ty = out[base + 1], tz = out[base + 2];
        const len = Math.hypot(tx, ty, tz);
        if (len > 1e-6) {
          out[base] = tx / len;
          out[base + 1] = ty / len;
          out[base + 2] = tz / len;
        } else {
          out[base] = 1;
          out[base + 1] = 0;
          out[base + 2] = 0;
        }
        out[base + 3] = out[base + 3] >= 0 ? 1 : -1;
      }
    }
    outAttributes[name] = out;
  }

  // Orthogonalize tangent against normal if both exist.
  if (outAttributes.normal && outAttributes.tangent) {
    const nArr = outAttributes.normal;
    const tArr = outAttributes.tangent;
    for (let cid = 0; cid < totalClusters; cid++) {
      const ni = cid * 3;
      const ti = cid * 4;
      const nx = nArr[ni], ny = nArr[ni + 1], nz = nArr[ni + 2];
      const dot = tArr[ti] * nx + tArr[ti + 1] * ny + tArr[ti + 2] * nz;
      let tx = tArr[ti] - dot * nx;
      let ty = tArr[ti + 1] - dot * ny;
      let tz = tArr[ti + 2] - dot * nz;
      let len = Math.hypot(tx, ty, tz);
      if (len <= 1e-6) {
        // Fallback orthogonal basis vector
        if (Math.abs(ny) < 0.9) {
          tx = nz;
          ty = 0;
          tz = -nx;
        } else {
          tx = 1;
          ty = 0;
          tz = 0;
        }
        len = Math.hypot(tx, ty, tz) || 1;
      }
      tArr[ti] = tx / len;
      tArr[ti + 1] = ty / len;
      tArr[ti + 2] = tz / len;
    }
  }

  const packed = packInterleavedVertexAttributes(
    outAttributes as MeshAsset['attributes'],
    totalClusters,
  );
  if (!packed.ok) return null;

  const outIndices =
    totalClusters <= 65535 && indices instanceof Uint16Array
      ? new Uint16Array(newIndicesList)
      : new Uint32Array(newIndicesList);

  const sourceTriangles = Math.floor(indices.length / 3);
  const targetTriangles = Math.floor(outIndices.length / 3);

  const lodMesh: MeshAsset = {
    kind: 'mesh',
    attributes: outAttributes as MeshAsset['attributes'],
    vertices: packed.value.vertices,
    indices: outIndices,
    aabb: new Float32Array(aabb),
    submeshes: newSubmeshes,
    materialSlots: readable.materialSlots.map((slot) => ({ ...slot })),
  };

  return {
    mesh: lodMesh,
    stats: {
      sourceTriangles,
      targetTriangles,
      ratio: targetTriangles / Math.max(1, sourceTriangles),
    },
  };
}

export function installDynamicLod(
  world: World,
  assets: AssetRegistry,
  config: DynamicLodConfig = {},
) {
  const cfg = { ...DEFAULT_CONFIG, ...config };
  const t0 = performance.now();

  const seenHandles = new Map<AssetHandle<'mesh'>, { name: string; tris: number; mesh: MeshAsset }>();
  for (const row of world.query({ read: [Name, MeshFilter, MeshRenderer] }).unwrap()) {
    const name = row.get(Name).value;
    if (SKIP_NAME_RE.test(name)) continue;
    const handle = row.get(MeshFilter).assetHandle;
    if (seenHandles.has(handle)) continue;
    const read = assets.read(handle);
    if (!read.ok || read.value.kind !== 'mesh') continue;
    const mesh = read.value;
    if (!isEligibleStaticRigidMesh(mesh)) continue;
    const tris = meshTriangleCount(mesh);
    if (tris < cfg.minTriangles) continue;
    seenHandles.set(handle, { name, tris, mesh });
  }

  const candidates = [...seenHandles.entries()]
    .sort((a, b) => b[1].tris - a[1].tris)
    .slice(0, cfg.maxMeshes);

  const createdHandles: AssetHandle<'mesh'>[] = [];
  const upgraded: AssetHandle<'mesh'>[] = [];
  let lod0Triangles = 0;
  let lod1Triangles = 0;
  let lod2Triangles = 0;

  for (const [handle, info] of candidates) {
    const lods: { mesh: AssetHandle<'mesh'>; screenCoverage: number }[] = [];
    const built1 = buildClusteredLodMesh(info.mesh, cfg.lod1GridDivisions);
    const built2 = buildClusteredLodMesh(info.mesh, cfg.lod2GridDivisions);

    let h1: AssetHandle<'mesh'> | undefined;
    let h2: AssetHandle<'mesh'> | undefined;

    if (built1 && built1.stats.ratio <= cfg.minReductionRatio) {
      const created = assets.create(built1.mesh);
      if (created.ok) {
        h1 = created.value;
        lods.push({ mesh: h1, screenCoverage: cfg.lod1Coverage });
      }
    }
    if (
      built2 &&
      built2.stats.ratio <= cfg.minReductionRatio &&
      (!built1 || built2.stats.targetTriangles < built1.stats.targetTriangles * 0.85)
    ) {
      const created = assets.create(built2.mesh);
      if (created.ok) {
        h2 = created.value;
        lods.push({ mesh: h2, screenCoverage: cfg.lod2Coverage });
      }
    }

    if (lods.length === 0) continue;

    const updated = assets.update(handle, {
      lods,
      lodHysteresis: cfg.hysteresis,
    });
    if (updated.ok) {
      if (h1 !== undefined) createdHandles.push(h1);
      if (h2 !== undefined) createdHandles.push(h2);
      upgraded.push(handle);
      lod0Triangles += info.tris;
      lod1Triangles += built1 && h1 !== undefined ? built1.stats.targetTriangles : info.tris;
      lod2Triangles +=
        built2 && h2 !== undefined
          ? built2.stats.targetTriangles
          : built1 && h1 !== undefined
            ? built1.stats.targetTriangles
            : info.tris;
    } else {
      if (h1 !== undefined) assets.release(h1);
      if (h2 !== undefined) assets.release(h2);
    }
  }

  const summary: DynamicLodSummary = {
    enabled: upgraded.length > 0,
    candidateMeshes: seenHandles.size,
    upgradedMeshes: upgraded.length,
    generatedLodHandles: createdHandles.length,
    lod0Triangles,
    lod1Triangles,
    lod2Triangles,
    elapsedMs: Math.round(performance.now() - t0),
  };

  return {
    read: () => ({ ...summary }),
    dispose: () => {
      for (const handle of upgraded) {
        assets.update(handle, { lods: undefined, lodHysteresis: undefined });
      }
      for (const handle of createdHandles) {
        assets.release(handle);
      }
      upgraded.length = 0;
      createdHandles.length = 0;
    },
  };
}
