import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {createBoxGeometry, packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {Layer, MeshFilter, MeshRenderer, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import type {AssetHandle, MeshAsset} from '@forgeax/engine/types';
import {connectVipToSharedRoof, isVipShell} from './pdr-vip-roof';
import {readableMesh} from './pdr-mesh-channels';

import {UPPER_DECK_RISE} from './pdr-upper-level';

// WB015 was authored at 3.20 m. The roof and its suspended equipment keep the
// accepted R8 suspension heights as the gallery and its column heads rise.
const acceptedDeckLift = 0.45;
export const DECK_LIFT = acceptedDeckLift + UPPER_DECK_RISE;
export const ROOF_LIFT = 0.65;
const sharedRoofUnderside = 8.60 + ROOF_LIFT;

const UPPER_TRANSFORM_NODES = new Set([
  'BOOTH_UE1', 'BOOTH_UE2', 'BOOTH_UE3', 'BOOTH_UE4',
  'BOOTH_UW1', 'BOOTH_UW2', 'BOOTH_UW3', 'BOOTH_UW4',
  'DECOR_PLANT_10', 'DECOR_PLANT_11', 'DECOR_PLANT_12', 'DECOR_PLANT_13',
  'VIP_E1_DOOR_LEAF', 'VIP_E1_LOUNGE_CHAIR_1', 'VIP_E1_LOUNGE_CHAIR_2', 'VIP_E1_LOUNGE_CHAIR_3', 'VIP_E1_LOUNGE_TABLE',
  'VIP_E2_DOOR_LEAF', 'VIP_E2_LOUNGE_CHAIR_1', 'VIP_E2_LOUNGE_CHAIR_2', 'VIP_E2_LOUNGE_CHAIR_3', 'VIP_E2_LOUNGE_TABLE',
  'VIP_W1_DOOR_LEAF', 'VIP_W1_LOUNGE_CHAIR_1', 'VIP_W1_LOUNGE_CHAIR_2', 'VIP_W1_LOUNGE_CHAIR_3', 'VIP_W1_LOUNGE_TABLE',
  'VIP_W2_DOOR_LEAF', 'VIP_W2_LOUNGE_CHAIR_1', 'VIP_W2_LOUNGE_CHAIR_2', 'VIP_W2_LOUNGE_CHAIR_3', 'VIP_W2_LOUNGE_TABLE',
  'WPANEL_UE1', 'WPANEL_UE2', 'WPANEL_UE3', 'WPANEL_UW1', 'WPANEL_UW2', 'WPANEL_UW3',
  'SIGN_COCKTAIL_01', 'SIGN_EYE_01', 'SIGN_LIPS_02', 'SIGN_NOSIGNAL', 'SIGN_TICKER', 'SIGN_WOMAN_02',
  'CAM06_GALLERY_WEST', 'CAM07_GALLERY_EAST', 'FP_STAIR_UPPER', 'FP_GALLERY_EXIT',
  'CAM10_GAL_W_CORRIDOR', 'CAM11_GAL_E_CORRIDOR',
  'CAM16_STAIR_LANDING_E', 'CAM16_STAIR_LANDING_W',
  'CAM17_STAIR_DOWN_E', 'CAM17_STAIR_DOWN_W',
  'CAM_VIP_E1_DOORIN', 'CAM_VIP_E1_IN', 'CAM_VIP_E1_OUT', 'CAM_VIP_E1_REV', 'CAM_VIP_E1_SHOW',
  'CAM_VIP_E2_DOORIN', 'CAM_VIP_E2_IN', 'CAM_VIP_E2_OUT', 'CAM_VIP_E2_REV', 'CAM_VIP_E2_SHOW',
  'CAM_VIP_W1_DOORIN', 'CAM_VIP_W1_IN', 'CAM_VIP_W1_OUT', 'CAM_VIP_W1_REV', 'CAM_VIP_W1_SHOW',
  'CAM_VIP_W2_DOORIN', 'CAM_VIP_W2_IN', 'CAM_VIP_W2_OUT', 'CAM_VIP_W2_REV', 'CAM_VIP_W2_SHOW',
]);

const CEILING_TRANSFORM_NODES = new Set([
  'CEIL_L_01', 'CEIL_L_02', 'CEIL_L_03', 'CEIL_L_04', 'CEIL_L_05', 'CEIL_L_06',
]);

const UPPER_ORIGIN_MESH_NODES = new Set([
  'ARCH_UPPER_DECK', 'ARCH_DECK_BEAMS_FASCIA',
  'RAIL_BRIDGE_NORTH', 'RAIL_DECK_SOUTH', 'RAIL_GAL_E', 'RAIL_GAL_W',
  'FIX_SOFFIT_PENDANTS',
]);

const CEILING_ORIGIN_MESH_NODES = new Set([
  'ARCH_ROOF_SLAB', 'ARCH_ROOF_BEAMS',
  'FIX_ROOF_LIGHT_BANDS',
  'MEP_DUCTS', 'MEP_NET_C', 'MEP_NET_F', 'MEP_NET_M', 'MEP_TRANSVERSE_SERVICES',
]);

function vertexLiftForMesh(name: string, _x: number, y: number, z: number): number | null {
  // One batch contains both the ground-floor paving and four upper VIP brick dados.
  if (name === 'Running bond side paving') return y > 3 ? UPPER_DECK_RISE : 0;
  if (UPPER_ORIGIN_MESH_NODES.has(name)) return DECK_LIFT;
  if (CEILING_ORIGIN_MESH_NODES.has(name)) return ROOF_LIFT;
  // Sapphire roof slab and six mounted optics keep their original scene transforms.
  // Integrated WEN already includes the final deck, roof and four portal heights.
  if (name === 'ARCH_WALL_SOUTH') {
    // Independent arrival facade; its entrance and transom do not sit on the bridge.
    return y > 5.0 ? ROOF_LIFT : y > 2.5 ? acceptedDeckLift : 0;
  }
  if (name === 'ARCH_COLUMNS' || name === 'ARCH_COLUMNS_WB015' || name === 'ARCH_PYLONS') {
    return y > 2.0 ? DECK_LIFT : 0;
  }
  if (isVipShell(name)) {
    return y > 7.5 ? ROOF_LIFT : DECK_LIFT;
  }
  if (name === 'LA_E' || name === 'LA_W') {
    return y > 2.0 ? ROOF_LIFT - acceptedDeckLift : 0;
  }
  if (name === 'MEP_PIPES') {
    return y >= 6.0 ? ROOF_LIFT : y >= 2.2 ? DECK_LIFT : 0;
  }
  if (name === 'MEP_TRAYS_WIRES_JBOX') {
    return y >= 6.0 ? ROOF_LIFT : DECK_LIFT;
  }
  if (name === 'STAIR_E' || name === 'STAIR_W' || name === 'STAIR_E_GLASS' || name === 'STAIR_W_GLASS') {
    if (y <= 0.005) return 0;
    const rampU = Math.max(0, Math.min(1, (-14.46 - z) / 5.34));
    return DECK_LIFT * rampU;
  }
  if (
    name === 'DECOR_POSTERS' ||
    name === 'DECOR_WALL_COLLAGE' ||
    name === 'FIX_SIDE_LIGHT_BARS_SCONCES'
  ) {
    return z < -19.5 && y > 2.8 ? DECK_LIFT : 0;
  }
  return null;
}

export function installElevationAndSoffitLights(
  world: World,
  assets: AssetRegistry,
  cookedMaterials?: ReadonlyMap<string, AssetHandle<'material'>>,
) {
  const savedTransforms: {entity: EntityHandle; pos: number[]}[] = [];
  const savedMeshes: {entity: EntityHandle; mesh: AssetHandle<'mesh'>}[] = [];
  const savedVisibilities: {entity: EntityHandle; state?: number}[] = [];
  const createdAssets: AssetHandle<'mesh' | 'material'>[] = [];
  const spawnedEntities: EntityHandle[] = [];
  const vipRoof: ({name:string} & ReturnType<typeof connectVipToSharedRoof>['stats'])[] = [];

  // 1. Shift Transform.pos.y for upper-floor, stair-mid, and ceiling entities
  const transformRows = Array.from(
    world.query({read: [Name, Transform]}).unwrap(),
    row => ({
      entity: row.entity,
      name: row.get(Name).value,
      pos: Array.from(row.get(Transform).pos),
    }),
  );
  for (const row of transformRows) {
    const {name, pos} = row;
    let dy = 0;
    if (
      UPPER_TRANSFORM_NODES.has(name) ||
      /^DRINK_BOOTH_U[EW]\d+_(?:COUPE|TUMBLER)$/.test(name)
    ) {
      dy = DECK_LIFT;
    } else if (name === 'LA_E' || name === 'LA_W') {
      dy = acceptedDeckLift; // Stage line arrays hang from the fixed roof.
    } else if (name === 'FP_STAIR_MID') {
      dy = DECK_LIFT * 0.5;
    } else if (CEILING_TRANSFORM_NODES.has(name)) {
      dy = ROOF_LIFT;
    }
    if (dy !== 0) {
      savedTransforms.push({entity: row.entity, pos});
      world.set(row.entity, Transform, {pos: [pos[0], pos[1] + dy, pos[2]]}).unwrap();
    }
    // Hide hanging conical pendant lamps (`FIX_SOFFIT_PENDANTS`) so only flush ceiling light strips remain
    if (name === 'FIX_SOFFIT_PENDANTS') {
      const vis = world.get(row.entity, Visibility);
      savedVisibilities.push({entity: row.entity, state: vis.ok ? vis.value.state : undefined});
      if (vis.ok) world.set(row.entity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
      else world.addComponent(row.entity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
    }
  }

  // 2. Elevate mesh vertices for origin-baked upper-deck, ceiling, column, wall, stair, and VIP shell meshes
  const meshRows = Array.from(
    world.query({read: [Name, MeshFilter, MeshRenderer]}).unwrap(),
    row => ({
      entity: row.entity,
      name: row.get(Name).value,
      handle: row.get(MeshFilter).assetHandle,
      materials: Array.from(row.get(MeshRenderer).materials),
    }),
  );
  const sharedTemplateElevated = new Map<number, AssetHandle<'mesh'>>();

  for (const row of meshRows) {
    if (sharedTemplateElevated.has(row.handle)) {
      const cached = sharedTemplateElevated.get(row.handle)!;
      if (cached !== row.handle) {
        savedMeshes.push({entity: row.entity, mesh: row.handle});
        world.set(row.entity, MeshFilter, {assetHandle: cached}).unwrap();
      }
      continue;
    }
    const read = assets.read(row.handle);
    if (!read.ok || read.value.kind !== 'mesh') continue;
    const mesh = readableMesh(read.value as MeshAsset);

    const p0 = mesh.attributes.position;
    if (!(p0 instanceof Float32Array)) continue;
    const probeLift = vertexLiftForMesh(row.name, 0, CEILING_TRANSFORM_NODES.has(row.name) ? 0.1 : 8.6, -30);
    if (probeLift === null) continue;

    const p = new Float32Array(p0);
    let changed = false;
    for (let i = 0; i < p.length; i += 3) {
      const dy = vertexLiftForMesh(row.name, p[i], p[i + 1], p[i + 2]);
      if (dy && Math.abs(dy) > 1e-5) {
        p[i + 1] += dy;
        changed = true;
      }
    }
    if (!changed) continue;

    const joined = isVipShell(row.name) ? connectVipToSharedRoof(mesh, p, sharedRoofUnderside + .005) : undefined;
    const attributes = {...mesh.attributes, position: p, ...(joined ? {uv:joined.uv} : {})};
    const vertices = packInterleavedVertexAttributes(attributes, p.length / 3).unwrap().vertices;
    const nextAabb = mesh.aabb?.length === 6
      ? [mesh.aabb[0], mesh.aabb[1], mesh.aabb[2], mesh.aabb[3], mesh.aabb[4] + Math.max(DECK_LIFT, ROOF_LIFT + 1.40), mesh.aabb[5]] as unknown as MeshAsset['aabb']
      : mesh.aabb;
    const created = joined
      ? assets.create({...mesh, attributes, vertices, indices:joined.indices, submeshes:joined.submeshes, aabb:joined.aabb})
      : assets.create({...mesh, attributes, vertices, ...(nextAabb ? {aabb: nextAabb} : {})});
    if (joined) {
      // The replacement is also used by physics. Never silently fall back to the low lid.
      created.unwrap();
      vipRoof.push({name:row.name,...joined.stats});
    }
    if (created.ok) {
      createdAssets.push(created.value);
      sharedTemplateElevated.set(row.handle, created.value);
      savedMeshes.push({entity: row.entity, mesh: row.handle});
      world.set(row.entity, MeshFilter, {assetHandle: created.value}).unwrap();
    } else {
      assets.update(row.handle, {attributes, vertices, attributeStorage: undefined}).unwrap();
      sharedTemplateElevated.set(row.handle, row.handle);
    }
  }
  if (vipRoof.length !== 4) throw new Error('Expected four VIP rooms attached to the shared roof');

  const spawnStrip = (
    name: string,
    size: readonly [number, number, number],
    pos: readonly [number, number, number],
    mat: AssetHandle<'material'>,
  ) => {
    const geom = createBoxGeometry(size[0], size[1], size[2]).unwrap();
    const h = assets.create(geom).unwrap();
    createdAssets.push(h);
    const e = world.spawn(
      {component: Name, data: {value: name}},
      {component: Transform, data: {pos: [...pos]}},
      {component: Layer, data: {value: 0}},
      {component: MeshFilter, data: {assetHandle: h}},
      {component: MeshRenderer, data: {materials: geom.materialSlots.map(() => mat)}},
    ).unwrap();
    spawnedEntities.push(e);
  };

  // The imported roof, soffit coffers and their lenses are installed in their
  // original architectural mesh slots. Only stair support geometry is spawned.
  // 6. Spawn solid glossy black step risers + continuous under-stair sloped soffit for STAIR_E and STAIR_W
  //    so the stairs to the 2nd floor read as a solid, smooth, reflective black structure with zero hollow gaps.
  // D109: the generated support pieces borrow the same DCC-authored coated
  // steel as the imported stairs; no separate hard-coded white-plastic lobe.
  const stairBlackMat = cookedMaterials?.get('D109_STAIR_COATED_STEEL');
  if (stairBlackMat === undefined) throw new Error('D109 Blender stair material donor missing');

  for (const sx of [13.30, -13.30]) {
    for (let k = 0; k < 19; k++) {
      const zFront = -14.48 - k * 0.28;
      const zMid = zFront - 0.14;
      const rampU = Math.max(0, Math.min(1, (-14.46 - zMid) / 5.34));
      const lift = DECK_LIFT * rampU;
      const yTop = (k + 1) * 0.16 + lift;
      const yBot = k * 0.16 + lift * (k / 19);
      const h = Math.max(0.16, yTop - yBot + 0.02);
      const yMid = yTop - h * 0.5;
      // Solid step block (riser + underside)
      spawnStrip(`PDR/STAIR_SOLID_STEP_${sx > 0 ? 'E' : 'W'}_${k}`, [1.38, h, 0.29], [sx, yMid, zMid], stairBlackMat);
    }
    // Under-stair solid support wall blocks from floor (y=0) up to each step so the stair is completely supported
    for (let k = 2; k < 19; k += 2) {
      const zMid = -14.62 - k * 0.28;
      const rampU = Math.max(0, Math.min(1, (-14.46 - zMid) / 5.34));
      const yTop = k * 0.16 + DECK_LIFT * rampU;
      if (yTop > 0.2) {
        spawnStrip(`PDR/STAIR_SUPPORT_${sx > 0 ? 'E' : 'W'}_${k}`, [1.36, yTop, 0.56], [sx, yTop * 0.5, zMid], stairBlackMat);
      }
    }
  }

  return {
    read: () => ({
      deckLiftM: DECK_LIFT,
      roofLiftM: ROOF_LIFT,
      elevatedTransforms: savedTransforms.length,
      elevatedMeshes: savedMeshes.length,
      spawnedSoffitFixtures: spawnedEntities.length,
      vipRoof,
    }),
    dispose: () => {
      for (const e of spawnedEntities) world.despawn(e).unwrap();
      for (const v of savedVisibilities) {
        if (v.state === undefined) world.removeComponent(v.entity, Visibility).unwrap();
        else world.set(v.entity, Visibility, {state: v.state}).unwrap();
      }
      for (const s of savedMeshes.reverse()) world.set(s.entity, MeshFilter, {assetHandle: s.mesh}).unwrap();
      for (const s of savedTransforms.reverse()) world.set(s.entity, Transform, {pos: s.pos}).unwrap();
      for (const h of createdAssets) assets.release(h).unwrap();
    },
  };
}
