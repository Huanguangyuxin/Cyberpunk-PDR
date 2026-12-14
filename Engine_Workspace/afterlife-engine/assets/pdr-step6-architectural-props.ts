/**
 * Step 6 Full-Club High-Poly Architectural, Sensor Door & VIP Suite Replacement Integration (`v30`):
 *
 * Editable Blender 5.2.3 master:
 *   `art-source/pdr-step6-architectural-props/build_step6_props.py`
 *   -> `art-source/pdr-step6-architectural-props/PDR-Step6-Architectural-Props.blend`
 *   -> `assets/PDR-Step6-Architectural-Props.glb` (`214,780` tris, `23` meshes, `max |n·t| = 0.0000001`)
 *
 * Replaces ALL remaining TypeScript procedurally-coded low-poly boxes/extrusions AND
 * legacy primitive-box GLB props across the nightclub, including the automatic sensor
 * sliding doors (`感应门` + overhead mmWave/IR sensors) and all low-poly VIP suite interiors:
 *   1. `S6_STREET_VESTIBULE_SHELL`   — Street entrance vestibule + arrival portal & 8 fan-relief panels
 *   2. `S6_SIDE_PORTAL_FRAMES`       — 4x 1F & 2F corridor louvered metal portal casings
 *   3. `S6_ENTRANCE_THRESHOLD`       — Grooved bronze/gunmetal entrance saddle with countersunk screws
 *   4. `S6_STAGE_TRUSS_CLAMPS`       — Dual CNC half-coupler truss clamps & safety cables at `[±2.20, 5.155, -39.60]`
 *   5. `S6_MIRROR_MOUNT_STAGE`       — True `[1,1,1]` finned rotary motor & truss mount on main stage
 *   6. `S6_MIRROR_MOUNT_VIP`         — 4x 2F VIP fluted bronze ceiling canopy, stem & motor bell mounts
 *   7. `S6_SUITE_DOOR_LEAF`          — 8x high-poly 3D fluted-reeded-glass & sunburst-bronze automatic pocket doors
 *   8. `S6_SUITE_PORTAL_ARCHITRAVES` — 4x suite sensor doorway portals + 8x overhead mmWave/IR automatic sensors
 *   9. `S6_SUITE_MEDIA_CONSOLES`     — 4x outer-suite fluted walnut/obsidian media credenzas + vacuum-tube Hi-Fi decks
 *  10. `S6_SUITE_INTERIOR_FURNITURE` — 4x channel-tufted bull-hide sofas + velvet pillows, 4x obsidian/brass coffee
 *                                      tables + crystal whiskey decanters & celadon tea sets, 2x executive walnut/obsidian
 *                                      desks + banker lamps & cyber-slates, 8x reference bookshelf studio monitors, &
 *                                      4x tiered crystal ceiling pendants (`W04, W01, E01, E04`)
 *  11. `S6_2F_VIP_PORTALS_AND_DOORS` — 4x 2F VIP room louvered bronze portals + open quilted-leather acoustic doors
 *  12. `S6_BAR_BACKBAR_AND_PREP`     — Illuminated 4-tier backbar, stainless prep island, shaker, jigger & crystal dashers
 *  13. `S6_PERIMETER_WALL_CLOSURES`  — Full-club perimeter corner pilasters, belt courses & baseboard closures
 *  14. `S6_HOLO_DIGIT_0`..`9`        — 10 sculpted 3D dual-layer optical numerals for roulette displays
 */
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {Layer, MeshFilter, MeshRenderer, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform, worldDespawnScene} from '@forgeax/engine/scene';
import type {AssetHandle, MaterialValue, MeshAsset} from '@forgeax/engine/types';
import {readableMesh} from './pdr-mesh-channels';
import {partitionEntityIntoRingWings} from './pdr-ring-wing-partition';
import type {mountSuiteDoors} from './pdr-suite-doors';

export const STEP6_SCENE_GUID = '01a23b7c-5d89-7a59-bb06-699004b21ece';
export const STEP6_SAMPLER_GUID = '01a23b7c-5d89-7a59-bb06-69932aa0eac4';
export const STEP6_MIRROR_MOUNT_STAGE_GUID = '01a23b7c-5d89-7a59-bb06-697794fac922';
export const STEP6_MIRROR_MOUNT_VIP_GUID = '01a23b7c-5d89-7a59-bb06-6978511f9c19';
export const STEP6_SUITE_DOOR_LEAF_GUID = '01a23b7c-5d89-7a59-bb06-697c35dc7eb5';
export const STEP6_SUITE_PORTAL_ARCHITRAVES_GUID = '01a23f5f-99d7-72b3-9040-9bfe4ddbe721';
export const STEP6_SUITE_INTERIOR_FURNITURE_GUID = '01a23f5f-99d6-74f6-b90e-73337fa36419';

