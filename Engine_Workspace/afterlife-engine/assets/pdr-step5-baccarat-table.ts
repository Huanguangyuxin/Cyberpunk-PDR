/**
 * Step 5 High-Poly VIP Punto Banco (Cyber-Baccarat) Gaming Table & Multi-Layer 3D Holograms:
 *
 * Replaces the middle casino gaming table's (`tx = -9.25, tz = -6.80, y_felt = 1.005 m`)
 * legacy flat-texture hologram cylinders, generic green roulette grid, white candle-cylinder
 * chip placeholders, and blocky brick shoe while keeping the table's obsidian-marble &
 * fluted-bronze pedestal, quilted oxblood leather bumper armrest, 4 chairs, and solid collider:
 *
 *  1. Surgically clips ONLY the 1,108 placeholder triangles on the middle table of `SF_CASINO_TABLES`.
 *  2. Instantiates `assets/PDR-Step5-Baccarat-Table.glb` (`97,436` tris across 15 meshes):
 *     - `BC_TABLETOP_LAYOUT`: Anti-glare dark slate-sapphire Punto Banco printed glass + 3D bronze
 *       arena moldings + 3 recessed CNC bronze & smoked-optical-glass holo-emitters.
 *     - `BC_DEALER_HARDWARE`: 8-channel brushed-brass dealer chip & VIP plaque float tray, optical
 *       electronic smart card shoe (with visible slanted 6-deck cards, brass roller & laser gate),
 *       smoked-acrylic discard card holder, cast-brass drop slot & paddle, 5 spun-brass recessed
 *       cup wells, cut-crystal whiskey tumbler with ice sphere, and apron OLED bead-road scoreboard.
 *     - `BC_PLAYER_BETS`: Grooved 43mm edge-spotted clay/ceramic chip stacks, gold-inlaid VIP
 *       plaques, and turned bronze/onyx dealer marker puck.
 *     - 12 Multi-Layer 3D Holographic Meshes (`BC_HOLO_*`): 4 double-sided 3D holographic cards
 *       (`A♠`, `8♠` = Natural 9 vs `K♦`, `7♦` = 7), 3-tier counter-rotating broken-arc gyro crown
 *       & faceted sapphire gem, 3D floating score numerals, and 3 coaxial 12-petal optical beam fans.
 *  3. Binds custom GPU WGSL hologram shaders (`baccarat_holo_field_v1` & `baccarat_holo_beam_v1`)
 *     and drives a smooth 6-DOF ECS hologram presentation & 3D card-turn cycle (`0` graph rebuilds).
 */
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {euler, quat} from '@forgeax/engine/math';
import {Layer, Materials, MeshFilter, MeshRenderer, ShadowParticipation, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform, worldDespawnScene} from '@forgeax/engine/scene';
import type {AssetHandle, MeshAsset} from '@forgeax/engine/types';
import {readableMesh} from './pdr-mesh-channels';

export const STEP5_BACCARAT_SCENE_GUID = '01a23aff-ee2c-7273-956c-6185a617d192';
export const STEP5_SAMPLER_GUID = '01a23aff-ee2c-7273-956c-6188374c1139';

export const STEP5_SOLID_COLLIDERS: readonly string[] = ['BC_CASINO_LOUNGE_SEATING'];
export const STEP5_RETIRED_COLLIDERS: readonly string[] = ['SF_CASINO_BANQUETTE'];

export const CASINO_PIT_TABLE_MOVES = [
  {name: 'roulette-south', origX: -9.55, origZ: -3.35, nextX: -9.18, nextZ: -3.48, yaw: 0.20},
  {name: 'baccarat-center', origX: -9.25, origZ: -6.80, nextX: -10.58, nextZ: -6.80, yaw: 0.00},
  {name: 'roulette-north', origX: -9.55, origZ: -10.25, nextX: -9.18, nextZ: -10.12, yaw: -0.20},
] as const;

