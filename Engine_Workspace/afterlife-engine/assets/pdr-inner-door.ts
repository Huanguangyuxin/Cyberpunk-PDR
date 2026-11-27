import type {World, EntityHandle} from '@forgeax/engine/ecs';
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {AssetHandle} from '@forgeax/engine/types';
import {quat} from '@forgeax/engine/math';
import {MeshFilter, MeshRenderer, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform, worldDespawnScene} from '@forgeax/engine/scene';
import {readableMesh} from './pdr-mesh-channels';

export const INNER_HINGE_X = 1.032;
export const INNER_HINGE_Z = .15;
const meshNames = ['INNER_DOOR_FRAME', 'INNER_DOOR_W', 'INNER_DOOR_E'] as const;
const replacedTrim = new Set([
  'Entry bronze threshold', 'Entry closer housing', 'Entry charcoal side pockets',
  'Entry diffuser channel', 'Entry folded portal', 'Entry meeting stile', 'Entry outer wall returns',
  'Entry portal head', 'Entry portal head reveal', 'Entry portal reveal', 'Entry pull fixing plates',
  'Entry satin door leaf inserts', 'Entry side return fins', 'Entry sign mounting pegs', 'Entry upper mitre',
  'Afterimage neon outline.002', 'Afterimage neon outline.003', 'Afterimage wordmark.001',
  'ENTRY_POST_E', 'ENTRY_POST_W',
]);

/** Both event poses and the original controller use the same two world-space hinges.
 * The Blender package holds closed geometry in hinge-local metres with an identity parent. */
