/**
 * Step 1 P0 High-Poly Replacements for the restored R5 original hall:
 *   - STAGE_MONITOR_1 & STAGE_MONITOR_2 (12 tris -> 3,980 tris touring floor wedges)
 *   - LA_E & LA_W (300 tris -> 6,760 tris 5-element splayed J-curve line arrays)
 *   - BAR_POS_AND_MATS (80 tris -> 5,914 tris Cyberpunk touchscreen POS + molded rubber bar mat)
 *
 * Copies exact live Transforms (including runtime lifts from pdr-elevation-and-soffit-lights
 * and pdr-foyer-refit), hides the legacy low-poly meshes while preserving their Rapier
 * colliders, and restores everything cleanly on dispose().
 */
import type {AssetHandle} from '@forgeax/engine/types';
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {MeshFilter, MeshRenderer, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import {loadFixtureMeshes} from './pdr-fixtures-d051';

const REPLACEMENTS: ReadonlyArray<{readonly legacy: string; readonly meshIndex: number; readonly label: string}> = [
  {legacy: 'STAGE_MONITOR_1', meshIndex: 0, label: 'PDR/HP/STAGE_MONITOR_1'},
  {legacy: 'STAGE_MONITOR_2', meshIndex: 0, label: 'PDR/HP/STAGE_MONITOR_2'},
  {legacy: 'LA_E', meshIndex: 1, label: 'PDR/HP/LA_E'},
  {legacy: 'LA_W', meshIndex: 1, label: 'PDR/HP/LA_W'},
  {legacy: 'BAR_POS_AND_MATS', meshIndex: 2, label: 'PDR/HP/BAR_POS_AND_MATS'},
];

export async function installStep1HighPoly(world: World, assets: AssetRegistry, guids: readonly string[]) {
  if (guids.length !== 3) {
    throw new Error(`Step 1 high-poly expects 3 mesh GUIDs [stageMonitor, lineArray, barPos], got ${guids.length}`);
  }
  const loaded = await loadFixtureMeshes(assets, guids);
  const hidden: {entity: EntityHandle; previous: number; existed: boolean}[] = [];
  const spawned: {entity: EntityHandle; name: string; legacy: string}[] = [];

  const byName = new Map<string, EntityHandle>();
  for (const row of world.query({read: [Name, Transform]}).unwrap()) {
    const name = row.get(Name).value;
    if (!byName.has(name)) byName.set(name, row.entity);
  }

  const dispose = () => {
    for (const s of spawned) world.despawn(s.entity).unwrap();
    spawned.length = 0;
    for (const h of hidden) {
      if (h.existed) world.set(h.entity, Visibility, {state: h.previous}).unwrap();
      else world.set(h.entity, Visibility, {state: VisibilityStateValue.inherited}).unwrap();
    }
    hidden.length = 0;
    loaded.dispose();
  };

  try {
    for (const spec of REPLACEMENTS) {
      const legacyEntity = byName.get(spec.legacy);
      if (legacyEntity === undefined) continue;
      const tr = world.get(legacyEntity, Transform).unwrap();
      const pos = Array.from(tr.pos) as [number, number, number];
      const quat = Array.from(tr.quat) as [number, number, number, number];
      const scale = Array.from(tr.scale) as [number, number, number];

      const beforeVis = world.get(legacyEntity, Visibility);
      hidden.push({
        entity: legacyEntity,
        previous: beforeVis.ok ? beforeVis.value.state : VisibilityStateValue.inherited,
        existed: beforeVis.ok,
      });
      if (beforeVis.ok) {
        world.set(legacyEntity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
      } else {
        world.addComponent(legacyEntity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
      }

      const row = loaded.rows[spec.meshIndex];
      const entity = world.spawn(
        {component: Name, data: {value: spec.label}},
        {component: Transform, data: {pos, quat, scale}},
        {component: MeshFilter, data: {assetHandle: row.handle}},
        {component: MeshRenderer, data: {materials: row.materials}},
      ).unwrap();
      spawned.push({entity, name: spec.label, legacy: spec.legacy});
    }
  } catch (err) {
    dispose();
    throw err;
  }

  return {
    read: () => ({
      source: 'art-source/pdr-step1-highpoly/PDR-Step1-HighPoly.blend -> assets/PDR-Step1-HighPoly.glb',
      replaced: spawned.map(s => ({
        name: s.name,
        legacy: s.legacy,
        pos: Array.from(world.get(s.entity, Transform).unwrap().pos),
      })),
    }),
    dispose,
  };
}

// Run after fitout and before LOD generation. Collision admission still reads the
// original MeshFilter; a retired surface must never submit a colour or shadow draw.
export function detachRetiredHallRenderers(world: World, retiredNames: ReadonlySet<string>, retiredStair: (name: string) => boolean) {
  const restore: Array<() => void> = [];
  const retired: Array<{name: string; entity: EntityHandle}> = [];
  const candidates = Array.from(world.query({read: [Name, MeshRenderer]}).unwrap(), row => ({
    entity: row.entity, name: row.get(Name).value,
  }));
  const dispose = () => { while (restore.length) restore.pop()!(); };
  try {
    for (const {name, entity} of candidates) {
      if (!retiredNames.has(name) && !retiredStair(name)) continue;
      const renderer = world.get(entity, MeshRenderer).unwrap();
      const original = {...renderer, materials: Array.from(renderer.materials)};
      world.removeComponent(entity, MeshRenderer).unwrap();
      restore.push(() => { world.addComponent(entity, {component: MeshRenderer, data: original}).unwrap(); });
      retired.push({name, entity});
    }
  } catch (err) {
    dispose();
    throw err;
  }
  return {
    read: () => ({
      removed: retired.map(row => row.name),
      stillRenderable: retired.filter(row => world.hasComponent(row.entity, MeshRenderer)).map(row => row.name),
    }),
    dispose,
  };
}

// The authored pedestal is one shared render mesh. Keep the six original stool
// entities (including the installed offsets) and feed their old mesh to physics.
export async function fitBarStools(
  world: World, assets: AssetRegistry, guid: string,
  collisionSources: Map<number, AssetHandle<'mesh'>>,
) {
  const seats = Array.from(world.query({read: [Name, MeshFilter, MeshRenderer]}).unwrap(), row => ({
    name: row.get(Name).value, entity: row.entity, original: row.get(MeshFilter).assetHandle,
  })).filter(seat => /^BAR_STOOL_0[1-6]$/.test(seat.name));
  if (new Set(seats.map(seat => seat.name)).size !== 6 || seats.length !== 6 ||
      new Set(seats.map(seat => seat.original)).size !== 1) {
    throw new Error('Expected six east bar stools using the shared hall mesh');
  }
  const handle = (await assets.load(assets.parseGuid(guid), 'mesh')).unwrap();
  const undo: Array<() => void> = [() => assets.release(handle).unwrap()];
  const dispose = () => { while (undo.length) undo.pop()!(); };
  try {
    const oldSlots = assets.read(seats[0].original).unwrap().materialSlots;
    const newSlots = assets.read(handle).unwrap().materialSlots;
    if (oldSlots.length !== newSlots.length || oldSlots.some((s, i) => s.slotName !== newSlots[i].slotName)) {
      throw new Error('Bar stool steel, chrome and leather slots no longer match the installed hall');
    }
    // Mesh material defaults are used when the scene instance has no explicit
    // renderer overrides. Reuse the loaded hall PBR maps in both cases.
    assets.update(handle, {materialSlots: oldSlots}).unwrap();
    undo.push(() => assets.update(handle, {materialSlots: newSlots}).unwrap());
    for (const seat of seats) {
      if (!collisionSources.has(seat.entity)) {
        collisionSources.set(seat.entity, seat.original);
        undo.push(() => { collisionSources.delete(seat.entity); });
      }
      world.set(seat.entity, MeshFilter, {assetHandle: handle}).unwrap();
      undo.push(() => world.set(seat.entity, MeshFilter, {assetHandle: seat.original}).unwrap());
    }
  } catch (error) {
    dispose();
    throw error;
  }
  return dispose;
}
