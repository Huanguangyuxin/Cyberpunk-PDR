import {UPPER_DECK_RISE} from './pdr-upper-level';
/** D189 phase-2 perimeter ring -- source-owned runtime integration.
 *
 * Editable Blender source: art-source/d189-phase2-ring/D189-Phase2-Ring.blend
 * Geometry contract: Blender (x,d,h) -> glTF/Engine (x,h,-d), 1 unit = 1 m.
 * Both GLBs are already Engine Y-up metres; no axis/scale conversion here.
 *
 * The runtime entity names carry a `PDR/` prefix so the new geometry is not
 * fed through the legacy R8 coplanar-triangle cleanup, which is authored for
 * the original club architecture.  The prefix also keeps the new meshes out
 * of the original finish/soffit/elevation owners, so the 32 native lights,
 * stage heads, mist and booth underlighting stay exactly as they were.
 */
import type {World, EntityHandle} from '@forgeax/engine/ecs';
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {AssetHandle, MeshAsset} from '@forgeax/engine/types';
import {readableMesh} from './pdr-mesh-channels';
import {createBoxGeometry} from '@forgeax/engine/geometry';
import {Layer, Materials, MeshFilter, MeshRenderer, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform, GlobalTransform, worldDespawnScene} from '@forgeax/engine/scene';
import {INNER_HINGE_X as DOOR_HINGE_X, INNER_HINGE_Z as DOOR_HINGE_Z, prepareInnerDoor} from './pdr-inner-door';
import {BODY} from './pdr-physical-navigation';
import {mountSuiteDoors} from './pdr-suite-doors';
import {RING_MESH_COUNT, RING_SOLID_NODES} from './pdr-phase2-export-count';

/** Runtime name prefix; the exported node names are `P2R_*`. */
const RUNTIME_PREFIX = 'PDR/';

export const PHASE2_SOLID_NAMES: readonly string[] = RING_SOLID_NODES.map(name => RUNTIME_PREFIX + name);

/** The two original internal flights and the closed entrance-door collider
 *  are retired: the former stair openings are now level portals, and the
 *  original AFTERIMAGE inner door has to remain walkable from the front lane.
 *  `ARCH_WALL_SOUTH` keeps its real 2.2 m door opening and its collider. */
export const PHASE2_RETIRED_COLLIDERS: readonly string[] = [
  'DECOR_ENTRANCE_DOORS', 'STAIR_E', 'STAIR_W', 'STAIR_E_GLASS', 'STAIR_W_GLASS',
];

/** Original GLB stair nodes, plus the runtime-only solid-step / support
 *  strips that installElevationAndSoffitLights spawns for the old flights.
 *  Those strips are created AFTER this module is installed, so the whole set
 *  is hidden again at the end of the fitout chain by hideRetiredVisuals(). */
const RETIRED_VISUAL_EXACT: readonly string[] = [
  'STAIR_E', 'STAIR_W', 'STAIR_E_GLASS', 'STAIR_W_GLASS',
  // D189 phase-1 finish pieces whose AABB is confined to the old stair zone
  // (z in [-20, -14.2]); hiding them never touches the bar, booths or stage.
  'M05 drilled garnet stair infill', 'Stair warm nosing diffuser',
];
const RETIRED_VISUAL_PREFIX: readonly string[] = [
  'PDR/STAIR_SOLID_STEP_', 'PDR/STAIR_SUPPORT_',
];
export const isRetiredStairVisual = (name: string): boolean =>
  RETIRED_VISUAL_EXACT.includes(name) || RETIRED_VISUAL_PREFIX.some(prefix => name.startsWith(prefix));

// The authored wall bays have four open portals. Only the retained landing
// thresholds still need trimming at the two upper connections.
const UPPER_CUT_NAMES = ['Landing threshold west', 'Landing threshold east'];
const UPPER_BOXES: readonly {lo: readonly number[]; hi: readonly number[]}[] = [
  {lo: [-14.10, 3.20, -23.20], hi: [-13.65, 6.60, -19.60]},
  {lo: [13.65, 3.20, -23.20], hi: [14.10, 6.60, -19.60]},
];

