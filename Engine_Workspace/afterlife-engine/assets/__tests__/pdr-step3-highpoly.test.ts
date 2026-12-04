import {AssetRegistry} from '@forgeax/engine/assets-runtime';
import {createBoxGeometry} from '@forgeax/engine/geometry';
import {expect, it} from 'vitest';
import {World} from '@forgeax/engine/ecs';
import {Materials, MeshFilter, MeshRenderer, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import {ok} from '@forgeax/engine/types';
import {holoBarrierMaterial, installStep3HighPolyAndHolo} from '../pdr-step3-highpoly';

it('binds holo_barrier to SF_BRIDGE_BALUSTRADE, mounts stairwell high-poly arch, replaces low-poly props, and rolls back on dispose', async () => {
  const matSpec = holoBarrierMaterial();
  expect(matSpec.passes).toHaveLength(1);
  expect(matSpec.passes[0].name).toBe('forward');

  const world = new World();
  const registry = new AssetRegistry();
  world.bindAssets(registry).unwrap();

  const baseMat = registry.create(Materials.standard({baseColor: [0.3, 0.2, 0.1, 1]})).unwrap();
  const holoMat = registry.create(Materials.standard({baseColor: [0.1, 0.8, 1.0, 1]})).unwrap();
  const rawBox = createBoxGeometry(0.2, 0.2, 0.2).unwrap();
  const balMesh = registry.create({
    ...rawBox,
    materialSlots: [
      {slotName: 'SF_Champagne_Bronze', defaultMaterial: baseMat},
      {slotName: 'SF_Mesh_Glass', defaultMaterial: baseMat},
      {slotName: 'SF_Mesh_Glass_Side', defaultMaterial: baseMat},
    ],
  }).unwrap();

  const balustrade = world.spawn(
    {component: Name, data: {value: 'SF_BRIDGE_BALUSTRADE'}},
    {component: Transform, data: {}},
    {component: MeshFilter, data: {assetHandle: balMesh}},
    {component: MeshRenderer, data: {materials: [baseMat, baseMat, baseMat]}},
  ).unwrap();

  const spkW = world.spawn(
    {component: Name, data: {value: 'SPK_W'}},
    {component: Transform, data: {pos: [-7.3, 0, -39.6], quat: [0, 0.07, 0, 0.998], scale: [1, 1, 1]}},
  ).unwrap();
  const vipChair = world.spawn(
    {component: Name, data: {value: 'VIP_W1_LOUNGE_CHAIR_1'}},
    {component: Transform, data: {pos: [-12.0, 4.05, -32.64], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
  ).unwrap();
  const lowStair = world.spawn(
    {component: Name, data: {value: 'PDR/StairwellFinish/baffleOpal'}},
    {component: Transform, data: {}},
  ).unwrap();

  const step3Meshes = [0, 1, 2, 3, 4, 5].map(() =>
    registry.create({...rawBox, materialSlots: [{slotName: 'S3_Slot', defaultMaterial: baseMat}]}).unwrap(),
  );
  const guidMap = new Map<string, number>(step3Meshes.map((h, i) => [`g-s3-${i}`, h]));
  guidMap.set('g-holo', holoMat);

  const mockAssets: any = {
    parseGuid: (g: string) => g,
    load: async (g: string) => (guidMap.has(g) ? ok(guidMap.get(g)!) : {ok: false, error: new Error('missing ' + g)}),
    read: (h: number) => registry.read(h as any),
    update: () => ok(undefined),
    release: () => ok(undefined),
  };

  const handle = await installStep3HighPolyAndHolo(
    world,
    mockAssets,
    ['g-s3-0', 'g-s3-1', 'g-s3-2', 'g-s3-3', 'g-s3-4', 'g-s3-5'],
    'g-holo',
    [],
  );

  const summary = handle.read();
  expect(summary.holoPanelsBound).toBe(2);
  expect(summary.stairwellArchMounted).toBe(true);
  expect(summary.replacedCount).toBe(2);
  expect(Array.from(world.get(balustrade, MeshRenderer).unwrap().materials)).toEqual([baseMat, holoMat, holoMat]);
  expect(world.get(spkW, Visibility).unwrap().state).toBe(VisibilityStateValue.hidden);
  expect(world.get(vipChair, Visibility).unwrap().state).toBe(VisibilityStateValue.hidden);
  expect(world.get(lowStair, Visibility).unwrap().state).toBe(VisibilityStateValue.hidden);

  handle.dispose();
  expect(Array.from(world.get(balustrade, MeshRenderer).unwrap().materials)).toEqual([baseMat, baseMat, baseMat]);
  expect(world.get(spkW, Visibility).unwrap().state).toBe(VisibilityStateValue.inherited);
  expect(world.get(lowStair, Visibility).unwrap().state).toBe(VisibilityStateValue.inherited);
});

it('keeps STEP3_STAIRWELL_ARCH handrails, brackets, sconces, and cornices 100% clear of 1F/2F doorways and wall sconces', async () => {
  const fs = await import('node:fs');
  const path = await import('node:path');
  const glbPath = path.resolve(__dirname, '../PDR-Step3-Props-Stairs.glb');
  const buf = fs.readFileSync(glbPath);
  const jsonLen = buf.readUInt32LE(12);
  const gltf = JSON.parse(buf.subarray(20, 20 + jsonLen).toString('utf8'));
  const binStart = 28 + jsonLen;

  const mats: string[] = gltf.materials.map((m: any) => m.name);
  const stairMesh = gltf.meshes.find((m: any) => m.name === 'STEP3_STAIRWELL_ARCH_mesh');
  expect(stairMesh).toBeDefined();

  const readVec3 = (accIdx: number): Float32Array => {
    const acc = gltf.accessors[accIdx];
    const bv = gltf.bufferViews[acc.bufferView];
    const off = binStart + (bv.byteOffset ?? 0) + (acc.byteOffset ?? 0);
    const out = new Float32Array(acc.count * 3);
    const stride = bv.byteStride ?? 12;
    for (let i = 0; i < acc.count; i++) {
      const base = off + i * stride;
      out[i * 3] = buf.readFloatLE(base);
      out[i * 3 + 1] = buf.readFloatLE(base + 4);
      out[i * 3 + 2] = buf.readFloatLE(base + 8);
    }
    return out;
  };

  let in2fDoor = 0;
  let in1fDoor = 0;
  let pastOuterWall = 0;
  let minCrystalClearanceAboveRail = Infinity;

  const railY = (z: number) => {
    const t = Math.max(0, Math.min(1, (-12.82 - z) / (-12.82 - -19.78)));
    return 0.92 + t * 4.05;
  };

  for (const prim of stairMesh.primitives) {
    const pos = readVec3(prim.attributes.POSITION);
    const matName = mats[prim.material];
    for (let i = 0; i < pos.length; i += 3) {
      const x = pos[i];
      const y = pos[i + 1];
      const z = pos[i + 2];
      const ax = Math.abs(x);
      if (ax > 20.952) pastOuterWall++;
      if (ax >= 17.50 && ax <= 18.25 && z >= -22.40 && z <= -19.995 && y >= 4.05 && y <= 6.40) {
        in2fDoor++;
      }
      if (ax >= 17.50 && ax <= 18.25 && z >= -12.50 && z <= -9.95 && y >= 0.00 && y <= 2.85) {
        in1fDoor++;
      }
      if (matName === 'S3_Fluted_Warm_Crystal') {
        minCrystalClearanceAboveRail = Math.min(minCrystalClearanceAboveRail, y - (railY(z) + 0.024));
      }
    }
  }

  expect(pastOuterWall).toBe(0);
  expect(in2fDoor).toBe(0);
  expect(in1fDoor).toBe(0);
  expect(minCrystalClearanceAboveRail).toBeGreaterThan(0.25);
});
