import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {describe, expect, it} from 'vitest';
import {AssetRegistry} from '@forgeax/engine/assets-runtime';
import {World} from '@forgeax/engine/ecs';
import {createBoxGeometry} from '@forgeax/engine/geometry';
import {Layer, Materials, MeshFilter, MeshRenderer, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import {ok, type AssetHandle} from '@forgeax/engine/types';
import {
  installStep10RingWalls,
  isLegacyDadoChairRailTriangle,
  isLegacyVitrineOrCornerTrimTriangle,
  STEP10_PIETRA_RETURN_MATERIAL_GUID,
  STEP10_RING_WALLS_ASSEMBLIES,
  STEP10_RING_WALLS_SAMPLER_GUIDS,
  STEP10_RING_WALLS_SCENE_GUID,
  STEP10_SMOKED_BRONZE_MATERIAL_GUID,
} from '../pdr-step10-ring-walls';

function parseGlb(glbPath: string) {
  const bytes = readFileSync(glbPath);
  const jsonLen = bytes.readUInt32LE(12);
  const gltf = JSON.parse(bytes.subarray(20, 20 + jsonLen).toString('utf8'));
  const binStart = 28 + jsonLen;

  const readFloatAccessor = (accIdx: number): Float32Array => {
    const acc = gltf.accessors[accIdx];
    const bv = gltf.bufferViews[acc.bufferView];
    const comps = acc.type === 'SCALAR' ? 1 : acc.type === 'VEC2' ? 2 : acc.type === 'VEC3' ? 3 : 4;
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

  const readIndexAccessor = (accIdx: number): Uint32Array => {
    const acc = gltf.accessors[accIdx];
    const bv = gltf.bufferViews[acc.bufferView];
    const off = binStart + (bv.byteOffset ?? 0) + (acc.byteOffset ?? 0);
    const isU32 = acc.componentType === 5125;
    const elemBytes = isU32 ? 4 : 2;
    const stride = bv.byteStride ?? elemBytes;
    const out = new Uint32Array(acc.count);
    for (let i = 0; i < acc.count; i++) {
      out[i] = isU32 ? bytes.readUInt32LE(off + i * stride) : bytes.readUInt16LE(off + i * stride);
    }
    return out;
  };

  return {gltf, readFloatAccessor, readIndexAccessor};
}

describe('Step 10 Ring Corridor Wall Redesign (Scheme B)', () => {
  it('ships all 4 high-poly assemblies & 4 layered PBR materials in PDR-Step10-Ring-Walls.glb with orthonormal tangents', () => {
    const {gltf, readFloatAccessor, readIndexAccessor} = parseGlb(
      resolve(__dirname, '../PDR-Step10-Ring-Walls.glb'),
    );

    const nodeNames = (gltf.nodes ?? []).map((n: {name?: string}) => n.name);
    for (const expected of STEP10_RING_WALLS_ASSEMBLIES) {
      expect(nodeNames).toContain(expected);
    }

    const matNames = (gltf.materials ?? []).map((m: {name?: string}) => m.name);
    expect(matNames).toEqual(
      expect.arrayContaining([
        'S10_Dark_Honed_Pietra_Stone',
        'S10_Dark_Honed_Pietra_Return',
        'S10_Champagne_Brass_Inlay',
        'S10_Patinated_Smoked_Bronze',
      ]),
    );
    expect((gltf.samplers ?? []).map((s: {name?: string}) => s.name)).toEqual([
      'S10_Tile_Sampler',
      'S10_Clamp_Sampler',
    ]);
    expect(STEP10_RING_WALLS_SAMPLER_GUIDS).toHaveLength(2);

    let totalPrims = 0;
    let totalTris = 0;
    for (const mesh of gltf.meshes ?? []) {
      for (const prim of mesh.primitives ?? []) {
        totalPrims++;
        const pos = readFloatAccessor(prim.attributes.POSITION);
        const nrm = readFloatAccessor(prim.attributes.NORMAL);
        const tan = readFloatAccessor(prim.attributes.TANGENT);
        const uv0 = readFloatAccessor(prim.attributes.TEXCOORD_0);
        const idx = readIndexAccessor(prim.indices);
        totalTris += idx.length / 3;

        const vCount = pos.length / 3;
        expect(uv0.length).toBe(vCount * 2);
        for (let v = 0; v < vCount; v++) {
          const nx = nrm[v * 3], ny = nrm[v * 3 + 1], nz = nrm[v * 3 + 2];
          const tx = tan[v * 4], ty = tan[v * 4 + 1], tz = tan[v * 4 + 2], tw = tan[v * 4 + 3];
          expect(Number.isFinite(pos[v * 3]) && Number.isFinite(uv0[v * 2])).toBe(true);
          expect(Math.hypot(nx, ny, nz)).toBeCloseTo(1, 4);
          expect(Math.hypot(tx, ty, tz)).toBeCloseTo(1, 4);
          expect(Math.abs(tw)).toBe(1);
          expect(Math.abs(nx * tx + ny * ty + nz * tz)).toBeLessThan(1e-5);
        }
      }
    }
    expect(totalPrims).toBe(8);
    expect(totalTris).toBe(24960);
  });

  it('surgically identifies all 33 waist-height dado chair-rail boxes (9,900 tris) in D189-Phase2-Ring.glb without touching VIP plaques or readers', () => {
    const {gltf, readFloatAccessor, readIndexAccessor} = parseGlb(
      resolve(__dirname, '../D189-Phase2-Ring.glb'),
    );

    let totalRailTris = 0;
    let batchCount = 0;
    for (const node of gltf.nodes ?? []) {
      const m = /^P2R_VIP_BATCH_([WEFR])_(?:FRONT|REAR)_COPPER$/.exec(String(node.name ?? ''));
      if (!m || node.mesh === undefined) continue;
      batchCount++;
      const wing = m[1] as 'W' | 'E' | 'F' | 'R';
      let hitInNode = 0;
      for (const prim of gltf.meshes[node.mesh].primitives) {
        const pos = readFloatAccessor(prim.attributes.POSITION);
        const idx = readIndexAccessor(prim.indices);
        for (let k = 0; k + 2 < idx.length; k += 3) {
          const a = idx[k] * 3, b = idx[k + 1] * 3, c = idx[k + 2] * 3;
          const cx = (pos[a] + pos[b] + pos[c]) / 3;
          const cy = (pos[a + 1] + pos[b + 1] + pos[c + 1]) / 3;
          const cz = (pos[a + 2] + pos[b + 2] + pos[c + 2]) / 3;
          if (isLegacyDadoChairRailTriangle(wing, cx, cy, cz)) hitInNode++;
        }
      }
      expect(hitInNode % 300).toBe(0);
      totalRailTris += hitInNode;
    }
    expect(batchCount).toBe(8);
    expect(totalRailTris).toBe(9900);

    // Explicitly verify VIP biometric reader (Y ≈ 1.275) & room plaque (Y ≈ 1.690) are never matched
    expect(isLegacyDadoChairRailTriangle('W', -17.530, 1.275, -7.475)).toBe(false);
    expect(isLegacyDadoChairRailTriangle('W', -17.530, 1.690, -7.475)).toBe(false);
    expect(isLegacyDadoChairRailTriangle('E', +17.530, 1.275, -42.793)).toBe(false);
    expect(isLegacyDadoChairRailTriangle('E', +17.530, 1.690, -42.793)).toBe(false);

    // v53: Verify vitrine brown jambs & raised EBONY sills are stripped in submesh 0 while EPDM mullions (submesh 1) & mullion shoes stay intact
    expect(isLegacyVitrineOrCornerTrimTriangle('F', 'COPPER', 0, -6.60, 1.50, 3.44)).toBe(true);
    expect(isLegacyVitrineOrCornerTrimTriangle('F', 'COPPER', 0, -7.77, 0.89, 3.31)).toBe(false); // glass mullion shoe preserved!
    expect(isLegacyVitrineOrCornerTrimTriangle('F', 'COPPER', 1, -6.60, 1.50, 3.44)).toBe(false); // submesh 1 EPDM preserved!
    expect(isLegacyVitrineOrCornerTrimTriangle('W', 'EBONY', 0, -18.10, 0.020, -6.00)).toBe(true);
  });

  it('mounts Scheme B assemblies, hides legacy walls, re-skins returns/piers, strips dado rails, and cleanly rolls back on dispose()', async () => {
    const world = new World();
    const realAssets = new AssetRegistry();
    world.bindAssets(realAssets).unwrap();

    const pietraHandle = realAssets.create(Materials.standard({baseColor: [0.2, 0.2, 0.2, 1], roughness: 0.48})).unwrap();
    const bronzeHandle = realAssets.create(Materials.standard({baseColor: [0.1, 0.08, 0.06, 1], roughness: 0.4, metallic: 0.72})).unwrap();
    const matLegacyWall = realAssets.create(Materials.standard({baseColor: [1, 1, 1, 1], roughness: 0.5})).unwrap();
    const matLegacyReturn = realAssets.create(Materials.standard({baseColor: [1, 1, 1, 1], roughness: 0.5})).unwrap();
    const matLegacyPier = realAssets.create(Materials.standard({baseColor: [1, 1, 1, 1], roughness: 0.5})).unwrap();
    const matLegacyCopper = realAssets.create(Materials.standard({baseColor: [1, 1, 1, 1], roughness: 0.5})).unwrap();
    const matS10 = realAssets.create(Materials.standard({baseColor: [0.7, 0.5, 0.25, 1], roughness: 0.28, metallic: 0.9})).unwrap();

    const boxGeom = createBoxGeometry(0.02, 0.015, 1.2).unwrap();
    const dummyMeshHandle = realAssets.create(boxGeom).unwrap();
    const copperMeshHandle = realAssets.create(createBoxGeometry(0.02, 0.015, 1.2).unwrap()).unwrap();

    const fakeSceneHandle = 999999 as unknown as AssetHandle<'scene'>;
    const guidMap = new Map<string, any>([
      [STEP10_RING_WALLS_SCENE_GUID, fakeSceneHandle],
      [STEP10_PIETRA_RETURN_MATERIAL_GUID, pietraHandle],
      [STEP10_SMOKED_BRONZE_MATERIAL_GUID, bronzeHandle],
    ]);

    const assetsProxy: any = {
      parseGuid: (s: string) => s,
      load: async (guid: string) => ok(guidMap.get(guid)!),
      read: (h: any) => realAssets.read(h),
      create: (val: any) => realAssets.create(val),
      release: (h: any) => {
        if (h === fakeSceneHandle || h === pietraHandle || h === bronzeHandle) return ok(undefined);
        return realAssets.release(h);
      },
      instantiate: () => {
        const rootEntity = world.spawn({component: Name, data: {value: 'S10_ROOT'}}).unwrap();
        for (const name of STEP10_RING_WALLS_ASSEMBLIES) {
          world.spawn(
            {component: Name, data: {value: name}},
            {component: Transform, data: {pos: [0, 0, 0], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
            {component: MeshFilter, data: {assetHandle: dummyMeshHandle}},
            {component: MeshRenderer, data: {materials: [matS10]}},
          ).unwrap();
        }
        return ok(rootEntity);
      },
    };

    const legacyWall = world.spawn(
      {component: Name, data: {value: 'PDR/P2R_VIP_BATCH_W_FRONT_FLUTED GALLERY WALNUT'}},
      {component: Transform, data: {pos: [0, 0, 0], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
      {component: MeshFilter, data: {assetHandle: dummyMeshHandle}},
      {component: MeshRenderer, data: {materials: [matLegacyWall]}},
    ).unwrap();

    const protrudingReturn = world.spawn(
      {component: Name, data: {value: 'PDR/P2R_VIP_W_PLANTER_0_STONE_LEFT_RETURN'}},
      {component: Transform, data: {pos: [0, 0, 0], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
      {component: MeshFilter, data: {assetHandle: dummyMeshHandle}},
      {component: MeshRenderer, data: {materials: []}},
    ).unwrap();

    const portalThreshold = world.spawn(
      {component: Name, data: {value: 'PDR/P2R_PORTAL_W_THRESHOLD'}},
      {component: Transform, data: {pos: [0, 0, 0], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
      {component: MeshFilter, data: {assetHandle: dummyMeshHandle}},
      {component: MeshRenderer, data: {materials: [matLegacyWall]}},
    ).unwrap();

    const stoneWell = world.spawn(
      {component: Name, data: {value: 'PDR/P2R_VIP_W_PLANT_WELLS'}},
      {component: Transform, data: {pos: [0, 0, 0], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
      {component: MeshFilter, data: {assetHandle: dummyMeshHandle}},
      {component: MeshRenderer, data: {materials: []}}, // glTF default-slot case (`materials: []`)!
    ).unwrap();

    const galleryPier = world.spawn(
      {component: Name, data: {value: 'PDR/P2R_VIP_E_GALLERY_2_PIER'}},
      {component: Transform, data: {pos: [0, 0, 0], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
      {component: MeshFilter, data: {assetHandle: dummyMeshHandle}},
      {component: MeshRenderer, data: {materials: [matLegacyPier]}},
    ).unwrap();

    const copperBatch = world.spawn(
      {component: Name, data: {value: 'PDR/P2R_VIP_BATCH_W_FRONT_COPPER'}},
      {component: Transform, data: {pos: [-17.55, 0.980, -15.0], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
      {component: MeshFilter, data: {assetHandle: copperMeshHandle}},
      {component: MeshRenderer, data: {materials: [matLegacyCopper]}},
    ).unwrap();

    const handle = await installStep10RingWalls(world, assetsProxy, {
      sceneGuid: STEP10_RING_WALLS_SCENE_GUID,
      pietraReturnMaterialGuid: STEP10_PIETRA_RETURN_MATERIAL_GUID,
      smokedBronzeMaterialGuid: STEP10_SMOKED_BRONZE_MATERIAL_GUID,
    });

    const report = handle.read();
    expect(report.mountedAssemblies).toHaveLength(4);
    expect(report.hiddenLegacyWalls).toBe(3);
    expect(report.reskinnedStoneReturns).toBe(1);
    expect(report.reskinnedBronzePiers).toBe(1);
    expect(report.strippedDadoRailTris).toBe(12);

    expect(world.get(legacyWall, Visibility).unwrap().state).toBe(VisibilityStateValue.hidden);
    expect(world.get(protrudingReturn, Visibility).unwrap().state).toBe(VisibilityStateValue.hidden);
    expect(world.get(portalThreshold, Visibility).unwrap().state).toBe(VisibilityStateValue.hidden);
    expect(Array.from(world.get(stoneWell, MeshRenderer).unwrap().materials)).toEqual([pietraHandle]);
    expect(Array.from(world.get(galleryPier, MeshRenderer).unwrap().materials)).toEqual([bronzeHandle]);
    expect(world.get(copperBatch, MeshFilter).unwrap().assetHandle).not.toBe(copperMeshHandle);

    // Every mounted assembly is placed on Layer 0
    for (const r of world.query({read: [Name, Layer]}).unwrap()) {
      if (r.get(Name).value.startsWith('S10_RING_')) {
        expect(r.get(Layer).value).toBe(0);
      }
    }

    handle.dispose();
    expect(world.hasComponent(legacyWall, Visibility)).toBe(false);
    expect(world.hasComponent(protrudingReturn, Visibility)).toBe(false);
    expect(world.hasComponent(portalThreshold, Visibility)).toBe(false);
    expect(Array.from(world.get(stoneWell, MeshRenderer).unwrap().materials)).toEqual([]);
    expect(Array.from(world.get(galleryPier, MeshRenderer).unwrap().materials)).toEqual([matLegacyPier]);
    expect(world.get(copperBatch, MeshFilter).unwrap().assetHandle).toBe(copperMeshHandle);
  });
});