export const STEP6_HOLO_DIGIT_GUIDS = [
  '01a23b7c-5d89-7a59-bb06-696dff71e4eb', // 0
  '01a23b7c-5d89-7a59-bb06-696e200a126e', // 1
  '01a23b7c-5d89-7a59-bb06-696f03f10a5e', // 2
  '01a23b7c-5d89-7a59-bb06-6970f48f0c39', // 3
  '01a23b7c-5d89-7a59-bb06-69717e7d0af0', // 4
  '01a23b7c-5d89-7a59-bb06-6972b2894d01', // 5
  '01a23b7c-5d89-7a59-bb06-697339694164', // 6
  '01a23b7c-5d89-7a59-bb06-6974f459490b', // 7
  '01a23b7c-5d89-7a59-bb06-6975027a9094', // 8
  '01a23b7c-5d89-7a59-bb06-69764b6d13e8', // 9
] as const;

/** World-placed Step 6 architectural & suite high-poly assemblies kept active on Layer 0. */
export const STEP6_WORLD_PLACED_NODES = [
  'S6_V61_VIP1__WING_WEST',
  'S6_V61_VIP1__WING_EAST',
  'S6_V61_VIP2__WING_WEST',
  'S6_V61_VIP2__WING_EAST',
  'S6_V61_MEP__WING_WEST',
  'S6_V61_MEP__WING_EAST',
  'S6_V61_MEP__WING_FRONT',
  'S6_V61_MEP__WING_REAR',
  'S6_V61_TRIM__WING_WEST',
  'S6_V61_TRIM__WING_EAST',
  'S6_V61_TRIM__WING_FRONT',
  'S6_V61_TRIM__WING_REAR',
  'S6_STREET_VESTIBULE_SHELL',
  'S6_SIDE_PORTAL_FRAMES',
  'S6_ENTRANCE_THRESHOLD',
  'S6_STAGE_TRUSS_CLAMPS',
  'S6_SUITE_PORTAL_ARCHITRAVES',
  'S6_SUITE_MEDIA_CONSOLES',
  'S6_SUITE_INTERIOR_FURNITURE',
  'S6_2F_VIP_PORTALS_AND_DOORS',
  'S6_BAR_BACKBAR_AND_PREP',
  'S6_PERIMETER_WALL_CLOSURES',
] as const;

/** Template donor nodes inside `PDR-Step6-Architectural-Props.glb` despawned after extracting handles. */
const STEP6_DONOR_TEMPLATE_NODES = new Set<string>([
  'S6_MIRROR_MOUNT_STAGE',
  'S6_MIRROR_MOUNT_VIP',
  'S6_SUITE_DOOR_LEAF',
  'S6_HOLO_DIGIT_0',
  'S6_HOLO_DIGIT_1',
  'S6_HOLO_DIGIT_2',
  'S6_HOLO_DIGIT_3',
  'S6_HOLO_DIGIT_4',
  'S6_HOLO_DIGIT_5',
  'S6_HOLO_DIGIT_6',
  'S6_HOLO_DIGIT_7',
  'S6_HOLO_DIGIT_8',
  'S6_HOLO_DIGIT_9',
]);

/** New high-poly static trimesh colliders registered before `fitoutReady = true`. */
export const STEP6_SOLID_COLLIDER_NAMES = [
  'S6_STREET_VESTIBULE_SHELL',
  'S6_SUITE_PORTAL_ARCHITRAVES',
  'S6_SUITE_MEDIA_CONSOLES',
  'S6_SUITE_INTERIOR_FURNITURE',
  'S6_2F_VIP_PORTALS_AND_DOORS',
  'S6_BAR_BACKBAR_AND_PREP',
  'S6_PERIMETER_WALL_CLOSURES',
] as const;

/** Legacy low-poly colliders replaced by `STEP6_SOLID_COLLIDER_NAMES` (hall + Phase-2 suite furniture). */
export const STEP6_RETIRED_COLLIDER_NAMES = [
  'BAR_BACK_BAR',
  'BAR_WORK_SURFACE',
  'VIP_E1_DOOR_LEAF',
  'VIP_E2_DOOR_LEAF',
  'VIP_W1_DOOR_LEAF',
  'VIP_W2_DOOR_LEAF',
  'PDR/P2R_VIP_W04_OTTOMAN_PLINTH',
  'PDR/P2R_VIP_W04_TEA_TOP',
  'PDR/P2R_VIP_W01_OTTOMAN_PLINTH',
  'PDR/P2R_VIP_W01_RETURN_PLINTH',
  'PDR/P2R_VIP_W01_TEA_TOP',
  'PDR/P2R_VIP_W01_DESK_CARCASS',
  'PDR/P2R_VIP_E01_OTTOMAN_PLINTH',
  'PDR/P2R_VIP_E01_TEA_TOP',
  'PDR/P2R_VIP_E04_OTTOMAN_PLINTH',
  'PDR/P2R_VIP_E04_RETURN_PLINTH',
  'PDR/P2R_VIP_E04_TEA_TOP',
  'PDR/P2R_VIP_E04_DESK_CARCASS',
] as const;

