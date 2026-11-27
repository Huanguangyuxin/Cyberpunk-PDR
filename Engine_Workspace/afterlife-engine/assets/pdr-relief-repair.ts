import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {MeshFilter} from '@forgeax/engine/render';
import {Name} from '@forgeax/engine/scene';
import type {AssetHandle} from '@forgeax/engine/types';
import {readableMesh} from './pdr-mesh-channels';

/**
 * D189 gallery relief repair (Item 1: heron relief alignment & UV uncropping).
 *
 * In the exported 11:18 `D189-Phase2-Ring.glb`, 18 of 28 carved basalt slabs
 * across the 8 `P2R_VIP_BATCH_*_CARVED BASALT` wall batches were generated with
 * off-center sub-crops (`zoom=0.67, base_v=0.30` and `zoom=0.54, base_v=0.025`),
 * slicing through the herons and fish registers while every wall batch already
 * contains at least one intact full-frame (`[0,1] x [0,1]`) 77x87 carved slab
 * sharing the exact same wall plane, outward normal, tangent and 22 mm relief.
 *
 * This runtime pass replaces each cropped slab's displaced vertices, normals,
 * tangents and UVs with a rigid in-plane copy of that wall batch's intact
 * full-frame slab, preserving GLB GUIDs, `RING_MESH_COUNT` and all colliders.
 */

export const RELIEF_SLAB_NX = 76;
export const RELIEF_SLAB_NY = 86;
export const RELIEF_SLAB_VERTS = (RELIEF_SLAB_NX + 1) * (RELIEF_SLAB_NY + 1); // 6699

const FULL_UV_SPAN_MIN = 0.985;

export interface ReliefBatchReport {
  readonly name: string;
  readonly slabsTotal: number;
  readonly slabsRepaired: number;
  readonly referenceSlab: number;
  readonly outwardFacingOk: boolean;
}

function slabUvBounds(uv: Float32Array, slabIndex: number) {
  const start = slabIndex * RELIEF_SLAB_VERTS;
  let uMin = Infinity;
  let uMax = -Infinity;
  let vMin = Infinity;
  let vMax = -Infinity;
  for (let k = 0; k < RELIEF_SLAB_VERTS; k++) {
    const i = (start + k) * 2;
    const u = uv[i];
    const v = uv[i + 1];
    if (u < uMin) uMin = u;
    if (u > uMax) uMax = u;
    if (v < vMin) vMin = v;
    if (v > vMax) vMax = v;
  }
  return {uMin, uMax, vMin, vMax, uSpan: uMax - uMin, vSpan: vMax - vMin};
}

function slabMeanVec3(data: Float32Array, slabIndex: number): [number, number, number] {
  const start = slabIndex * RELIEF_SLAB_VERTS;
  let sx = 0;
  let sy = 0;
  let sz = 0;
  for (let k = 0; k < RELIEF_SLAB_VERTS; k++) {
    const i = (start + k) * 3;
    sx += data[i];
    sy += data[i + 1];
    sz += data[i + 2];
  }
  return [sx / RELIEF_SLAB_VERTS, sy / RELIEF_SLAB_VERTS, sz / RELIEF_SLAB_VERTS];
}

function slabFacingSign(pos: Float32Array, nrm: Float32Array, slabIndex: number): number {
  const base = slabIndex * RELIEF_SLAB_VERTS;
  const i00 = base * 3;
  const i10 = (base + RELIEF_SLAB_NX) * 3;
  const i01 = (base + RELIEF_SLAB_NY * (RELIEF_SLAB_NX + 1)) * 3;
  const dux = pos[i10] - pos[i00];
  const duy = pos[i10 + 1] - pos[i00 + 1];
  const duz = pos[i10 + 2] - pos[i00 + 2];
  const dvx = pos[i01] - pos[i00];
  const dvy = pos[i01 + 1] - pos[i00 + 1];
  const dvz = pos[i01 + 2] - pos[i00 + 2];
  const cx = duy * dvz - duz * dvy;
  const cy = duz * dvx - dux * dvz;
  const cz = dux * dvy - duy * dvx;
  const [nx, ny, nz] = slabMeanVec3(nrm, slabIndex);
  return cx * nx + cy * ny + cz * nz;
}