export async function prepareInnerDoor(world: World, assets: AssetRegistry, sceneGuid: string, finishesBySlot: Readonly<Record<string,string>>) {
  const scene = (await assets.load(assets.parseGuid(sceneGuid), 'scene')).unwrap();
  const release: (() => void)[] = [() => assets.release(scene).unwrap()];
  function dispose() { while (release.length) release.pop()!(); }
  try {
    const root = assets.instantiate(scene, world).unwrap();
    release.push(() => worldDespawnScene(world, root).unwrap());
    const panels = new Map<string, {entity: EntityHandle; sign: number; triangles: number; sections: number}>();
    const bindings = new Map<string, AssetHandle<'material'>>();
    const finishes: {name: string; slot: string; material: number; surface: string | undefined; passes: string[]; values: Record<string, unknown>}[] = [];
    const imported = Array.from(world.query({read: [Name, Transform, MeshFilter, MeshRenderer]}).unwrap(), row => ({
      entity: row.entity, name: row.get(Name).value, transform: row.get(Transform),
      mesh: row.get(MeshFilter).assetHandle, materials: Array.from(row.get(MeshRenderer).materials),
    })).filter(row => meshNames.some(meshName => meshName === row.name));
    for (const row of imported) {
      const name = row.name;
      if (panels.has(name)) throw Error('Duplicate inner door component: ' + name);
      const sign = name === 'INNER_DOOR_W' ? -1 : name === 'INNER_DOOR_E' ? 1 : 0;
      const original = row.transform;
      const pivot = [sign * INNER_HINGE_X, 0, sign ? INNER_HINGE_Z : 0];
      if (pivot.some((v, k) => Math.abs(original.pos[k] - v) > .001) ||
          Array.from(original.scale).some(v => Math.abs(v - 1) > .001) ||
          Array.from(original.quat).slice(0, 3).some(v => Math.abs(v) > .001)) {
        throw Error('Unexpected inner door hinge transform: ' + name);
      }
      const mesh = assets.read(row.mesh).unwrap();
      const assigned = row.materials;
      let triangles = 0;
      for (const section of mesh.submeshes) {
        triangles += section.indexCount / 3;
        const index = section.materialSlot, slot = mesh.materialSlots[index];
        const override = finishesBySlot[slot.slotName];
        const source = override ? assets.parseGuid(override) : assigned[index] || slot.defaultMaterial;
        if (!source) throw Error('Unbound inner door surface: ' + slot.slotName);
        let handle: AssetHandle<'material'>;
        if (typeof source === 'number') {
          handle = source;
        } else {
          const cached = bindings.get(slot.slotName);
          if (cached) handle = cached;
          else {
            // An imported mesh can retain its default as a 16-byte AssetGuid.
            // The renderer expects a concrete handle from this registry.
            handle = (await assets.load(source, 'material')).unwrap();
            bindings.set(slot.slotName, handle);
            release.push(() => assets.release(handle).unwrap());
          }
        }
        assigned[index] = handle;
        const material = assets.read(handle).unwrap();
        finishes.push({name, slot: slot.slotName, material: handle,
          surface: material.surface?.module, passes: material.passes?.map(pass => pass.name) ?? [],
          values: Object.fromEntries(Object.entries(material.values ?? {}).filter(([key]) =>
            ['baseColor', 'metallic', 'roughness', 'alphaMode', 'baseColorTexture',
             'metallicRoughnessTexture', 'normalTexture', 'emissive', 'emissiveIntensity'].includes(key)))});
      }
      if (!triangles) throw Error('Empty inner door component: ' + name);
      world.set(row.entity, MeshRenderer, {materials: assigned}).unwrap();
      world.set(row.entity, Name, {value: 'PDR/' + name}).unwrap();
      panels.set(name, {entity: row.entity, sign, triangles, sections: mesh.submeshes.length});
    }
    const missing = meshNames.filter(name => !panels.has(name));
    if (missing.length) throw Error('Missing inner door components: ' + missing.join(', '));
    const leaves = [panels.get('INNER_DOOR_W')!, panels.get('INNER_DOOR_E')!];
    function pose(angle: number) {
      for (const {entity, sign} of leaves) {
        const rotation = quat.fromEuler(quat.create(), 0, sign * angle, 0, 'YXZ');
        world.set(entity, Transform, {quat: Array.from(rotation)}).unwrap();
      }
    }

    function retireOriginal() {
      // All historic doorway finishes have now been installed. The nearby bar uses
      // its own wordmark and two profiles, with distinct unsuffixed/.001 node names.
      const entries = Array.from(world.query({read: [Name, MeshFilter, MeshRenderer]}).unwrap(), row => ({
        entity: row.entity, name: row.get(Name).value, mesh: row.get(MeshFilter).assetHandle,
      }));
      const originals = entries.filter(row => row.name === 'DECOR_ENTRANCE_DOORS');
      if (originals.length !== 1) throw Error('Expected the original entrance assembly once');
      const old = originals[0], mesh = readableMesh(assets.read(old.mesh).unwrap());
      const floor = mesh.submeshes.filter(part => mesh.materialSlots[part.materialSlot].slotName === 'M_ROOF_DARK');
      if (floor.length !== 1 || !mesh.indices) throw Error('Missing apron in original entrance assembly');
      const part = floor[0];
      const apron = assets.create({...mesh, indices: mesh.indices.slice(part.indexOffset, part.indexOffset + part.indexCount),
        submeshes: [{...part, indexOffset: 0}]}).unwrap() as AssetHandle<'mesh'>;
      release.push(() => assets.release(apron).unwrap());
      world.set(old.entity, MeshFilter, {assetHandle: apron}).unwrap();
      release.push(() => world.set(old.entity, MeshFilter, {assetHandle: old.mesh}).unwrap());
      for (const row of entries) {
        if (!replacedTrim.has(row.name)) continue;
        const prior = world.get(row.entity, Visibility);
        if (prior.ok && prior.value.state === VisibilityStateValue.hidden) continue;
        if (prior.ok) {
          const state = prior.value.state;
          world.set(row.entity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
          release.push(() => world.set(row.entity, Visibility, {state}).unwrap());
        } else {
          world.addComponent(row.entity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
          release.push(() => world.removeComponent(row.entity, Visibility).unwrap());
        }
      }
    }
    return {pose, retireOriginal, dispose, finishes, sections: panels.get('INNER_DOOR_FRAME')!.sections,
      triangles: {west: leaves[0].triangles, east: leaves[1].triangles}};
  } catch (error) {
    dispose();
    throw error;
  }
}