const DOOR_OPEN_ANGLE = 85 * Math.PI / 180;
const DOOR_SPEED = 2.1; // rad / s, ~0.7 s for a full swing
const DOOR_NEARBY_RADIUS = 3.4;
const DOOR_OPEN_TOLERANCE = 0.02;

const onDoorLevel = (position: ArrayLike<number>): boolean => position[1] >= 0 && position[1] < 2.7;
const inDoorSwing = (position: ArrayLike<number>): boolean => {
  const clearance = BODY.radius + BODY.skin;
  return onDoorLevel(position) && Math.abs(position[0]) <= DOOR_HINGE_X + clearance &&
    position[2] >= DOOR_HINGE_Z - clearance &&
    position[2] <= DOOR_HINGE_Z + DOOR_HINGE_X + clearance;
};

/** The two level portals were cut out of the phase-1 brick skins. The authored
 *  P2R_PORTAL_*_FRAME sits inside the wall thickness (x≈±14.34..±13.96) and is
 *  hidden by the skin at x≈±13.95, so a runtime frame is required. Engine
 *  z = -PORTAL_D. The jamb spans the full wall thickness and a 0.50 m
 *  trim band on each side of the 2.8 m clear opening; a dark graphite
 *  outer leaf keeps that wide band from reading as one oversized gold slab. */
const PORTAL_Z: readonly [number, number] = [-16.6, -13.8];
const PORTAL_TRIM_WIDTH = 0.50;        
const PORTAL_JAMB_X = 14.08;
const PORTAL_JAMB_THICK = 0.60;       // 13.78 .. 14.38, full wall thickness
const PORTAL_JAMB_GRAPHITE = 0.36;    // outer, wall-toned part of the band
const PORTAL_JAMB_BRONZE = 0.14;      // inner, readable bronze edge
const PORTAL_JAMB_HEIGHT = 3.10;      // up to the frame head
const PORTAL_LINTEL_BRONZE_TOP = 2.94;
const PORTAL_REVEAL_X = 13.755;
const PORTAL_REVEAL_THICK = 0.03;

// Connector clear span matches the enclosed Blender corridor.
const UPPER_Z: readonly [number, number] = [-22.4, -20.0];
const UPPER_HEAD = 6.40;
const UPPER_SILL = 3.35 + UPPER_DECK_RISE;

/** Separate street entrance: the outer front wall (z 3.60..3.85) has a real
 *  3.2 m opening at x∈[-1.6,1.6], but nothing beyond it. Looking straight out
 *  of the open AFTERIMAGE inner door therefore showed a plain white void, and
 *  a player walking out had no floor. This shallow vestibule adds a dark,
 *  readable exterior depth plus a real floor/side/back collider set. */
const VEST_Z: readonly [number, number] = [3.55, 7.20];
const VEST_X = 3.00;
const VEST_TOP = 3.10;

export interface EntranceDoorState {
  mounted: boolean;
  target: boolean;   // requested state: true = open
  open: boolean;     // fully open right now
  settled: boolean;  // animation reached the requested angle
  angle: number;     // current swing, radians
  leaves: number;         // glass door leaves
  skins: number;          // independently hinged legacy overlays, retired by the authored doors
  swingEntities: number;  // total entities following the swing
  frameSections: number;
  leafTriangles: {west: number; east: number};
  nearby: boolean;
  closingObstructed: boolean;
  /** true while the closed leaves must block the character controller. */
  blocking: boolean;
}

type Held = AssetHandle<'mesh' | 'material' | 'scene'>;