/** Shared-GLB hall entities held by earlier finish/elevation owners: detach their renderers cleanly. */
export const STEP6_RETIRED_RENDERER_NAMES = [
  'BAR_BACK_BAR',
  'BAR_WORK_SURFACE',
  'VIP_E1_DOOR_LEAF',
  'VIP_E2_DOOR_LEAF',
  'VIP_W1_DOOR_LEAF',
  'VIP_W2_DOOR_LEAF',
] as const;

/** Unreferenced low-poly bar tools & Phase-2 suite furniture/speaker entities safe to `world.despawn()`. */
const DESPAWN_LEGACY_NAMES = new Set<string>([
  'Shaker mixing tin',
  'Shaker measuring cups',
  'Shaker service',
  'Service aromatic dashers',
  'Service aromatic flasks',
  // Media cabinets & counters (W04, W01, E01, E04)
  'PDR/P2R_VIP_W01_MEDIA_CABINET',
  'PDR/P2R_VIP_W04_MEDIA_CABINET',
  'PDR/P2R_VIP_E01_MEDIA_CABINET',
  'PDR/P2R_VIP_E04_MEDIA_CABINET',
  'PDR/P2R_VIP_W01_MEDIA_COUNTER',
  'PDR/P2R_VIP_W04_MEDIA_COUNTER',
  'PDR/P2R_VIP_E01_MEDIA_COUNTER',
  'PDR/P2R_VIP_E04_MEDIA_COUNTER',
  'PDR/P2R_VIP_BATCH_W01_INTERIOR_HONED BRECCIA',
  'PDR/P2R_VIP_BATCH_E04_INTERIOR_HONED BRECCIA',
  // Low-poly grey monitor speakers on media consoles (4 suites)
  'PDR/P2R_VIP_W04_DRIVER_CONES',
  'PDR/P2R_VIP_W01_DRIVER_CONES',
  'PDR/P2R_VIP_E01_DRIVER_CONES',
  'PDR/P2R_VIP_E04_DRIVER_CONES',
  'PDR/P2R_VIP_BATCH_W04_INTERIOR_GRAPHITE POWDER-COATED ALUMINIUM',
  'PDR/P2R_VIP_BATCH_W01_INTERIOR_GRAPHITE POWDER-COATED ALUMINIUM',
  'PDR/P2R_VIP_BATCH_E01_INTERIOR_GRAPHITE POWDER-COATED ALUMINIUM',
  'PDR/P2R_VIP_BATCH_E04_INTERIOR_GRAPHITE POWDER-COATED ALUMINIUM',
  'PDR/P2R_VIP_BATCH_W04_INTERIOR_CHARCOAL ELASTOMER',
  'PDR/P2R_VIP_BATCH_W01_INTERIOR_CHARCOAL ELASTOMER',
  'PDR/P2R_VIP_BATCH_E01_INTERIOR_CHARCOAL ELASTOMER',
  'PDR/P2R_VIP_BATCH_E04_INTERIOR_CHARCOAL ELASTOMER',
  // Blocky sofas & stiff pillows (4 suites)
  'PDR/P2R_VIP_W04_OTTOMAN_PLINTH',
  'PDR/P2R_VIP_W01_OTTOMAN_PLINTH',
  'PDR/P2R_VIP_E01_OTTOMAN_PLINTH',
  'PDR/P2R_VIP_E04_OTTOMAN_PLINTH',
  'PDR/P2R_VIP_W01_RETURN_PLINTH',
  'PDR/P2R_VIP_E04_RETURN_PLINTH',
  'PDR/P2R_VIP_W04_SOFA_PILLOWS',
  'PDR/P2R_VIP_W01_SOFA_PILLOWS',
  'PDR/P2R_VIP_E01_SOFA_PILLOWS',
  'PDR/P2R_VIP_E04_SOFA_PILLOWS',
  'PDR/P2R_VIP_BATCH_W04_INTERIOR_INK BULL HIDE',
  'PDR/P2R_VIP_BATCH_W01_INTERIOR_INK BULL HIDE',
  'PDR/P2R_VIP_BATCH_E01_INTERIOR_INK BULL HIDE',
  'PDR/P2R_VIP_BATCH_E04_INTERIOR_INK BULL HIDE',
  // Low-poly coffee tables, orange carafes & blocky tea sets (4 suites)
  'PDR/P2R_VIP_W04_TEA_TOP',
  'PDR/P2R_VIP_W01_TEA_TOP',
  'PDR/P2R_VIP_E01_TEA_TOP',
  'PDR/P2R_VIP_E04_TEA_TOP',
  'PDR/P2R_VIP_W04_TEA_PLINTH',
  'PDR/P2R_VIP_E01_TEA_PLINTH',
  'PDR/P2R_VIP_W04_TEA_SERVICE',
  'PDR/P2R_VIP_E01_TEA_SERVICE',
  'PDR/P2R_VIP_W04_CARAFE',
  'PDR/P2R_VIP_W01_CARAFE',
  'PDR/P2R_VIP_E01_CARAFE',
  'PDR/P2R_VIP_E04_CARAFE',
  'PDR/P2R_VIP_BATCH_W01_INTERIOR_PORCELAIN',
  'PDR/P2R_VIP_BATCH_E04_INTERIOR_PORCELAIN',
  // Low-poly executive desks, portfolios & pendant thimbles (W01 & E04)
  'PDR/P2R_VIP_W01_DESK_CARCASS',
  'PDR/P2R_VIP_E04_DESK_CARCASS',
  'PDR/P2R_VIP_W01_PORTFOLIOS',
  'PDR/P2R_VIP_E04_PORTFOLIOS',
  'PDR/P2R_VIP_W01_PENDANT_TIP',
  'PDR/P2R_VIP_E04_PENDANT_TIP',
  'PDR/P2R_VIP_BATCH_W01_INTERIOR_GUN',
  'PDR/P2R_VIP_BATCH_E04_INTERIOR_GUN',
  // Legacy jagged-hem VIP tub armchair shells & hides (replaced by 8x high-poly swivel club tub armchairs in S6_SUITE_INTERIOR_FURNITURE)
  'PDR/P2R_VIP_W04_CHAIR_ARMS',
  'PDR/P2R_VIP_W01_CHAIR_ARMS',
  'PDR/P2R_VIP_E01_CHAIR_ARMS',
  'PDR/P2R_VIP_E04_CHAIR_ARMS',
  'PDR/P2R_VIP_BATCH_W04_INTERIOR_LOUNGE CLARET HIDE',
  'PDR/P2R_VIP_BATCH_E01_INTERIOR_LOUNGE CLARET HIDE',
  'PDR/P2R_VIP_BATCH_W01_INTERIOR_LOUNGE TEAL HIDE',
  'PDR/P2R_VIP_BATCH_E04_INTERIOR_LOUNGE TEAL HIDE',
]);

