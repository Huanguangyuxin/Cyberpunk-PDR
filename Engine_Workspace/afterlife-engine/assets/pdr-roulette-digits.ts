// Four-place 3D sculpted optical numeral readouts on the two east-facing roulette readers.
// Uses Blender 5.2.3 high-poly dual-layer meshes (`S6_HOLO_DIGIT_0`..`9` in `PDR-Step6-Architectural-Props.glb`).
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {quat} from '@forgeax/engine/math';
import {MeshFilter, MeshRenderer, ShadowParticipation, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import {loadFixtureMeshes} from './pdr-fixtures-d051';
import {STEP6_HOLO_DIGIT_GUIDS} from './pdr-step6-architectural-props';

type Table = 0 | 1;

export interface RouletteDigitPose {
  readonly x: number;
  readonly z: number;
  readonly yaw: number;
}

const DEFAULT_TABLE_POSES: readonly [RouletteDigitPose, RouletteDigitPose] = [
  {x: -9.18, z: -3.48, yaw: 0.20},
  {x: -9.18, z: -10.12, yaw: -0.20},
];

const digitPitch = 0.031;
const screenY = 0.938;
// Local +X offset of the glass surface from table centre (`-8.912 - (-9.55) = +0.638`), inlaid 1.5 mm proud.
const localScreenX = 0.638 + 0.0015;

function amountText(value: number): string {
  if (!Number.isInteger(value) || value < 0 || value > 9999) {
    throw new RangeError('Settlement display needs an integer from 0 to 9999');
  }
  return String(value).padStart(4, '0');
}

export async function installRouletteDigits(
  world: World,
  assets: AssetRegistry,
  initial: readonly [number, number] = [0, 0],
  tablePoses: readonly [RouletteDigitPose, RouletteDigitPose] = DEFAULT_TABLE_POSES,
  digitGuids: readonly string[] = STEP6_HOLO_DIGIT_GUIDS,
) {
  if (digitGuids.length !== 10) {
    throw new Error(`Roulette digits require 10 Blender numeral mesh GUIDs, got ${digitGuids.length}`);
  }
  const loaded = await loadFixtureMeshes(assets, digitGuids);
  const amounts = initial.map(amountText);
  const projected: EntityHandle[] = [];
  // Each screen cell holds 10 static numeral entities (only active digit has `scale = [1,1,1]`)
  // so `update()` never mutates CPU vertex buffers or triggers a RenderGraph rebuild!
  const cellDigits: [EntityHandle[][], EntityHandle[][]] = [[], []];
  let disposed = false;

  const dispose = () => {
    if (disposed) return;
    disposed = true;
    for (const entity of projected) world.despawn(entity).unwrap();
    for (const table of cellDigits) {
      for (const col of table) {
        for (const entity of col) world.despawn(entity).unwrap();
      }
    }
    loaded.dispose();
  };

  try {
    for (const table of [0, 1] as const) {
      const pose = tablePoses[table];
      const cy = Math.cos(pose.yaw);
      const sy = Math.sin(pose.yaw);
      const qYaw = Array.from(quat.fromEuler(quat.create(), 0, pose.yaw, 0, 'YXZ'));
      for (let column = 0; column < 4; column++) {
        const dz = (1.5 - column) * digitPitch;
        const wx = pose.x + localScreenX * cy + dz * sy;
        const wz = pose.z - localScreenX * sy + dz * cy;
        const activeDigit = Number(amounts[table][column]);
        const colEntities: EntityHandle[] = [];
        for (let d = 0; d < 10; d++) {
          const row = loaded.rows[d];
          const scale: [number, number, number] = d === activeDigit ? [1, 1, 1] : [0, 0, 0];
          colEntities.push(world.spawn(
            {component: Name, data: {value: `PDR/RouletteAmount/${table + 1}/${column + 1}/d${d}`}},
            {component: Transform, data: {pos: [wx, screenY, wz], quat: qYaw, scale}},
            {component: Visibility, data: {state: VisibilityStateValue.inherited}},
            {component: MeshFilter, data: {assetHandle: row.handle}},
            {component: MeshRenderer, data: {materials: row.materials}},
            {component: ShadowParticipation, data: {cast: false, receive: false}},
          ).unwrap());
        }
        cellDigits[table].push(colEntities);
      }
    }
  } catch (error) {
    dispose();
    throw error;
  }

  return {
    project: (name: string, value: number, centre: readonly number[], visible: boolean, yaw = 0) => {
      const text = String(value);
      const entities: EntityHandle[] = [];
      const initScale: [number, number, number] = visible ? [1, 1, 1] : [0, 0, 0];
      const cy = Math.cos(yaw);
      const sy = Math.sin(yaw);
      const qYaw = Array.from(quat.fromEuler(quat.create(), 0, yaw, 0, 'YXZ'));
      for (let i = 0; i < text.length; i++) {
        const dz = ((text.length - 1) / 2 - i) * digitPitch;
        const row = loaded.rows[Number(text[i])];
        const entity = world.spawn(
          {component: Name, data: {value: `PDR/RouletteAmount/${name}/${i}`}},
          {component: Transform, data: {pos: [centre[0] + dz * sy, centre[1], centre[2] + dz * cy], quat: qYaw, scale: initScale}},
          {component: Visibility, data: {state: VisibilityStateValue.inherited}},
          {component: MeshFilter, data: {assetHandle: row.handle}},
          {component: MeshRenderer, data: {materials: row.materials}},
          {component: ShadowParticipation, data: {cast: false, receive: false}},
        ).unwrap();
        projected.push(entity);
        entities.push(entity);
      }
      return (show: boolean) => {
        if (show === visible) return;
        const nextScale: [number, number, number] = show ? [1, 1, 1] : [0, 0, 0];
        for (const entity of entities) world.set(entity, Transform, {scale: nextScale}).unwrap();
        visible = show;
      };
    },
    update: (table: Table, value: number) => {
      const next = amountText(value);
      if (next === amounts[table]) return;
      for (let i = 0; i < 4; i++) {
        if (next[i] !== amounts[table][i]) {
          const prevDigit = Number(amounts[table][i]);
          const nextDigit = Number(next[i]);
          world.set(cellDigits[table][i][prevDigit], Transform, {scale: [0, 0, 0]}).unwrap();
          world.set(cellDigits[table][i][nextDigit], Transform, {scale: [1, 1, 1]}).unwrap();
        }
      }
      amounts[table] = next;
    },
    read: () => ({
      amounts: [...amounts],
      centres: tablePoses.map(p => [p.x + localScreenX * Math.cos(p.yaw), screenY, p.z - localScreenX * Math.sin(p.yaw)]),
      glyphMeshes: loaded.rows.length,
    }),
    dispose,
  };
}