export interface Phase2Ring {
  suites: ReturnType<typeof mountSuiteDoors>;
  /** Re-scan the world for retired old-stair visuals. Call once every fitout
   *  owner has installed, because elevation/soffit spawns extra strips late. */
  hideRetiredVisuals(): number;
  /** Fit the surviving thresholds to the upper connectors. */
  cutUpperOpenings(): {entities: number; removed: number};
  /** Retire the legacy door fittings and mount the authored frame and hinged leaves.
   *  Call at the end of the fitout chain, after every finish owner has run. */
  mountEntranceDoors(): void;
  /** Stand a readable bronze jamb + amber reveal around both level portals. */
  mountPortalJambs(): number;
  /** Finish the upper connector jambs at the hall wall. */
  mountUpperJambs(): number;
  /** Build the shallow street vestibule beyond the separate outer entrance.
   *  Returns the runtime names that MUST be registered as static colliders. */
  mountStreetVestibule(): readonly string[];
  /** Request open / closed; the swing is animated by tickEntranceDoor(). */
  setEntranceDoor(open: boolean): EntranceDoorState;
  /** Advance the swing. Safe to call every frame; no-ops once settled. */
  tickEntranceDoor(dt: number, position?: ArrayLike<number>): void;
  /** Report the door state and whether the player is close enough to use it. */
  readEntranceDoor(position?: ArrayLike<number>): EntranceDoorState;
  dispose(): void;
  read(): {
    sceneNodes: number;
    renamed: number;
    hiddenOriginalStairs: number;
    hallWallBound: boolean;
    wallSlot: string;
    portalCut: {entities: number; removed: number};
    upperCut: {entities: number; removed: number};
    entranceDoor: EntranceDoorState;
    innerDoorFinishes: Awaited<ReturnType<typeof prepareInnerDoor>>['finishes'];
    portalJambs: number;
    upperJambs: number;
    streetVestibule: number;
    vestibuleColliders: readonly string[];
  };
}