const HIDE_LEGACY_COLLIDER_SEATS_RE = /^PDR\/P2R_VIP_(?:W04|W01|E01|E04)_CHAIR_SEAT_[01]$/;

function computeAabb(pos: Float32Array): [number, number, number, number, number, number] {
  let minX = Infinity, minY = Infinity, minZ = Infinity;
  let maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;
  for (let i = 0; i < pos.length; i += 3) {
    const x = pos[i], y = pos[i + 1], z = pos[i + 2];
    if (x < minX) minX = x;
    if (y < minY) minY = y;
    if (z < minZ) minZ = z;
    if (x > maxX) maxX = x;
    if (y > maxY) maxY = y;
    if (z > maxZ) maxZ = z;
  }
  if (!Number.isFinite(minX)) return [0, 0, 0, 0, 0, 0];
  return [minX, minY, minZ, maxX, maxY, maxZ];
}

/**
 * Filter triangles out of a shared batched mesh while keeping room columns, rug borders,
 * lounge chair brass frames, and window-sill planters 100% intact!
 */
function rotateByQuat(
  vx: number,
  vy: number,
  vz: number,
  q: readonly [number, number, number, number],
): [number, number, number] {
  const [qx, qy, qz, qw] = q;
  const tx = 2 * (qy * vz - qz * vy);
  const ty = 2 * (qz * vx - qx * vz);
  const tz = 2 * (qx * vy - qy * vx);
  return [
    vx + qw * tx + (qy * tz - qz * ty),
    vy + qw * ty + (qz * tx - qx * tz),
    vz + qw * tz + (qx * ty - qy * tx),
  ];
}

