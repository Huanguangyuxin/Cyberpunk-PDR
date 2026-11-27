import { expect, it } from 'vitest';
import { packInterleavedVertexAttributes } from '@forgeax/engine/geometry';
import type { MeshAsset } from '@forgeax/engine/types';
import { buildClusteredLodMesh } from '../pdr-dynamic-lod';

function makeGridMesh(segs: number): MeshAsset {
  const verts = (segs + 1) * (segs + 1);
  const position = new Float32Array(verts * 3);
  const normal = new Float32Array(verts * 3);
  const tangent = new Float32Array(verts * 4);
  const uv = new Float32Array(verts * 2);
  for (let z = 0; z <= segs; z++) {
    for (let x = 0; x <= segs; x++) {
      const i = z * (segs + 1) + x;
      position.set([x / segs, Math.sin(x * 0.2) * 0.05, z / segs], i * 3);
      normal.set([0, 1, 0], i * 3);
      tangent.set([1, 0, 0, 1], i * 4);
      uv.set([x / segs, z / segs], i * 2);
    }
  }
  const indices: number[] = [];
  for (let z = 0; z < segs; z++) {
    for (let x = 0; x < segs; x++) {
      const a = z * (segs + 1) + x;
      const b = a + 1;
      const c = a + segs + 1;
      const d = c + 1;
      indices.push(a, c, b, b, c, d);
    }
  }
  const mid = Math.floor(indices.length / 6) * 3;
  const attributes = { position, normal, tangent, uv };
  const packed = packInterleavedVertexAttributes(attributes, verts).unwrap();
  return {
    kind: 'mesh',
    attributes,
    vertices: packed.vertices,
    indices: new Uint32Array(indices),
    aabb: new Float32Array([0, -0.05, 0, 1, 0.05, 1]),
    submeshes: [
      { indexOffset: 0, indexCount: mid, vertexCount: verts, topology: 'triangle-list', materialSlot: 0 },
      { indexOffset: mid, indexCount: indices.length - mid, vertexCount: verts, topology: 'triangle-list', materialSlot: 1 },
    ],
    materialSlots: [
      { slotName: 'A', defaultMaterial: 1 as never },
      { slotName: 'B', defaultMaterial: 2 as never },
    ],
  };
}

it('builds strictly reduced multi-level LOD meshes preserving submeshes, attributes, and unit normals/tangents', () => {
  const source = makeGridMesh(64); // 8,192 triangles across 2 submeshes
  const lod1 = buildClusteredLodMesh(source, 32);
  const lod2 = buildClusteredLodMesh(source, 16);

  expect(lod1).not.toBeNull();
  expect(lod2).not.toBeNull();
  expect(lod1!.stats.sourceTriangles).toBe(8192);
  expect(lod1!.stats.targetTriangles).toBeLessThan(lod1!.stats.sourceTriangles * 0.5);
  expect(lod2!.stats.targetTriangles).toBeLessThan(lod1!.stats.targetTriangles * 0.5);

  for (const res of [lod1!, lod2!]) {
    expect(res.mesh.submeshes.length).toBe(2);
    expect(res.mesh.submeshes[0].materialSlot).toBe(0);
    expect(res.mesh.submeshes[1].materialSlot).toBe(1);
    expect(Object.keys(res.mesh.attributes).sort()).toEqual(['normal', 'position', 'tangent', 'uv']);

    const n = res.mesh.attributes.normal as Float32Array;
    const t = res.mesh.attributes.tangent as Float32Array;
    const vCount = (res.mesh.attributes.position as Float32Array).length / 3;
    for (let i = 0; i < vCount; i++) {
      const nl = Math.hypot(n[i * 3], n[i * 3 + 1], n[i * 3 + 2]);
      const tl = Math.hypot(t[i * 4], t[i * 4 + 1], t[i * 4 + 2]);
      expect(nl).toBeCloseTo(1, 3);
      expect(tl).toBeCloseTo(1, 3);
      const dot = n[i * 3] * t[i * 4] + n[i * 3 + 1] * t[i * 4 + 1] + n[i * 3 + 2] * t[i * 4 + 2];
      expect(Math.abs(dot)).toBeLessThan(1e-3);
    }
    for (let i = 0; i < res.mesh.indices!.length; i++) {
      expect(res.mesh.indices![i]).toBeLessThan(vCount);
    }
  }
});

it('emits each clustered face once per winding and submesh, preserving tiny material details', () => {
  const grid = makeGridMesh(16);
  const faces: number[] = [];
  // Each corner ranges over a separate 4x4 patch of source vertices.
  // All 96 distinct triangles collapse onto the same three grid cells.
  const patchOffsets = [0, 1, 2, 3, 17, 18, 19, 20, 34, 35, 36, 37, 51, 52, 53, 54];
  for (let i = 0; i < 96; i++) {
    const a = patchOffsets[i % 16];
    const b = 12 + patchOffsets[Math.floor(i / 16)];
    const c = 204 + patchOffsets[i % 16];
    if (i % 3 === 0) faces.push(a, b, c);
    else if (i % 3 === 1) faces.push(b, c, a);
    else faces.push(c, b, a);
  }
  const source = {
    ...grid,
    indices: Uint32Array.from([...faces, ...faces, 0, 1, 17]),
    submeshes: [
      { ...grid.submeshes[0], indexOffset: 0, indexCount: faces.length },
      { ...grid.submeshes[1], indexOffset: faces.length, indexCount: faces.length },
      { ...grid.submeshes[0], indexOffset: 2 * faces.length, indexCount: 3 },
    ],
  };
  const mesh = buildClusteredLodMesh(source, 4)!.mesh;
  expect(mesh.submeshes.map(sm => [sm.materialSlot, sm.indexCount])).toEqual([[0, 6], [1, 6], [0, 3]]);
  for (const sm of mesh.submeshes.slice(0, 2)) {
    const [a, b, c, d, e, f] = mesh.indices!.slice(sm.indexOffset, sm.indexOffset + 6);
    expect([d, e, f]).toEqual([c, b, a]);
  }
  const positions = mesh.attributes.position as Float32Array;
  const original = source.attributes.position as Float32Array;
  const detail = mesh.indices!.slice(12, 15);
  for (const [i, src] of [0, 1, 17].entries()) {
    expect(positions.slice(detail[i] * 3, detail[i] * 3 + 3)).toEqual(original.slice(src * 3, src * 3 + 3));
  }
});
