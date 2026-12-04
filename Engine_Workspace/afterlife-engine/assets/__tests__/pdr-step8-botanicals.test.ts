import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {describe, expect, it} from 'vitest';
import {
  BOTANICAL_1F_PLACEMENTS,
  BOTANICAL_WIND_PROFILES,
  deformBotanicalMeshInPlace,
  type BotanicalArchetypeKey,
} from '../pdr-botanical-motion';
import {evaluateClubAcoustics} from '../pdr-club-audio';

describe('Step 8 v31 reference-led high-poly botanicals, zero-clipping cavities & quiet corridor ambience', () => {
  it('ships all 5 botanical donor meshes in PDR-Step8-Botanicals.glb with valid UV0, UV1 (root s=0), unit normals & orthogonal tangents', () => {
    const glbPath = resolve(__dirname, '../PDR-Step8-Botanicals.glb');
    const bytes = readFileSync(glbPath);
    const jsonLen = bytes.readUInt32LE(12);
    const gltf = JSON.parse(bytes.subarray(20, 20 + jsonLen).toString('utf8'));
    const binStart = 28 + jsonLen;

    const readF32 = (accIdx: number): Float32Array => {
      const acc = gltf.accessors[accIdx];
      const bv = gltf.bufferViews[acc.bufferView];
      const compCount =
        acc.type === 'SCALAR' ? 1 : acc.type === 'VEC2' ? 2 : acc.type === 'VEC3' ? 3 : 4;
      const offset = binStart + (bv.byteOffset ?? 0) + (acc.byteOffset ?? 0);
      const slice = bytes.subarray(offset, offset + acc.count * compCount * 4);
      return new Float32Array(slice.buffer, slice.byteOffset, acc.count * compCount);
    };

    expect(gltf.meshes).toHaveLength(5);
    let maxNormalErr = 0;
    let maxTanErr = 0;
    let maxDot = 0;
    let pinnedSoilVerts = 0;
    let flexibleFoliageVerts = 0;

    const meshBounds = new Map<string, [number, number, number, number, number, number]>();

    for (const mesh of gltf.meshes) {
      let minX = Infinity, minY = Infinity, minZ = Infinity;
      let maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;
      for (const prim of mesh.primitives) {
        expect(prim.attributes.TEXCOORD_0).toBeTypeOf('number');
        expect(prim.attributes.TEXCOORD_1).toBeTypeOf('number');
        const pos = readF32(prim.attributes.POSITION);
        const norm = readF32(prim.attributes.NORMAL);
        const tan = readF32(prim.attributes.TANGENT);
        const uv1 = readF32(prim.attributes.TEXCOORD_1);

        for (let v = 0; v < pos.length / 3; v++) {
          const x = pos[v * 3], y = pos[v * 3 + 1], z = pos[v * 3 + 2];
          if (x < minX) minX = x;
          if (y < minY) minY = y;
          if (z < minZ) minZ = z;
          if (x > maxX) maxX = x;
          if (y > maxY) maxY = y;
          if (z > maxZ) maxZ = z;

          const s = uv1[v * 2];
          expect(s).toBeGreaterThanOrEqual(-1e-4);
          expect(s).toBeLessThanOrEqual(1.001);
          if (s <= 0.0005) pinnedSoilVerts++;
          else flexibleFoliageVerts++;

          const nx = norm[v * 3], ny = norm[v * 3 + 1], nz = norm[v * 3 + 2];
          const tx = tan[v * 4], ty = tan[v * 4 + 1], tz = tan[v * 4 + 2];
          maxNormalErr = Math.max(maxNormalErr, Math.abs(Math.hypot(nx, ny, nz) - 1));
          maxTanErr = Math.max(maxTanErr, Math.abs(Math.hypot(tx, ty, tz) - 1));
          maxDot = Math.max(maxDot, Math.abs(nx * tx + ny * ty + nz * tz));
        }
      }
      meshBounds.set(mesh.name, [minX, minY, minZ, maxX, maxY, maxZ]);
    }

    expect(maxNormalErr).toBeLessThan(1e-3);
    expect(maxTanErr).toBeLessThan(1e-3);
    expect(maxDot).toBeLessThan(1e-4);
    expect(pinnedSoilVerts).toBeGreaterThan(500);
    expect(flexibleFoliageVerts).toBeGreaterThan(15000);

    // Verify all 41 1F & Suite placements remain 100% inside their obstacle-free safeWorldBox even at peak wind!
    const meshNameByArch: Record<BotanicalArchetypeKey, string> = {
      palmFloorSlim: 'S8_PALM_FLOOR_SLIM_mesh',
      terrariumTall: 'S8_TERRARIUM_TALL_SPECIMEN_mesh',
      terrariumBench: 'S8_TERRARIUM_BENCH_SPECIMEN_mesh',
      suiteSillSansevieria: 'S8_SUITE_SILL_SANSEVIERIA_mesh',
      palm2fCrown: 'S8_2F_VIP_PALM_CROWN_mesh',
    };

    expect(BOTANICAL_1F_PLACEMENTS).toHaveLength(42);
    for (const p of BOTANICAL_1F_PLACEMENTS) {
      const b = meshBounds.get(meshNameByArch[p.archetype])!;
      const prof = BOTANICAL_WIND_PROFILES[p.archetype];
      const maxWind = Math.max(prof.ampX, prof.ampZ) + prof.ampFlutter * 0.5;
      const cy = Math.cos(p.yawRad), sy = Math.sin(p.yawRad);

      let wMinX = Infinity, wMinY = Infinity, wMinZ = Infinity;
      let wMaxX = -Infinity, wMaxY = -Infinity, wMaxZ = -Infinity;
      for (const lx of [b[0], b[3]]) {
        for (const ly of [b[1], b[4]]) {
          for (const lz of [b[2], b[5]]) {
            const sx = lx * p.scale[0];
            const syVal = ly * p.scale[1];
            const sz = lz * p.scale[2];
            const wx = p.pos[0] + sx * cy + sz * sy;
            const wy = p.pos[1] + syVal;
            const wz = p.pos[2] - sx * sy + sz * cy;
            wMinX = Math.min(wMinX, wx - maxWind);
            wMaxX = Math.max(wMaxX, wx + maxWind);
            wMinY = Math.min(wMinY, wy);
            wMaxY = Math.max(wMaxY, wy + prof.ampY);
            wMinZ = Math.min(wMinZ, wz - maxWind);
            wMaxZ = Math.max(wMaxZ, wz + maxWind);
          }
        }
      }

      const [sMinX, sMaxX, sMinY, sMaxY, sMinZ, sMaxZ] = p.safeWorldBox;
      expect(wMinX, `${p.id} minX`).toBeGreaterThanOrEqual(sMinX);
      expect(wMaxX, `${p.id} maxX`).toBeLessThanOrEqual(sMaxX);
      expect(wMinY, `${p.id} minY`).toBeGreaterThanOrEqual(sMinY);
      expect(wMaxY, `${p.id} maxY`).toBeLessThanOrEqual(sMaxY);
      expect(wMinZ, `${p.id} minZ`).toBeGreaterThanOrEqual(sMinZ);
      expect(wMaxZ, `${p.id} maxZ`).toBeLessThanOrEqual(sMaxZ);
    }
  });

  it('eliminates hologram_game_420352 beeps from club_cyber_ambience_loop and keeps outer-corridor ambience whisper-quiet', () => {
    const provenance = JSON.parse(
      readFileSync(resolve(__dirname, '../../art-source/pdr-step7-club-audio/CC0_PROVENANCE.json'), 'utf8'),
    );
    const ambEntry = provenance.clips.find((c: {file: string}) => c.file === 'assets/audio/club_cyber_ambience_loop.flac');
    expect(ambEntry).toBeDefined();
    expect(ambEntry.sourceUrl).not.toContain('420352');

    const corridorZone = evaluateClubAcoustics(16.0, 1.65, -38.5, false);
    expect(corridorZone.zone).toBe('outer-corridor');
    expect(corridorZone.ambienceGain).toBeLessThanOrEqual(0.10);
  });
});
