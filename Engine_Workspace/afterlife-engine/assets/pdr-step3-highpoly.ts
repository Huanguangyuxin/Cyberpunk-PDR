/**
 * Step 3 High-Poly Architectural Stairwell Luminaires, Dynamic 2F Holographic Barrier,
 * and Scene-Wide Low-Poly Prop Replacements:
 *
 *  1. Dynamic GPU `input.frameTime` Holographic Force-Field Barrier (`cyberpunk_pdr::holo_barrier`)
 *     bound to `SF_BRIDGE_BALUSTRADE` (`SF_Mesh_Glass` & `SF_Mesh_Glass_Side`), paired with
 *     high-poly CNC micro-collimator emitter pods & sapphire-cyan diodes in `PDR-Step2-Sapphire-Foyer.glb`.
 *  2. High-Poly West & East 2F Enclosed Stairwells (`STEP3_STAIRWELL_ARCH` in `PDR-Step3-Props-Stairs.glb`):
 *     - Continuous swept ergonomic brushed-bronze handrails + concealed under-rail warm linear LEDs
 *     - 6x 32-flute warm-amber crystal & dark-gunmetal vertical stairwell sconces
 *     - 8x sculpted beveled coffered ceiling luminaires with parabolic bronze louvers
 *     - 2x 3D CNC backlit directional waypoint signs (`PDR/P2R_VIP_E/W_STAIR_WAYPOINT`)
 *  3. High-Poly Scene Prop Replacements (preserving original Rapier colliders):
 *     - `SPK_W`, `SPK_E` -> Dual-18" touring subwoofer + bronze phase-plug horn stack (`7,406` tris)
 *     - `VIP_E1/E2/W1/W2_LOUNGE_CHAIR_1..3` (12x) -> Fluted oxblood-leather & bronze barrel chairs (`3,794` tris)
 *     - `VIP_E1/E2/W1/W2_LOUNGE_TABLE` (4x) -> Obsidian & bronze cocktail tables + fluted crystal lamps (`2,634` tris)
 *     - `DECOR_PLANT_10..13` (4x) -> Fluted bronze/basalt planters + warm rim light + 3D fronds (`3,144` tris)
 *     - `CEIL_L_01..06` (6x) -> Recessed quad-cell gunmetal & bronze ceiling luminaire pods (`1,328` tris)
 *     - `STAGE_MOVING_HEAD_1,2,5,6` + `PDR/legacy-stage-*` -> High-poly D051 3-part stage moving heads
 */
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {quat} from '@forgeax/engine/math';
import {Materials, MeshFilter, MeshRenderer, ShadowParticipation, SpotLight, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import type {AssetHandle} from '@forgeax/engine/types';
import {loadFixtureMeshes} from './pdr-fixtures-d051';
import {partitionEntityIntoRingWings} from './pdr-ring-wing-partition';

export const STEP3_SAMPLER_GUID = '01a23748-9e63-7c40-9a1e-b5370f7adc3a';

export const STEP3_MESH_GUIDS = [
  '01a23748-9e63-7c40-9a1e-b51b27c03444', // 0: STEP3_STAIRWELL_ARCH_mesh
  '01a23748-9e63-7c40-9a1e-b5181f05da2d', // 1: S3_TOUR_SPEAKER_STACK_mesh
  '01a23748-9e63-7c40-9a1e-b51915749b51', // 2: S3_VIP_LOUNGE_CHAIR_mesh
  '01a23748-9e63-7c40-9a1e-b51aefae16c8', // 3: S3_VIP_LOUNGE_TABLE_mesh
  '01a23748-9e63-7c40-9a1e-b5170688e2ed', // 4: S3_LUXURY_PLANTER_mesh
  '01a23748-9e63-7c40-9a1e-b51686cdff3d', // 5: S3_CEIL_DOWNLIGHT_POD_mesh
] as const;

export function holoBarrierMaterial() {
  const material = Materials.standard({
    surfaceModule: 'cyberpunk_pdr::holo_barrier_v2',
    parameters: [
      {name: 'accent', type: 'color', colorSpace: 'linear'},
      {name: 'secondary', type: 'color', colorSpace: 'linear'},
    ],
    values: {
      accent: [0.07, 0.84, 1.0, 1],
      secondary: [1.0, 0.66, 0.26, 1],
      alphaMode: 0,
    },
    renderState: {
      cullMode: 'none',
      depthWriteEnabled: false,
      blend: {
        color: {srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add'},
        alpha: {srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add'},
      },
    },
  });
  const forward = material.passes!.find(pass => pass.name === 'forward');
  if (!forward) throw new Error('Holographic barrier material requires a forward pass');
  return {...material, passes: [forward] as const};
}

interface PropReplacementSpec {
  readonly legacy: string;
  readonly meshIndex: 1 | 2 | 3 | 4 | 5;
  readonly detachRenderer: boolean;
}

const PROP_REPLACEMENTS: readonly PropReplacementSpec[] = [
  // Stage PA speaker stacks
  {legacy: 'SPK_W', meshIndex: 1, detachRenderer: true},
  {legacy: 'SPK_E', meshIndex: 1, detachRenderer: true},
  // 2F VIP Lounge barrel armchairs (12x)
  {legacy: 'VIP_E1_LOUNGE_CHAIR_1', meshIndex: 2, detachRenderer: true},
  {legacy: 'VIP_E1_LOUNGE_CHAIR_2', meshIndex: 2, detachRenderer: true},
  {legacy: 'VIP_E1_LOUNGE_CHAIR_3', meshIndex: 2, detachRenderer: true},
  {legacy: 'VIP_E2_LOUNGE_CHAIR_1', meshIndex: 2, detachRenderer: true},
  {legacy: 'VIP_E2_LOUNGE_CHAIR_2', meshIndex: 2, detachRenderer: true},
  {legacy: 'VIP_E2_LOUNGE_CHAIR_3', meshIndex: 2, detachRenderer: true},
  {legacy: 'VIP_W1_LOUNGE_CHAIR_1', meshIndex: 2, detachRenderer: true},
  {legacy: 'VIP_W1_LOUNGE_CHAIR_2', meshIndex: 2, detachRenderer: true},
  {legacy: 'VIP_W1_LOUNGE_CHAIR_3', meshIndex: 2, detachRenderer: true},
  {legacy: 'VIP_W2_LOUNGE_CHAIR_1', meshIndex: 2, detachRenderer: true},
  {legacy: 'VIP_W2_LOUNGE_CHAIR_2', meshIndex: 2, detachRenderer: true},
  {legacy: 'VIP_W2_LOUNGE_CHAIR_3', meshIndex: 2, detachRenderer: true},
  // 2F VIP Lounge obsidian & bronze cocktail tables + fluted cordless lamps (4x)
  {legacy: 'VIP_E1_LOUNGE_TABLE', meshIndex: 3, detachRenderer: true},
  {legacy: 'VIP_E2_LOUNGE_TABLE', meshIndex: 3, detachRenderer: true},
  {legacy: 'VIP_W1_LOUNGE_TABLE', meshIndex: 3, detachRenderer: true},
  {legacy: 'VIP_W2_LOUNGE_TABLE', meshIndex: 3, detachRenderer: true},
  // 2F VIP Luxury planters (4x)
  {legacy: 'DECOR_PLANT_10', meshIndex: 4, detachRenderer: true},
  {legacy: 'DECOR_PLANT_11', meshIndex: 4, detachRenderer: true},
  {legacy: 'DECOR_PLANT_12', meshIndex: 4, detachRenderer: true},
  {legacy: 'DECOR_PLANT_13', meshIndex: 4, detachRenderer: true},
  // Hall recessed ceiling downlight pods (6x — keep MeshRenderer component for hallCeilingLighting rollback)
  {legacy: 'CEIL_L_01', meshIndex: 5, detachRenderer: false},
  {legacy: 'CEIL_L_02', meshIndex: 5, detachRenderer: false},
  {legacy: 'CEIL_L_03', meshIndex: 5, detachRenderer: false},
  {legacy: 'CEIL_L_04', meshIndex: 5, detachRenderer: false},
  {legacy: 'CEIL_L_05', meshIndex: 5, detachRenderer: false},
  {legacy: 'CEIL_L_06', meshIndex: 5, detachRenderer: false},
];

const HIDDEN_LOWPOLY_EXACT = new Set<string>([
  'PDR/StairwellFinish/blackenedSteel',
  'PDR/StairwellFinish/brushedBronze',
  'PDR/StairwellFinish/warmWallGlow',
  'PDR/StairwellFinish/baffleOpal',
  'PDR/P2R_VIP_W_STAIR_WAYPOINT',
  'PDR/P2R_VIP_E_STAIR_WAYPOINT',
  'P2R_VIP_W_STAIR_WAYPOINT',
  'P2R_VIP_E_STAIR_WAYPOINT',
  'STAGE_MOVING_HEAD_1',
  'STAGE_MOVING_HEAD_2',
  'STAGE_MOVING_HEAD_5',
  'STAGE_MOVING_HEAD_6',
]);

const STATIC_TRUSS_FIXTURES: ReadonlyArray<{
  readonly label: string;
  readonly pos: [number, number, number];
  readonly target: [number, number, number];
}> = [
  {label: 'W_OUTER', pos: [-4.95, 4.82, -39.60], target: [-4.40, 0.55, -40.80]},
  {label: 'W_INNER', pos: [-2.95, 4.82, -39.60], target: [-3.40, 1.85, -42.10]},
  {label: 'E_INNER', pos: [2.95, 4.82, -39.60], target: [3.40, 1.85, -42.10]},
  {label: 'E_OUTER', pos: [4.95, 4.82, -39.60], target: [4.40, 0.55, -40.80]},
];

export async function installStep3HighPolyAndHolo(
  world: World,
  assets: AssetRegistry,
  step3MeshGuids: readonly string[],
  holoBarrierGuid: string,
  headMeshGuids: readonly string[],
) {
  if (step3MeshGuids.length !== 6) {
    throw new Error(`Step 3 high-poly expects 6 mesh GUIDs, got ${step3MeshGuids.length}`);
  }
  const loadedStep3 = await loadFixtureMeshes(assets, step3MeshGuids);
  const loadedHeads = headMeshGuids.length === 3 ? await loadFixtureMeshes(assets, headMeshGuids) : null;
  let holoMatHandle: AssetHandle<'material'> | null = null;
  const undo: Array<() => void> = [];
  const spawned: EntityHandle[] = [];
  const replacedProps: Array<{name: string; legacy: string}> = [];
  const retiredLegacyNames: string[] = [];
  let holoPanelsBound = 0;

  const hideEntity = (entity: EntityHandle) => {
    const before = world.get(entity, Visibility);
    const prevState = before.ok ? before.value.state : VisibilityStateValue.inherited;
    const existed = before.ok;
    if (existed) {
      world.set(entity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
    } else {
      world.addComponent(entity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
    }
    undo.push(() => {
      if (!world.hasComponent(entity, Name)) return;
      if (existed) world.set(entity, Visibility, {state: prevState}).unwrap();
      else world.set(entity, Visibility, {state: VisibilityStateValue.inherited}).unwrap();
    });
  };

  const dispose = () => {
    while (spawned.length) {
      const e = spawned.pop()!;
      if (world.hasComponent(e, Name)) world.despawn(e).unwrap();
    }
    while (undo.length) undo.pop()!();
    if (holoMatHandle !== null) {
      assets.release(holoMatHandle).unwrap();
      holoMatHandle = null;
    }
    loadedHeads?.dispose();
    loadedStep3.dispose();
  };

  try {
    // 0. Upgrade Step 3 GLB sampler to 16x anisotropic trilinear filtering
    const smpLoaded = await assets.load(assets.parseGuid(STEP3_SAMPLER_GUID), 'sampler');
    if (smpLoaded.ok) {
      const smpHandle = smpLoaded.value;
      const prevSmp = {...assets.read(smpHandle).unwrap()};
      assets.update(smpHandle, {
        ...prevSmp,
        minFilter: 'linear',
        magFilter: 'linear',
        mipmapFilter: 'linear',
        maxAnisotropy: 16,
      }).unwrap();
      undo.push(() => {
        assets.update(smpHandle, prevSmp).unwrap();
        assets.release(smpHandle).unwrap();
      });
    }

    // 1. Bind dynamic GPU holographic force-field shader to SF_BRIDGE_BALUSTRADE glass panels
    holoMatHandle = (await assets.load(assets.parseGuid(holoBarrierGuid), 'material')).unwrap();
    const balustradeRows = Array.from(world.query({read: [Name, MeshFilter, MeshRenderer]}).unwrap(), r => ({
      entity: r.entity,
      name: r.get(Name).value,
      mesh: r.get(MeshFilter).assetHandle,
      materials: Array.from(r.get(MeshRenderer).materials),
    })).filter(r => r.name === 'SF_BRIDGE_BALUSTRADE');

    for (const row of balustradeRows) {
      const slots = assets.read(row.mesh).unwrap().materialSlots;
      const nextMats: AssetHandle<'material'>[] = [];
      let updated = false;
      for (const [idx, slot] of slots.entries()) {
        if (slot.slotName === 'SF_Mesh_Glass' || slot.slotName === 'SF_Mesh_Glass_Side') {
          nextMats.push(holoMatHandle);
          holoPanelsBound++;
          updated = true;
        } else if (row.materials[idx]) {
          nextMats.push(row.materials[idx]);
        } else if (typeof slot.defaultMaterial === 'number') {
          nextMats.push(slot.defaultMaterial as AssetHandle<'material'>);
        } else if (typeof slot.defaultMaterial === 'string') {
          const fallback = (await assets.load(assets.parseGuid(slot.defaultMaterial), 'material')).unwrap();
          undo.push(() => assets.release(fallback).unwrap());
          nextMats.push(fallback);
        } else {
          nextMats.push(holoMatHandle);
        }
      }
      if (updated) {
        const prevMats = row.materials;
        world.set(row.entity, MeshRenderer, {materials: nextMats}).unwrap();
        undo.push(() => {
          if (world.hasComponent(row.entity, MeshRenderer)) {
            world.set(row.entity, MeshRenderer, {materials: prevMats}).unwrap();
          }
        });
      }
    }

    // 2. Hide low-poly TS stairwell boxes, paper-flat stairwell signs, and legacy truss boxes
    const namedEntities = Array.from(world.query({read: [Name]}).unwrap(), r => ({
      entity: r.entity,
      name: r.get(Name).value,
    }));
    for (const {entity, name} of namedEntities) {
      if (HIDDEN_LOWPOLY_EXACT.has(name) || name.startsWith('PDR/legacy-stage-')) {
        hideEntity(entity);
        if (name.startsWith('STAGE_MOVING_HEAD_')) retiredLegacyNames.push(name);
      }
    }

    // 3. Mount High-Poly Stairwell Luminaires, Handrails, Coffers & Waypoint Plaques
    const stairRow = loadedStep3.rows[0];
    const stairEntity = world.spawn(
      {component: Name, data: {value: 'PDR/HP3/STAIRWELL_ARCH'}},
      {component: Transform, data: {pos: [0, 0, 0], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
      {component: MeshFilter, data: {assetHandle: stairRow.handle}},
      {component: MeshRenderer, data: {materials: stairRow.materials}},
      {component: ShadowParticipation, data: {cast: false, receive: true}},
    ).unwrap();
    spawned.push(stairEntity);
    const stairPartitioned = partitionEntityIntoRingWings(world, assets, stairEntity, {splitStoreyAboveY: 3.30});
    if (stairPartitioned) {
      undo.push(stairPartitioned.restore);
    }

    // 4. Replace all 28 low-poly scene props at their exact live Transforms
    const byName = new Map<string, EntityHandle>();
    for (const r of world.query({read: [Name, Transform]}).unwrap()) {
      const nm = r.get(Name).value;
      if (!byName.has(nm)) byName.set(nm, r.entity);
    }

    for (const spec of PROP_REPLACEMENTS) {
      const legacyEntity = byName.get(spec.legacy);
      if (legacyEntity === undefined) continue;
      const tr = world.get(legacyEntity, Transform).unwrap();
      const pos = Array.from(tr.pos) as [number, number, number];
      const rot = Array.from(tr.quat) as [number, number, number, number];
      const scale = Array.from(tr.scale) as [number, number, number];

      hideEntity(legacyEntity);
      if (spec.detachRenderer) retiredLegacyNames.push(spec.legacy);

      const row = loadedStep3.rows[spec.meshIndex];
      const label = `PDR/HP3/${spec.legacy}`;
      spawned.push(world.spawn(
        {component: Name, data: {value: label}},
        {component: Transform, data: {pos, quat: rot, scale}},
        {component: MeshFilter, data: {assetHandle: row.handle}},
        {component: MeshRenderer, data: {materials: row.materials}},
        {component: ShadowParticipation, data: {cast: spec.meshIndex !== 5, receive: true}},
      ).unwrap());
      replacedProps.push({name: label, legacy: spec.legacy});
    }

    // 5. Mount 4 High-Poly D051 3-part moving-head fixtures replacing STAGE_MOVING_HEAD_1,2,5,6
    if (loadedHeads) {
      for (const fix of STATIC_TRUSS_FIXTURES) {
        const dx = fix.target[0] - fix.pos[0];
        const dy = fix.target[1] - fix.pos[1];
        const dz = fix.target[2] - fix.pos[2];
        const yaw = Math.atan2(-dx, -dz);
        const pitch = Math.atan2(dy, Math.hypot(dx, dz));
        for (const [partIdx, part] of loadedHeads.rows.entries()) {
          const rQuat = Array.from(quat.fromEuler(quat.create(), partIdx === 2 ? pitch : 0, partIdx === 0 ? 0 : yaw, 0, 'YXZ'));
          spawned.push(world.spawn(
            {component: Name, data: {value: `PDR/HP3/STAGE_HEAD/${fix.label}/${['mount', 'yoke', 'head'][partIdx]}`}},
            {component: Transform, data: {pos: [...fix.pos], quat: rQuat, scale: [1, 1, 1]}},
            {component: MeshFilter, data: {assetHandle: part.handle}},
            {component: MeshRenderer, data: {materials: part.materials}},
            {component: ShadowParticipation, data: {cast: false, receive: true}},
          ).unwrap());
        }
      }
    }

    // 6. Mount dedicated 2nd-floor mezzanine corridor, skybridge deck & 2F VIP lounge architectural down-washes
    //    (resolves dark 2F walkways |x| in [8.32..10.50], y = 4.05 m and skybridge connector landings)
    const spawnDownWash = (
      name: string,
      pos: [number, number, number],
      direction: [number, number, number],
      intensity: number,
      range: number,
      innerConeDeg: number,
      outerConeDeg: number,
      color: [number, number, number],
    ) => {
      spawned.push(world.spawn(
        {component: Name, data: {value: name}},
        {component: Transform, data: {pos, quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
        {component: SpotLight, data: {color, intensity, range, direction, innerConeDeg, outerConeDeg, castShadow: false}},
      ).unwrap());
    };

    // (a) 6x West & East 2F longitudinal gallery corridor downlights (x = ±9.42, y = 6.92 -> floor y = 4.05)
    for (const [sideTag, xWalk] of [['W', -9.42], ['E', 9.42]] as const) {
      for (const [idx, zWalk] of [-24.60, -32.60, -40.60].entries()) {
        spawnDownWash(
          `PDR/HP3/2F_CORRIDOR_WASH_${sideTag}_${idx}`,
          [xWalk, 6.92, zWalk],
          [0, -1, 0],
          76,
          6.2,
          38,
          68,
          [1.0, 0.78, 0.52],
        );
      }
    }

    // (b) 3x 2F Skybridge & stair-connector landing overhead washes (z = -21.20, y = 6.95 -> deck y = 4.05)
    for (const [tag, xBr] of [['W_LANDING', -11.40], ['CENTER', 0.0], ['E_LANDING', 11.40]] as const) {
      spawnDownWash(
        `PDR/HP3/2F_BRIDGE_WASH_${tag}`,
        [xBr, 6.95, -21.20],
        [0, -1, 0],
        82,
        6.6,
        40,
        70,
        tag === 'CENTER' ? [0.72, 0.86, 1.0] : [1.0, 0.78, 0.52],
      );
    }

    // (c) 4x 2F VIP room lounge table warm ceiling pools (illuminating barrel chairs, obsidian tables & planters)
    for (const [tag, xVip, zVip] of [
      ['W1', -12.0, -32.02],
      ['W2', -12.0, -42.45],
      ['E1', 12.0, -32.02],
      ['E2', 12.0, -42.45],
    ] as const) {
      spawnDownWash(
        `PDR/HP3/2F_VIP_LOUNGE_POOL_${tag}`,
        [xVip, 6.55, zVip],
        [0, -1, 0],
        56,
        5.2,
        34,
        64,
        [1.0, 0.75, 0.46],
      );
    }
  } catch (err) {
    dispose();
    throw err;
  }

  return {
    retiredLegacyNames,
    read: () => ({
      source: 'art-source/pdr-step3-highpoly/PDR-Step3-Props-Stairs.blend -> assets/PDR-Step3-Props-Stairs.glb',
      holoPanelsBound,
      stairwellArchMounted: true,
      replacedCount: replacedProps.length,
      replacedProps,
      stageHeadsUpgraded: loadedHeads ? STATIC_TRUSS_FIXTURES.length : 0,
    }),
    dispose,
  };
}
