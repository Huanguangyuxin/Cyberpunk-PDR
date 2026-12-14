import {existsSync, readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {describe, expect, it} from 'vitest';
import {
  STEP6_HOLO_DIGIT_GUIDS,
  STEP6_RETIRED_COLLIDER_NAMES,
  STEP6_SOLID_COLLIDER_NAMES,
  STEP6_WORLD_PLACED_NODES,
} from '../pdr-step6-architectural-props';
import {BOTANICAL_WIND_PROFILES, deformBotanicalMeshInPlace} from '../pdr-botanical-motion';
import {constrainHingedEntranceDoors} from '../pdr-physical-navigation';

describe('Step 6 full-club Blender high-poly replacements, v30 sensor doors, suite furniture & botanical sway', () => {
  it('ships all 35 high-poly meshes in PDR-Step6-Architectural-Props.glb with finite UVs, unit normals, and orthogonal tangents', () => {
    const glbPath = resolve(__dirname, '../PDR-Step6-Architectural-Props.glb');
    const bytes = readFileSync(glbPath);
    const jsonLen = bytes.readUInt32LE(12);
    const gltf = JSON.parse(bytes.subarray(20, 20 + jsonLen).toString('utf8'));
    const binStart = 28 + jsonLen;

    const readF32 = (accIdx: number): Float32Array => {
      const acc = gltf.accessors[accIdx];
      const bv = gltf.bufferViews[acc.bufferView];
      const comps = acc.type === 'VEC2' ? 2 : acc.type === 'VEC3' ? 3 : 4;
      const off = binStart + (bv.byteOffset ?? 0) + (acc.byteOffset ?? 0);
      const stride = bv.byteStride ?? comps * 4;
      const out = new Float32Array(acc.count * comps);
      for (let i = 0; i < acc.count; i++) {
        for (let c = 0; c < comps; c++) {
          out[i * comps + c] = bytes.readFloatLE(off + i * stride + c * 4);
        }
      }
      return out;
    };

    expect(gltf.meshes).toHaveLength(35);
    const finishes=STEP6_WORLD_PLACED_NODES.filter(n=>n.startsWith('S6_V61_'));
    expect(finishes).toHaveLength(12);
    for(const name of finishes){
      expect(name).toMatch(/__WING_(EAST|WEST|FRONT|REAR)$/);
      expect(STEP6_SOLID_COLLIDER_NAMES).not.toContain(name);
      expect(gltf.nodes.some((n:{name:string})=>n.name===name)).toBe(true);
    }
    expect(STEP6_HOLO_DIGIT_GUIDS).toHaveLength(10);
    expect(STEP6_WORLD_PLACED_NODES).toHaveLength(22);
    expect(STEP6_SOLID_COLLIDER_NAMES).toHaveLength(7);
    expect(STEP6_RETIRED_COLLIDER_NAMES).toHaveLength(18);

    const meshBounds = new Map<string, [number, number, number, number, number, number]>();
    let totalPrimitives = 0;

    for (const mesh of gltf.meshes) {
      let minX = Infinity, minY = Infinity, minZ = Infinity;
      let maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;
      for (const prim of mesh.primitives) {
        totalPrimitives++;
        expect(prim.attributes.POSITION).toBeDefined();
        expect(prim.attributes.NORMAL).toBeDefined();
        expect(prim.attributes.TANGENT).toBeDefined();
        expect(prim.attributes.TEXCOORD_0).toBeDefined();

        const pos = readF32(prim.attributes.POSITION);
        const nrm = readF32(prim.attributes.NORMAL);
        const tan = readF32(prim.attributes.TANGENT);
        const uv = readF32(prim.attributes.TEXCOORD_0);

        let maxNormalErr = 0;
        let maxTangentErr = 0;
        let maxDot = 0;
        let badSignCount = 0;
        let nonFiniteUvCount = 0;

        for (let i = 0; i < pos.length / 3; i++) {
          const x = pos[i * 3], y = pos[i * 3 + 1], z = pos[i * 3 + 2];
          if (x < minX) minX = x;
          if (y < minY) minY = y;
          if (z < minZ) minZ = z;
          if (x > maxX) maxX = x;
          if (y > maxY) maxY = y;
          if (z > maxZ) maxZ = z;

          const nx = nrm[i * 3], ny = nrm[i * 3 + 1], nz = nrm[i * 3 + 2];
          const tx = tan[i * 4], ty = tan[i * 4 + 1], tz = tan[i * 4 + 2], tw = tan[i * 4 + 3];
          maxNormalErr = Math.max(maxNormalErr, Math.abs(Math.hypot(nx, ny, nz) - 1));
          maxTangentErr = Math.max(maxTangentErr, Math.abs(Math.hypot(tx, ty, tz) - 1));
          maxDot = Math.max(maxDot, Math.abs(nx * tx + ny * ty + nz * tz));
          if (Math.abs(tw) !== 1) badSignCount++;
          if (!Number.isFinite(uv[i * 2]) || !Number.isFinite(uv[i * 2 + 1])) nonFiniteUvCount++;
        }
        expect(maxNormalErr).toBeLessThan(0.001);
        expect(maxTangentErr).toBeLessThan(0.001);
        expect(maxDot).toBeLessThan(0.002);
        expect(badSignCount).toBe(0);
        expect(nonFiniteUvCount).toBe(0);
      }
      meshBounds.set(mesh.name, [minX, minY, minZ, maxX, maxY, maxZ]);
    }

    expect(totalPrimitives).toBeGreaterThanOrEqual(80);

    // Suite door leaf exact metric envelope (`~0.078m incl. recessed pulls x 2.30m tall x 1.226m wide`)
    const door = meshBounds.get('S6_SUITE_DOOR_LEAF_mesh')!;
    expect(door[4] - door[1]).toBeCloseTo(2.30, 2);
    expect(door[5] - door[2]).toBeCloseTo(1.226, 2);
    expect(door[3] - door[0]).toBeLessThan(0.09);

    // Street vestibule spans Z in [3.55, 7.34] and X in [-3.14, +3.14]
    const vest = meshBounds.get('S6_STREET_VESTIBULE_SHELL_mesh')!;
    expect(vest[0]).toBeLessThan(-3.05);
    expect(vest[3]).toBeGreaterThan(3.05);
    expect(vest[2]).toBeCloseTo(3.55, 1);
    expect(vest[5]).toBeGreaterThan(7.25);

    // Backbar & prep island cover X in [10.66, 14.01] and Z in [-13.90, -4.75]
    const bar = meshBounds.get('S6_BAR_BACKBAR_AND_PREP_mesh')!;
    expect(bar[0]).toBeLessThan(10.75);
    expect(bar[3]).toBeGreaterThan(13.95);
    expect(bar[4]).toBeCloseTo(2.459, 1);

    // Perimeter wall corner pilasters & seam closures cover Outer Ring (±17.6, -47.6..+3.6) and Main Hall (0..9.25m)
    const wallClosures = meshBounds.get('S6_PERIMETER_WALL_CLOSURES_mesh')!;
    expect(wallClosures[0]).toBeLessThan(-17.5);
    expect(wallClosures[3]).toBeGreaterThan(17.5);
    expect(wallClosures[2]).toBeLessThan(-47.5);
    expect(wallClosures[5]).toBeGreaterThan(3.5);
    expect(wallClosures[4]).toBeCloseTo(9.25, 1);

    // v30 Suite Portal Architraves + Overhead Automatic Sensors cover W04/W01 (-18.4..-17.4) & E01/E04 (+17.4..+18.4)
    // and E04 North jamb stays >= -42.67m so shifted E04 plaque ([-42.904, -42.682]) has full clearance!
    const suitePortals = meshBounds.get('S6_SUITE_PORTAL_ARCHITRAVES_mesh')!;
    expect(suitePortals[0]).toBeLessThan(-18.35);
    expect(suitePortals[3]).toBeGreaterThan(18.35);
    expect(suitePortals[2]).toBeGreaterThan(-42.69);
    expect(suitePortals[4]).toBeGreaterThan(2.44);

    // v53: Suite Interior Furniture holds high-poly sculpted sofas, L-returns & 8 swivel tub armchairs (>300k tris)
    // and S6_ENTRANCE_THRESHOLD holds zero-curb stone doorway feather transitions across all 1F portals (max Y <= 0.035m)
    const suiteFurn = meshBounds.get('S6_SUITE_INTERIOR_FURNITURE_mesh')!;
    expect(suiteFurn[0]).toBeLessThan(-29.80);
    expect(suiteFurn[3]).toBeGreaterThan(26.90);
    expect(suiteFurn[2]).toBeLessThan(-44.90);
    expect(suiteFurn[4]).toBeCloseTo(3.304, 2);
    const suiteFurnMesh = gltf.meshes.find((m: {name: string}) => m.name === 'S6_SUITE_INTERIOR_FURNITURE_mesh');
    const suiteFurnTris = suiteFurnMesh.primitives.reduce(
      (sum: number, p: {indices: number}) => sum + gltf.accessors[p.indices].count / 3,
      0,
    );
    expect(suiteFurnTris).toBeGreaterThan(300_000);

    const zeroCurbTransitions = meshBounds.get('S6_ENTRANCE_THRESHOLD_mesh')!;
    expect(zeroCurbTransitions[0]).toBeLessThan(-18.2);
    expect(zeroCurbTransitions[3]).toBeGreaterThan(18.2);
    expect(zeroCurbTransitions[4]).toBeLessThanOrEqual(0.035);
  });

  it('pins botanical roots (s=0) while flexing individual fronds out-of-phase with orthogonal tangents', () => {
    const pos0 = new Float32Array([
      0, 0.01, 0, // v0: soil/root (s = 0.0 -> pinned!)
      0.05, 0.90, 0.12, // v1: frond 0 tip (s = 0.95, flutter = +0.34)
      -0.05, 0.88, -0.10, // v2: frond 3 tip (s = 0.95, flutter = -0.30)
    ]);
    const norm0 = new Float32Array([0, 1, 0, 0, 1, 0, 0, 1, 0]);
    const tan0 = new Float32Array([1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1]);
    const uv1 = new Float32Array([0.0, 0.5, 0.95, 0.84, 0.95, 3.20]);
    const outPos = new Float32Array(pos0.length);
    const outNorm = new Float32Array(norm0.length);
    const outTan = new Float32Array(tan0.length);

    const maxD = deformBotanicalMeshInPlace(
      pos0,
      norm0,
      tan0,
      uv1,
      outPos,
      outNorm,
      outTan,
      {...BOTANICAL_WIND_PROFILES.palmFloorSlim, variantSeed: 1},
      2.35,
    );
    expect(maxD).toBeGreaterThan(0.002);
    expect(maxD).toBeLessThan(0.030);
    // Soil/root vertex v0 (`s = 0`) is 100.000% locked!
    expect(Math.hypot(outPos[0] - pos0[0], outPos[1] - pos0[1], outPos[2] - pos0[2])).toBe(0);
    // Frond 0 and Frond 3 move on independent phases (`delta1 !== delta2`)!
    const d1x = outPos[3] - pos0[3], d1z = outPos[5] - pos0[5];
    const d2x = outPos[6] - pos0[6], d2z = outPos[8] - pos0[8];
    expect(Math.hypot(d1x - d2x, d1z - d2z)).toBeGreaterThan(0.001);
    // Normals stay unit length and tangents stay orthogonal!
    for (let v = 0; v < 3; v++) {
      const nl = Math.hypot(outNorm[v * 3], outNorm[v * 3 + 1], outNorm[v * 3 + 2]);
      const tl = Math.hypot(outTan[v * 4], outTan[v * 4 + 1], outTan[v * 4 + 2]);
      const dot = Math.abs(
        outNorm[v * 3] * outTan[v * 4] +
        outNorm[v * 3 + 1] * outTan[v * 4 + 1] +
        outNorm[v * 3 + 2] * outTan[v * 4 + 2],
      );
      expect(nl).toBeCloseTo(1, 5);
      expect(tl).toBeCloseTo(1, 5);
      expect(dot).toBeLessThan(1e-5);
    }
  });

  it('blocks walking through the swung-open 85-deg main entrance glass doors from all sides while keeping center passage clear', () => {
    const openAngle = (85 * Math.PI) / 180;

    // 1. Center doorway (`x = 0, z = -0.35 -> +1.65`) passes completely unimpeded when open
    const centerStep: [number, number, number] = [0, 0, 2.0];
    constrainHingedEntranceDoors([0, 0.9, -0.35], centerStep, openAngle);
    expect(centerStep[2]).toBeCloseTo(2.0, 5);

    // 2. Walking straight at the open West glass leaf (`x = -0.96, z = -0.35 -> +1.65`) stops cleanly ~0.294m before the z = 0.15 hinge (`z ≈ -0.144`)
    const hitWestFront: [number, number, number] = [0, 0, 2.0];
    constrainHingedEntranceDoors([-0.96, 0.9, -0.35], hitWestFront, openAngle);
    expect(-0.35 + hitWestFront[2]).toBeLessThan(-0.10);

    // 3. Standing between the open leaves (`x = -0.35, z = 0.65`) and walking laterally West into the glass pane stops solidly
    const hitWestInside: [number, number, number] = [-1.5, 0, 0];
    constrainHingedEntranceDoors([-0.35, 0.9, 0.65], hitWestInside, openAngle);
    expect(-0.35 + hitWestInside[0]).toBeGreaterThan(-0.72);

    // 4. Standing in outer corridor (`x = +1.60, z = 0.65`) and walking West into the East open glass pane stops solidly
    const hitEastOutside: [number, number, number] = [-1.5, 0, 0];
    constrainHingedEntranceDoors([1.60, 0.9, 0.65], hitEastOutside, openAngle);
    expect(1.60 + hitEastOutside[0]).toBeGreaterThan(1.25);

    // 5. When doors are closed (`0 deg`), walking down center (`x = 0`) is blocked
    const hitClosedCenter: [number, number, number] = [0, 0, 2.0];
    constrainHingedEntranceDoors([0, 0.9, -0.35], hitClosedCenter, 0);
    expect(-0.35 + hitClosedCenter[2]).toBeLessThan(-0.15);
  });

  it('confirms superseded procedural modules and low-poly D189-VIP-Portals.glb are completely deleted', () => {
    const deletedFiles = [
      '../pdr-arrival-trim.ts',
      '../pdr-portal-metal-frame.ts',
      '../pdr-floor-accents.ts',
      '../pdr-legacy-fixture-fit.ts',
      '../pdr-legacy-fixture-fit.json',
      '../pdr-booth-grid.ts',
      '../pdr-cobalt-flow.ts',
      '../pdr-cobalt-collector.ts',
      '../pdr-cobalt-stream-geometry.ts',
      '../D189-VIP-Portals.glb',
      '../D189-VIP-Portals.glb.meta.json',
    ];
    for (const rel of deletedFiles) {
      expect(existsSync(resolve(__dirname, rel)), rel).toBe(false);
    }

    // Also verify zero procedural `createBoxGeometry` calls remain in runtime scene modules
    const cleanedRuntimeFiles = [
      '../pdr-phase2-ring.ts',
      '../pdr-elevation-and-soffit-lights.ts',
      '../pdr-hall-fitout-clearance.ts',
      '../pdr-stairwell-finish.ts',
      '../pdr-roulette-digits.ts',
    ];
    for (const rel of cleanedRuntimeFiles) {
      const src = readFileSync(resolve(__dirname, rel), 'utf8');
      expect(src.includes('createBoxGeometry'), rel).toBe(false);
    }
  });
});
