/**
 * Step 2 Black Sapphire (宝石青) Foyer Overhaul:
 *   1. Column-free exposed forged-steel & rebar Warren truss skybridge
 *      (`SF_BRIDGE_TRUSS` + `SF_BRIDGE_BALUSTRADE`), retiring all 4 ugly floor
 *      columns (`ARCH_PYLONS`, `Bridge portal pier`, and the 2 `z = -20` columns
 *      of `ARCH_COLUMNS`), legacy soffit boxes/strips, and base LED rings while
 *      keeping `ARCH_UPPER_DECK` (y = 3.65 m) 100% walkable.
 *   2. Redesigned West Foyer High-Roller Black Sapphire Casino Lounge
 *      (`SF_CASINO_PLINTH`, `SF_CASINO_FEATURE_WALL`, `SF_CASINO_BANQUETTE`,
 *      `SF_CASINO_TABLES`, `SF_CASINO_CHANDELIERS`), retiring legacy
 *      `PDR/P2R_CLUB_*`, `Portrait lounge plinth`, clashing pink `Portrait glass`
 *      / `Photographic lightbox`, and West hanging opal pendants.
 *   3. Black Sapphire `AFTERIMAGE` Entrance Portal & South Foyer Wall
 *      (`SF_ENTRANCE_PORTAL`, `SF_SOUTH_FOYER_WALL`), retiring the legacy
 *      `PDR/INNER_DOOR_FRAME`, flat red brick dado on South/West walls, and
 *      pasted vent louvers while keeping openable `PDR/INNER_DOOR_W` /
 *      `PDR/INNER_DOOR_E` glass doors 100% intact.
 *
 * Editable Blender source:
 *   art-source/pdr-step2-sapphire-foyer/build_sapphire_foyer.py
 *   -> PDR-Step2-Sapphire-Foyer.blend -> assets/PDR-Step2-Sapphire-Foyer.glb
 */
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import type {AssetHandle, MeshAsset} from '@forgeax/engine/types';
import {MeshFilter, MeshRenderer, RectAreaLight, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {GlobalTransform, Name, Transform, worldDespawnScene} from '@forgeax/engine/scene';
import {readableMesh} from './pdr-mesh-channels';

export const SAPPHIRE_FOYER_SCENE_GUID = '01a21b34-64fc-778c-a42d-5fff1de5bf08';
export const SAPPHIRE_FOYER_SAMPLER_GUID = '01a21b34-64fd-70ca-bb73-faa3eec4fe03';

export const SAPPHIRE_FOYER_SOLID_COLLIDERS: readonly string[] = [
  'SF_CASINO_PLINTH',
  'SF_CASINO_BANQUETTE',
  'SF_CASINO_TABLES',
  'SF_BRIDGE_BALUSTRADE',
  'SF_ENTRANCE_PORTAL',
];

export const SAPPHIRE_FOYER_RETIRED_COLLIDERS: readonly string[] = [
  'ARCH_PYLONS',
  'Bridge portal pier',
  'Portal lintel',
  'RAIL_BRIDGE_NORTH',
  'RAIL_DECK_SOUTH',
  'RAIL_GAL_W',
  'RAIL_GAL_E',
  'Portrait lounge plinth',
  'PDR/P2R_CLUB_ROULETTE_A_BASE',
  'PDR/P2R_CLUB_ROULETTE_A_CARCASS',
  'PDR/P2R_CLUB_ROULETTE_B_BASE',
  'PDR/P2R_CLUB_ROULETTE_B_CARCASS',
  'PDR/P2R_CLUB_SERVICE_FEET',
  'PDR/P2R_CLUB_SERVICE_CUIRASS',
  'PDR/P2R_CLUB_FOYER_WAINSCOT_BACK',
];

const RETIRED_EXACT_VISUALS = new Set<string>([
  // Bridge columns, portal piers, old bearings, soffit beams, and old railings
  'ARCH_PYLONS',
  'Bridge portal pier',
  'Portal lintel',
  'Portal lintel reveal',
  'Portal illuminated reveal',
  'Bridge column bearing',
  'Bridge column bearing cap',
  'Bridge joist flanges',
  'Bridge supporting webs',
  'RAIL_BRIDGE_NORTH',
  'RAIL_DECK_SOUTH',
  'RAIL_GAL_W',
  'RAIL_GAL_E',
  'PDR/SOFFIT_BRIDGE_STRIP_0',
  'PDR/SOFFIT_BRIDGE_STRIP_1',
  'PDR/SOFFIT_BRIDGE_BEAM_SOUTH',
  'PDR/SOFFIT_BRIDGE_BEAM_NORTH',
  // Legacy West casino plinth, coves, and clashing pink portrait lightbox
  'Portrait lounge plinth',
  'Lounge cove carrier',
  'Lounge cove diffuser',
  'Lounge cove shielding lip',
  'Portrait glass',
  'Portrait glass.001',
  'Photographic lightbox',
  'Portrait edge fastener',
  'Portrait folded jamb',
  'Portrait folded rail',
  'Portrait lower gasket',
  'Portrait head wash',
  'Portrait head wash diffuser',
  'Portrait head wash hood',
  // Legacy South entrance surround & flat pasted vents (keep openable INNER_DOOR_W / E!)
  'PDR/INNER_DOOR_FRAME',
  'Entrance service bezel',
  'Stamped vent louvers',
  // Retire legacy skinny white hanging pendants over East bar (replaced by symmetric 2x Black Sapphire chandeliers)
  'Opal pendant envelopes',
  'Pendant cable',
  'Pendant ferrule',
]);

const RETIRED_PREFIXES = [
  'PDR/P2R_CLUB_FOYER_',
  'PDR/P2R_CLUB_ROULETTE_',
  'PDR/P2R_CLUB_SERVICE_',
  'Portrait ',
  'Lounge cove',
] as const;

export function isRetiredSapphireFoyerVisual(name: string): boolean {
  return RETIRED_EXACT_VISUALS.has(name) || RETIRED_PREFIXES.some(prefix => name.startsWith(prefix));
}

type ClipRule = {
  readonly name: string;
  readonly updateCollisionSource?: boolean;
  readonly shouldDrop: (wx: number, wy: number, wz: number) => boolean;
};

const CLIP_RULES: readonly ClipRule[] = [
  // Drop ONLY the 2 front bridge-edge columns at z = -20.0 (x = ±10.55), keeping all stage/dance-floor columns (z <= -26.9)
  {
    name: 'ARCH_COLUMNS',
    updateCollisionSource: true,
    shouldDrop: (_wx, _wy, wz) => wz > -22.62,
  },
  // Drop white floor base LED rings under the retired bridge columns & pylons (z > -22.62)
  {
    name: 'WB018_BASE_LED_LINES',
    shouldDrop: (_wx, _wy, wz) => wz > -22.62,
  },
  // Drop ONLY the transverse bridge fascia beams inside z > -22.65 (our SF_BRIDGE_TRUSS + SF_BRIDGE_BALUSTRADE replace them)
  {
    name: 'ARCH_DECK_BEAMS_FASCIA',
    shouldDrop: (_wx, _wy, wz) => wz > -22.65,
  },
  // Drop the orphaned center ceiling chandelier rosette (`x ≈ 0, z ≈ -9.50`) while keeping the 2 West Casino rosettes (`x ≈ -9.45`)
  {
    name: 'ARCH_ROOF_BEAMS',
    shouldDrop: wx => wx > -4.0,
  },
];

type Vec3 = [number, number, number];

export async function installStep2SapphireFoyer(
  world: World,
  assets: AssetRegistry,
  sceneGuid: string,
  hallCollisionSources?: Map<number, AssetHandle<'mesh'>>,
) {
  const undo: Array<() => void> = [];
  const heldMeshes: Array<AssetHandle<'mesh'>> = [];
  const retiredRenderers = new Set<string>();
  const clippedSummary: Array<{name: string; droppedTris: number; keptTris: number}> = [];
  const lightEntities: EntityHandle[] = [];
  let loadedScene: AssetHandle<'scene'> | null = null;
  let sceneRoot: EntityHandle | null = null;

  const dispose = () => {
    while (undo.length) undo.pop()!();
    for (const entity of lightEntities) world.despawn(entity).unwrap();
    lightEntities.length = 0;
    if (sceneRoot !== null) {
      worldDespawnScene(world, sceneRoot).unwrap();
      sceneRoot = null;
    }
    if (loadedScene !== null) {
      assets.release(loadedScene).unwrap();
      loadedScene = null;
    }
    for (const handle of heldMeshes) assets.release(handle).unwrap();
    heldMeshes.length = 0;
  };

  try {
    // 1. Hide legacy bridge pillars, soffit beams, West casino props, and South door surround
    // Snapshot entity list first so addComponent(Visibility) does not invalidate query iteration.
    const namedRows = Array.from(world.query({read: [Name]}).unwrap(), row => ({
      entity: row.entity,
      name: row.get(Name).value,
    }));
    for (const {entity, name} of namedRows) {
      if (!isRetiredSapphireFoyerVisual(name)) continue;
      retiredRenderers.add(name);
      const before = world.get(entity, Visibility);
      const prevState = before.ok ? before.value.state : VisibilityStateValue.inherited;
      const existed = before.ok;
      if (existed) {
        world.set(entity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
      } else {
        world.addComponent(entity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
      }
      undo.push(() => {
        world.set(entity, Visibility, {state: prevState}).unwrap();
      });
    }

    // 2. Surgically clip partial legacy meshes (front 2 columns of ARCH_COLUMNS, West pendants)
    const clipByName = new Map(CLIP_RULES.map(rule => [rule.name, rule]));
    const rows = Array.from(world.query({read: [Name, MeshFilter]}).unwrap(), row => {
      const gt = world.get(row.entity, GlobalTransform);
      return {
        entity: row.entity,
        name: row.get(Name).value,
        handle: row.get(MeshFilter).assetHandle,
        matrix: gt.ok ? (gt.value.world as Float32Array) : null,
      };
    });

    for (const row of rows) {
      const rule = clipByName.get(row.name);
      if (!rule) continue;
      const mesh = readableMesh(assets.read(row.handle).unwrap() as MeshAsset);
      const position = mesh.attributes.position;
      if (!(position instanceof Float32Array) || !mesh.indices) continue;

      const m = row.matrix;
      const vertexDrops = (i: number): boolean => {
        const x = position[i * 3], y = position[i * 3 + 1], z = position[i * 3 + 2];
        if (!m) return rule.shouldDrop(x, y, z);
        const wx = m[0] * x + m[4] * y + m[8] * z + m[12];
        const wy = m[1] * x + m[5] * y + m[9] * z + m[13];
        const wz = m[2] * x + m[6] * y + m[10] * z + m[14];
        return rule.shouldDrop(wx, wy, wz);
      };

      const ids: number[] = [];
      const sections: MeshAsset['submeshes'][number][] = [];
      let droppedTris = 0;
      let keptTris = 0;
      for (const section of mesh.submeshes) {
        const start = ids.length;
        for (let k = section.indexOffset; k < section.indexOffset + section.indexCount; k += 3) {
          const a = mesh.indices[k], b = mesh.indices[k + 1], c = mesh.indices[k + 2];
          if (vertexDrops(a) && vertexDrops(b) && vertexDrops(c)) {
            droppedTris++;
            continue;
          }
          ids.push(a, b, c);
          keptTris++;
        }
        if (ids.length > start) {
          sections.push({...section, indexOffset: start, indexCount: ids.length - start});
        }
      }
      if (droppedTris === 0) continue;
      if (ids.length === 0) {
        retiredRenderers.add(row.name);
        const before = world.get(row.entity, Visibility);
        const prevState = before.ok ? before.value.state : VisibilityStateValue.inherited;
        if (before.ok) world.set(row.entity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
        else world.addComponent(row.entity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
        undo.push(() => world.set(row.entity, Visibility, {state: prevState}).unwrap());
        clippedSummary.push({name: row.name, droppedTris, keptTris: 0});
        continue;
      }

      const next = assets.create({
        ...mesh,
        indices: Uint32Array.from(ids),
        submeshes: sections,
        cardLayout: undefined,
        distanceField: undefined,
      }).unwrap() as AssetHandle<'mesh'>;
      heldMeshes.push(next);
      world.set(row.entity, MeshFilter, {assetHandle: next}).unwrap();
      undo.push(() => world.set(row.entity, MeshFilter, {assetHandle: row.handle}).unwrap());

      if (rule.updateCollisionSource && hallCollisionSources) {
        const prevSource = hallCollisionSources.get(row.entity);
        hallCollisionSources.set(row.entity, next);
        undo.push(() => {
          if (prevSource !== undefined) hallCollisionSources.set(row.entity, prevSource);
          else hallCollisionSources.delete(row.entity);
        });
      }
      // Mirror the 2 sculpted champagne-bronze ceiling rosettes (`ARCH_ROOF_BEAMS`: `[-9.45, y, -4.45/-9.15]`)
      // onto the 2 symmetric East Bar chandeliers (`[+9.45, y, -6.45/-11.15]`) via pure translation `[+18.90, 0, -2.00]`!
      if (row.name === 'ARCH_ROOF_BEAMS' && world.hasComponent(row.entity, MeshRenderer)) {
        const mats = Array.from(world.get(row.entity, MeshRenderer).unwrap().materials);
        const eastRosettes = world.spawn(
          {component: Name, data: {value: 'PDR/SF_EAST_BAR_CHANDELIER_ROSETTES'}},
          {component: Transform, data: {pos: [18.90, 0.0, -2.00], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
          {component: GlobalTransform, data: {}},
          {component: MeshFilter, data: {assetHandle: next}},
          {component: MeshRenderer, data: {materials: mats}},
        ).unwrap();
        undo.push(() => world.despawn(eastRosettes).unwrap());
      }
      clippedSummary.push({name: row.name, droppedTris, keptTris});
    }

    // 3. Instantiate the Black Sapphire Foyer high-poly scene
    loadedScene = (await assets.load(assets.parseGuid(sceneGuid), 'scene')).unwrap();
    const inst = assets.instantiate(loadedScene, world);
    if (!inst.ok) throw inst.error;
    sceneRoot = inst.value;
  } catch (err) {
    dispose();
    throw err;
  }

  // 4. Deferred architectural light mount: must run AFTER installFixedLighting()
  // and renderer.setProfile({ lightCount: 256 }) so the 32-light original hall
  // allocation check stays untouched.
  const mountLights = () => {
    if (lightEntities.length > 0) return;
    const mountLight = (
      name: string,
      pos: Vec3,
      width: number,
      height: number,
      intensity: number,
      color: Vec3,
      range: number,
      quat: [number, number, number, number],
    ) => {
      const entity = world.spawn(
        {component: Name, data: {value: name}},
        {component: Transform, data: {pos, quat, scale: [1, 1, 1]}},
        {component: RectAreaLight, data: {width, height, intensity, color, range}},
      ).unwrap();
      lightEntities.push(entity);
    };

    // ForgeaX RectAreaLight emits along local +Z (so Rx(+pi/2) -> -Y down, Rx(-pi/2) -> +Y up, Ry(-pi/2) -> -X west, identity -> +Z south)
    const downQuat: [number, number, number, number] = [Math.sin(Math.PI / 4), 0, 0, Math.cos(Math.PI / 4)];
    const upQuat: [number, number, number, number] = [Math.sin(-Math.PI / 4), 0, 0, Math.cos(-Math.PI / 4)];
    const westQuat: [number, number, number, number] = [0, Math.sin(-Math.PI / 4), 0, Math.cos(-Math.PI / 4)];
    const southQuat: [number, number, number, number] = [0, 0, 0, 1];

    // Warm champagne grazing upward along the exposed forged-steel & rebar under-bridge Warren truss
    mountLight('PDR_SF_BRIDGE_TRUSS_GLOW_W', [-6.5, 2.15, -21.20], 9.0, 1.4, 9.5, [1.0, 0.72, 0.42], 6.5, upQuat);
    mountLight('PDR_SF_BRIDGE_TRUSS_GLOW_E', [6.5, 2.15, -21.20], 9.0, 1.4, 9.5, [1.0, 0.72, 0.42], 6.5, upQuat);
    // Warm architectural wash across the Black Sapphire casino hammered bronze sunburst feature wall (width spans Z = 8.8 m)
    mountLight('PDR_SF_CASINO_WALL_GRAZE', [-11.8, 3.65, -6.80], 8.8, 1.8, 12.5, [1.0, 0.76, 0.48], 7.0, westQuat);
    // Symmetric East Bar Black Sapphire Crystal Chandeliers (`x = +9.45`, matching West Casino `PDR_CASINO_FIRST/SECOND`)
    mountLight('PDR_SF_BAR_CHANDELIER_1', [9.45, 4.72, -6.45], 1.45, 1.45, 52, [1.0, 0.72, 0.42], 8.5, downQuat);
    mountLight('PDR_SF_BAR_CHANDELIER_2', [9.45, 4.72, -11.15], 1.45, 1.45, 52, [1.0, 0.72, 0.42], 8.5, downQuat);
    // South entrance AFTERIMAGE portal warm wash (aimed +Z onto z = 0 portal & honed mineral wall)
    mountLight('PDR_SF_PORTAL_WASH', [0.0, 3.15, -2.35], 5.2, 1.6, 11.0, [1.0, 0.75, 0.46], 6.5, southQuat);
  };

  const spawnedNames = Array.from(world.query({read: [Name, MeshFilter]}).unwrap(), row => row.get(Name).value)
    .filter(name => name.startsWith('SF_'))
    .sort();

  return {
    solidColliderNames: SAPPHIRE_FOYER_SOLID_COLLIDERS,
    retiredColliderNames: SAPPHIRE_FOYER_RETIRED_COLLIDERS,
    retiredRenderers,
    mountLights,
    read: () => ({
      source: 'art-source/pdr-step2-sapphire-foyer/PDR-Step2-Sapphire-Foyer.blend -> assets/PDR-Step2-Sapphire-Foyer.glb',
      spawnedNames,
      clipped: clippedSummary,
      retiredCount: retiredRenderers.size,
      solidColliders: [...SAPPHIRE_FOYER_SOLID_COLLIDERS],
      retiredColliders: [...SAPPHIRE_FOYER_RETIRED_COLLIDERS],
      lights: lightEntities.map(e => world.get(e, Name).unwrap().value),
    }),
    dispose,
  };
}