function filterMeshTriangles(
  rawSource: MeshAsset,
  entityOffset: readonly [number, number, number],
  entityQuat: readonly [number, number, number, number],
  entityScale: readonly [number, number, number],
  dropPredicate: (submeshIndex: number, cx: number, cy: number, cz: number) => boolean,
): {mesh: MeshAsset; droppedTriangles: number} | null {
  const readable = readableMesh(rawSource);
  const pos0 = readable.attributes.position as Float32Array | undefined;
  const idx0 = readable.indices;
  if (!pos0 || !idx0 || pos0.length < 9) return null;

  const [ox, oy, oz] = entityOffset;
  const [sx, sy, sz] = entityScale;
  const newIndices: number[] = [];
  const newSubmeshes: MeshAsset['submeshes'][number][] = [];
  let droppedTriangles = 0;

  for (let si = 0; si < readable.submeshes.length; si++) {
    const sm = readable.submeshes[si];
    const start = sm.indexOffset;
    const end = start + sm.indexCount;
    const outStart = newIndices.length;
    for (let k = start; k + 2 < end; k += 3) {
      const i0 = idx0[k] * 3, i1 = idx0[k + 1] * 3, i2 = idx0[k + 2] * 3;
      const lx = ((pos0[i0] + pos0[i1] + pos0[i2]) / 3) * sx;
      const ly = ((pos0[i0 + 1] + pos0[i1 + 1] + pos0[i2 + 1]) / 3) * sy;
      const lz = ((pos0[i0 + 2] + pos0[i1 + 2] + pos0[i2 + 2]) / 3) * sz;
      const [rx, ry, rz] = rotateByQuat(lx, ly, lz, entityQuat);
      const cx = rx + ox;
      const cy = ry + oy;
      const cz = rz + oz;
      if (dropPredicate(si, cx, cy, cz)) {
        droppedTriangles++;
        continue;
      }
      newIndices.push(idx0[k], idx0[k + 1], idx0[k + 2]);
    }
    let outCount = newIndices.length - outStart;
    if (outCount === 0 && sm.indexCount >= 3) {
      // Preserve non-empty submesh contract with 1 degenerate subterranean triangle if needed
      newIndices.push(idx0[start], idx0[start], idx0[start]);
      outCount = 3;
    }
    newSubmeshes.push({
      ...sm,
      indexOffset: outStart,
      indexCount: outCount,
    });
  }

  if (droppedTriangles === 0) return null;

  const outAttrs: Record<string, Float32Array> = {};
  for (const [k, v] of Object.entries(readable.attributes)) {
    if (ArrayBuffer.isView(v) && (v as Float32Array).length > 0) {
      outAttrs[k] = v as Float32Array;
    }
  }
  const vertCount = Math.floor(pos0.length / 3);
  const packed = packInterleavedVertexAttributes(
    outAttrs as MeshAsset['attributes'],
    vertCount,
  ).unwrap();
  const idxTyped = vertCount > 65535 ? new Uint32Array(newIndices) : new Uint16Array(newIndices);
  return {
    mesh: {
      kind: 'mesh',
      attributes: outAttrs as MeshAsset['attributes'],
      vertices: packed.vertices,
      indices: idxTyped,
      aabb: new Float32Array(computeAabb(pos0)),
      submeshes: newSubmeshes,
      materialSlots: readable.materialSlots.map(slot => ({...slot})),
    },
    droppedTriangles,
  };
}

const SUITE_DOOR_CENTERS_Z = [-6.0, -28.2, -26.4, -41.4] as const;
function nearSuiteDoorwayZ(cz: number, halfSpan: number): boolean {
  return SUITE_DOOR_CENTERS_Z.some(zc => Math.abs(cz - zc) <= halfSpan);
}

export interface Step6InstallOptions {
  readonly sceneGuid: string;
  readonly suites: ReturnType<typeof mountSuiteDoors>;
}