export function baccaratHoloFieldMaterial(palette: 'cyan' | 'coral') {
  const isCyan = palette === 'cyan';
  const std = Materials.standard({baseColor: [0, 0, 0, 1], metallic: 0, roughness: 1, specular: 0, ior: 1.0});
  const stdParams = std.parameters!.map(p => (p.name === 'ior' || p.name === 'specular' ? {...p, optional: false} : p));
  const material = Materials.standard({
    surfaceModule: 'cyberpunk_pdr::baccarat_holo_field_v2',
    colorSpace: 'linear',
    parameters: [
      ...stdParams,
      {name: 'accent', type: 'color', colorSpace: 'linear'},
      {name: 'secondary', type: 'color', colorSpace: 'linear'},
    ],
    values: {
      ...std.values,
      ior: 1.0,
      specular: 0,
      accent: isCyan ? [0.10, 0.78, 1.0, 1] : [1.0, 0.28, 0.40, 1],
      secondary: isCyan ? [0.65, 0.94, 1.0, 1] : [1.0, 0.76, 0.36, 1],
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
  if (!forward) throw new Error('Baccarat holo field material requires a forward pass');
  return {...material, passes: [forward] as const};
}

export function baccaratHoloBeamMaterial(palette: 'cyan' | 'gold' | 'coral') {
  const accent =
    palette === 'cyan'
      ? [0.16, 0.78, 1.0, 1]
      : palette === 'gold'
        ? [1.0, 0.56, 0.20, 1]
        : [1.0, 0.34, 0.24, 1];
  const secondary =
    palette === 'cyan'
      ? [0.75, 0.96, 1.0, 1]
      : palette === 'gold'
        ? [0.30, 0.88, 1.0, 1]
        : [1.0, 0.78, 0.38, 1];
  const std = Materials.standard({baseColor: [0, 0, 0, 1], metallic: 0, roughness: 1, specular: 0, ior: 1.0});
  const stdParams = std.parameters!.map(p => (p.name === 'ior' || p.name === 'specular' ? {...p, optional: false} : p));
  const material = Materials.standard({
    surfaceModule: 'cyberpunk_pdr::baccarat_holo_beam_v2',
    colorSpace: 'linear',
    parameters: [
      ...stdParams,
      {name: 'accent', type: 'color', colorSpace: 'linear'},
      {name: 'secondary', type: 'color', colorSpace: 'linear'},
    ],
    values: {
      ...std.values,
      ior: 1.0,
      specular: 0,
      accent,
      secondary,
      alphaMode: 0,
    },
    renderState: {
      cullMode: 'none',
      depthWriteEnabled: false,
      blend: {
        color: {srcFactor: 'one', dstFactor: 'one', operation: 'add'},
        alpha: {srcFactor: 'zero', dstFactor: 'one', operation: 'add'},
      },
    },
  });
  const forward = material.passes!.find(pass => pass.name === 'forward');
  if (!forward) throw new Error('Baccarat holo beam material requires a forward pass');
  return {...material, passes: [forward] as const};
}

export interface Step5BaccaratConfig {
  readonly sceneGuid: string;
  readonly holoFieldCyanGuid: string;
  readonly holoFieldCoralGuid: string;
  readonly holoBeamCyanGuid: string;
  readonly holoBeamGoldGuid: string;
  readonly holoBeamCoralGuid: string;
  readonly hallCollisionSources?: Map<number, AssetHandle<'mesh'>>;
}

interface HoloNodeState {
  readonly name: string;
  readonly entity: EntityHandle;
  readonly restPos: [number, number, number];
  readonly restEuler: [number, number, number];
  readonly restScale: [number, number, number];
}

function smoothTurnPulse(phase01: number, start: number, duration: number): number {
  const u = (phase01 - start) / duration;
  if (u <= 0 || u >= 1) return 0;
  // Smooth C2 quintic S-curve from 0 -> 2*PI so the double-sided 3D card performs a full 360° reveal!
  const s = u * u * u * (u * (u * 6 - 15) + 10);
  return s * Math.PI * 2;
}

export async function installStep5BaccaratTable(
  world: World,
  assets: AssetRegistry,
  config: Step5BaccaratConfig,
) {
  const undo: Array<() => void> = [];
  const heldHandles: Array<AssetHandle<'scene' | 'material' | 'mesh'>> = [];
  const clonedMaterials: Array<AssetHandle<'material'>> = [];
  let sceneRoot: EntityHandle | null = null;
  let clippedMiddleTableTris = 0;
  let strippedLegacyChairTris = 0;
  let retiredBanquette = false;

  const dispose = () => {
    while (undo.length) undo.pop()!();
    if (sceneRoot !== null) {
      worldDespawnScene(world, sceneRoot).unwrap();
      sceneRoot = null;
    }
    while (clonedMaterials.length) {
      assets.release(clonedMaterials.pop()!).unwrap();
    }
    while (heldHandles.length) {
      assets.release(heldHandles.pop()!).unwrap();
    }
  };

  try {
    // 1A. Retire the rigid 9.4m wall banquette (`SF_CASINO_BANQUETTE` with 5 square upright brass divider boards);
    //     replaced by sculpted C-arc VIP cocktail lounge alcoves + obsidian tables + sunburst credenza!
    const banqEntities = Array.from(world.query({read: [Name]}).unwrap(), row => ({
      entity: row.entity,
      name: row.get(Name).value,
    })).filter(r => r.name === 'SF_CASINO_BANQUETTE');

    for (const {entity} of banqEntities) {
      retiredBanquette = true;
      const before = world.get(entity, Visibility);
      const prevState = before.ok ? before.value.state : VisibilityStateValue.inherited;
      if (before.ok) {
        world.set(entity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
      } else {
        world.addComponent(entity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
      }
      undo.push(() => {
        if (world.get(entity, Visibility).ok) {
          world.set(entity, Visibility, {state: prevState}).unwrap();
        }
      });
    }

    // 1B. Rearrange `SF_CASINO_TABLES`:
    //     - Strip all 10–12 cramped/colliding legacy chairs (`outside the 3 stadium table envelopes`);
    //     - Strip the middle table's 1,108 legacy tabletop placeholder triangles;
    //     - Rigidly relocate & rotate all 3 stadium table bodies into the Staggered V-Chevron Amphitheater
    //       (`South Roulette (-9.18, -3.48, +0.20 rad)`, `Center Hero Punto Banco (-10.58, -6.80, 0.0 rad)`,
    //        `North Roulette (-9.18, -10.12, -0.20 rad)`), updating `hallCollisionSources` BEFORE `fitoutReady`!
    const tableEntry = Array.from(world.query({read: [Name, MeshFilter, Transform]}).unwrap(), row => {
      const t = row.get(Transform);
      return {
        entity: row.entity,
        name: row.get(Name).value,
        assetHandle: row.get(MeshFilter).assetHandle,
        tx: t.pos[0],
        ty: t.pos[1],
        tz: t.pos[2],
      };
    }).find(r => r.name === 'SF_CASINO_TABLES');

    if (tableEntry) {
      const origHandle = tableEntry.assetHandle;
      const mesh = readableMesh(assets.read(origHandle).unwrap() as MeshAsset);
      const origPos = mesh.attributes.position;

      if (origPos instanceof Float32Array && mesh.indices) {
        const pos = new Float32Array(origPos);
        const nrm = mesh.attributes.normal instanceof Float32Array ? new Float32Array(mesh.attributes.normal) : undefined;
        const tan = mesh.attributes.tangent instanceof Float32Array ? new Float32Array(mesh.attributes.tangent) : undefined;
        const vertexCount = pos.length / 3;
        const vertexTableIdx = new Int8Array(vertexCount).fill(-1);

        const worldPt = (vi: number): [number, number, number] => [
          origPos[vi * 3] + tableEntry.tx,
          origPos[vi * 3 + 1] + tableEntry.ty,
          origPos[vi * 3 + 2] + tableEntry.tz,
        ];

        const classifyTable = (wx: number, wz: number): number => {
          for (let ti = 0; ti < CASINO_PIT_TABLE_MOVES.length; ti++) {
            const tm = CASINO_PIT_TABLE_MOVES[ti];
            if (Math.abs(wx - tm.origX) < 0.68 && Math.abs(wz - tm.origZ) < 1.235) {
              return ti;
            }
          }
          return -1;
        };

        const ids: number[] = [];
        const sections: MeshAsset['submeshes'][number][] = [];
        for (const section of mesh.submeshes) {
          const slotName = mesh.materialSlots[section.materialSlot]?.slotName ?? '';
          const keepMidSlot = slotName === 'SF_Oxblood_Leather';
          const yCut = slotName === 'SF_Emerald_Felt' ? 1.004 : 1.000;
          const start = ids.length;

          for (let k = section.indexOffset; k < section.indexOffset + section.indexCount; k += 3) {
            const a = mesh.indices[k], b = mesh.indices[k + 1], c = mesh.indices[k + 2];
            const pa = worldPt(a), pb = worldPt(b), pc = worldPt(c);
            const ta = classifyTable(pa[0], pa[2]);
            const tb = classifyTable(pb[0], pb[2]);
            const tc = classifyTable(pc[0], pc[2]);

            // Any triangle outside the 3 stadium table envelopes is one of the legacy cramped chairs!
            if (ta < 0 || tb < 0 || tc < 0) {
              strippedLegacyChairTris++;
              continue;
            }

            // On the middle Baccarat table (`ti === 1`), strip legacy tabletop placeholders above `yCut`
            if (ta === 1 && !keepMidSlot) {
              const inMidTop = [pa, pb, pc].every(
                ([wx, wy, wz]) => wx > -9.88 && wx < -8.62 && wz > -7.96 && wz < -5.64 && wy > yCut,
              );
              if (inMidTop) {
                clippedMiddleTableTris++;
                continue;
              }
            }

            vertexTableIdx[a] = ta;
            vertexTableIdx[b] = tb;
            vertexTableIdx[c] = tc;
            ids.push(a, b, c);
          }
          if (ids.length > start) {
            sections.push({...section, indexOffset: start, indexCount: ids.length - start});
          }
        }

        if (sections.length > 0) {
          const lo: [number, number, number] = [Infinity, Infinity, Infinity];
          const hi: [number, number, number] = [-Infinity, -Infinity, -Infinity];

          for (let vi = 0; vi < vertexCount; vi++) {
            const ti = vertexTableIdx[vi];
            if (ti < 0) continue;
            const tm = CASINO_PIT_TABLE_MOVES[ti];
            const cy = Math.cos(tm.yaw);
            const sy = Math.sin(tm.yaw);

            const wx = origPos[vi * 3] + tableEntry.tx;
            const wy = origPos[vi * 3 + 1] + tableEntry.ty;
            const wz = origPos[vi * 3 + 2] + tableEntry.tz;
            const lx = wx - tm.origX;
            const lz = wz - tm.origZ;
            const nxW = tm.nextX + lx * cy + lz * sy;
            const nzW = tm.nextZ - lx * sy + lz * cy;

            pos[vi * 3] = nxW - tableEntry.tx;
            pos[vi * 3 + 1] = wy - tableEntry.ty;
            pos[vi * 3 + 2] = nzW - tableEntry.tz;

            for (let axis = 0; axis < 3; axis++) {
              const v = pos[vi * 3 + axis];
              if (v < lo[axis]) lo[axis] = v;
              if (v > hi[axis]) hi[axis] = v;
            }

            if (nrm) {
              const nx0 = nrm[vi * 3], nz0 = nrm[vi * 3 + 2];
              nrm[vi * 3] = nx0 * cy + nz0 * sy;
              nrm[vi * 3 + 2] = -nx0 * sy + nz0 * cy;
            }
            if (tan) {
              const tx0 = tan[vi * 4], tz0 = tan[vi * 4 + 2];
              tan[vi * 4] = tx0 * cy + tz0 * sy;
              tan[vi * 4 + 2] = -tx0 * sy + tz0 * cy;
            }
          }

          const attributes = {
            ...mesh.attributes,
            position: pos,
            ...(nrm ? {normal: nrm} : {}),
            ...(tan ? {tangent: tan} : {}),
          };
          const packed = packInterleavedVertexAttributes(attributes, vertexCount).unwrap();
          const trimmed = assets.create({
            ...mesh,
            attributes,
            vertices: packed.vertices,
            indices: Uint32Array.from(ids),
            submeshes: sections,
            aabb: Number.isFinite(lo[0]) ? new Float32Array([...lo, ...hi]) : mesh.aabb,
            cardLayout: undefined,
            distanceField: undefined,
          }).unwrap() as AssetHandle<'mesh'>;
          heldHandles.push(trimmed);
          world.set(tableEntry.entity, MeshFilter, {assetHandle: trimmed}).unwrap();
          undo.push(() => {
            if (world.get(tableEntry.entity, MeshFilter).ok) {
              world.set(tableEntry.entity, MeshFilter, {assetHandle: origHandle}).unwrap();
            }
          });

          if (config.hallCollisionSources) {
            const prevCol = config.hallCollisionSources.get(tableEntry.entity);
            config.hallCollisionSources.set(tableEntry.entity, trimmed);
            undo.push(() => {
              if (prevCol !== undefined) config.hallCollisionSources!.set(tableEntry.entity, prevCol);
              else config.hallCollisionSources!.delete(tableEntry.entity);
            });
          }
        }
      }
    }

    // 2. Load cooked WGSL hologram materials & instantiate `PDR-Step5-Baccarat-Table.glb`
    const loadMat = async (guid: string) => {
      const h = (await assets.load(assets.parseGuid(guid), 'material')).unwrap();
      heldHandles.push(h);
      return h;
    };
    const fieldCyanMat = await loadMat(config.holoFieldCyanGuid);
    const fieldCoralMat = await loadMat(config.holoFieldCoralGuid);
    const beamCyanMat = await loadMat(config.holoBeamCyanGuid);
    const beamGoldMat = await loadMat(config.holoBeamGoldGuid);
    const beamCoralMat = await loadMat(config.holoBeamCoralGuid);

    const loadedScene = (await assets.load(assets.parseGuid(config.sceneGuid), 'scene')).unwrap();
    heldHandles.push(loadedScene);
    const inst = assets.instantiate(loadedScene, world);
    if (!inst.ok) throw inst.error;
    sceneRoot = inst.value;

    // 3. Bind custom WGSL hologram shaders, tune 3D wireframe HDR emission to prevent bloom washout,
    //    set render layers, and capture rest transforms for 6-DOF animation!
    const wireCloneCache = new Map<AssetHandle<'material'>, AssetHandle<'material'>>();
    const calibrateWireSlot = (orig: AssetHandle<'material'>, slotName: string): AssetHandle<'material'> => {
      const hit = wireCloneCache.get(orig);
      if (hit !== undefined) return hit;
      const copy = assets.copy(orig).unwrap();
      clonedMaterials.push(copy);
      const prevVals = {...(assets.read(copy).unwrap().values ?? {})};
      const patch =
        slotName === 'BC_Holo_Wire_Cyan'
          ? {baseColor: [0.14, 0.78, 0.98, 0.94], emissive: [0.18, 0.84, 1.0], emissiveIntensity: 1.55}
          : slotName === 'BC_Holo_Wire_Coral'
            ? {baseColor: [0.98, 0.30, 0.42, 0.94], emissive: [1.0, 0.32, 0.44], emissiveIntensity: 1.55}
            : {baseColor: [1.0, 0.78, 0.36, 0.94], emissive: [1.0, 0.74, 0.32], emissiveIntensity: 1.42};
      assets.update(copy, {values: {...prevVals, ...patch}}).unwrap();
      wireCloneCache.set(orig, copy);
      return copy;
    };

    // NOTE: Copy `pos`, `quat`, `scale` immediately inside the `world.query` callback!
    // `row.get(Transform)` is a reused archetype cursor view that mutates on subsequent iterations.
    const bcRows = Array.from(world.query({read: [Name, MeshFilter, MeshRenderer, Transform]}).unwrap(), row => {
      const t = row.get(Transform);
      return {
        entity: row.entity,
        name: row.get(Name).value,
        meshHandle: row.get(MeshFilter).assetHandle,
        materials: Array.from(row.get(MeshRenderer).materials),
        pos: [t.pos[0], t.pos[1], t.pos[2]] as [number, number, number],
        quat: [t.quat[0], t.quat[1], t.quat[2], t.quat[3]] as [number, number, number, number],
        scale: [t.scale[0], t.scale[1], t.scale[2]] as [number, number, number],
      };
    }).filter(r => r.name.startsWith('BC_'));

    const holoNodes = new Map<string, HoloNodeState>();
    const mountedMeshes: string[] = [];

    for (const row of bcRows) {
      mountedMeshes.push(row.name);
      const isHolo = row.name.startsWith('BC_HOLO_');
      const layerVal = isHolo ? 15 : 0;
      if (world.get(row.entity, Layer).ok) {
        world.set(row.entity, Layer, {value: layerVal}).unwrap();
      } else {
        world.addComponent(row.entity, {component: Layer, data: {value: layerVal}}).unwrap();
      }

      if (isHolo) {
        if (world.get(row.entity, ShadowParticipation).ok) {
          world.set(row.entity, ShadowParticipation, {cast: false, receive: true}).unwrap();
        } else {
          world.addComponent(row.entity, {component: ShadowParticipation, data: {cast: false, receive: true}}).unwrap();
        }

        const meshAsset = assets.read(row.meshHandle).unwrap() as MeshAsset;
        const nextMats = [...row.materials];
        let changed = false;
        for (let i = 0; i < meshAsset.materialSlots.length && i < nextMats.length; i++) {
          const slotName = meshAsset.materialSlots[i].slotName;
          if (slotName === 'BC_Holo_Field_Cyan') {
            nextMats[i] = fieldCyanMat;
            changed = true;
          } else if (slotName === 'BC_Holo_Field_Coral') {
            nextMats[i] = fieldCoralMat;
            changed = true;
          } else if (slotName === 'BC_Holo_Beam_Fan') {
            nextMats[i] =
              row.name === 'BC_HOLO_FAN_PUNTO'
                ? beamCyanMat
                : row.name === 'BC_HOLO_FAN_CROWN'
                  ? beamGoldMat
                  : beamCoralMat;
            changed = true;
          } else if (
            slotName === 'BC_Holo_Wire_Cyan' ||
            slotName === 'BC_Holo_Wire_Coral' ||
            slotName === 'BC_Holo_Wire_Gold'
          ) {
            nextMats[i] = calibrateWireSlot(nextMats[i], slotName);
            changed = true;
          }
        }
        if (changed) {
          world.set(row.entity, MeshRenderer, {materials: nextMats}).unwrap();
        }

        const eul = euler.fromQuat(euler.create(), row.quat, 'YXZ');
        holoNodes.set(row.name, {
          name: row.name,
          entity: row.entity,
          restPos: row.pos,
          restEuler: [eul.x, eul.y, eul.z],
          restScale: row.scale,
        });
      }
    }

    const qTmp = quat.create();
    const setNodePose = (
      node: HoloNodeState | undefined,
      dy: number,
      dPitch: number,
      dYaw: number,
      dRoll: number,
      scaleMul: [number, number, number] = [1, 1, 1],
    ) => {
      if (!node) return;
      quat.fromEuler(
        qTmp,
        node.restEuler[0] + dPitch,
        node.restEuler[1] + dYaw,
        node.restEuler[2] + dRoll,
        'YXZ',
      );
      world.set(node.entity, Transform, {
        pos: [node.restPos[0], node.restPos[1] + dy, node.restPos[2]],
        quat: [qTmp[0], qTmp[1], qTmp[2], qTmp[3]],
        scale: [
          node.restScale[0] * scaleMul[0],
          node.restScale[1] * scaleMul[1],
          node.restScale[2] * scaleMul[2],
        ],
      }).unwrap();
    };

    // 4. Real-Time 6-DOF 3D Holographic Animation Cycle (`zero` RenderGraph rebuilds)
    const tick = (elapsed: number) => {
      if (!Number.isFinite(elapsed)) return;
      const t = Math.max(0, elapsed);
      const cycle01 = (t % 14.0) / 14.0;

      // Central 3-tier counter-rotating broken-arc gyro & faceted sapphire gem
      setNodePose(holoNodes.get('BC_HOLO_CROWN_OUTER'), 0.005 * Math.sin(t * 1.35), 0.03 * Math.sin(t * 0.9), t * 0.34, 0);
      setNodePose(holoNodes.get('BC_HOLO_CROWN_INNER'), 0.006 * Math.cos(t * 1.55), 0.07 * Math.sin(t * 1.1), -t * 0.52, 0.06 * Math.cos(t * 0.85));
      setNodePose(holoNodes.get('BC_HOLO_CROWN_CORE'), 0.008 * Math.sin(t * 1.8 + 0.7), 0, t * 0.44, 0);

      // 4 Double-sided 3D holographic cards: organic hover + staggered 360° 3D reveal turns!
      const pTurn = smoothTurnPulse(cycle01, 0.12, 0.22);
      const bTurn = smoothTurnPulse(cycle01, 0.56, 0.22);
      setNodePose(holoNodes.get('BC_HOLO_CARD_P1'), 0.007 * Math.sin(t * 1.65), 0.04 * Math.sin(t * 1.1), 0.10 * Math.sin(t * 0.72) + pTurn, 0);
      setNodePose(holoNodes.get('BC_HOLO_CARD_P2'), 0.007 * Math.sin(t * 1.65 + 1.1), 0.04 * Math.cos(t * 1.05), 0.10 * Math.sin(t * 0.72 + 0.6) + pTurn, 0);
      setNodePose(holoNodes.get('BC_HOLO_CARD_B1'), 0.007 * Math.sin(t * 1.65 + 2.2), 0.04 * Math.sin(t * 1.08 + 1.2), 0.10 * Math.cos(t * 0.70) + bTurn, 0);
      setNodePose(holoNodes.get('BC_HOLO_CARD_B2'), 0.007 * Math.sin(t * 1.65 + 3.3), 0.04 * Math.cos(t * 1.12 + 1.8), 0.10 * Math.cos(t * 0.70 + 0.6) + bTurn, 0);

      // Floating 3D score badges (`9` Natural over Punto, `7` over Banco)
      const winPulse = 1.0 + 0.06 * Math.max(0, Math.sin(cycle01 * Math.PI * 2));
      setNodePose(holoNodes.get('BC_HOLO_SCORE_P'), 0.006 * Math.sin(t * 2.0 + 0.4), 0, 0.12 * Math.sin(t * 0.85), 0, [winPulse, winPulse, winPulse]);
      setNodePose(holoNodes.get('BC_HOLO_SCORE_B'), 0.006 * Math.sin(t * 2.0 + 2.1), 0, 0.12 * Math.cos(t * 0.85), 0);

      // Coaxial 12-petal optical projector beam curtains
      for (const [idx, fanName] of ['BC_HOLO_FAN_PUNTO', 'BC_HOLO_FAN_CROWN', 'BC_HOLO_FAN_BANCO'].entries()) {
        const ph = t * 1.5 + idx * 1.9;
        const sxz = 1.0 + 0.045 * Math.sin(ph);
        const sy = 1.0 + 0.035 * Math.cos(ph * 0.8);
        setNodePose(holoNodes.get(fanName), 0, 0, 0.16 * Math.sin(ph * 0.55), 0, [sxz, sy, sxz]);
      }
    };

    return {
      active: true,
      solidColliderNames: STEP5_SOLID_COLLIDERS,
      retiredColliderNames: STEP5_RETIRED_COLLIDERS,
      tick,
      read: () => ({
        active: true,
        source: 'art-source/pdr-step5-baccarat-table/PDR-Step5-Baccarat-Table.blend -> assets/PDR-Step5-Baccarat-Table.glb',
        retiredBanquette,
        strippedLegacyChairTris,
        clippedMiddleTableTris,
        tableLayout: CASINO_PIT_TABLE_MOVES,
        mountedMeshes: mountedMeshes.sort(),
        animatedHoloNodes: holoNodes.size,
      }),
      dispose,
    };
  } catch (err) {
    dispose();
    throw err;
  }
}
