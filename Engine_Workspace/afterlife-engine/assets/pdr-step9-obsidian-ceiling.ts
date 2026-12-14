/**
 * Step 9 v2 Continuous Hall, Gallery & Ring Corridor Ceilings (`v37`):
 * Smoked Obsidian Mirror-Glass Vault, Hairline Champagne-Brass Art-Deco Lattice,
 * Continuous 1F/2F Gallery Light Coves, and 45°-Mitered Closed Ring Corridor Coves
 *
 * Editable Blender 5.2.3 master:
 *   `art-source/pdr-step9-obsidian-ceiling/build_obsidian_ceiling.py`
 *   -> `art-source/pdr-step9-obsidian-ceiling/PDR-Step9-Obsidian-Ceiling.blend`
 *   -> `assets/PDR-Step9-Obsidian-Ceiling.glb` (`8,552` tris, `20` primitives, `max |n·t| = 9e-8`)
 *
 * Continuity & Architectural Guarantees:
 *   1. Unifies the previously split Foyer & Atrium mirror pools across the 2F Skybridge (`Z = -17.45..-23.45`)
 *      into ONE unbroken `34.30 m` Smoked-Obsidian Mirror-Glass & Art-Deco Champagne-Brass Vault
 *      (`X ∈ [-6.10, +6.10] m, Z ∈ [-36.65, -2.35] m`), sealing the old `Z = -19.80 m` bisecting groove
 *      across both the central vault and flanking side soffits while 100% preserving all 4 Foyer chandeliers,
 *      all 6 inset ceiling vents, and all 10 Stage-front louvre bars.
 *   2. Replaces the broken 2-piece `Gallery grazer valance` & `Gallery grazer diffuser` on 2F West/East
 *      galleries with continuous `23.59 m` sculpted `S9_2F_GALLERY_CONTINUOUS_COVE` (`Z ∈ [-43.45, -19.86] m`).
 *   3. Neutralizes the chopped 4-dash emissive strip on `WB018_ROOF_LIGHT_BANDS_COOL` under 1F side galleries
 *      and mounts continuous `23.67 m` `S9_1F_GALLERY_CONTINUOUS_SOFFIT` inner/outer light rails + bridge infills.
 *   4. Surgically strips the 8 disconnected/overshooting legacy Ring Corridor ceiling coves and mounts
 *      `S9_RING_CORRIDOR_CONTINUOUS_COVES` (45°-mitered closed outer & inner cove loops + 4 corner medallions).
 */
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {Layer, MeshFilter, MeshRenderer, RectAreaLight, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {GlobalTransform, Name, Transform, worldDespawnScene} from '@forgeax/engine/scene';
import type {AssetHandle, MeshAsset} from '@forgeax/engine/types';
import {readableMesh} from './pdr-mesh-channels';
import {partitionEntityIntoRingWings} from './pdr-ring-wing-partition';

export const STEP9_OBSIDIAN_CEILING_SCENE_GUID = '01a24740-79a8-7200-b744-1613901b67db';
export const STEP9_OBSIDIAN_CEILING_SAMPLER_GUID = '01a24740-79a8-7200-b744-1618816dd86a';

/** Zone C Scheme 3 (`C3`) Ring Corridor high-poly assemblies in `PDR-Step9-Obsidian-Ceiling.glb`. */
export const STEP9_RING_SCHEME3_ASSEMBLIES: readonly string[] = [
  'S9_RING_CONTINUOUS_SOFFIT',
  'S9_RING_CORRIDOR_CONTINUOUS_COVES',
  'S9_RING_OPTICAL_SPINE_AND_INLAYS',
  'S9_RING_SPINE_MIRROR_DECK',
];

/** `Rx(-pi/2)` rotates `RectAreaLight` local `+Z` emission axis strictly to world `+Y` (ceiling-only graze). */
export const RING_CEILING_UPWARD_QUAT: readonly [number, number, number, number] = [
  -Math.SQRT1_2,
  0,
  0,
  Math.SQRT1_2,
];

/** Legacy 4-slab Ring Corridor ceiling soffits with 90°-rotated directional UV blotches, replaced by seamless `S9_RING_CONTINUOUS_SOFFIT`. */
export const RETIRED_RING_SOFFIT_NAMES: ReadonlySet<string> = new Set([
  'PDR/P2R_VIP_F_SOFFIT',
  'PDR/P2R_VIP_W_SATIN_SOFFIT',
  'PDR/P2R_VIP_E_SATIN_SOFFIT',
  'PDR/P2R_VIP_R_SATIN_SOFFIT',
]);

export interface RectCutoutXZ {
  readonly xMin: number;
  readonly xMax: number;
  readonly zMin: number;
  readonly zMax: number;
  readonly yMin?: number;
  readonly yMax?: number;
}

/** Single unbroken `34.30 m` mirror vault cutout spanning Foyer -> 2F Skybridge -> Dancefloor Atrium. */
export const UNIFIED_HALL_MIRROR_CUTOUT: RectCutoutXZ = {
  xMin: -6.10,
  xMax: +6.10,
  zMin: -36.65,
  zMax: -2.35,
  yMin: 7.300,
  yMax: 7.620,
};

/** Legacy aliases retained for unit-test compatibility & sub-zone reference. */
export const FOYER_MIRROR_CUTOUT: RectCutoutXZ = {
  xMin: -6.10,
  xMax: +6.10,
  zMin: -17.45,
  zMax: -2.35,
  yMin: 7.520,
  yMax: 7.620,
};

export const ATRIUM_MIRROR_CUTOUT: RectCutoutXZ = {
  xMin: -6.10,
  xMax: +6.10,
  zMin: -36.65,
  zMax: -23.45,
  yMin: 7.520,
  yMax: 7.620,
};

/** Clips ONLY the dipped (`y ∈ [7.300, 7.530] m`) old R8 `Z = -19.80 m` bisecting groove on flanking soffits, keeping the `7.597 m` plenum cap above. */
export const FLANKING_BRIDGE_GROOVE_CUTOUTS: readonly RectCutoutXZ[] = [
  {xMin: -13.62, xMax: -6.10, zMin: -20.50, zMax: -19.10, yMin: 7.300, yMax: 7.530},
  {xMin: +6.10, xMax: +13.62, zMin: -20.50, zMax: -19.10, yMin: 7.300, yMax: 7.530},
];

export const DEFAULT_STEP9_ROOF_CUTOUTS: readonly RectCutoutXZ[] = [
  UNIFIED_HALL_MIRROR_CUTOUT,
  ...FLANKING_BRIDGE_GROOVE_CUTOUTS,
];

export const STEP9_DOWNSPOUT_REPOSITIONS: Readonly<Record<string, readonly [number, number]>> = {
  CEIL_L_01: [-9.85, -14.65],
  CEIL_L_02: [+10.18, -15.60],
  CEIL_L_03: [-9.85, -1.35],
  CEIL_L_04: [+6.95, -24.50],
  CEIL_L_05: [-6.95, -31.80],
  CEIL_L_06: [+6.95, -34.20],
};

/** High-roof (`Y > 7 m`) Step 9 meshes hidden only during `CAM09_CUTAWAY` top-down inspection. */
const CUTAWAY_ROOF_NAMES = new Set<string>([
  'S9_HALL_COFFER_AND_MIRROR',
  'S9_HALL_BRASS_LATTICE',
  'S9_2F_GALLERY_CONTINUOUS_COVE',
]);

interface RichVertex {
  readonly pos: [number, number, number];
  readonly normal: [number, number, number];
  readonly tangent?: [number, number, number, number];
  readonly uv0?: [number, number];
  readonly uv1?: [number, number];
}

function lerpVertex(a: RichVertex, b: RichVertex, t: number): RichVertex {
  const lp = (u: number, v: number) => u + (v - u) * t;
  const nx = lp(a.normal[0], b.normal[0]);
  const ny = lp(a.normal[1], b.normal[1]);
  const nz = lp(a.normal[2], b.normal[2]);
  const nl = Math.hypot(nx, ny, nz) || 1;
  let tangent: [number, number, number, number] | undefined;
  if (a.tangent && b.tangent) {
    const tx = lp(a.tangent[0], b.tangent[0]);
    const ty = lp(a.tangent[1], b.tangent[1]);
    const tz = lp(a.tangent[2], b.tangent[2]);
    const tl = Math.hypot(tx, ty, tz) || 1;
    tangent = [tx / tl, ty / tl, tz / tl, a.tangent[3]];
  }
  return {
    pos: [lp(a.pos[0], b.pos[0]), lp(a.pos[1], b.pos[1]), lp(a.pos[2], b.pos[2])],
    normal: [nx / nl, ny / nl, nz / nl],
    ...(tangent ? {tangent} : {}),
    ...(a.uv0 && b.uv0 ? {uv0: [lp(a.uv0[0], b.uv0[0]), lp(a.uv0[1], b.uv0[1])]} : {}),
    ...(a.uv1 && b.uv1 ? {uv1: [lp(a.uv1[0], b.uv1[0]), lp(a.uv1[1], b.uv1[1])]} : {}),
  };
}

function clipPolygonHalfPlane(
  poly: readonly RichVertex[],
  evalSigned: (v: RichVertex) => number,
): RichVertex[] {
  if (poly.length < 3) return [];
  const out: RichVertex[] = [];
  for (let i = 0; i < poly.length; i++) {
    const curr = poly[i];
    const prev = poly[(i + poly.length - 1) % poly.length];
    const dc = evalSigned(curr);
    const dp = evalSigned(prev);
    const currIn = dc >= -1e-6;
    const prevIn = dp >= -1e-6;
    if (currIn !== prevIn) {
      const denom = dp - dc;
      const t = Math.abs(denom) > 1e-9 ? Math.max(0, Math.min(1, dp / denom)) : 0.5;
      out.push(lerpVertex(prev, curr, t));
    }
    if (currIn) out.push(curr);
  }
  return out.length >= 3 ? out : [];
}

function clipConvexBoxXZ(
  poly: readonly RichVertex[],
  xMin: number,
  xMax: number,
  zMin: number,
  zMax: number,
): RichVertex[] {
  let p = clipPolygonHalfPlane(poly, v => v.pos[0] - xMin);
  if (!p.length) return [];
  p = clipPolygonHalfPlane(p, v => xMax - v.pos[0]);
  if (!p.length) return [];
  p = clipPolygonHalfPlane(p, v => v.pos[2] - zMin);
  if (!p.length) return [];
  return clipPolygonHalfPlane(p, v => zMax - v.pos[2]);
}

export function subtractRectCutoutFromPolygon(
  poly: readonly RichVertex[],
  cut: RectCutoutXZ,
): RichVertex[][] {
  if (poly.length < 3) return [];
  let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
  for (const v of poly) {
    if (v.pos[0] < minX) minX = v.pos[0];
    if (v.pos[0] > maxX) maxX = v.pos[0];
    if (v.pos[2] < minZ) minZ = v.pos[2];
    if (v.pos[2] > maxZ) maxZ = v.pos[2];
  }
  if (maxX <= cut.xMin + 1e-5 || minX >= cut.xMax - 1e-5 || maxZ <= cut.zMin + 1e-5 || minZ >= cut.zMax - 1e-5) {
    return [Array.from(poly)];
  }
  if (minX >= cut.xMin - 1e-5 && maxX <= cut.xMax + 1e-5 && minZ >= cut.zMin - 1e-5 && maxZ <= cut.zMax + 1e-5) {
    return [];
  }
  const pieces: RichVertex[][] = [];
  const INF = 1e5;
  const west = clipConvexBoxXZ(poly, -INF, cut.xMin, -INF, INF);
  if (west.length >= 3) pieces.push(west);
  const east = clipConvexBoxXZ(poly, cut.xMax, INF, -INF, INF);
  if (east.length >= 3) pieces.push(east);
  const north = clipConvexBoxXZ(poly, cut.xMin, cut.xMax, -INF, cut.zMin);
  if (north.length >= 3) pieces.push(north);
  const south = clipConvexBoxXZ(poly, cut.xMin, cut.xMax, cut.zMax, INF);
  if (south.length >= 3) pieces.push(south);
  return pieces;
}

export function cutMirrorAperturesInRoofMesh(
  source: MeshAsset,
  cutouts: readonly RectCutoutXZ[] = DEFAULT_STEP9_ROOF_CUTOUTS,
): {meshData: Omit<MeshAsset, 'kind'>; originalTris: number; resultingTris: number} {
  const pos = source.attributes.position;
  const nrm = source.attributes.normal;
  const tan = source.attributes.tangent;
  const uv0 = source.attributes.uv;
  const uv1 = source.attributes.uv1;
  const idx = source.indices;
  if (!(pos instanceof Float32Array) || !(nrm instanceof Float32Array) || !idx) {
    throw new Error('Step 9 roof aperture cutter requires readable CPU position/normal/indices');
  }
  const hasTan = tan instanceof Float32Array;
  const hasUv0 = uv0 instanceof Float32Array;
  const hasUv1 = uv1 instanceof Float32Array;

  const outPos: number[] = [];
  const outNrm: number[] = [];
  const outTan: number[] = [];
  const outUv0: number[] = [];
  const outUv1: number[] = [];
  const outIdx: number[] = [];
  const nextSubmeshes: MeshAsset['submeshes'][number][] = [];

  const readVert = (vi: number): RichVertex => ({
    pos: [pos[vi * 3], pos[vi * 3 + 1], pos[vi * 3 + 2]],
    normal: [nrm[vi * 3], nrm[vi * 3 + 1], nrm[vi * 3 + 2]],
    ...(hasTan ? {tangent: [tan[vi * 4], tan[vi * 4 + 1], tan[vi * 4 + 2], tan[vi * 4 + 3]]} : {}),
    ...(hasUv0 ? {uv0: [uv0[vi * 2], uv0[vi * 2 + 1]]} : {}),
    ...(hasUv1 ? {uv1: [uv1[vi * 2], uv1[vi * 2 + 1]]} : {}),
  });

  const emitVert = (v: RichVertex): number => {
    const vi = outPos.length / 3;
    outPos.push(v.pos[0], v.pos[1], v.pos[2]);
    outNrm.push(v.normal[0], v.normal[1], v.normal[2]);
    if (hasTan) {
      const t = v.tangent ?? [1, 0, 0, 1];
      outTan.push(t[0], t[1], t[2], t[3]);
    }
    if (hasUv0) {
      const u = v.uv0 ?? [0, 0];
      outUv0.push(u[0], u[1]);
    }
    if (hasUv1) {
      const u = v.uv1 ?? [0, 0];
      outUv1.push(u[0], u[1]);
    }
    return vi;
  };

  let originalTris = 0;
  for (const sub of source.submeshes) {
    const startIdx = outIdx.length;
    for (let i = sub.indexOffset; i < sub.indexOffset + sub.indexCount; i += 3) {
      originalTris++;
      const va = readVert(idx[i]);
      const vb = readVert(idx[i + 1]);
      const vc = readVert(idx[i + 2]);

      const minY = Math.min(va.pos[1], vb.pos[1], vc.pos[1]);
      const maxY = Math.max(va.pos[1], vb.pos[1], vc.pos[1]);

      let polys: RichVertex[][] = [[va, vb, vc]];
      for (const cut of cutouts) {
        const yLo = cut.yMin ?? 7.520;
        const yHi = cut.yMax ?? 7.620;
        if (minY >= yLo && maxY <= yHi) {
          polys = polys.flatMap(p => subtractRectCutoutFromPolygon(p, cut));
          if (!polys.length) break;
        }
      }

      for (const poly of polys) {
        if (poly.length < 3) continue;
        const v0 = emitVert(poly[0]);
        for (let k = 1; k + 1 < poly.length; k++) {
          const v1 = emitVert(poly[k]);
          const v2 = emitVert(poly[k + 1]);
          outIdx.push(v0, v1, v2);
        }
      }
    }
    const indexCount = outIdx.length - startIdx;
    if (indexCount > 0) {
      nextSubmeshes.push({
        ...sub,
        indexOffset: startIdx,
        indexCount,
        vertexCount: outPos.length / 3,
      });
    }
  }

  const attributes: MeshAsset['attributes'] = {
    ...source.attributes,
    position: new Float32Array(outPos),
    normal: new Float32Array(outNrm),
    ...(hasTan ? {tangent: new Float32Array(outTan)} : {}),
    ...(hasUv0 ? {uv: new Float32Array(outUv0)} : {}),
    ...(hasUv1 ? {uv1: new Float32Array(outUv1)} : {}),
  };

  const bounds = new Float32Array([Infinity, Infinity, Infinity, -Infinity, -Infinity, -Infinity]);
  for (let i = 0; i < outPos.length; i += 3) {
    for (let axis = 0; axis < 3; axis++) {
      const val = outPos[i + axis];
      if (val < bounds[axis]) bounds[axis] = val;
      if (val > bounds[axis + 3]) bounds[axis + 3] = val;
    }
  }
  const vertexCount = outPos.length / 3;
  const packed = packInterleavedVertexAttributes(attributes, vertexCount).unwrap();
  const indices = vertexCount > 65535 ? new Uint32Array(outIdx) : new Uint16Array(outIdx);

  const {kind: _dropKind, ...rest} = source;
  return {
    meshData: {
      ...rest,
      attributes,
      vertices: packed.vertices,
      indices,
      submeshes: nextSubmeshes,
      aabb: bounds,
      cardLayout: undefined,
      distanceField: undefined,
    },
    originalTris,
    resultingTris: outIdx.length / 3,
  };
}

/**
 * Predicate identifying ONLY the 8 disconnected / corner-overshooting legacy Ring Corridor
 * ceiling coves (`gallery_ceiling_optics.py#cove` at `Y ∈ [2.920, 2.986] m`), while strictly
 * preserving all vertical carved-basalt wall light channels (`|X| ≤ 14.52`, `Z ≤ 0.57`, `Z ≥ -44.53`)!
 */
export function isLegacyRingCeilingCoveTriangle(cx: number, cy: number, cz: number): boolean {
  if (cy < 2.920 || cy > 2.986) return false;
  const ax = Math.abs(cx);
  return (
    Math.abs(ax - 14.62) <= 0.085 ||
    Math.abs(ax - 17.27) <= 0.085 ||
    Math.abs(cz - 0.686) <= 0.085 ||
    Math.abs(cz - 3.327) <= 0.085 ||
    Math.abs(cz - (-44.67)) <= 0.085 ||
    Math.abs(cz - (-47.29)) <= 0.085
  );
}

export function rotateByQuat(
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

function stripRingCoveTrianglesFromBatchMesh(
  rawSource: MeshAsset,
  posOffset: readonly [number, number, number],
  rotQuat: readonly [number, number, number, number],
  scaleVec: readonly [number, number, number],
): {mesh: MeshAsset; dropped: number} | null {
  const readable = readableMesh(rawSource);
  const pos0 = readable.attributes.position as Float32Array | undefined;
  const idx0 = readable.indices;
  if (!pos0 || !idx0 || pos0.length < 9) return null;

  const [ox, oy, oz] = posOffset;
  const [sx, sy, sz] = scaleVec;
  const nextIndices: number[] = [];
  const nextSubmeshes: MeshAsset['submeshes'][number][] = [];
  let dropped = 0;

  for (const sm of readable.submeshes) {
    const start = sm.indexOffset;
    const end = start + sm.indexCount;
    const outStart = nextIndices.length;
    for (let k = start; k + 2 < end; k += 3) {
      const i0 = idx0[k] * 3, i1 = idx0[k + 1] * 3, i2 = idx0[k + 2] * 3;
      const lx = ((pos0[i0] + pos0[i1] + pos0[i2]) / 3) * sx;
      const ly = ((pos0[i0 + 1] + pos0[i1 + 1] + pos0[i2 + 1]) / 3) * sy;
      const lz = ((pos0[i0 + 2] + pos0[i1 + 2] + pos0[i2 + 2]) / 3) * sz;
      const [rx, ry, rz] = rotateByQuat(lx, ly, lz, rotQuat);
      if (isLegacyRingCeilingCoveTriangle(rx + ox, ry + oy, rz + oz)) {
        dropped++;
        continue;
      }
      nextIndices.push(idx0[k], idx0[k + 1], idx0[k + 2]);
    }
    let outCount = nextIndices.length - outStart;
    if (outCount === 0 && sm.indexCount >= 3) {
      nextIndices.push(idx0[start], idx0[start], idx0[start]);
      outCount = 3;
    }
    nextSubmeshes.push({
      ...sm,
      indexOffset: outStart,
      indexCount: outCount,
    });
  }

  if (dropped === 0) return null;
  const vertCount = Math.floor(pos0.length / 3);
  const packed = packInterleavedVertexAttributes(readable.attributes, vertCount).unwrap();
  const typedIdx = vertCount > 65535 ? new Uint32Array(nextIndices) : new Uint16Array(nextIndices);
  return {
    mesh: {
      ...readable,
      kind: 'mesh',
      vertices: packed.vertices,
      indices: typedIdx,
      submeshes: nextSubmeshes,
    },
    dropped,
  };
}

const RING_COVE_BATCH_RE =
  /^PDR\/P2R_VIP_BATCH_[WEFR]_(?:FRONT|REAR)_(?:GUN|COPPER|GALLERY AMBER DIFFUSER)$/;

export async function installStep9ObsidianCeiling(
  world: World,
  assets: AssetRegistry,
  options: {
    readonly sceneGuid: string;
    readonly hallCollisionSources?: Map<number, AssetHandle<'mesh'>>;
  },
) {
  const undo: Array<() => void> = [];
  const createdMeshes: Array<AssetHandle<'mesh'>> = [];
  const createdMaterials: Array<AssetHandle<'material'>> = [];
  const lightEntities: EntityHandle[] = [];
  const ceilingEntities: EntityHandle[] = [];
  const cutawayRoofEntities: EntityHandle[] = [];
  let loadedScene: AssetHandle<'scene'> | null = null;
  let sceneRoot: EntityHandle | null = null;
  let roofCutStats: {originalTris: number; resultingTris: number} | null = null;
  const movedPods: string[] = [];
  let continuityFinalized = false;
  let hiddenBroken2FGrazers = 0;
  let hiddenBrokenRingSoffits = 0;
  let mutedChopped1FStrips = 0;
  let strippedRingCoveTris = 0;
  let balancedBridgeReturnLight = false;

  try {
    const rows = Array.from(
      world.query({read: [Name, Transform, MeshFilter]}).unwrap(),
      row => ({
        entity: row.entity,
        name: row.get(Name).value,
        pos: Array.from(row.get(Transform).pos),
        mesh: row.get(MeshFilter).assetHandle,
      }),
    );

    // 1. Cut the unified 34.30 m mirror vault aperture + flanking bisecting groove into `ARCH_ROOF_SLAB`
    const roofRow = rows.find(r => r.name === 'ARCH_ROOF_SLAB');
    if (!roofRow) throw new Error('Step 9 missing ARCH_ROOF_SLAB');
    const rawRoof = assets.read(roofRow.mesh).unwrap();
    if (rawRoof.kind !== 'mesh') throw new Error('Step 9 ARCH_ROOF_SLAB mesh not ready');
    const readableRoof = readableMesh(rawRoof);
    const {meshData, originalTris, resultingTris} = cutMirrorAperturesInRoofMesh(readableRoof);
    roofCutStats = {originalTris, resultingTris};
    const nextRoofMesh = assets.create({kind: 'mesh', ...meshData}).unwrap();
    createdMeshes.push(nextRoofMesh);
    world.set(roofRow.entity, MeshFilter, {assetHandle: nextRoofMesh}).unwrap();
    const prevCol = options.hallCollisionSources?.get(roofRow.entity);
    options.hallCollisionSources?.set(roofRow.entity, nextRoofMesh);
    undo.push(() => {
      world.set(roofRow.entity, MeshFilter, {assetHandle: roofRow.mesh}).unwrap();
      if (options.hallCollisionSources) {
        if (prevCol !== undefined) options.hallCollisionSources.set(roofRow.entity, prevCol);
        else options.hallCollisionSources.delete(roofRow.entity);
      }
    });

    // 2. Align `CEIL_L_01..06` recessed pods onto the flat brushed smoked-titanium perimeter soffits
    for (const row of rows) {
      const targetXZ = STEP9_DOWNSPOUT_REPOSITIONS[row.name];
      if (!targetXZ) continue;
      const savedPos = [...row.pos];
      world.set(row.entity, Transform, {pos: [targetXZ[0], savedPos[1], targetXZ[1]]}).unwrap();
      movedPods.push(row.name);
      undo.push(() => {
        world.set(row.entity, Transform, {pos: savedPos}).unwrap();
      });
    }

    // 3. Instantiate `PDR-Step9-Obsidian-Ceiling.glb` (`5` continuous assemblies) on Layer 0
    loadedScene = (await assets.load(assets.parseGuid(options.sceneGuid), 'scene')).unwrap();
    sceneRoot = assets.instantiate(loadedScene, world).unwrap();
    const ringAssemblySet = new Set<string>(STEP9_RING_SCHEME3_ASSEMBLIES);
    for (const row of Array.from(world.query({read: [Name, MeshRenderer]}).unwrap(), r => ({
      entity: r.entity,
      name: r.get(Name).value,
    }))) {
      if (!row.name.startsWith('S9_')) continue;
      ceilingEntities.push(row.entity);
      if (CUTAWAY_ROOF_NAMES.has(row.name)) {
        cutawayRoofEntities.push(row.entity);
      }
      if (world.hasComponent(row.entity, Layer)) {
        world.set(row.entity, Layer, {value: 0}).unwrap();
      } else {
        world.addComponent(row.entity, {component: Layer, data: {value: 0}}).unwrap();
      }
      if (!world.hasComponent(row.entity, Visibility)) {
        world.addComponent(row.entity, {component: Visibility, data: {state: VisibilityStateValue.inherited}}).unwrap();
      }
      // Partition 4-wing Ring Corridor ceiling assemblies into per-wing entities so each wing's
      // AABB center selects its own `PDR/ring-reflection/{west,east,front,rear}` probe instead
      // of the Main Hall's red-stage `PDR/wet-floor-deep-hall-reflection-fallback` probe!
      if (ringAssemblySet.has(row.name)) {
        const partitioned = partitionEntityIntoRingWings(world, assets, row.entity);
        if (partitioned) {
          ceilingEntities.push(...partitioned.wingEntities);
          undo.push(partitioned.restore);
        }
      }
    }

    // 4. Subtle non-shadow 2700K RectAreaLight grazing across all 3 bays of the unified 34.3 m vault
    //    PLUS evenly segmented strictly upward-facing (`+Y`) LTC ceiling-graze strips along all 4 wings
    //    (matching `pdr-club-lighting.ts` ~5.5 m segmentation so `range` covers the full corridor evenly
    //    without a localized bright-white sphere hotspot at `Z = -22` or `X = 0`!).
    const downQuat: [number, number, number, number] = [Math.sin(Math.PI / 4), 0, 0, Math.cos(Math.PI / 4)];
    const upQuat: [number, number, number, number] = [...RING_CEILING_UPWARD_QUAT];
    const spawnCoveArea = (
      name: string,
      pos: [number, number, number],
      width: number,
      height: number,
      intensity: number,
      color: [number, number, number],
      range: number,
      quat: [number, number, number, number] = downQuat,
    ) => {
      const e = world.spawn(
        {component: Name, data: {value: name}},
        {component: Transform, data: {pos, quat, scale: [1, 1, 1]}},
        {component: GlobalTransform, data: {}},
        {component: RectAreaLight, data: {width, height, intensity, color, range}},
      ).unwrap();
      lightEntities.push(e);
    };

    spawnCoveArea('PDR_S9_FOYER_COVE_WASH', [0.0, 7.48, -9.70], 10.5, 12.6, 3.8, [1.0, 0.72, 0.42], 6.5);
    spawnCoveArea('PDR_S9_BRIDGE_COVE_WASH', [0.0, 7.48, -20.50], 10.5, 7.6, 3.6, [1.0, 0.72, 0.42], 6.5);
    spawnCoveArea('PDR_S9_ATRIUM_COVE_WASH', [0.0, 7.48, -30.30], 10.5, 11.2, 4.2, [1.0, 0.72, 0.42], 7.0);

    const ringGrazeRuns: ReadonlyArray<readonly [string, number, number, number, number]> = [
      ['W', -15.93, -44.20, -15.93, +0.20],
      ['E', +15.93, -44.20, +15.93, +0.20],
      ['F', -15.20, +1.98, +15.20, +1.98],
      ['R', -15.20, -45.99, +15.20, -45.99],
    ];
    for (const [tag, x0, z0, x1, z1] of ringGrazeRuns) {
      const runLen = Math.hypot(x1 - x0, z1 - z0);
      const count = Math.ceil(runLen / 5.6);
      const piece = runLen / count;
      const alongZ = x0 === x1;
      for (let i = 0; i < count; i++) {
        const t = (i + 0.5) / count;
        spawnCoveArea(
          `PDR_S9_RING_CEIL_GRAZE_${tag}_${i + 1}`,
          [x0 + (x1 - x0) * t, 2.84, z0 + (z1 - z0) * t],
          alongZ ? 2.15 : piece,
          alongZ ? piece : 2.15,
          0.36,
          [1.0, 0.82, 0.60],
          piece * 0.5 + 0.95,
          upQuat,
        );
      }
    }
  } catch (error) {
    for (const e of lightEntities) world.despawn(e).unwrap();
    if (sceneRoot !== null) worldDespawnScene(world, sceneRoot).unwrap();
    if (loadedScene !== null) assets.release(loadedScene).unwrap();
    while (undo.length) undo.pop()!();
    for (const m of createdMaterials) assets.release(m).unwrap();
    for (const m of createdMeshes) assets.release(m).unwrap();
    throw error;
  }

  /**
   * Late continuity pass invoked immediately after `installUpperGalleryFitout` (and after
   * `step6Props` + `stageBCyberpunk`) so all earlier fitout checks succeed untouched before:
   *   1. Hiding the broken 2-piece `Gallery grazer valance` & `Gallery grazer diffuser`
   *   2. Muting the chopped 4-dash `M18_BAND_COOL_DIM` strip on `WB018_ROOF_LIGHT_BANDS_COOL`
   *   3. Stripping the 8 disconnected/overshooting legacy Ring Corridor ceiling coves
   *   4. Re-centering `L07_` (`RectAreaLight`) symmetrically above the Skybridge (eliminating the half-lit West streak)
   */
  const finalizeContinuity = () => {
    if (continuityFinalized) return;
    continuityFinalized = true;

    const meshRows = Array.from(
      world.query({read: [Name, Transform, MeshFilter, MeshRenderer]}).unwrap(),
      row => ({
        entity: row.entity,
        name: row.get(Name).value,
        pos: Array.from(row.get(Transform).pos) as [number, number, number],
        quat: Array.from(row.get(Transform).quat) as [number, number, number, number],
        scale: Array.from(row.get(Transform).scale) as [number, number, number],
        mesh: row.get(MeshFilter).assetHandle,
        materials: Array.from(row.get(MeshRenderer).materials),
      }),
    );

    for (const r of meshRows) {
      // 18 mm clear plenum + 1.5 mm liner extend to 3.0045. Retain the original
      // collision handle and top face. Only the visual underside moves, by 6 mm.
      if (r.name === 'PDR/P2R_RING_CEILING' && options.hallCollisionSources) {
        const original = readableMesh(assets.read(r.mesh).unwrap());
        const position = new Float32Array(original.attributes.position as Float32Array);
        let count = 0;
        for (let i=1;i<position.length;i+=3) {
          if (Math.abs(position[i]-3)<1e-5) {position[i]=3.006;count++;}
        }
        if (!count) throw Error('Unexpected ring backing datum');
        const attributes = {...original.attributes,position};
        const packed = packInterleavedVertexAttributes(attributes,position.length/3).unwrap();
        const visual = assets.create({...original,attributes,vertices:packed.vertices}).unwrap();
        createdMeshes.push(visual);
        const sources=options.hallCollisionSources;
        const prior=sources.get(r.entity);
        if (!prior) sources.set(r.entity,r.mesh);
        world.set(r.entity,MeshFilter,{assetHandle:visual}).unwrap();
        undo.push(()=>{
          if (!prior) sources.delete(r.entity);
          if(world.hasComponent(r.entity,MeshFilter)) world.set(r.entity,MeshFilter,{assetHandle:r.mesh}).unwrap();
        });
        continue;
      }
      // 1. Hide broken 2-piece 2F gallery grazer valance & diffuser AND 4 mismatched Ring Corridor soffit slabs
      if (
        r.name === 'Gallery grazer valance' ||
        r.name === 'Gallery grazer diffuser' ||
        RETIRED_RING_SOFFIT_NAMES.has(r.name)
      ) {
        const prevVis = world.get(r.entity, Visibility);
        const savedState = prevVis.ok ? prevVis.value.state : undefined;
        if (prevVis.ok) {
          world.set(r.entity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
        } else {
          world.addComponent(r.entity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
        }
        if (RETIRED_RING_SOFFIT_NAMES.has(r.name)) hiddenBrokenRingSoffits++;
        else hiddenBroken2FGrazers++;
        undo.push(() => {
          if (!world.hasComponent(r.entity, Name)) return;
          if (savedState !== undefined) world.set(r.entity, Visibility, {state: savedState}).unwrap();
          else if (world.hasComponent(r.entity, Visibility)) world.removeComponent(r.entity, Visibility).unwrap();
        });
        continue;
      }

      // 2. Mute chopped 4-dash `M18_BAND_COOL_DIM` slot on `WB018_ROOF_LIGHT_BANDS_COOL` into flush charcoal satin
      if (r.name === 'WB018_ROOF_LIGHT_BANDS_COOL') {
        const mRead = assets.read(r.mesh);
        if (mRead.ok && mRead.value.kind === 'mesh') {
          const slots = mRead.value.materialSlots;
          const nextMats = [...r.materials];
          let changed = false;
          for (const [idx, slot] of slots.entries()) {
            if (slot.slotName !== 'M18_BAND_COOL_DIM') continue;
            const handle = nextMats[idx];
            if (typeof handle !== 'number' || !handle) continue;
            const matRead = assets.read(handle);
            if (!matRead.ok || matRead.value.kind !== 'material') continue;
            const darkClone = assets.copy(handle).unwrap();
            createdMaterials.push(darkClone);
            assets.update(darkClone, {
              values: {
                ...matRead.value.values,
                baseColor: [0.065, 0.056, 0.050, 1],
                metallic: 0.42,
                roughness: 0.46,
                emissive: [0.015, 0.011, 0.008],
                emissiveIntensity: 0.25,
              },
            }).unwrap();
            nextMats[idx] = darkClone;
            changed = true;
            mutedChopped1FStrips++;
          }
          if (changed) {
            const savedMats = r.materials;
            world.set(r.entity, MeshRenderer, {materials: nextMats}).unwrap();
            undo.push(() => {
              if (world.hasComponent(r.entity, MeshRenderer)) {
                world.set(r.entity, MeshRenderer, {materials: savedMats}).unwrap();
              }
            });
          }
        }
        continue;
      }

      // 3. Surgically strip the 8 disconnected/overshooting legacy Ring Corridor ceiling coves
      if (RING_COVE_BATCH_RE.test(r.name)) {
        const mRead = assets.read(r.mesh);
        if (mRead.ok && mRead.value.kind === 'mesh') {
          const stripped = stripRingCoveTrianglesFromBatchMesh(mRead.value, r.pos, r.quat, r.scale);
          if (stripped) {
            const nextMesh = assets.create(stripped.mesh).unwrap();
            createdMeshes.push(nextMesh);
            const prevMesh = r.mesh;
            world.set(r.entity, MeshFilter, {assetHandle: nextMesh}).unwrap();
            strippedRingCoveTris += stripped.dropped;
            undo.push(() => {
              if (world.hasComponent(r.entity, MeshFilter)) {
                world.set(r.entity, MeshFilter, {assetHandle: prevMesh}).unwrap();
              }
            });
          }
        }
      }
    }

    // 4. Symmetrize `L07_` RectAreaLight (was `[-8.15, 7.419, -19.277]` lighting only the West half of the removed bisecting groove!)
    const rectRows = Array.from(
      world.query({read: [Name, Transform, RectAreaLight]}).unwrap(),
      row => ({
        entity: row.entity,
        name: row.get(Name).value,
        pos: Array.from(row.get(Transform).pos),
        rect: {...row.get(RectAreaLight), color: Array.from(row.get(RectAreaLight).color)},
      }),
    );
    const l07 = rectRows.find(r => r.name.startsWith('L07_'));
    if (l07) {
      const savedPos = l07.pos;
      const savedRect = l07.rect;
      world.set(l07.entity, Transform, {pos: [0.0, 7.42, -20.50]}).unwrap();
      world.set(l07.entity, RectAreaLight, {
        ...savedRect,
        width: 14.8,
        height: 0.24,
        intensity: 58,
        range: 11.0,
        color: [1.0, 0.70, 0.38],
      }).unwrap();
      balancedBridgeReturnLight = true;
      undo.push(() => {
        if (!world.hasComponent(l07.entity, Name)) return;
        world.set(l07.entity, Transform, {pos: savedPos}).unwrap();
        world.set(l07.entity, RectAreaLight, savedRect).unwrap();
      });
    }
  };

  return {
    ceilingEntities,
    finalizeContinuity,
    setCutawayHidden(hidden: boolean) {
      const state = hidden ? VisibilityStateValue.hidden : VisibilityStateValue.inherited;
      for (const e of cutawayRoofEntities) {
        if (world.hasComponent(e, Visibility)) world.set(e, Visibility, {state}).unwrap();
      }
    },
    read: () => ({
      scheme: 'R3-v4-Ring-Scheme3-Chevron-Brass-And-Optical-Spine',
      roofCutStats,
      movedPods,
      mountedMeshes: ceilingEntities.length,
      coveAreaLights: lightEntities.length,
      continuityFinalized,
      hiddenBroken2FGrazers,
      hiddenBrokenRingSoffits,
      mutedChopped1FStrips,
      strippedRingCoveTris,
      balancedBridgeReturnLight,
    }),
    dispose() {
      for (const e of lightEntities) world.despawn(e).unwrap();
      if (sceneRoot !== null) worldDespawnScene(world, sceneRoot).unwrap();
      if (loadedScene !== null) assets.release(loadedScene).unwrap();
      while (undo.length) undo.pop()!();
      for (const m of createdMaterials) assets.release(m).unwrap();
      for (const m of createdMeshes) assets.release(m).unwrap();
    },
  };
}
