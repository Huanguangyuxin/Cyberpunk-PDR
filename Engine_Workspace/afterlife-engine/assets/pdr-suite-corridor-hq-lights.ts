import type {World} from '@forgeax/engine/ecs';
import {RectAreaLight, SpotLight} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';

type Vec3 = [number, number, number];
const unit = (v: Vec3): Vec3 => {
  const n = Math.hypot(v[0], v[1], v[2]) || 1;
  return [v[0] / n, v[1] / n, v[2] / n];
};

// World-space suite bounds in metres: [side, minimum depth, maximum depth, far wall, code, salon].
export const VIP_SUITES: ReadonlyArray<readonly [number, number, number, number, string, boolean]> = [
  [-1, .05, 9.0, 30.60, 'W04', false],   // Claret / Black Sapphire theme
  [-1, 23.01, 36.35, 27.40, 'W01', true], // Teal / Mr. Hands theme
  [1, 22.87, 34.60, 27.70, 'E01', false], // Claret / Black Sapphire theme
  [1, 34.64, 46.88, 27.40, 'E04', true],  // Teal / Mr. Hands theme
];

/**
 * Installs the architectural accents in each VIP suite at a fixed output.
 * Their reach is local to the fixtures and independent of the viewer.
 */
export function installSuiteHqLights(world: World) {
  const fixtures: {entity: ReturnType<ReturnType<World['spawn']>['unwrap']>; name: string; component: typeof SpotLight | typeof RectAreaLight}[] = [];
  const spawnSpot = (
    name: string, pos: Vec3, direction: Vec3, intensity: number, color: Vec3, range: number,
    innerConeDeg: number, outerConeDeg: number,
  ) => {
    const e = world.spawn(
      {component: Name, data: {value: name}},
      {component: Transform, data: {pos, quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
      {component: SpotLight, data: {intensity, color, range, direction, innerConeDeg, outerConeDeg, castShadow: false}},
    ).unwrap();
    fixtures.push({entity: e, name, component: SpotLight});
  };
  const spawnArea = (
    name: string, pos: Vec3, width: number, height: number, intensity: number, color: Vec3, range: number,
    tilt = Math.PI / 2,
  ) => {
    const e = world.spawn(
      {component: Name, data: {value: name}},
      {component: Transform, data: {pos, quat: [Math.sin(tilt / 2), 0, 0, Math.cos(tilt / 2)], scale: [1, 1, 1]}},
      {component: RectAreaLight, data: {width, height, intensity, color, range}},
    ).unwrap();
    fixtures.push({entity: e, name, component: RectAreaLight});
  };

  // Four local accents per suite.
  for (const [s, lo, hi, far, code, salon] of VIP_SUITES) {
    const centre = (lo + hi) * 0.5;
    const half = (hi - lo) * 0.5 - 0.14;
    const wallZ = -centre + s * half;
    const mediaX = s * 21.26;

    // A) Raking key spot illuminating the 13-blade folded bronze fan & both flanking two-way speakers
    spawnSpot(
      `HQ_${code}_MEDIA_FAN_KEY`,
      [mediaX, 2.92, wallZ - s * 1.92],
      unit([0, -0.56, s * 0.828]),
      82,
      [1.0, 0.77, 0.48],
      6.6,
      28,
      62,
    );

    // In W04 the previous pool originated against the chandelier diffuser.
    const loungeInset = code === 'W04' ? 4.80 : 3.70;
    // B) Sculpting architectural spot across the leather sofa wrinkles, 17-flute chairs & semi-polished floor
    spawnSpot(
      `HQ_${code}_LOUNGE_SCULPT_KEY`,
      [s * (far - loungeInset), 2.94, -centre + s * 0.48],
      unit([s * 0.42, -0.84, -s * 0.34]),
      salon ? 64 : 72,
      salon ? [0.92, 0.94, 0.86] : [1.0, 0.74, 0.44],
      7.4,
      26,
      60,
    );

    // C) Dedicated theme-colored rear/cove wash giving depth to the suite back wall & teal/claret drapery
    if (salon) {
      spawnArea(
        `HQ_${code}_TEAL_COVE`,
        [s * (far - 1.25), 2.50, -centre + s * half * 0.18],
        0.92,
        Math.min(7.2, 2 * half - 1.0),
        4.6,
        [0.24, 0.82, 0.68],
        5.6,
      );
    } else {
      spawnArea(
        `HQ_${code}_REAR_WASH`,
        [s * (far - 0.72), 2.78, -centre],
        0.58,
        Math.min(hi - lo - 1.1, 4.8),
        3.6,
        [1.0, 0.80, 0.54],
        5.0,
      );
    }

    // D) Gentle warm floor-reflection booster directly beneath the coffee table / chandelier axis
    spawnSpot(
      `HQ_${code}_TABLE_GLINT`,
      [s * (far - 2.48), 2.38, -centre - s * (salon ? 0.55 : 0.15)],
      [0, -1, 0],
      48,
      [1.0, 0.72, 0.38],
      5.2,
      22,
      54,
    );
  }

  return {
    read: () => {
      const states = fixtures.map(({entity, name, component}) => {
        const light = component === SpotLight ? world.get(entity, SpotLight) : world.get(entity, RectAreaLight);
        return {name, pos: Array.from(world.get(entity, Transform).unwrap().pos),
          intensity: light.ok ? light.value.intensity : 0};
      });
      return {total: states.length, active: states.filter(light => light.intensity > 0).length, fixtures: states};
    },
    dispose: () => {
      for (const {entity} of fixtures) world.despawn(entity);
      fixtures.length = 0;
    },
  };
}
