import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {World} from '@forgeax/engine/ecs';
import {Materials, MeshRenderer, ShadowParticipation} from '@forgeax/engine/render';
import {Name} from '@forgeax/engine/scene';
import {RenderQueue, type AssetHandle} from '@forgeax/engine/types';

const part = /_CAT_(BODY|HEAD|EAR_NEAR|EAR_FAR|TAIL|EYES)_[LR]$/;

export function catOpticalMaterial(kind: 'body' | 'eyes' | 'skinned-body') {
  const standard = Materials.standard({baseColor: [0,0,0,1], roughness: 1, specular: 0});
  const material = Materials.standard({
    surfaceModule: 'cyberpunk_pdr::cat_hologram_' + (kind === 'eyes' ? 'eyes' : 'body'),
    parameters: standard.parameters!,
    values: {...standard.values, alphaMode: 0},
    queue: RenderQueue.Transparent,
    renderState: {
      cullMode: 'back', depthWriteEnabled: false,
      blend: {
        color: {srcFactor: 'src-alpha', dstFactor: 'one-minus-src-alpha', operation: 'add'},
        alpha: {srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add'},
      },
    },
  });
  const forward = material.passes?.find(pass => pass.name === 'forward');
  if (!forward) throw new Error('A translucent feline projection requires a forward pass.');
  if (kind === 'skinned-body') {
    const tags = forward.renderState?.tags as Readonly<Record<string,string>> | undefined;
    const skinned = {...forward,
      program: {...forward.program, module: 'forgeax_material::pbr-skin'},
      renderState: {...forward.renderState, tags: {...tags, GeometryVariant: 'skinned'}},
    };
    return {...material, passes: [skinned] as const};
  }
  return {...material, passes: [forward] as const};
}

export async function installCatOptics(world: World, assets: AssetRegistry, bodyGuid: string, eyeGuid: string, skinGuid: string) {
  // Capture detached fields before structural ECS writes invalidate query rows.
  const surfaces = Array.from(world.query({read: [Name, MeshRenderer]}).unwrap(), row => {
    const name = row.get(Name).value;
    const shadows = world.get(row.entity, ShadowParticipation);
    return {
      entity: row.entity, name, part: part.exec(name)?.[1],
      materials: Array.from(row.get(MeshRenderer).materials),
      shadows: shadows.ok ? {cast: shadows.value.cast, receive: shadows.value.receive, channels: shadows.value.channels} : undefined,
    };
  }).filter(row => row.part);

  const held: AssetHandle<'material'>[] = [];
  const restore: (() => void)[] = [];
  function dispose() {
    while (restore.length) restore.pop()!();
    while (held.length) assets.release(held.pop()!).unwrap();
  }
  try {
    for (const guid of [bodyGuid, eyeGuid, skinGuid]) {
      held.push((await assets.load(assets.parseGuid(guid), 'material')).unwrap());
    }
    for (const row of surfaces) {
      const {entity, materials, shadows} = row;
      const material = row.part === 'BODY' ? held[2] : row.part === 'EYES' ? held[1] : held[0];
      world.set(entity, MeshRenderer, {materials: new Array(Math.max(materials.length,1)).fill(material)}).unwrap();
      restore.push(() => world.set(entity, MeshRenderer, {materials}).unwrap());
      if (shadows) {
        world.set(entity, ShadowParticipation, {cast: false, receive: false}).unwrap();
        restore.push(() => world.set(entity, ShadowParticipation, shadows).unwrap());
      } else {
        world.addComponent(entity, {component: ShadowParticipation, data: {cast: false, receive: false}}).unwrap();
        restore.push(() => world.removeComponent(entity, ShadowParticipation).unwrap());
      }
    }
  } catch (error) {
    dispose();
    throw error;
  }

  return {
    dispose,
    read: () => ({
      bodyMaterial: bodyGuid, eyeMaterial: eyeGuid, skinnedBodyMaterial: skinGuid,
      bodyParts: surfaces.filter(row => row.part !== 'EYES').length,
      eyePairs: surfaces.filter(row => row.part === 'EYES').length,
    }),
  };
}