export function repairReliefBatchAttributes(
  positionIn: Float32Array,
  normalIn: Float32Array,
  uvIn: Float32Array,
  tangentIn?: Float32Array,
): {
  position: Float32Array;
  normal: Float32Array;
  uv: Float32Array;
  tangent?: Float32Array;
  slabsTotal: number;
  slabsRepaired: number;
  referenceSlab: number;
  outwardFacingOk: boolean;
} {
  const vertexCount = positionIn.length / 3;
  if (vertexCount < RELIEF_SLAB_VERTS || vertexCount % RELIEF_SLAB_VERTS !== 0) {
    throw new Error(`Expected relief batch vertex count to be a multiple of ${RELIEF_SLAB_VERTS}, got ${vertexCount}`);
  }
  const slabsTotal = vertexCount / RELIEF_SLAB_VERTS;
  let referenceSlab = -1;
  const croppedSlabs: number[] = [];

  for (let s = 0; s < slabsTotal; s++) {
    const b = slabUvBounds(uvIn, s);
    if (b.uSpan >= FULL_UV_SPAN_MIN && b.vSpan >= FULL_UV_SPAN_MIN) {
      if (referenceSlab < 0) referenceSlab = s;
    } else {
      croppedSlabs.push(s);
    }
  }
  if (referenceSlab < 0) {
    throw new Error('Relief batch has no intact full-frame reference slab');
  }

  const position = new Float32Array(positionIn);
  const normal = new Float32Array(normalIn);
  const uv = new Float32Array(uvIn);
  const tangent = tangentIn ? new Float32Array(tangentIn) : undefined;

  const refMeanN = slabMeanVec3(normalIn, referenceSlab);
  const nLen = Math.hypot(refMeanN[0], refMeanN[1], refMeanN[2]) || 1;
  const avgNx = refMeanN[0] / nLen;
  const avgNy = refMeanN[1] / nLen;
  const avgNz = refMeanN[2] / nLen;
  const refCenter = slabMeanVec3(positionIn, referenceSlab);
  const refStart = referenceSlab * RELIEF_SLAB_VERTS;

  for (const targetSlab of croppedSlabs) {
    const targetCenter = slabMeanVec3(positionIn, targetSlab);
    // Rigid in-plane translation only: strip out any tiny normal-axis delta
    // caused by different mean displacement heights on the cropped sub-window.
    const rx = targetCenter[0] - refCenter[0];
    const ry = targetCenter[1] - refCenter[1];
    const rz = targetCenter[2] - refCenter[2];
    const dn = rx * avgNx + ry * avgNy + rz * avgNz;
    const dx = rx - dn * avgNx;
    const dy = ry - dn * avgNy;
    const dz = rz - dn * avgNz;

    const dstStart = targetSlab * RELIEF_SLAB_VERTS;
    for (let k = 0; k < RELIEF_SLAB_VERTS; k++) {
      const s3 = (refStart + k) * 3;
      const d3 = (dstStart + k) * 3;
      position[d3] = positionIn[s3] + dx;
      position[d3 + 1] = positionIn[s3 + 1] + dy;
      position[d3 + 2] = positionIn[s3 + 2] + dz;

      normal[d3] = normalIn[s3];
      normal[d3 + 1] = normalIn[s3 + 1];
      normal[d3 + 2] = normalIn[s3 + 2];

      const s2 = (refStart + k) * 2;
      const d2 = (dstStart + k) * 2;
      uv[d2] = uvIn[s2];
      uv[d2 + 1] = uvIn[s2 + 1];

      if (tangent && tangentIn) {
        const s4 = (refStart + k) * 4;
        const d4 = (dstStart + k) * 4;
        tangent[d4] = tangentIn[s4];
        tangent[d4 + 1] = tangentIn[s4 + 1];
        tangent[d4 + 2] = tangentIn[s4 + 2];
        tangent[d4 + 3] = tangentIn[s4 + 3];
      }
    }
  }

  let outwardFacingOk = true;
  for (let s = 0; s < slabsTotal; s++) {
    if (!(slabFacingSign(position, normal, s) > 0)) {
      outwardFacingOk = false;
      break;
    }
  }

  return {
    position,
    normal,
    uv,
    tangent,
    slabsTotal,
    slabsRepaired: croppedSlabs.length,
    referenceSlab,
    outwardFacingOk,
  };
}

