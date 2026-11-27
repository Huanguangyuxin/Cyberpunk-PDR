import type {World} from '@forgeax/engine/ecs';
import {RectAreaLight} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import {VIP_SUITES} from './pdr-suite-corridor-hq-lights';

type Vec3 = [number, number, number];

const corridorCoves = [
  ['WEST', -17.289, -44.297, -17.289, .297, 16],
  ['EAST', 17.289, -44.297, 17.289, .297, 16],
  ['REAR', -17.48, -47.309, 17.48, -47.309, 20],
  ['FRONT_WEST', -17.59, 3.346, -1.74, 3.346, 16],
  ['FRONT_EAST', 1.74, 3.346, 17.59, 3.346, 16],
] as const;

export function installClubLighting(world: World) {
  const slots: {entity: ReturnType<ReturnType<World['spawn']>['unwrap']>; name: string}[] = [];
  function mount(name: string, pos: Vec3, width: number, height: number, intensity: number, color: Vec3, range: number, tilt = Math.PI / 2) {
    const entity = world.spawn(
      {component: Name, data: {value: name}},
      {component: Transform, data: {pos, quat: [Math.sin(tilt / 2), 0, 0, Math.cos(tilt / 2)], scale: [1, 1, 1]}},
      {component: RectAreaLight, data: {width, height, intensity, color, range}},
    ).unwrap();
    slots.push({entity, name});
  }

  // Each contiguous piece follows the existing 24 mm glass. Limiting its
  // reach at the source keeps the cove from washing adjacent rooms.
  for (const [name, x0, z0, x1, z1, power] of corridorCoves) {
    const length = Math.hypot(x1 - x0, z1 - z0);
    const count = Math.ceil(length / 6);
    const piece = length / count;
    for (let index = 0; index < count; index++) {
      const t = (index + .5) / count;
      const pos: Vec3 = [x0 + (x1 - x0) * t, 2.930, z0 + (z1 - z0) * t];
      mount(`PDR_COVE_${name}_${index + 1}`, pos, x0 === x1 ? .024 : piece,
        x0 === x1 ? piece : .024, power, [1, .56, .22], piece / 2 + 1.1);
    }
  }
  mount('PDR_STREET_FRAME', [0, 2.772, 3.49], 2.57, .56, 9, [1, .77, .48], 4.4);
  mount('PDR_STREET_GLASS', [0, 2.437, 6.973], 2.94, .59, 4, [1, .75, .44], 4.2, 2.67);
  // Two Black Sapphire casino chandeliers centered over the redesigned West gaming tables.
  const casinoWarm: Vec3 = [1, .72, .42];
  mount('PDR_CASINO_FIRST', [-9.35, 4.72, -4.45], 1.45, 1.45, 22.0, casinoWarm, 8.5);
  mount('PDR_CASINO_SECOND', [-9.35, 4.72, -9.15], 1.45, 1.45, 22.0, casinoWarm, 8.5);

  for (const [side, lo, hi, far, code, salon] of VIP_SUITES) {
    const centre = (lo + hi) / 2;
    const half = (hi - lo) / 2 - .14;
    if (salon) {
      mount(`PDR_${code}_CHANDELIER`, [side * (far - 2.22), 2.58, -centre - side * half * .36],
        1.48, 1.15, 10.8, [1, .70, .42], 6.2);
    } else {
      mount(`PDR_${code}_CHANDELIER`, [side * (far - 2.50), 2.36, -centre],
        1.55, 1.35, 11.5, [1, .70, .42], 6.4);
    }
    mount(`PDR_${code}_MEDIA_DIFFUSER`, [side * 21.26, 2.674, -centre + side * (half - .1925)],
      3.84, .055, 42, [1, .68, .36], 5.2);
  }

  return {
    read: () => ({
      slots: slots.map(({entity, name}) => {
        const light = world.get(entity, RectAreaLight);
        return {
          name,
          pos: Array.from(world.get(entity, Transform).unwrap().pos),
          intensity: light.ok ? light.value.intensity : 0,
        };
      }),
    }),
    dispose: () => {
      for (const {entity} of slots) world.despawn(entity);
      slots.length = 0;
    },
  };
}
