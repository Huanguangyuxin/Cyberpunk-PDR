import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {describe, expect, it} from 'vitest';
import {AssetRegistry} from '@forgeax/engine/assets-runtime';
import {World} from '@forgeax/engine/ecs';
import {packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {Layer, Materials, MeshFilter, MeshRenderer, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {GlobalTransform, Name, Transform} from '@forgeax/engine/scene';
import type {MeshAsset} from '@forgeax/engine/types';
import {
  classifyRingCorridorWing,
  partitionEntityIntoRingWings,
  partitionMeshByRingWings,
} from '../pdr-ring-wing-partition';

const RING_PROBES = {
  WEST: {pos: [-15.95, 1.48, -22.0], half: [2.12, 1.65, 22.60]},
  EAST: {pos: [+15.95, 1.48, -22.0], half: [2.12, 1.65, 22.60]},
  FRONT: {pos: [0.0, 1.48, +1.95], half: [17.85, 1.65, 1.88]},
  REAR: {pos: [0.0, 1.48, -45.95], half: [17.85, 1.65, 1.88]},
} as const;

function insideBox(
  center: readonly [number, number, number],
  box: {readonly pos: readonly [number, number, number]; readonly half: readonly [number, number, number]},
): boolean {
  return (
    Math.abs(center[0] - box.pos[0]) <= box.half[0] &&
    Math.abs(center[1] - box.pos[1]) <= box.half[1] &&
    Math.abs(center[2] - box.pos[2]) <= box.half[2]
  );
}

function aabbCenter(aabb: ArrayLike<number>): [number, number, number] {
  return [(aabb[0] + aabb[3]) * 0.5, (aabb[1] + aabb[4]) * 0.5, (aabb[2] + aabb[5]) * 0.5];
}

function readGlbMeshAsMeshAsset(glbPath: string, meshName: string): MeshAsset {
  const buf = readFileSync(glbPath);
  const jsonLen = buf.readUInt32LE(12);
  const gltf = JSON.parse(buf.subarray(20, 20 + jsonLen).toString('utf8'));
  const binOff = 28 + jsonLen;
  const nodeDef = gltf.nodes?.find((n: {name?: string; mesh?: number}) => n.name === meshName && n.mesh !== undefined);
  const meshDef =
    nodeDef !== undefined
      ? gltf.meshes[nodeDef.mesh]
      : gltf.meshes.find((m: {name: string}) => m.name === meshName || m.name === `${meshName}_mesh`);
  if (!meshDef) throw new Error(`Mesh ${meshName} not found in ${glbPath}`);

  const readAccF32 = (accIdx: number, comps: number): Float32Array => {
    const acc = gltf.accessors[accIdx];
    const bv = gltf.bufferViews[acc.bufferView];
    const byteOff = binOff + (bv.byteOffset ?? 0) + (acc.byteOffset ?? 0);
    const stride = bv.byteStride ?? comps * 4;
    const out = new Float32Array(acc.count * comps);
    for (let i = 0; i < acc.count; i++) {
      for (let c = 0; c < comps; c++) {
        out[i * comps + c] = buf.readFloatLE(byteOff + i * stride + c * 4);
      }
    }
    return out;
  };

  const readIndices = (accIdx: number): Uint32Array => {
    const acc = gltf.accessors[accIdx];
    const bv = gltf.bufferViews[acc.bufferView];
    const byteOff = binOff + (bv.byteOffset ?? 0) + (acc.byteOffset ?? 0);
    const out = new Uint32Array(acc.count);
    for (let i = 0; i < acc.count; i++) {
      out[i] = acc.componentType === 5125 ? buf.readUInt32LE(byteOff + i * 4) : buf.readUInt16LE(byteOff + i * 2);
    }
    return out;
  };

  const allPos: number[] = [];
  const allNrm: number[] = [];
  const allUv: number[] = [];
  const allIdx: number[] = [];
  const submeshes: MeshAsset['submeshes'][number][] = [];
  const materialSlots: MeshAsset['materialSlots'][number][] = [];

  for (let pi = 0; pi < meshDef.primitives.length; pi++) {
    const prim = meshDef.primitives[pi];
    const vBase = allPos.length / 3;
    const pos = readAccF32(prim.attributes.POSITION, 3);
    const nrm = readAccF32(prim.attributes.NORMAL, 3);
    const uv = readAccF32(prim.attributes.TEXCOORD_0, 2);
    const idx = readIndices(prim.indices);
    for (let i = 0; i < pos.length; i++) allPos.push(pos[i]);
    for (let i = 0; i < nrm.length; i++) allNrm.push(nrm[i]);
    for (let i = 0; i < uv.length; i++) allUv.push(uv[i]);
    const idxStart = allIdx.length;
    for (let i = 0; i < idx.length; i++) allIdx.push(vBase + idx[i]);
    submeshes.push({
      indexOffset: idxStart,
      indexCount: idx.length,
      vertexCount: 0,
      materialSlot: pi,
      topology: 'triangle-list',
    });
    materialSlots.push({slotName: `slot_${pi}`});
  }
  const vertCount = allPos.length / 3;
  for (const sm of submeshes) (sm as {vertexCount: number}).vertexCount = vertCount;
  const attributes: MeshAsset['attributes'] = {
    position: new Float32Array(allPos),
    normal: new Float32Array(allNrm),
    uv: new Float32Array(allUv),
  };
  const packed = packInterleavedVertexAttributes(attributes, vertCount).unwrap();
  return {
    kind: 'mesh',
    attributes,
    vertices: packed.vertices,
    indices: new Uint32Array(allIdx),
    aabb: new Float32Array([-18, 0, -48, 18, 3, 4]),
    submeshes,
    materialSlots,
  };
}

describe('pdr-ring-wing-partition (corridor red-probe bleed elimination)', () => {
  it('classifies straight runs and 45° corner miter planes deterministically', () => {
    expect(classifyRingCorridorWing(-15.95, -22.0)).toBe('WEST');
    expect(classifyRingCorridorWing(+15.95, -22.0)).toBe('EAST');
    expect(classifyRingCorridorWing(0.0, +1.95)).toBe('FRONT');
    expect(classifyRingCorridorWing(0.0, -45.95)).toBe('REAR');

    // Outer VIP suites also stay on their respective West / East side
    expect(classifyRingCorridorWing(-24.5, -28.0)).toBe('WEST');
    expect(classifyRingCorridorWing(+24.5, -28.0)).toBe('EAST');

    // Across the South-East 45° miter line through (+14.3, +0.3)
    expect(classifyRingCorridorWing(+16.2, +1.8)).toBe('EAST'); // dxE=1.9 > dzF=1.5
    expect(classifyRingCorridorWing(+15.8, +2.2)).toBe('FRONT'); // dzF=1.9 > dxE=1.5
  });

  it('partitions shipped Step 9, Step 10, and Step 6 Ring Corridor GLB meshes so every wing AABB center lands inside its own corridor ReflectionProbe', () => {
    const root = resolve(__dirname, '../..');
    const step9Glb = resolve(root, 'assets/PDR-Step9-Obsidian-Ceiling.glb');
    const step10Glb = resolve(root, 'assets/PDR-Step10-Ring-Walls.glb');
    const step6Glb = resolve(root, 'assets/PDR-Step6-Architectural-Props.glb');

    const ringTargets: Array<[string, string]> = [
      [step9Glb, 'S9_RING_CONTINUOUS_SOFFIT'],
      [step9Glb, 'S9_RING_CORRIDOR_CONTINUOUS_COVES'],
      [step9Glb, 'S9_RING_OPTICAL_SPINE_AND_INLAYS'],
      [step9Glb, 'S9_RING_SPINE_MIRROR_DECK'],
      [step10Glb, 'S10_RING_STONE_WALL_SLABS'],
      [step10Glb, 'S10_RING_ARTDECO_BRASS_FRAMES'],
      [step10Glb, 'S10_RING_RELIEF_GALLERY_FRAMES'],
      [step10Glb, 'S10_RING_BASE_SKIRTING_AND_PIERS'],
    ];

    for (const [glbPath, meshName] of ringTargets) {
      const source = readGlbMeshAsMeshAsset(glbPath, meshName);
      const origTris = Math.floor(source.indices!.length / 3);
      const slices = partitionMeshByRingWings(source);
      expect(slices, `${meshName} must split into 4 wings`).not.toBeNull();
      expect(slices!).toHaveLength(4);

      const sumTris = slices!.reduce((acc, s) => acc + s.triangleCount, 0);
      expect(sumTris, `${meshName} triangle conservation`).toBe(origTris);

      for (const slice of slices!) {
        const c = aabbCenter(slice.localAabb);
        const probe = RING_PROBES[slice.wing];
        expect(
          insideBox(c, probe),
          `${meshName} [${slice.wing}] AABB center ${JSON.stringify(c)} must lie inside ${slice.wing} corridor probe`,
        ).toBe(true);
      }
    }

    // Also verify `S6_SUITE_PORTAL_ARCHITRAVES` and 1F `S6_SIDE_PORTAL_FRAMES` split cleanly into
    // WEST and EAST corridor probes (eliminating the crimson-red lintel on E01/W01!)
    const architraves = readGlbMeshAsMeshAsset(step6Glb, 'S6_SUITE_PORTAL_ARCHITRAVES');
    const archSlices = partitionMeshByRingWings(architraves);
    expect(archSlices).not.toBeNull();
    expect(archSlices!).toHaveLength(2);
    for (const slice of archSlices!) {
      const c = aabbCenter(slice.localAabb);
      expect(insideBox(c, RING_PROBES[slice.wing])).toBe(true);
    }

    const sidePortals = readGlbMeshAsMeshAsset(step6Glb, 'S6_SIDE_PORTAL_FRAMES');
    const sideSlices = partitionMeshByRingWings(sidePortals, {splitStoreyAboveY: 3.30});
    expect(sideSlices).not.toBeNull();
    for (const slice of sideSlices!.filter(s => s.bucket.endsWith('-1F'))) {
      const c = aabbCenter(slice.localAabb);
      expect(insideBox(c, RING_PROBES[slice.wing])).toBe(true);
    }
  });

  it('spawns per-wing visual entities while preserving hidden original entity MeshFilter and clean dispose rollback', () => {
    const world = new World();
    const assets = new AssetRegistry();
    world.bindAssets(assets);

    const mat = assets.create(Materials.standard({baseColor: [0.2, 0.2, 0.2, 1], roughness: 0.5})).unwrap();
    const pos = new Float32Array([
      // WEST quad tri
      -16.0, 1.5, -20.0, -16.0, 2.0, -20.0, -16.0, 1.5, -21.0,
      // EAST quad tri
      +16.0, 1.5, -20.0, +16.0, 2.0, -20.0, +16.0, 1.5, -21.0,
    ]);
    const nrm = new Float32Array([
      1, 0, 0, 1, 0, 0, 1, 0, 0,
      -1, 0, 0, -1, 0, 0, -1, 0, 0,
    ]);
    const attributes: MeshAsset['attributes'] = {position: pos, normal: nrm};
    const packed = packInterleavedVertexAttributes(attributes, 6).unwrap();
    const meshHandle = assets
      .create({
        kind: 'mesh',
        attributes,
        vertices: packed.vertices,
        indices: new Uint16Array([0, 1, 2, 3, 4, 5]),
        aabb: new Float32Array([-16, 1.5, -21, 16, 2.0, -20]),
        submeshes: [{indexOffset: 0, indexCount: 6, vertexCount: 6, materialSlot: 0, topology: 'triangle-list'}],
        materialSlots: [{slotName: 'stone'}],
      })
      .unwrap();

    const entity = world
      .spawn(
        {component: Name, data: {value: 'S10_RING_STONE_WALL_SLABS'}},
        {component: Transform, data: {pos: [0, 0, 0], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
        {component: GlobalTransform, data: {}},
        {component: MeshFilter, data: {assetHandle: meshHandle}},
        {component: MeshRenderer, data: {materials: [mat]}},
        {component: Layer, data: {value: 0}},
      )
      .unwrap();

    const res = partitionEntityIntoRingWings(world, assets, entity);
    expect(res).not.toBeNull();
    expect(res!.wingEntities).toHaveLength(2);
    expect(res!.buckets.sort()).toEqual(['EAST', 'WEST']);

    // Original entity stays alive with MeshFilter intact (for physics/bounds) and Visibility hidden
    expect(world.get(entity, MeshFilter).unwrap().assetHandle).toBe(meshHandle);
    expect(world.get(entity, Visibility).unwrap().state).toBe(VisibilityStateValue.hidden);

    // Rollback restores original visibility and removes wing entities
    res!.restore();
    expect(world.hasComponent(entity, Visibility)).toBe(false);
    const remainingNames = Array.from(world.query({read: [Name]}).unwrap(), r => r.get(Name).value);
    expect(remainingNames).toEqual(['S10_RING_STONE_WALL_SLABS']);

    assets.release(meshHandle).unwrap();
    assets.release(mat).unwrap();
  });
});
