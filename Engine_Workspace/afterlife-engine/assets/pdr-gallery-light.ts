import type {World} from '@forgeax/engine/ecs';
import {SpotLight} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import {ringFittings, type OpticalPoint} from './pdr-gallery-optics';

// Mount all 34 ring-corridor ceiling coffer stations on their vertical centre
// aperture ([0, -1, 0]) so the corridor floor, full-height reliefs, and VIP
// portals receive even overhead illumination without angled outer-wall glare.
const recessed = ringFittings.slice(0, 34).map((fitting, index) => {
  const rear = fitting.depth > 44;
  const {origin, direction} = fitting.apertures[1];
  // Unified Black Sapphire palette matching the Main Hall: clean twilight-cyan primary
  // pools with warm champagne-gold relief highlights (bright & welcoming, never eerie).
  const warmRelief = index % 3 === 1;
  return {
    name: `PDR_GALLERY_APERTURE_${index}`,
    origin,
    direction,
    intensity: rear ? 38 : 34,
    inner: 22,
    outer: 48,
    range: 5.4,
    // 2026-12-06 red-cast fix: saturated amber (1,.68,.38) on orange walnut/oak/limestone plus the
    // global blue skylight summed to salmon-pink walls. Softer warm-white and pale-ice pools mix neutral.
    color: (warmRelief ? [1, .82, .62] : [.76, .86, 1]) as OpticalPoint,
  };
});

const accents = [...recessed, ...[-1, 1].map(sign => {
  const axis: OpticalPoint = [-sign * .16, -.85, .50];
  const length = Math.hypot(...axis);
  return {name: `PDR_GALLERY_ENTRANCE_${sign}`, origin: [sign * .79, 2.956, 6.47] as OpticalPoint,
    direction: axis.map(v => v / length) as OpticalPoint, intensity: 8, inner: 24, outer: 44, range: 3.4, color: [1, .84, .66] as OpticalPoint};
})];

export function installGalleryLight(world: World) {
  const mounts = accents.map(({name, origin, direction, intensity, inner, outer, range, color}) => ({
    name,
    entity: world.spawn(
      {component: Name, data: {value: name}},
      {component: Transform, data: {pos: origin, quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
      {component: SpotLight, data: {intensity, color, range, direction, innerConeDeg: inner, outerConeDeg: outer, castShadow: false}},
    ).unwrap(),
  }));
  return {
    read: () => ({
      fixtureStations: ringFittings.length,
      scatterVisible: false,
      emitters: mounts.map(({name, entity}) => ({
        name,
        pos: Array.from(world.get(entity, Transform).unwrap().pos),
        power: world.get(entity, SpotLight).unwrap().intensity,
      })),
    }),
    dispose: () => {
      for (const {entity} of mounts) world.despawn(entity);
      mounts.length = 0;
    },
  };
}