export function installReliefRepair(world: World, assets: AssetRegistry) {
  const swaps: {entity: EntityHandle; original: AssetHandle<'mesh'>; repaired: AssetHandle<'mesh'>}[] = [];
  const reports: ReliefBatchReport[] = [];

  const dispose = () => {
    while (swaps.length) {
      const swap = swaps.pop()!;
      if (world.hasComponent(swap.entity, MeshFilter)) {
        world.set(swap.entity, MeshFilter, {assetHandle: swap.original}).unwrap();
      }
      assets.release(swap.repaired).unwrap();
    }
  };

  try {
    for (const row of world.query({read: [Name, MeshFilter]}).unwrap()) {
      const name = row.get(Name).value;
      if (!name.startsWith('P2R_VIP_BATCH_') || !name.endsWith('_CARVED BASALT')) continue;
      const original = row.get(MeshFilter).assetHandle;
      const raw = assets.read(original);
      if (!raw.ok || raw.value.kind !== 'mesh') continue;
      const mesh = readableMesh(raw.value);
      const pos = mesh.attributes.position;
      const nrm = mesh.attributes.normal;
      const uv = mesh.attributes.uv;
      if (!(pos instanceof Float32Array && nrm instanceof Float32Array && uv instanceof Float32Array)) {
        throw new Error(`Relief mesh ${name} is missing CPU position/normal/uv channels`);
      }
      const tan = mesh.attributes.tangent instanceof Float32Array ? mesh.attributes.tangent : undefined;
      const repairedData = repairReliefBatchAttributes(pos, nrm, uv, tan);
      reports.push({
        name,
        slabsTotal: repairedData.slabsTotal,
        slabsRepaired: repairedData.slabsRepaired,
        referenceSlab: repairedData.referenceSlab,
        outwardFacingOk: repairedData.outwardFacingOk,
      });
      if (repairedData.slabsRepaired === 0) continue;

      const attributes = {
        ...mesh.attributes,
        position: repairedData.position,
        normal: repairedData.normal,
        uv: repairedData.uv,
        ...(repairedData.tangent ? {tangent: repairedData.tangent} : {}),
      };
      const vertexCount = repairedData.position.length / 3;
      const {vertices} = packInterleavedVertexAttributes(attributes, vertexCount).unwrap();
      const aabb = new Float32Array([Infinity, Infinity, Infinity, -Infinity, -Infinity, -Infinity]);
      for (let i = 0; i < repairedData.position.length; i++) {
        const axis = i % 3;
        const v = repairedData.position[i];
        if (v < aabb[axis]) aabb[axis] = v;
        if (v > aabb[axis + 3]) aabb[axis + 3] = v;
      }
      const repaired = assets.create({...mesh, attributes, vertices, aabb}).unwrap();
      world.set(row.entity, MeshFilter, {assetHandle: repaired}).unwrap();
      swaps.push({entity: row.entity, original, repaired});
    }
  } catch (error) {
    dispose();
    throw error;
  }

  return {
    read: () => ({
      batches: reports.length,
      slabsTotal: reports.reduce((acc, r) => acc + r.slabsTotal, 0),
      slabsRepaired: reports.reduce((acc, r) => acc + r.slabsRepaired, 0),
      allOutwardFacingOk: reports.every(r => r.outwardFacingOk),
      details: reports,
    }),
    dispose,
  };
}