export async function installPhase2Ring(
  world: World,
  assets: AssetRegistry,
  ringSceneGuid: string,
  innerDoorSceneGuid: string,
  innerFinishes: Readonly<Record<string,string>>,
): Promise<Phase2Ring> {
  const held: Held[] = [];
  const undo: (() => void)[] = [];
  const hiddenEntities = new Set<EntityHandle>();
  let sceneRoot: EntityHandle | null = null;
  let renamed = 0;
  let hiddenOriginalStairs = 0;

  const fail = (error: unknown): never => {
    while (undo.length) undo.pop()!();
    for (const handle of held) assets.release(handle).unwrap();
    throw error;
  };

  /** Idempotent, re-runnable late pass. Keeps every component attached, so the
   *  finish / elevation owners still see the slots they require. */
  const hideRetiredVisuals = (): number => {
    let added = 0;
    const rows = Array.from(world.query({read: [Name]}).unwrap(), row => ({
      entity: row.entity, name: row.get(Name).value,
    }));
    for (const row of rows) {
      if (!isRetiredStairVisual(row.name) || hiddenEntities.has(row.entity)) continue;
      const prior = world.get(row.entity, Visibility);
      const previous = prior.ok ? prior.value.state : undefined;
      // hall fitout may already own this entity's hidden state; do not write an
      // undo entry that would restore it as permanently hidden on teardown.
      if (previous === VisibilityStateValue.hidden) {
        hiddenEntities.add(row.entity);
        hiddenOriginalStairs++;
        continue;
      }
      if (prior.ok) world.set(row.entity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
      else world.addComponent(row.entity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
      undo.push(() => {
        if (previous === undefined) {
          if (world.hasComponent(row.entity, Visibility)) world.removeComponent(row.entity, Visibility).unwrap();
        } else world.set(row.entity, Visibility, {state: previous}).unwrap();
      });
      hiddenEntities.add(row.entity);
      hiddenOriginalStairs++;
      added++;
    }
    return added;
  };

  const upperCut = {entities: 0, removed: 0};
  const cutUpperOpenings = (): {entities: number; removed: number} => {
    const rows = Array.from(world.query({read: [Name, MeshFilter, GlobalTransform]}).unwrap(), row => ({
      entity: row.entity, name: row.get(Name).value,
      handle: row.get(MeshFilter).assetHandle,
      matrix: row.get(GlobalTransform).world,
    })).filter(row => UPPER_CUT_NAMES.includes(row.name));
    const replaced = new Map<AssetHandle<'mesh'>, AssetHandle<'mesh'>>();
    for (const row of rows) {
      let next = replaced.get(row.handle);
      if (next === undefined) {
        const mesh = readableMesh(assets.read(row.handle).unwrap() as MeshAsset);
        const position = mesh.attributes.position;
        if (!(position instanceof Float32Array) || !mesh.indices) {
          throw new Error('D189 phase 2 upper cut needs CPU positions on ' + row.name);
        }
        const m = row.matrix as Float32Array;
        const inside = (i: number): boolean => {
          const x = position[i * 3], y = position[i * 3 + 1], z = position[i * 3 + 2];
          const wx = m[0] * x + m[4] * y + m[8] * z + m[12];
          const wy = m[1] * x + m[5] * y + m[9] * z + m[13];
          const wz = m[2] * x + m[6] * y + m[10] * z + m[14];
          return UPPER_BOXES.some(box => wx >= box.lo[0] && wx <= box.hi[0] &&
            wy >= box.lo[1] && wy <= box.hi[1] && wz >= box.lo[2] && wz <= box.hi[2]);
        };
        const ids: number[] = [];
        const sections: MeshAsset['submeshes'][number][] = [];
        let removed = 0;
        for (const section of mesh.submeshes) {
          const start = ids.length;
          for (let k = section.indexOffset; k < section.indexOffset + section.indexCount; k += 3) {
            const tri = [mesh.indices[k], mesh.indices[k + 1], mesh.indices[k + 2]];
            if (tri.every(inside)) { removed++; continue; }
            ids.push(...tri);
          }
          if (ids.length > start) sections.push({...section, indexOffset: start, indexCount: ids.length - start});
        }
        if (removed > 0 && ids.length > 0) {
          next = assets.create({...mesh, indices: Uint32Array.from(ids), submeshes: sections}).unwrap() as AssetHandle<'mesh'>;
          held.push(next);
        } else next = row.handle;
        replaced.set(row.handle, next);
        upperCut.removed += removed;
      }
      if (next === row.handle) continue;
      world.set(row.entity, MeshFilter, {assetHandle: next}).unwrap();
      undo.push(() => world.set(row.entity, MeshFilter, {assetHandle: row.handle}).unwrap());
      upperCut.entities++;
    }
    return {...upperCut};
  };

  // --- D189 phase 2: open the AFTERIMAGE inner door for real -----------------
  let doorMounted = false;
  let doorTargetOpen = true;
  let doorAngle = DOOR_OPEN_ANGLE;
  let innerDoor: Awaited<ReturnType<typeof prepareInnerDoor>>;

  const doorIsOpen = () => doorAngle >= DOOR_OPEN_ANGLE - DOOR_OPEN_TOLERANCE;
  const readEntranceDoor = (position?: ArrayLike<number>): EntranceDoorState => ({
    mounted: doorMounted,
    target: doorTargetOpen,
    open: doorIsOpen(),
    settled: Math.abs(doorAngle - (doorTargetOpen ? DOOR_OPEN_ANGLE : 0)) < 1e-3,
    angle: doorAngle,
    leaves: doorMounted ? 2 : 0,
    skins: 0,
    swingEntities: doorMounted ? 2 : 0,
    frameSections: doorMounted ? innerDoor.sections : 0,
    leafTriangles: doorMounted ? {...innerDoor.triangles} : {west: 0, east: 0},
    nearby: doorMounted && position !== undefined && onDoorLevel(position) &&
      Math.hypot(position[0], position[2] - DOOR_HINGE_Z) <= DOOR_NEARBY_RADIUS,
    closingObstructed: position !== undefined && inDoorSwing(position),
    blocking: doorMounted && (!doorTargetOpen || !doorIsOpen()),
  });

  const setEntranceDoor = (open: boolean): EntranceDoorState => {
    if (!doorMounted) throw new Error('D189 phase 2 entrance door is not mounted');
    doorTargetOpen = open;
    return readEntranceDoor();
  };

  const tickEntranceDoor = (dt: number, position?: ArrayLike<number>): void => {
    if (!doorMounted) return;
    // Someone can approach the swept volume while the leaves are closing.
    if (!doorTargetOpen && doorAngle > 0 && position && inDoorSwing(position)) {
      doorTargetOpen = true;
    }
    const target = doorTargetOpen ? DOOR_OPEN_ANGLE : 0;
    const step = Math.min(Math.abs(target - doorAngle), DOOR_SPEED * Math.max(0, Math.min(0.1, dt)));
    if (step < 1e-5) return;
    doorAngle += Math.sign(target - doorAngle) * step;
    if (Math.abs(target - doorAngle) < 1e-4) doorAngle = target;
    innerDoor.pose(doorAngle);
  };

  const mountEntranceDoors = (): void => {
    if (doorMounted) return;
    innerDoor.retireOriginal();
    innerDoor.pose(doorAngle);
    doorMounted = true;
  };

  let portalJambsMounted = false;
  let portalJambCount = 0;
  let upperJambsMounted = false;
  let upperJambCount = 0;
  let vestibuleMounted = false;
  let vestibuleCount = 0;
  const vestibuleColliderNames: string[] = [];

  // Self-contained runtime materials. Reading a material handle back off an
  // instantiated GLB entity is unreliable (its slot can be an unresolved
  // reference) and a missing finish would fail the whole project startup.
  // Same Materials.standard pattern as installElevationAndSoffitLights. No
  // native PointLight / SpotLight / RectAreaLight is added: the 32-light
  // budget and the emissive-only ring lighting stay untouched.
  type Finishes = {bronze: AssetHandle<'material'>; amber: AssetHandle<'material'>;
    graphite: AssetHandle<'material'>; burgundy: AssetHandle<'material'>};
  let finishes: Finishes | null = null;
  const getFinishes = (): Finishes => {
    if (!finishes) {
      const bronze = assets.create(Materials.standard({
        baseColor: [0.48, 0.33, 0.16, 1], metallic: 0.82, roughness: 0.30,
        emissive: [0.18, 0.10, 0.03], emissiveIntensity: 0.6,
      })).unwrap();
      const amber = assets.create(Materials.standard({
        baseColor: [0.02, 0.015, 0.01, 1], metallic: 0.0, roughness: 0.40,
        emissive: [1.0, 0.55, 0.18], emissiveIntensity: 3.0,
      })).unwrap();
      const graphite = assets.create(Materials.standard({
        baseColor: [0.085, 0.09, 0.11, 1], metallic: 0.32, roughness: 0.62,
        emissive: [0.02, 0.02, 0.03], emissiveIntensity: 0.35,
      })).unwrap();
      const burgundy = assets.create(Materials.standard({
        baseColor: [0.20, 0.045, 0.065, 1], metallic: 0.15, roughness: 0.58,
        emissive: [0.06, 0.01, 0.02], emissiveIntensity: 0.5,
      })).unwrap();
      held.push(bronze, amber, graphite, burgundy);
      finishes = {bronze, amber, graphite, burgundy};
    }
    return finishes;
  };
  const spawnBox = (
    name: string, size: readonly [number, number, number],
    pos: readonly [number, number, number], mat: AssetHandle<'material'>,
    bucket: 'jamb' | 'upper' | 'vest', solid = false,
  ): void => {
    const geom = createBoxGeometry(size[0], size[1], size[2]).unwrap();
    const handle = assets.create(geom).unwrap();
    held.push(handle);
    const entity = world.spawn(
      {component: Name, data: {value: name}},
      {component: Transform, data: {pos: [...pos]}},
      {component: Layer, data: {value: 0}},
      {component: MeshFilter, data: {assetHandle: handle}},
      {component: MeshRenderer, data: {materials: geom.materialSlots.map(() => mat)}},
    ).unwrap();
    undo.push(() => world.despawn(entity).unwrap());
    if (bucket === 'jamb') portalJambCount++;
    else if (bucket === 'upper') upperJambCount++;
    else {
      vestibuleCount++;
      if (solid) vestibuleColliderNames.push(name);
    }
  };

  /** A portal cut through the brick skin alone reads as a hole in the wall.
   *  Each edge gets a dark graphite outer leaf (covering the 0.50 m over-clip
   *  band) and a thin bronze inner leaf, all across the full wall thickness,
   *  with an amber reveal exactly on the clear 2.8 m opening. Nothing here is
   *  a collider; the 24 registered ring solids stay as-is. */
  const mountPortalJambs = (): number => {
    if (portalJambsMounted) return portalJambCount;
    const f = getFinishes();
    const [z0, z1] = PORTAL_Z;
    const zc = (z0 + z1) / 2, zlen = z1 - z0;
    const h = PORTAL_JAMB_HEIGHT;
    const g = PORTAL_JAMB_GRAPHITE, b = PORTAL_JAMB_BRONZE;
    const lining = .008;
    for (const [side, tag] of [[-1, 'W'], [1, 'E']] as const) {
      const jx = side * PORTAL_JAMB_X, rx = side * PORTAL_REVEAL_X;
      const P = (n: string) => 'PDR/P2R_PORTAL_' + tag + '_' + n;
      // Left edge: outer band toward -z; right edge: outer band toward +z.
      spawnBox(P('JAMB_0_GRAPHITE'), [PORTAL_JAMB_THICK, h, g],
        [jx, h / 2, z0 - PORTAL_TRIM_WIDTH + g / 2], f.graphite, 'jamb');
      spawnBox(P('JAMB_0_BRONZE'), [PORTAL_JAMB_THICK, h, b + lining],
        [jx, h / 2, z0 - (b - lining) / 2], f.bronze, 'jamb');
      spawnBox(P('JAMB_1_BRONZE'), [PORTAL_JAMB_THICK, h, b + lining],
        [jx, h / 2, z1 + (b - lining) / 2], f.bronze, 'jamb');
      spawnBox(P('JAMB_1_GRAPHITE'), [PORTAL_JAMB_THICK, h, g],
        [jx, h / 2, z1 + PORTAL_TRIM_WIDTH - g / 2], f.graphite, 'jamb');
      // Lintel only over the clear opening; the tall jambs already cover the
      // over-clip bands up to 3.10 m.
      spawnBox(P('LINTEL'), [PORTAL_JAMB_THICK, PORTAL_LINTEL_BRONZE_TOP - 2.80 + lining, zlen - 2*lining],
        [jx, (2.80 + PORTAL_LINTEL_BRONZE_TOP) / 2, zc], f.bronze, 'jamb');
      spawnBox(P('LINTEL_UPPER'), [PORTAL_JAMB_THICK, h - PORTAL_LINTEL_BRONZE_TOP, zlen - 2*lining],
        [jx, (PORTAL_LINTEL_BRONZE_TOP + h) / 2, zc], f.graphite, 'jamb');
      for (const [i, z] of [z0, z1].entries()) {
        spawnBox(P('REVEAL_' + i), [PORTAL_REVEAL_THICK, 2.7375, 0.045],
          [rx, 1.38875, z], f.amber, 'jamb');
      }
      spawnBox(P('REVEAL_HEAD'), [PORTAL_REVEAL_THICK, 0.045, zlen + .045],
        [rx, 2.78, zc], f.amber, 'jamb');
    }
    portalJambsMounted = true;
    return portalJambCount;
  };

  const mountUpperJambs = (): number => {
    if (upperJambsMounted) return upperJambCount;
    const f = getFinishes();
    const thick = PORTAL_JAMB_THICK;
    for (const [side, tag] of [[-1, 'W'], [1, 'E']] as const) {
      const jx = side * PORTAL_JAMB_X, rx = side * PORTAL_REVEAL_X;
      const U = (n: string) => 'PDR/P2R_UPPER_' + tag + '_' + n;
      const [u0, u1] = UPPER_Z;
      const uzc = (u0 + u1) / 2, ulen = u1 - u0;
      const uh = UPPER_HEAD - UPPER_SILL;
      const uyc = (UPPER_SILL + UPPER_HEAD) / 2;
      const lining = 0.006;
      // Side bands butt against one another. The copper inner face sits
      // clear of the structural return to avoid coplanar reflections.
      spawnBox(U('JAMB_0_GRAPHITE'), [thick, uh, PORTAL_JAMB_GRAPHITE],
        [jx, uyc, u0 - PORTAL_TRIM_WIDTH + PORTAL_JAMB_GRAPHITE / 2], f.graphite, 'upper');
      spawnBox(U('JAMB_0_BRONZE'), [thick, uh, PORTAL_JAMB_BRONZE + lining],
        [jx, uyc, u0 - (PORTAL_JAMB_BRONZE - lining) / 2], f.bronze, 'upper');
      spawnBox(U('JAMB_1_BRONZE'), [thick, uh, PORTAL_JAMB_BRONZE + lining],
        [jx, uyc, u1 + (PORTAL_JAMB_BRONZE - lining) / 2], f.bronze, 'upper');
      spawnBox(U('JAMB_1_GRAPHITE'), [thick, uh, PORTAL_JAMB_GRAPHITE],
        [jx, uyc, u1 + PORTAL_TRIM_WIDTH - PORTAL_JAMB_GRAPHITE / 2], f.graphite, 'upper');
      spawnBox(U('LINTEL'), [thick, PORTAL_JAMB_BRONZE, ulen - 2 * lining],
        [jx, UPPER_HEAD - PORTAL_JAMB_BRONZE / 2, uzc], f.bronze, 'upper');
      spawnBox(U('HEAD_REVEAL'), [PORTAL_REVEAL_THICK, 0.045, ulen + .045],
        [rx, UPPER_HEAD - 0.0225, uzc], f.amber, 'upper');
      for (const [i, z] of [u0, u1].entries()) {
        spawnBox(U('REVEAL_' + i), [PORTAL_REVEAL_THICK, uh - .045, 0.045],
          [rx, uyc - .0225, z], f.amber, 'upper');
      }
    }
    upperJambsMounted = true;
    return upperJambCount;
  };

  /** Beyond the separate street entrance there used to be no geometry at all:
   *  looking straight through the open inner door showed a plain white void,
   *  and walking out left the capsule with no floor. A shallow dark vestibule
   *  gives the exterior real depth. Four of its boxes are returned so the pack
   *  can register them as native static trimesh colliders. */
  const mountStreetVestibule = (): readonly string[] => {
    if (vestibuleMounted) return vestibuleColliderNames;
    const f = getFinishes();
    const [z0, z1] = VEST_Z;
    const zc = (z0 + z1) / 2, zlen = z1 - z0;
    const h = VEST_TOP, w = VEST_X * 2 + 0.12;
    const P = (n: string) => 'PDR/P2R_VEST_' + n;
    spawnBox(P('FLOOR'), [w, 0.04, zlen], [0, -0.02, zc], f.graphite, 'vest', true);
    for (const [side, tag] of [[-1, 'W'], [1, 'E']] as const) {
      spawnBox(P('WALL_' + tag), [0.12, h, zlen],
        [side * (VEST_X + 0.06), h / 2, zc], f.graphite, 'vest', true);
      spawnBox(P('GUIDE_' + tag), [0.035, 0.05, zlen - 0.30],
        [side * (VEST_X - 0.02), 0.18, zc], f.amber, 'vest');
      spawnBox(P('PILASTER_' + tag), [0.06, 2.50, 0.06],
        [side * (VEST_X - 0.05), 1.55, z1 - 0.28], f.bronze, 'vest');
    }
    spawnBox(P('BACK'), [w, h, 0.12], [0, h / 2, z1 + 0.06], f.burgundy, 'vest', true);
    spawnBox(P('CEILING'), [w, 0.08, zlen], [0, h + 0.04, zc], f.graphite, 'vest');
    vestibuleMounted = true;
    return vestibuleColliderNames;
  };

  try {
    // 1. Formally imported scene. Mesh nodes are already in Y-up metres.
    const ringAsset = (await assets.load(assets.parseGuid(ringSceneGuid), 'scene')).unwrap();
    held.push(ringAsset);
    sceneRoot = assets.instantiate(ringAsset, world).unwrap();
    undo.push(() => { if (sceneRoot !== null) worldDespawnScene(world, sceneRoot!).unwrap(); });

    // 2. Rename only the new nodes; original architecture keeps every name.
    const nameRows = Array.from(world.query({read: [Name]}).unwrap(), row => ({
      entity: row.entity, name: row.get(Name).value,
    }));
    for (const row of nameRows) {
      if (!row.name.startsWith('P2R_')) continue;
      world.set(row.entity, Name, {value: RUNTIME_PREFIX + row.name}).unwrap();
      undo.push(() => world.set(row.entity, Name, {value: row.name}).unwrap());
      renamed++;
    }
    let meshCount = 0;
    for (const row of world.query({read: [Name, MeshFilter]}).unwrap()) {
      if (row.get(Name).value.startsWith(RUNTIME_PREFIX + 'P2R_')) meshCount++;
    }
    if (meshCount !== RING_MESH_COUNT) {
      throw new Error(`D189 phase 2 expected ${RING_MESH_COUNT} ring-scene mesh nodes, got ${meshCount}`);
    }

    // Bind HDR intensities on the imported lens materials in scene-linear units.
    // The gallery optics carry their own HDR intensities in the imported materials.
    // These two retained fixtures use the commissioning levels from the earlier fitout.
    const lensProfiles: {guid:string; values:Record<string,number|number[]>}[] = [
      {guid:'020275e2-b9fb-5d6c-b292-8a0e086a8ab8',values:{emissive:[1,.71,.40],emissiveIntensity:5.0}},
      {guid:'c02c30a0-4c8c-5ebe-b9e6-4c4bc1e4c9fb',values:{emissive:[1,.72,.42],emissiveIntensity:9.2}},
      // Glass over the two touch surfaces retains the original UI and emissive maps.
      {guid:'b89c3ea0-0d41-5f5a-8fb5-4cb1cb5d3c79',values:{roughness:.24,metallic:.02}},
      {guid:'440d9767-cc4a-5f8a-9e5a-fbf9b1b2718e',values:{roughness:.24,metallic:.02}},
    ];
    for(const {guid,values} of lensProfiles){
      const lens=(await assets.load(assets.parseGuid(guid),'material')).unwrap();
      const original={...assets.read(lens).unwrap().values};
      assets.update(lens,{values:{...original,...values}}).unwrap();
      undo.push(()=>{assets.update(lens,{values:original}).unwrap();assets.release(lens).unwrap();});
    }
    innerDoor = await prepareInnerDoor(world, assets, innerDoorSceneGuid, innerFinishes);
    undo.push(innerDoor.dispose);
    const suites=mountSuiteDoors(world,assets);

    // 3. Hide the four GLB flights now; the late pass in the pack repeats this
    //    for the solid-step / support strips spawned by elevation/soffit.
    hideRetiredVisuals();

    // The hall asset owns the wall and its four portal openings from load time.
    let wallSlot: string | undefined;
    for (const row of world.query({read: [Name, MeshFilter]}).unwrap()) {
      if (row.get(Name).value !== 'ARCH_WALLS_WEN') continue;
      wallSlot = assets.read(row.get(MeshFilter).assetHandle).unwrap().materialSlots[0]?.slotName;
      break;
    }
    if (wallSlot !== 'WB015_M_WALL_NAVY') throw new Error('Unexpected structural wall material');

    return {
      suites,
      hideRetiredVisuals,
      cutUpperOpenings,
      mountEntranceDoors,
      mountPortalJambs,
      mountUpperJambs,
      mountStreetVestibule,
      setEntranceDoor,
      tickEntranceDoor,
      readEntranceDoor,
      dispose() {
        while (undo.length) undo.pop()!();
        for (const handle of held) assets.release(handle).unwrap();
      },
      read: () => ({sceneNodes: renamed, renamed, hiddenOriginalStairs,
        hiddenRetiredVisuals: hiddenOriginalStairs, hallWallBound: true, wallSlot,
        portalCut: {entities: 0, removed: 0}, upperCut: {...upperCut},
        entranceDoor: readEntranceDoor(), innerDoorFinishes: innerDoor.finishes, portalJambs: portalJambCount,
        upperJambs: upperJambCount,
        streetVestibule: vestibuleCount, vestibuleColliders: [...vestibuleColliderNames]}),
    };
  } catch (error) {
    return fail(error);
  }
}
