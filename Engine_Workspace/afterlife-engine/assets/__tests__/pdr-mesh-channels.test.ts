import { describe, expect, it } from 'vitest';
import { AssetRegistry } from '@forgeax/engine/assets-runtime';
import { createBoxGeometry, interleavedMesh } from '@forgeax/engine/geometry';
import { meshPositions, readableMesh } from '../pdr-mesh-channels';

describe('pdr-mesh-channels (ForgeaX 0.5.1 interleaved MeshAsset support)', () => {
  it('reads positions and unpacks all CPU channels from an interleaved bundle mesh', () => {
    const box = createBoxGeometry(1.2, 2.3, 0.08).unwrap();
    const packed = interleavedMesh(box);

    expect(packed.attributeStorage).toBe('interleaved');
    expect((packed.attributes.position as Float32Array).length).toBe(0);

    const pos = meshPositions(packed);
    expect(pos).toBeInstanceOf(Float32Array);
    expect(pos!.length).toBe((box.attributes.position as Float32Array).length);
    expect(Array.from(pos!)).toEqual(Array.from(box.attributes.position as Float32Array));

    const readable = readableMesh(packed);
    expect(readable.attributeStorage).toBeUndefined();
    expect((readable.attributes.position as Float32Array).length).toBe(pos!.length);
    expect((readable.attributes.normal as Float32Array).length).toBe(pos!.length);
    expect((readable.attributes.uv as Float32Array).length).toBe((pos!.length / 3) * 2);

    const assets = new AssetRegistry();
    const created = assets.create(readable);
    expect(created.ok).toBe(true);

    const interleavedHandle = assets.create(packed).unwrap();
    const updated = assets.update(interleavedHandle, {
      attributes: readable.attributes,
      vertices: readable.vertices,
      attributeStorage: undefined,
    });
    expect(updated.ok).toBe(true);
  });
});
