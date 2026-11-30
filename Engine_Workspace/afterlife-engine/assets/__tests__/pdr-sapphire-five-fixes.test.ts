import {AssetRegistry} from '@forgeax/engine/assets-runtime';
import {createBoxGeometry} from '@forgeax/engine/geometry';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {describe, expect, it} from 'vitest';
import {World} from '@forgeax/engine/ecs';
import {Materials, MeshFilter, MeshRenderer, SpotLight, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import {ok} from '@forgeax/engine/types';
import {VIP_BALL_CONTAINMENT, vipProjectorDirection} from '../pdr-mirror-balls';
import {
  EXTRA_FINISH_SAMPLERS,
  MOIRE_GUID_TARGETS,
  installMoireMitigation,
} from '../pdr-moire-mitigation';
import {
  PORTAL_SPECS,
  buildPortalFrameGeometry,
  installPortalMetalFrames,
} from '../pdr-portal-metal-frame';
import {
  RELIEF_SLAB_VERTS,
  repairReliefBatchAttributes,
} from '../pdr-relief-repair';
import {
  STAIR_CONTRACT,
  buildStairwellGeometry,
  buildStairwellLights,
  installStairwellFinish,
} from '../pdr-stairwell-finish';

function createMockAssets() {
  let nextHandle = 1;
  const store = new Map<number, any>();
  const guidToHandle = new Map<string, number>();

  const registerGuid = (guid: string, asset: any) => {
    const h = nextHandle++;
    store.set(h, asset);
    guidToHandle.set(guid, h);
    return h;
  };

  const assets: any = {
    parseGuid: (s: string) => s,
    load: async (guid: string) => {
      const h = guidToHandle.get(guid);
      return h !== undefined ? ok(h) : {ok: false, error: new Error('not found: ' + guid)};
    },
    read: (h: number) => {
      const v = store.get(h);
      return v !== undefined ? ok(v) : {ok: false, error: new Error('missing handle ' + h)};
    },
    create: (asset: any) => {
      const h = nextHandle++;
      store.set(h, asset);
      return ok(h);
    },
    copy: (h: number) => {
      const next = nextHandle++;
      const orig = store.get(h);
      store.set(next, {...orig, values: orig?.values ? {...orig.values} : undefined});
      return ok(next);
    },
    update: (h: number, patch: any) => {
      const cur = store.get(h);
      store.set(h, {...cur, ...patch});
      return ok(undefined);
    },
    release: (h: number) => {
      // Keep GUID-registered donor assets alive in store, delete created assets
      if (!Array.from(guidToHandle.values()).includes(h)) store.delete(h);
      return ok(undefined);
    },
  };

  return {assets, store, registerGuid};
}

describe('Sapphire 11:18 five-item targeted fixes', () => {
  it('Item 4: keeps VIP mirror-ball outer cone strictly inside partition walls across all 360 phases', () => {
    const {floorY, partitionWallAbsX, outerWallAbsX, outerConeDeg, range} = VIP_BALL_CONTAINMENT;
    const dropY = (6.90 - 0.302) - floorY; // 3.398 m
    const coneRad = (outerConeDeg * Math.PI) / 180;

    for (const [side, centerX] of [[1, 12.02], [-1, -12.02]] as const) {
      for (const centerZ of [-30.71, -40.96]) {
        const zLo = centerZ === -30.71 ? -33.46 : -44.00;
        const zHi = centerZ === -30.71 ? -23.14 : -33.34;
        for (let deg = 0; deg < 360; deg += 5) {
          const angle = (deg * Math.PI) / 180;
          const [dx, dy, dz] = vipProjectorDirection(side, angle);
          expect(dy).toBeLessThan(-0.9);
          // Construct exact orthonormal basis around cone axis to sample outer cone rim
          const ref: [number, number, number] = [0, 0, 1];
          const ux = dy * ref[2] - dz * ref[1];
          const uy = dz * ref[0] - dx * ref[2];
          const uz = dx * ref[1] - dy * ref[0];
          const uLen = Math.hypot(ux, uy, uz);
          const bx = ux / uLen, by = uy / uLen, bz = uz / uLen;
          const vx = dy * bz - dz * by;
          const vy = dz * bx - dx * bz;
          const vz = dx * by - dy * bx;

          for (let phi = 0; phi < 360; phi += 15) {
            const p = (phi * Math.PI) / 180;
            const rx = dx * Math.cos(coneRad) + (bx * Math.cos(p) + vx * Math.sin(p)) * Math.sin(coneRad);
            const ry = dy * Math.cos(coneRad) + (by * Math.cos(p) + vy * Math.sin(p)) * Math.sin(coneRad);
            const rz = dz * Math.cos(coneRad) + (bz * Math.cos(p) + vz * Math.sin(p)) * Math.sin(coneRad);
            expect(ry).toBeLessThan(0);
            const t = -dropY / ry;
            const hitX = centerX + rx * t;
            const hitZ = centerZ + rz * t;
            // Must never cross the 2F glass partition wall into the corridor walkway (|x| <= 10.41)
            expect(Math.abs(hitX)).toBeGreaterThan(partitionWallAbsX + 0.15);
            // Must never pierce the outer shell wall (|x| >= 14.00)
            expect(Math.abs(hitX)).toBeLessThan(outerWallAbsX - 0.10);
            // Must stay within each VIP booth's north/south Z envelope
            expect(hitZ).toBeGreaterThan(zLo + 0.15);
            expect(hitZ).toBeLessThan(zHi - 0.15);
          }
        }
      }
    }
    // Range reaches the floor cleanly (dropY = 3.398 m) without piercing deep into 1F booths
    expect(range).toBeGreaterThan(3.9);
    expect(range).toBeLessThan(4.4);
  });

  it('Item 1: ships all 28 uncropped relief slabs in the baked D189-Phase2-Ring.glb with full [0,1] UVs and outward normals', () => {
    const glbPath = resolve(__dirname, '../D189-Phase2-Ring.glb');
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

    let batches = 0;
    let totalSlabs = 0;
    let totalRepaired = 0;
    expect(gltf.nodes.some((node: {name?: string}) => node.name?.startsWith('P2R_VIP_R_SERVICE_0_'))).toBe(false);
    for (const node of gltf.nodes) {
      if (node.mesh === undefined || !String(node.name ?? '').includes('CARVED BASALT')) continue;
      const prim = gltf.meshes[node.mesh].primitives[0];
      const pos = readF32(prim.attributes.POSITION);
      const nrm = readF32(prim.attributes.NORMAL);
      const uv = readF32(prim.attributes.TEXCOORD_0);
      const tan = prim.attributes.TANGENT !== undefined ? readF32(prim.attributes.TANGENT) : undefined;

      const fixed = repairReliefBatchAttributes(pos, nrm, uv, tan);
      batches++;
      totalSlabs += fixed.slabsTotal;
      totalRepaired += fixed.slabsRepaired;
      expect(fixed.outwardFacingOk).toBe(true);

      // Verify every single slab now covers full [0,1] x [0,1] UV and finite unit normals
      for (let s = 0; s < fixed.slabsTotal; s++) {
        const base = s * RELIEF_SLAB_VERTS;
        let uMin = Infinity, uMax = -Infinity, vMin = Infinity, vMax = -Infinity;
        let bottom = Infinity, top = -Infinity, left = Infinity, right = -Infinity;
        const alongAxis = /^P2R_VIP_BATCH_[EW]_/.test(node.name) ? 2 : 0;
        for (let k = 0; k < RELIEF_SLAB_VERTS; k++) {
          const height = pos[(base + k) * 3 + 1];
          const along = pos[(base + k) * 3 + alongAxis];
          bottom = Math.min(bottom, height);
          top = Math.max(top, height);
          left = Math.min(left, along);
          right = Math.max(right, along);
          const u = fixed.uv[(base + k) * 2];
          const v = fixed.uv[(base + k) * 2 + 1];
          if (u < uMin) uMin = u;
          if (u > uMax) uMax = u;
          if (v < vMin) vMin = v;
          if (v > vMax) vMax = v;
          const nx = fixed.normal[(base + k) * 3];
          const ny = fixed.normal[(base + k) * 3 + 1];
          const nz = fixed.normal[(base + k) * 3 + 2];
          const len = Math.hypot(nx, ny, nz);
          expect(Number.isFinite(len)).toBe(true);
          expect(len).toBeGreaterThan(0.99);
          expect(len).toBeLessThan(1.01);
        }
        expect(bottom).toBeCloseTo(.032, 4);
        expect(top).toBeCloseTo(2.982, 4);
        expect((right-left)/(top-bottom)).toBeCloseTo(2.16/2.45, 5);
        if (alongAxis === 2) expect(right <= -16.6 || left >= -13.8).toBe(true);
        if (node.name.startsWith('P2R_VIP_BATCH_F_')) expect(right <= -2.6 || left >= 2.6).toBe(true);
        expect(uMin).toBeLessThan(0.005);
        expect(uMax).toBeGreaterThan(0.995);
        expect(vMin).toBeLessThan(0.005);
        expect(vMax).toBeGreaterThan(0.995);
      }
    }

    expect(batches).toBe(8);
    expect(totalSlabs).toBe(28);
    expect(totalRepaired).toBe(0);
  });

  it('Item 2: hides legacy flat portal boxes and mounts folded blackened-steel casings with valid normals and clearance', () => {
    const geo = buildPortalFrameGeometry();
    for (const [finish, batch] of Object.entries(geo)) {
      expect(batch.indices.length, finish).toBeGreaterThan(0);
      expect(batch.position.length / 3).toBe(batch.normal.length / 3);
      for (let i = 0; i < batch.normal.length; i += 3) {
        const len = Math.hypot(batch.normal[i], batch.normal[i + 1], batch.normal[i + 2]);
        expect(len).toBeCloseTo(1, 4);
      }
    }
    expect(PORTAL_SPECS).toHaveLength(2);

    const world = new World();
    const assets = new AssetRegistry();
    world.bindAssets(assets).unwrap();
    const mesh = assets.create(createBoxGeometry(.1,.1,.1).unwrap()).unwrap();

    const legacy = world.spawn(
      {component: Name, data: {value: 'PDR/P2R_PORTAL_W_JAMB_0_BRONZE'}},
      {component: MeshFilter, data: {assetHandle: mesh}},
    ).unwrap();
    const threshold = world.spawn(
      {component: Name, data: {value: 'P2R_PORTAL_W_THRESHOLD'}},
      {component: MeshFilter, data: {assetHandle: mesh}},
    ).unwrap();

    const handle = installPortalMetalFrames(world, assets);
    expect(handle.read().hiddenLegacyParts).toBe(1);
    expect(handle.read().mountedGroups).toBe(4);
    expect(world.get(legacy, Visibility).unwrap().state).toBe(VisibilityStateValue.hidden);
    expect(world.hasComponent(threshold, Visibility)).toBe(false);

    handle.dispose();
    expect(world.hasComponent(legacy, Visibility)).toBe(false);
  });

  it('Item 3: replaces bare ceiling strip, adds stairwell trim, and bounds all 12 warm lights inside stair pockets', () => {
    const geo = buildStairwellGeometry();
    for (const [finish, batch] of Object.entries(geo)) {
      expect(batch.indices.length, finish).toBeGreaterThan(0);
      for (let i = 0; i < batch.normal.length; i += 3) {
        const len = Math.hypot(batch.normal[i], batch.normal[i + 1], batch.normal[i + 2]);
        expect(len).toBeCloseTo(1, 4);
      }
    }

    const lights = buildStairwellLights();
    expect(lights).toHaveLength(12);
    for (const l of lights) {
      // Every stairwell light sits outside the main hall (|x| > 16 m) with strictly bounded range
      expect(Math.abs(l.pos[0])).toBeGreaterThan(16.0);
      expect(l.range).toBeLessThanOrEqual(4.4);
      // Verify no light's range can reach the main hall 2F gallery walkway (|x| <= 10.41)
      expect(Math.abs(l.pos[0]) - l.range).toBeGreaterThan(12.5);
    }

    // Both cheeks of each flight remain clear at the former projecting grip ends.
    const {stepZ0, riserHeight, nSteps, treadDepth, deckY, pocketCeilingY} = STAIR_CONTRACT;
    expect(nSteps).toBe(24);
    expect(nSteps * riserHeight).toBeCloseTo(4.05);
    expect(stepZ0 - nSteps * treadDepth).toBeCloseTo(-19.78);
    expect(pocketCeilingY - .085 - deckY).toBeCloseTo(2.265);
    expect(Object.keys(geo)).toHaveLength(4);
    for (const finish of [geo.brushedBronze, geo.blackenedSteel]) {
      for (let i = 0; i < finish.position.length; i += 3) {
        const [, y, z] = finish.position.slice(i, i + 3);
        expect(Math.abs(z - (stepZ0 + .20)) < .001 && Math.abs(y - (.92 + riserHeight / 2)) < .05).toBe(false);
      }
    }

    const world = new World();
    const assets = new AssetRegistry();
    world.bindAssets(assets).unwrap();
    const mesh = assets.create(createBoxGeometry(.1,.1,.1).unwrap()).unwrap();

    const matA = assets.create(Materials.standard({baseColor:[1,1,1,1],roughness:.4})).unwrap();
    const matB = assets.create(Materials.standard({baseColor:[1,1,1,1],roughness:.7})).unwrap();
    const strip = world.spawn(
      {component: Name, data: {value: 'P2R_STAIR_W_LIGHT_DIFFUSERS'}},
      {component: MeshFilter, data: {assetHandle: mesh}},
      {component: MeshRenderer, data: {materials: [matA]}},
    ).unwrap();
    const nosing = world.spawn(
      {component: Name, data: {value: 'PDR/P2R_STAIR_W_NOSING_LENSES'}},
      {component: MeshFilter, data: {assetHandle: mesh}},
      {component: MeshRenderer, data: {materials: [matB]}},
    ).unwrap();

    const handle = installStairwellFinish(world, assets);
    expect(handle.read().hiddenRawCeilingStrips).toBe(1);
    expect(handle.read().upgradedNosingLenses).toBe(1);
    expect(handle.read().localWarmLights).toBe(12);
    expect(world.get(strip, Visibility).unwrap().state).toBe(VisibilityStateValue.hidden);
    expect(world.get(nosing, MeshRenderer).unwrap().materials[0]).not.toBe(matB);
    expect(Array.from(world.query({read: [SpotLight]}).unwrap())).toHaveLength(12);

    handle.dispose();
    expect(world.hasComponent(strip, Visibility)).toBe(false);
    expect(world.get(nosing, MeshRenderer).unwrap().materials[0]).toBe(matB);
    expect(Array.from(world.query({read: [SpotLight]}).unwrap())).toHaveLength(0);
  });

  it('Item 5: upgrades all 11 missing GLB samplers to 16x trilinear and stabilizes striped material normalScale/roughness with full rollback', async () => {
    const world = new World();
    const {assets, store, registerGuid} = createMockAssets();

    const samplerHandles = EXTRA_FINISH_SAMPLERS.map(guid =>
      registerGuid(guid, {kind: 'sampler', minFilter: 'linear', magFilter: 'linear', mipmapFilter: 'linear', maxAnisotropy: 1}),
    );
    const matHandles = MOIRE_GUID_TARGETS.map(target =>
      registerGuid(target.guid, {
        kind: 'material',
        values: target.maxNormalScale !== undefined
          ? {normalTexture: {texture: 't'}, normalScale: [1, 1], metallicRoughnessTexture: {texture: 'orm'}}
          : {roughness: 0.08, metallic: 1},
      }),
    );

    const handle = await installMoireMitigation(world, assets);
    const report = handle.read();
    expect(report.samplersUpgraded).toBe(11);
    expect(report.stabilizedCount).toBe(MOIRE_GUID_TARGETS.length);
    expect(report.taaPreserved).toBe(true);

    for (const h of samplerHandles) {
      expect(store.get(h).maxAnisotropy).toBe(16);
      expect(store.get(h).mipmapFilter).toBe('linear');
    }
    const graphiteIndex=MOIRE_GUID_TARGETS.findIndex(item=>item.label==='M13 brushed charcoal technical panels');
    expect(graphiteIndex).toBeGreaterThanOrEqual(0);
    expect(store.get(matHandles[graphiteIndex]).values.normalScale).toEqual([0.46, 0.46]);
    expect(store.get(matHandles[matHandles.length - 1]).values.roughness).toBe(0.28);

    handle.dispose();
    for (const h of samplerHandles) expect(store.get(h).maxAnisotropy).toBe(1);
    expect(store.get(matHandles[0]).values.normalScale).toEqual([1, 1]);
    expect(store.get(matHandles[matHandles.length - 1]).values.roughness).toBe(0.08);
  });
});
