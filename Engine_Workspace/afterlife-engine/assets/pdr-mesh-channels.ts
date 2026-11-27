import { copyMeshAttribute, meshAttributeChannels } from '@forgeax/engine/geometry';
import type { MeshAsset } from '@forgeax/engine/types';

/**
 * ForgeaX 0.5.1 decodes bundle meshes with `attributeStorage: 'interleaved'`
 * where `mesh.attributes.*` holds zero-length layout markers and vertex bytes
 * live in `mesh.vertices`. Unpack CPU channels on demand when a caller inspects
 * or edits mesh geometry, while leaving non-interleaved meshes untouched.
 */
export function readableMesh(mesh: MeshAsset): MeshAsset {
  if (mesh.attributeStorage !== 'interleaved') return mesh;
  const { attributeStorage: _ignored, ...rest } = mesh;
  return { ...rest, attributes: meshAttributeChannels(mesh) };
}

export function meshPositions(mesh: MeshAsset): Float32Array | undefined {
  if (mesh.attributeStorage !== 'interleaved') {
    const p = mesh.attributes.position;
    if (p instanceof Float32Array) return p;
    if (p instanceof ArrayBuffer) return new Float32Array(p);
    return undefined;
  }
  return copyMeshAttribute(mesh, 'position');
}
