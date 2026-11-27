import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {mat4} from '@forgeax/engine/math';
import {MeshFilter, type Renderer} from '@forgeax/engine/render';
import {Name, readPresentationWorldMatrix} from '@forgeax/engine/scene';
import {Skin, skinVertexPosition} from '@forgeax/engine/skinning';
import type {MeshAsset, SkeletonAsset} from '@forgeax/engine/types';
import {readableMesh} from './pdr-mesh-channels';

export function bindCatSkin(world: World, assets: AssetRegistry, body: EntityHandle, chest: EntityHandle, skull: EntityHandle) {
  const binding = world.get(body, Skin).unwrap();
  const joints = Array.from(binding.joints);
  const skeleton = assets.read(binding.skeleton).unwrap() as SkeletonAsset;
  const chestIndex = joints.indexOf(chest);
  const skullIndex = joints.indexOf(skull);
  if (skeleton.jointCount !== joints.length || skullIndex < 0 || chestIndex < 0) {
    throw new Error('The imported feline skin must resolve its own chest and skull.');
  }
  const mesh = readableMesh(assets.read(world.get(body, MeshFilter).unwrap().assetHandle).unwrap() as MeshAsset);
  const {position, skinIndex, skinWeight} = mesh.attributes;
  if (!(position instanceof Float32Array) || !(skinIndex instanceof Uint16Array) || !(skinWeight instanceof Float32Array)) {
    throw new Error('The feline skin requires native positions and four-lane joint and weight streams.');
  }

  // Select real vertices once for the inspection panel. Animation only writes two joint poses.
  const targets = [0, .5, 1];
  const samples = targets.map(() => ({vertex: 0, skullWeight: 0, error: Infinity}));
  let blended = 0;
  for (let vertex = 0; vertex < position.length / 3; vertex++) {
    let w = 0;
    for (let lane = 0; lane < 4; lane++) {
      const at = 4 * vertex + lane;
      if (skinWeight[at] > 0 && skinIndex[at] !== skullIndex && skinIndex[at] !== chestIndex) {
        throw new Error('A feline body was weighted to another armature pair.');
      }
      if (skinIndex[at] === skullIndex) w += skinWeight[at];
    }
    if (w > .001 && w < .999) blended++;
    for (let i = 0; i < targets.length; i++) {
      const error = Math.abs(targets[i] - w);
      if (error < samples[i].error) samples[i] = {vertex, skullWeight: w, error};
    }
  }
  if (!blended) throw new Error('The cat has no weighted transition between its shoulders and head.');
  const own = [chestIndex,skullIndex];
  const names = own.map(i => world.get(joints[i] as EntityHandle, Name).unwrap().value);
  const bodyName = world.get(body, Name).unwrap().value;
  return (renderer?: Renderer) => {
    // These are the same interpolated joint matrices and immutable inverse binds consumed
    // by the renderer. Only this explicit inspection reconstructs the palette on the CPU.
    const palette = new Float32Array(skeleton.jointCount * 16);
    for (const i of own) {
      const matrix = readPresentationWorldMatrix(world, joints[i] as EntityHandle);
      if (!matrix) throw new Error('A feline presentation transform is unavailable.');
      mat4.multiply(mat4.view(palette,i), matrix, mat4.view(skeleton.inverseBindMatrices,i));
    }
    return {body: bodyName, joints: names, jointIndices: own, skeletonJoints: skeleton.jointCount,
      blendedVertices: blended, vertexCount: position.length / 3,
      rendererBounds: renderer?.bounds(world, body) ?? null,
      paletteFromPresentation: own.flatMap(i => Array.from(mat4.view(palette,i))),
      samples: samples.map(({vertex, skullWeight}) => {
        const out = new Float64Array(4);
        if (!skinVertexPosition(out, position, skinIndex, skinWeight, palette, vertex)) throw new Error('Invalid skin sample.');
        return {vertex, skullWeight, world: Array.from(out.subarray(0,3))};
      }),
    };
  };
}