export async function installStep6ArchitecturalProps(
  world: World,
  assets: AssetRegistry,
  options: Step6InstallOptions,
) {
  let sceneAsset: AssetHandle<'scene'> | null = null;
  let sceneRoot: EntityHandle | null = null;
  const createdFilteredMeshes: AssetHandle<'mesh'>[] = [];
  const restoreCallbacks: Array<() => void> = [];
  const worldPlacedFound: string[] = [];
  const despawnedLegacy: string[] = [];
  const defaults = new Map<string,AssetHandle<'material'>>();
  const finishes = new Map<AssetHandle<'material'>,AssetHandle<'material'>>();
  function finish(source:AssetHandle<'material'>, slot:string, mep:boolean) {
    if(!mep && slot==='S6_Folded_Blackened_Steel')return source;
    const existing=finishes.get(source);
    if(existing)return existing;
    const patch:Record<string,MaterialValue>|null = slot==='S6_Smoked_Reeded_Glass'
      ? {roughness:.31,clearcoat:.10,clearcoatRoughness:.33,specular:.19,baseColor:[.022,.034,.045,1]}
      : slot==='S6_Brushed_Champagne_Bronze'
      ? {roughness:.34,metallic:.72,emissive:[1,.55,.20],emissiveIntensity:.047,baseColor:[.62,.385,.16,1]}
      : mep && slot==='S6_Folded_Blackened_Steel'
      ? {roughness:.60,clearcoat:.035,clearcoatRoughness:.5,metallic:.45,specular:.24}
      : null;
    if(!patch)return source;
    const h=assets.copy(source).unwrap();
    finishes.set(source,h);
    const values=assets.read(h).unwrap().values;
    assets.update(h,{values:{...values,...patch}}).unwrap();
    return h;
  }
  let reader:AssetHandle<'material'>|undefined;
  let lastPulse=-1, pulse=0;
  // Use one instance of the original cyan slot to avoid pulsing the existing door optics.
  function updateReader(seconds:number, eye:ArrayLike<number>){
    if(!reader || (Math.abs(eye[0])<14 && (eye[1]<3.6||Math.abs(eye[0])<6.8||eye[2]>-18)))return;
    const frame=Math.floor(seconds*8);
    if(frame===lastPulse)return;
    lastPulse=frame;
    pulse=1.42+.36*Math.sin(frame*Math.PI/16);
    const material=assets.read(reader).unwrap();
    assets.update(reader,{values:{...material.values,emissiveIntensity:pulse}}).unwrap();
  }
  let despawnedDonors = 0;
  let strippedBatchTriangles = 0;
  let suiteDoorUpgrade = {upgradedLeaves: 0, despawnedSubParts: 0};

  const dispose = () => {
    for (let i = restoreCallbacks.length - 1; i >= 0; i--) {
      restoreCallbacks[i]();
    }
    for (const h of createdFilteredMeshes) {
      assets.release(h).unwrap();
    }
    if (sceneRoot !== null) {
      worldDespawnScene(world, sceneRoot).unwrap();
      sceneRoot = null;
    }
    if(reader){assets.release(reader).unwrap();reader=undefined;}
    for (const handle of defaults.values()) assets.release(handle).unwrap();
    defaults.clear();
    for (const h of finishes.values()) assets.release(h).unwrap();
    finishes.clear();
    if (sceneAsset !== null) {
      assets.release(sceneAsset).unwrap();
      sceneAsset = null;
    }
  };

  try {
    sceneAsset = (await assets.load(assets.parseGuid(options.sceneGuid), 'scene')).unwrap();
    sceneRoot = assets.instantiate(sceneAsset, world).unwrap();

    const rows = Array.from(world.query({read: [Name, Transform, MeshFilter, MeshRenderer]}).unwrap(), row => ({
      entity: row.entity,
      name: row.get(Name).value,
      pos: Array.from(row.get(Transform).pos) as [number, number, number],
      quat: Array.from(row.get(Transform).quat) as [number, number, number, number],
      scale: Array.from(row.get(Transform).scale) as [number, number, number],
      mesh: row.get(MeshFilter).assetHandle,
      materials: Array.from(row.get(MeshRenderer).materials),
    }));

    // 1. Upgrade all 8 automatic sliding suite door leaves with high-poly `S6_SUITE_DOOR_LEAF`
    //    and despawn the 16 redundant `_LOWER_INSERT` / `_PANEL_SEAM` low-poly boxes!
    const doorDonor = rows.find(r => r.name === 'S6_SUITE_DOOR_LEAF');
    if (!doorDonor) {
      throw new Error('Missing S6_SUITE_DOOR_LEAF donor node in PDR-Step6-Architectural-Props.glb');
    }
    suiteDoorUpgrade = options.suites.replaceLeafVisuals(doorDonor.mesh, doorDonor.materials);

    // 2. Activate the 10 world-placed high-poly assemblies on Layer 0, despawn the 13 donor templates,
    //    despawn the 53 unreferenced low-poly bar/suite entities, and surgically strip replaced
    //    sub-parts from shared batched suite/corridor meshes!
    const worldSet = new Set<string>(STEP6_WORLD_PLACED_NODES);
    const ringPartitionNodes = new Set<string>([
      'S6_ENTRANCE_THRESHOLD',
      'S6_SIDE_PORTAL_FRAMES',
      'S6_SUITE_PORTAL_ARCHITRAVES',
      'S6_SUITE_MEDIA_CONSOLES',
      'S6_SUITE_INTERIOR_FURNITURE',
      'S6_PERIMETER_WALL_CLOSURES',
    ]);
    for (const r of rows) {
      if (worldSet.has(r.name)) {
        if (world.hasComponent(r.entity, Layer)) {
          world.set(r.entity, Layer, {value: 0}).unwrap();
        } else {
          world.addComponent(r.entity, {component: Layer, data: {value: 0}}).unwrap();
        }
        if (ringPartitionNodes.has(r.name)) {
          const needsStoreySplit =
            r.name === 'S6_SIDE_PORTAL_FRAMES' || r.name === 'S6_PERIMETER_WALL_CLOSURES';
          const partitioned = partitionEntityIntoRingWings(world, assets, r.entity, {
            ...(needsStoreySplit ? {splitStoreyAboveY: 3.30} : {}),
          });
          if (partitioned) {
            restoreCallbacks.push(partitioned.restore);
          }
        }
        // Install on the detached row snapshot before the first live occlusion query.
        if(r.name.startsWith('S6_V61_') && !world.hasComponent(r.entity,Visibility)){
          world.addComponent(r.entity,{component:Visibility,data:{state:VisibilityStateValue.inherited}}).unwrap();
        }
        if(r.name.startsWith('S6_V61_')){
          const mep=r.name.startsWith('S6_V61_MEP');
          const slots=assets.read(r.mesh).unwrap().materialSlots;
          const index=slots.findIndex(slot=>slot.slotName==='S6_Cyber_Telemetry_Cyan');
          if(index<0 && r.name.startsWith('S6_V61_VIP'))throw Error('Missing reader optics');
          // Imported glTF can have zero overrides. A partial array with holes is invalid.
          const materials:AssetHandle<'material'>[]=[];
          for(const [i,slot] of slots.entries()){
            const ref=r.materials[i]||slot.defaultMaterial;
            if(!ref)throw Error('Missing finish material '+slot.slotName);
            let handle:AssetHandle<'material'>;
            if(typeof ref==='string'){
              const cached=defaults.get(ref);
              handle=cached??(await assets.load(assets.parseGuid(ref),'material')).unwrap();
              if(!cached)defaults.set(ref,handle);
            }else handle=ref as AssetHandle<'material'>;
            if(i===index){
              reader??=assets.copy(handle).unwrap();
              materials.push(reader);
            }else materials.push(finish(handle,slot.slotName,mep));
          }
          world.set(r.entity,MeshRenderer,{materials}).unwrap();
        }
        worldPlacedFound.push(r.name);
        continue;
      }
      if (STEP6_DONOR_TEMPLATE_NODES.has(r.name)) {
        world.despawn(r.entity).unwrap();
        despawnedDonors++;
        continue;
      }
      if (DESPAWN_LEGACY_NAMES.has(r.name)) {
        world.despawn(r.entity).unwrap();
        despawnedLegacy.push(r.name);
        continue;
      }
      // Entirely dedicated to the former keypad, scanner glass and plaque LEDs.
      const oldFace = /^PDR\/P2R_VIP_BATCH_(?:W_FRONT|W_REAR|E_REAR)_(?:CYAN DIODE|RECESSED SCREEN GLASS|CHAMPAGNE OPAL)$/.test(r.name);
      if (oldFace || HIDE_LEGACY_COLLIDER_SEATS_RE.test(r.name)) {
        const prevVis = world.get(r.entity, Visibility);
        const savedState = prevVis.ok ? prevVis.value.state : undefined;
        if (prevVis.ok) {
          world.set(r.entity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
        } else {
          world.addComponent(r.entity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
        }
        restoreCallbacks.push(() => {
          if (!world.hasComponent(r.entity, Name)) return;
          if (savedState !== undefined) {
            world.set(r.entity, Visibility, {state: savedState}).unwrap();
          } else if (world.hasComponent(r.entity, Visibility)) {
            world.removeComponent(r.entity, Visibility).unwrap();
          }
        });
        continue;
      }

      // Surgical sub-cluster retirement on shared Phase-2 batched meshes:
      let dropFn: ((si: number, cx: number, cy: number, cz: number) => boolean) | null = null;
      if (/^PDR\/P2R_VIP_BATCH_(?:W04|W01|E01|E04)_INTERIOR_LEATHER_SEAM$/.test(r.name)) {
        // Drop old sofa piping (cy > 0.12), keep rug perimeter stitching (cy <= 0.04)!
        dropFn = (_si, _cx, cy) => cy > 0.12;
      } else if (/^PDR\/P2R_VIP_BATCH_(?:W04|W01|E01|E04)_INTERIOR_SMOKED MEDIA CABINET$/.test(r.name)) {
        // Drop old media-cabinet doors & W01/E04 desk wooden legs; keep outer window-sill planters!
        const sillMinAbsX = r.name.includes('_W04_') ? 29.6 : 26.4;
        dropFn = (_si, cx) => Math.abs(cx) < sillMinAbsX;
      } else if (/^PDR\/P2R_VIP_BATCH_(?:W04|W01|E01|E04)_INTERIOR_EBONY$/.test(r.name)) {
        // Drop old tea-table saucers & desk blotter boxes (`cy ∈ [0.44, 0.88]` in lounge/desk middle),
        // keeping room wall frames, corner columns, doorway headers & Cat Vitrine plinths!
        const isW04 = r.name.includes('_W04_');
        dropFn = (_si, cx, cy) => cy >= 0.44 && cy <= 0.88 && Math.abs(cx) >= 22.8 && Math.abs(cx) <= (isW04 ? 28.6 : 25.4);
      } else if (/^PDR\/P2R_VIP_BATCH_(?:W04|W01|E01|E04)_INTERIOR_MACHINED CHAMPAGNE BRASS$/.test(r.name)) {
        // Drop old sofa plinth brass strips, old armchair brass rings/pedestals, W01/E04 desk lamp & W01/E04 pendant collar;
        // keep W04/E01 8,376-tri ceiling chandeliers & room perimeter columns!
        const isW04 = r.name.includes('_W04_');
        const isE01 = r.name.includes('_E01_');
        dropFn = (_si, cx, cy) => {
          const ax = Math.abs(cx);
          const onOldSofaTrim =
            cy >= 0.16 && cy <= 0.23 &&
            ((isW04 && ax >= 28.80 && ax <= 29.95) ||
             (isE01 && ax >= 25.90 && ax <= 27.05) ||
             (!isW04 && !isE01 && ax >= 24.15 && ax <= 25.25));
          const onOldArmchairBrass =
            cy <= 0.96 &&
            (isW04
              ? ax >= 26.40 && ax <= 27.45
              : isE01
                ? ax >= 23.50 && ax <= 24.55
                : ax >= 21.70 && ax <= 23.90);
          const onOldDeskLamp = !isW04 && !isE01 && cy >= 0.80 && cy <= 1.22 && ax >= 24.55 && ax <= 24.85;
          const onOldPendantCollar = !isW04 && !isE01 && cy >= 2.62 && cy <= 3.12 && ax >= 23.55 && ax <= 23.85;
          return onOldSofaTrim || onOldArmchairBrass || onOldDeskLamp || onOldPendantCollar;
        };
      } else if (/^PDR\/P2R_VIP_BATCH_(?:W01|E04)_INTERIOR_COPPER$/.test(r.name)) {
        // Drop rotated old desk trim/cup in W01/E04 (`|cx| ∈ [24.0, 25.05], cy ∈ [0.70, 1.25]`), keeping corridor plaques!
        dropFn = (_si, cx, cy) => Math.abs(cx) >= 24.0 && Math.abs(cx) <= 25.05 && cy >= 0.70 && cy <= 1.25;
      } else if (/^PDR\/P2R_VIP_BATCH_(?:W01|E04)_INTERIOR_WARM FLUTED OPAL$/.test(r.name)) {
        // Drop old floating desk-lamp disc (`|cx| ∈ [24.50, 24.90], cy ∈ [1.08, 1.25]`), keeping room wall/ceiling coves!
        dropFn = (_si, cx, cy) => Math.abs(cx) >= 24.50 && Math.abs(cx) <= 24.90 && cy >= 1.08 && cy <= 1.25;
      } else if (/^PDR\/P2R_VIP_BATCH_[EW]_(?:FRONT|REAR)_COPPER$/.test(r.name)) {
        // Strip only the 8-tri blocky brown doorway jamb/lintel boxes (submesh 0) around the 4 suite portals,
        // keeping submesh 1 (planter glass mullions) and corridor plaques (`cy ∈ [0.95, 1.95], |cz - zc| > 1.32`) intact!
        dropFn = (si, cx, cy, cz) =>
          si === 0 && Math.abs(cx) >= 17.515 && Math.abs(cx) <= 17.95 && cy <= 2.48 && nearSuiteDoorwayZ(cz, 1.32);
      } else if (/^PDR\/P2R_VIP_BATCH_[EW]_(?:FRONT|REAR)_GALLERY AMBER DIFFUSER$/.test(r.name)) {
        dropFn = (_si, cx, cy, cz) =>
          Math.abs(cx) >= 17.515 && Math.abs(cx) <= 17.65 && cy <= 2.45 && nearSuiteDoorwayZ(cz, 1.32);
      }

      // Step 6 precedes the botanical E04 +82 mm correction. Test original room centres.
      // Both rotated embossed type and fixed casings are in shared material batches.
      if (/^PDR\/P2R_VIP_BATCH_(?:(?:W_FRONT|W_REAR|E_REAR)_(?:COPPER|GUN)|[WE]0[14]_INTERIOR_(?:CHAMPAGNE OPAL|COPPER))$/.test(r.name)) {
        const prior = dropFn;
        dropFn = (si,x,y,z) => !!prior?.(si,x,y,z) ||
          (Math.abs(x) > 17.49 && Math.abs(x) < 17.556 && y > 1.06 && y < 1.84 &&
            (x < 0 ? Math.min(Math.abs(z+7.475),Math.abs(z+29.675))
                   : Math.min(Math.abs(z+27.875),Math.abs(z+42.875))) < .115);
      }
      if (dropFn) {
        const srcRes = assets.read(r.mesh);
        if (srcRes.ok && srcRes.value.kind === 'mesh') {
          const filtered = filterMeshTriangles(srcRes.value as MeshAsset, r.pos, r.quat, r.scale, dropFn);
          if (filtered) {
            const newHandle = assets.create(filtered.mesh).unwrap();
            createdFilteredMeshes.push(newHandle);
            const prevMesh = r.mesh;
            world.set(r.entity, MeshFilter, {assetHandle: newHandle}).unwrap();
            restoreCallbacks.push(() => {
              if (world.hasComponent(r.entity, MeshFilter)) {
                world.set(r.entity, MeshFilter, {assetHandle: prevMesh}).unwrap();
              }
            });
            strippedBatchTriangles += filtered.droppedTriangles;
          }
        }
      }
    }

    if (worldPlacedFound.length !== STEP6_WORLD_PLACED_NODES.length) {
      throw new Error(
        `Step 6 expected ${STEP6_WORLD_PLACED_NODES.length} world-placed assemblies, found ${worldPlacedFound.length}: ${worldPlacedFound.join(', ')}`,
      );
    }

    return {
      updateReader,
      solidColliderNames: STEP6_SOLID_COLLIDER_NAMES,
      retiredColliderNames: STEP6_RETIRED_COLLIDER_NAMES,
      retiredRendererNames: STEP6_RETIRED_RENDERER_NAMES,
      read: () => ({
        source: 'art-source/pdr-step6-architectural-props/PDR-Step6-Architectural-Props.blend -> assets/PDR-Step6-Architectural-Props.glb',
        readerIntensity:pulse,
        worldPlacedNodes: [...worldPlacedFound],
        despawnedDonors,
        despawnedLegacyNodes: [...despawnedLegacy],
        strippedBatchTriangles,
        suiteDoorUpgrade,
      }),
      dispose,
    };
  } catch (error) {
    dispose();
    throw error;
  }
}
