import {quat, vec3} from '@forgeax/engine/math';
import {Time, type EntityHandle, type World} from '@forgeax/engine/ecs';
import {Name, Transform} from '@forgeax/engine/scene';
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {Renderer} from '@forgeax/engine/render';
import {hiddenFromHall} from './pdr-hall-occlusion';
import {bindCatSkin} from './pdr-cat-skin';

const parts = ['BODY', 'HEAD', 'EYES', 'EAR_NEAR', 'EAR_FAR', 'TAIL', 'RIG', 'JOINT_CHEST', 'JOINT_SKULL'] as const;
type Part = typeof parts[number];
type Joint = {
  name: string;
  entity: EntityHandle;
  position: Float32Array;
  rotation: Float32Array;
  scale: Float32Array;
};
type Cat = {footprint: readonly [number,number,number,number]; joints: Record<Part, Joint>; phase: number; facing: Float32Array; side: Float32Array; readSkin: ReturnType<typeof bindCatSkin>};
const up = new Float32Array([0, 1, 0]);
const tilt = (axis: Float32Array, angle: number) => quat.fromAxisAngle(quat.create(), axis, angle);
const compose = (a: Float32Array, b: Float32Array) => quat.multiply(quat.create(), a, b);

// The armature is translated to the BODY pivot. Its sibling bones have parallel
// rest axes. Vertices blend chest and skull on the GPU; the rigid eye and lid
// attachments use the identical skull transform in their common parent space.
function animateCat(world: World, cat: Cat, seconds: number) {
  const {joints, phase, facing, side} = cat;
  const t = seconds + phase;
  const breath = .012 * (1 - Math.cos(2.1 * t));
  const attention = Math.tanh(1.8 * Math.sin(.68 * t + .24 * Math.sin(.37 * t)));
  const gaze = compose(tilt(up, .30 * attention), tilt(side, .095 * Math.sin(.93 * t) + .045 * attention));
  const earFlick = (time: number) => {
    const beat = time % 6.7;
    return .32 * Math.exp(-20 * (beat - 1.4) ** 2) - .12 * Math.exp(-33 * (beat - 1.65) ** 2);
  };
  const rise = (y: number) => (y - joints.RIG.position[1]) * breath;
  const headCenter = joints.HEAD.position;
  const chest = joints.JOINT_CHEST;
  const skull = joints.JOINT_SKULL;
  const lift = rise(headCenter[1]);
  const chestScale = chest.scale.slice();
  chestScale[1] *= 1 + breath;
  world.set(chest.entity, Transform, {scale: Array.from(chestScale)}).unwrap();
  const skullPos = skull.position.slice();
  skullPos[1] += lift;
  world.set(skull.entity, Transform, {pos: Array.from(skullPos), quat: Array.from(compose(gaze, skull.rotation))}).unwrap();

  for (const part of ['HEAD', 'EYES', 'EAR_NEAR', 'EAR_FAR'] as const) {
    const joint = joints[part];
    const offset = vec3.sub(vec3.create(), joint.position, headCenter);
    quat.transformVec3(offset, gaze, offset);
    const pos = vec3.add(offset, offset, headCenter);
    pos[1] += lift;
    let rotation = gaze;
    if (part === 'EAR_NEAR' || part === 'EAR_FAR') {
      const near = part === 'EAR_NEAR';
      rotation = compose(gaze, tilt(facing, near ? earFlick(t) : -earFlick(t + 1.09)));
    }
    world.set(joint.entity, Transform, {pos: Array.from(pos), quat: Array.from(compose(rotation, joint.rotation))}).unwrap();
  }
  const tail = joints.TAIL;
  const wave = Math.sin(1.22 * t + .66 * Math.sin(.40 * t));
  const curl = compose(tilt(up, .28 * wave), tilt(side, .095 * (.3 + wave)));
  const pos = tail.position.slice();
  pos[1] += rise(pos[1]);
  world.set(tail.entity, Transform, {pos: Array.from(pos), quat: Array.from(compose(curl, tail.rotation))}).unwrap();
}

export function mountClubProjection(world: World, assets: AssetRegistry) {
  const chips: Joint[] = [];
  const groups = new Map<string, Partial<Record<Part, Joint>>>();
  for (const row of world.query({read: [Name, Transform]}).unwrap()) {
    const name = row.get(Name).value;
    const cat = /_(W01|E04)_CAT_(BODY|HEAD|EYES|EAR_NEAR|EAR_FAR|TAIL|RIG|JOINT_CHEST|JOINT_SKULL)_([LR])$/.exec(name);
    const chip = /_PROJECTED_CHIP_(EDGES|CHECKS)$/.test(name);
    if (!cat && !chip) continue;
    const rest = row.get(Transform);
    const joint = {name, entity: row.entity, position: Float32Array.from(rest.pos),
      rotation: Float32Array.from(rest.quat), scale: Float32Array.from(rest.scale)};
    if (cat) {
      const id = cat[1] + '_' + cat[3];
      const group = groups.get(id) ?? {};
      group[cat[2] as Part] = joint;
      groups.set(id, group);
    } else chips.push(joint);
  }
  const cats: Cat[] = [];
  for (const [id, group] of groups) {
    if (!parts.every(p => group[p])) throw new Error('Incomplete holographic cat rig: ' + id);
    const joints = group as Record<Part, Joint>;
    const facing = vec3.sub(vec3.create(), joints.HEAD.position, joints.TAIL.position);
    facing[1] = 0;
    vec3.normalize(facing, facing);
    const readSkin = bindCatSkin(world, assets, joints.BODY.entity, joints.JOINT_CHEST.entity, joints.JOINT_SKULL.entity);
    // The rig pivot is authored in building coordinates. A 4 m square includes the
    // whole case, including the tail at both ends of its animation.
    const [x,,z] = joints.RIG.position;
    cats.push({footprint:[x-2,x+2,z-2,z+2], joints, facing, side: vec3.cross(vec3.create(), facing, up), readSkin,
      phase: (id.endsWith('R') ? 2.94 : 0) + (id.startsWith('E') ? 1.37 : 0)});
  }
  let chipTime = 0;
  return {
    update(dt: number, eye?:ArrayLike<number>) {
      chipTime = (chipTime + dt) % 120;
      for (const joint of chips) {
        const phase = joint.name.includes('ROULETTE_B') ? 1.6 : 0;
        const [x, y, z] = joint.position;
        world.set(joint.entity, Transform, {pos: [x, y + .013 * Math.sin(chipTime * 1.3 + phase), z]}).unwrap();
      }
      const elapsed = world.getResource(Time).elapsed;
      for (const cat of cats) {
        // The cats are in the two outer suites, behind the hall's solid side walls.
        // Keep them active across the full corridor and inside each suite.
        if (eye && hiddenFromHall(eye[0], eye[1], eye[2], cat.footprint)) continue;
        animateCat(world,cat,elapsed);
      }
    },
    read() {
      return [...chips, ...cats.flatMap(cat => parts.map(p => cat.joints[p]))].map(joint => {
        const current = world.get(joint.entity, Transform).unwrap();
        return {name: joint.name, offset: current.pos[1] - joint.position[1], pos: Array.from(current.pos),
          quat: Array.from(current.quat), scale: Array.from(current.scale)};
      });
    },
    readSkins: (renderer?: Renderer) => cats.map(cat => cat.readSkin(renderer)),
  };
}
