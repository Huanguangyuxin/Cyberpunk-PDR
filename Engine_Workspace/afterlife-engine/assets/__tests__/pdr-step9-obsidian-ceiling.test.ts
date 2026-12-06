import {describe, expect, it} from 'vitest';
import {packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import type {MeshAsset} from '@forgeax/engine/types';
import {
  ATRIUM_MIRROR_CUTOUT,
  cutMirrorAperturesInRoofMesh,
  DEFAULT_STEP9_ROOF_CUTOUTS,
  FOYER_MIRROR_CUTOUT,
  isLegacyRingCeilingCoveTriangle,
  RETIRED_RING_SOFFIT_NAMES,
  RING_CEILING_UPWARD_QUAT,
  rotateByQuat,
  STEP9_RING_SCHEME3_ASSEMBLIES,
  subtractRectCutoutFromPolygon,
  UNIFIED_HALL_MIRROR_CUTOUT,
} from '../pdr-step9-obsidian-ceiling';

function triangleAreaXZ(pts: readonly {pos: [number, number, number]}[]): number {
  let area = 0;
  for (let i = 1; i + 1 < pts.length; i++) {
    const x1 = pts[i].pos[0] - pts[0].pos[0];
    const z1 = pts[i].pos[2] - pts[0].pos[2];
    const x2 = pts[i + 1].pos[0] - pts[0].pos[0];
    const z2 = pts[i + 1].pos[2] - pts[0].pos[2];
    area += 0.5 * Math.abs(x1 * z2 - z1 * x2);
  }
  return area;
}

describe('Step 9 v2 continuous Hall, Gallery & Ring ceiling geometry', () => {
  it('cuts a single unbroken 34.30 m hall aperture across Foyer, 2F Skybridge, and Atrium with exact area conservation', () => {
    const quad = [
      {pos: [-14.0, 7.534, -40.0] as [number, number, number], normal: [0, -1, 0] as [number, number, number], uv0: [0, 0] as [number, number]},
      {pos: [+14.0, 7.534, -40.0] as [number, number, number], normal: [0, -1, 0] as [number, number, number], uv0: [1, 0] as [number, number]},
      {pos: [+14.0, 7.534, -1.0] as [number, number, number], normal: [0, -1, 0] as [number, number, number], uv0: [1, 1] as [number, number]},
      {pos: [-14.0, 7.534, -1.0] as [number, number, number], normal: [0, -1, 0] as [number, number, number], uv0: [0, 1] as [number, number]},
    ];
    const pieces = subtractRectCutoutFromPolygon(quad, UNIFIED_HALL_MIRROR_CUTOUT);
    const totalFullArea = 28.0 * 39.0;
    const cutoutArea =
      (UNIFIED_HALL_MIRROR_CUTOUT.xMax - UNIFIED_HALL_MIRROR_CUTOUT.xMin) *
      (UNIFIED_HALL_MIRROR_CUTOUT.zMax - UNIFIED_HALL_MIRROR_CUTOUT.zMin);
    const remainingArea = pieces.reduce((acc, p) => acc + triangleAreaXZ(p), 0);
    expect(UNIFIED_HALL_MIRROR_CUTOUT.zMax - UNIFIED_HALL_MIRROR_CUTOUT.zMin).toBeCloseTo(34.30, 4);
    expect(remainingArea).toBeCloseTo(totalFullArea - cutoutArea, 4);

    // Every emitted polygon centroid must sit strictly outside the unbroken 34.30 m mirror vault
    for (const p of pieces) {
      const cx = p.reduce((s, v) => s + v.pos[0], 0) / p.length;
      const cz = p.reduce((s, v) => s + v.pos[2], 0) / p.length;
      const inside =
        cx > UNIFIED_HALL_MIRROR_CUTOUT.xMin + 1e-4 &&
        cx < UNIFIED_HALL_MIRROR_CUTOUT.xMax - 1e-4 &&
        cz > UNIFIED_HALL_MIRROR_CUTOUT.zMin + 1e-4 &&
        cz < UNIFIED_HALL_MIRROR_CUTOUT.zMax - 1e-4;
      expect(inside).toBe(false);
    }

    // Confirm legacy Foyer & Atrium sub-cutouts are both completely covered by UNIFIED_HALL_MIRROR_CUTOUT
    expect(UNIFIED_HALL_MIRROR_CUTOUT.zMin).toBeLessThanOrEqual(ATRIUM_MIRROR_CUTOUT.zMin);
    expect(UNIFIED_HALL_MIRROR_CUTOUT.zMax).toBeGreaterThanOrEqual(FOYER_MIRROR_CUTOUT.zMax);
  });

  it('removes the dipped Z = -19.80 bisecting groove while preserving stage fixtures and flanking plenum caps', () => {
    const position = new Float32Array([
      // Submesh 0a: Full-hall flat sheet at y = 7.534 m
      -10, 7.534, -38,
      +10, 7.534, -38,
      +10, 7.534, -2,
      -10, 7.534, -2,
      // Submesh 0b: Flanking dipped bisecting groove step at y = 7.38 m, x in [-12, -8], z in [-20.1, -19.5]
      -12, 7.38, -20.1,
      -8, 7.38, -20.1,
      -8, 7.38, -19.5,
      // Submesh 0c: Flanking plenum cap above groove at y = 7.597 m, x in [-12, -8], z in [-20.1, -19.5]
      -12, 7.597, -20.1,
      -8, 7.597, -20.1,
      -8, 7.597, -19.5,
      // Submesh 1: Stage fixture louver triangle at y = 7.34 m inside X=[-4,-3], Z=[-39.5,-38.5]
      -4, 7.34, -39.5,
      -3, 7.34, -39.5,
      -3.5, 7.34, -38.5,
    ]);
    const normal = new Float32Array(13 * 3);
    for (let i = 0; i < 13; i++) normal[i * 3 + 1] = -1;
    const uv = new Float32Array(13 * 2);
    const attributes = {position, normal, uv};
    const packed = packInterleavedVertexAttributes(attributes, 13).unwrap();
    const mockMesh: MeshAsset = {
      kind: 'mesh',
      attributes,
      vertices: packed.vertices,
      indices: new Uint16Array([0, 1, 2, 0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]),
      submeshes: [
        {materialSlot: 0, indexOffset: 0, indexCount: 12, vertexCount: 10, topology: 'triangle-list'},
        {materialSlot: 1, indexOffset: 12, indexCount: 3, vertexCount: 3, topology: 'triangle-list'},
      ],
      materialSlots: [{slotName: 'Sapphire smoke titanium panels'}, {slotName: 'Stage honey prismatic glass'}],
      aabb: new Float32Array([-12, 7.34, -39.5, 10, 7.597, -2]),
    };

    const {meshData} = cutMirrorAperturesInRoofMesh(mockMesh, DEFAULT_STEP9_ROOF_CUTOUTS);
    expect(meshData.submeshes[1].indexCount).toBe(3); // Stage fixture untouched

    // Verify no surviving vertex sits at y = 7.38 (the dipped flanking groove triangle was cleanly dropped),
    // while the y = 7.597 flanking plenum cap survived!
    const outPos = meshData.attributes.position as Float32Array;
    let foundDippedGroove = false;
    let foundFlankingPlenumCap = false;
    for (let i = 0; i < outPos.length; i += 3) {
      if (Math.abs(outPos[i + 1] - 7.38) < 1e-3) foundDippedGroove = true;
      if (Math.abs(outPos[i + 1] - 7.597) < 1e-3) foundFlankingPlenumCap = true;
    }
    expect(foundDippedGroove).toBe(false);
    expect(foundFlankingPlenumCap).toBe(true);
  });

  it('targets all 8 legacy Ring Corridor ceiling coves while strictly preserving carved-basalt wall light channels', () => {
    // Legacy ceiling coves (side inner/outer, front inner/outer, rear inner/outer incl. ±17.48 overshoot)
    expect(isLegacyRingCeilingCoveTriangle(-14.62, 2.94, -18.0)).toBe(true);
    expect(isLegacyRingCeilingCoveTriangle(+17.27, 2.95, -18.0)).toBe(true);
    expect(isLegacyRingCeilingCoveTriangle(-8.0, 2.94, +0.686)).toBe(true);
    expect(isLegacyRingCeilingCoveTriangle(+8.0, 2.94, +3.327)).toBe(true);
    expect(isLegacyRingCeilingCoveTriangle(-16.8, 2.94, -44.67)).toBe(true);
    expect(isLegacyRingCeilingCoveTriangle(+12.0, 2.95, -47.29)).toBe(true);

    // Vertical carved-basalt wall light channels (`|X| = 14.47..14.51`, `Z = +0.52`, `Z = -44.49`) MUST stay false!
    expect(isLegacyRingCeilingCoveTriangle(-14.49, 2.935, -10.0)).toBe(false);
    expect(isLegacyRingCeilingCoveTriangle(-8.0, 2.935, +0.52)).toBe(false);
    expect(isLegacyRingCeilingCoveTriangle(+8.0, 2.935, -44.49)).toBe(false);
    expect(isLegacyRingCeilingCoveTriangle(-14.62, 1.50, -18.0)).toBe(false);

    // Retires all 4 directional-blotch Ring Corridor ceiling slabs in favor of Scheme 3 chevron & spine assemblies
    expect([...RETIRED_RING_SOFFIT_NAMES]).toEqual([
      'PDR/P2R_VIP_F_SOFFIT',
      'PDR/P2R_VIP_W_SATIN_SOFFIT',
      'PDR/P2R_VIP_E_SATIN_SOFFIT',
      'PDR/P2R_VIP_R_SATIN_SOFFIT',
    ]);
    expect(STEP9_RING_SCHEME3_ASSEMBLIES).toEqual([
      'S9_RING_CONTINUOUS_SOFFIT',
      'S9_RING_CORRIDOR_CONTINUOUS_COVES',
      'S9_RING_OPTICAL_SPINE_AND_INLAYS',
      'S9_RING_SPINE_MIRROR_DECK',
    ]);

    // Upward Ring ceiling graze orientation maps local +Z strictly to world +Y (0, +1, 0)
    const [gx, gy, gz] = rotateByQuat(0, 0, 1, RING_CEILING_UPWARD_QUAT);
    expect(gx).toBeCloseTo(0, 6);
    expect(gy).toBeCloseTo(1, 6);
    expect(gz).toBeCloseTo(0, 6);
  });
});
