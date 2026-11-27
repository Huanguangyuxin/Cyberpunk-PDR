import {expect, it} from 'vitest';
import {World} from '@forgeax/engine/ecs';
import {SpotLight} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import {installGalleryLight} from '../pdr-gallery-light';

it('mounts vertical overhead corridor spots at all 34 ceiling stations and leaves the stage spotlight in place', () => {
  const world = new World();
  const stage = world.spawn(
    {component: Name, data: {value: 'L23_STAGE_HEAD_2'}},
    {component: Transform, data: {pos: [-1, 7, -38]}},
    {component: SpotLight, data: {intensity: 70}},
  ).unwrap();
  const lights = installGalleryLight(world);
  const {emitters, scatterVisible} = lights.read();
  expect(emitters).toHaveLength(36);
  expect(emitters.every(row => row.pos[1] > 2.9 && row.power > 0)).toBe(true);
  const installed = Array.from(world.query({read: [Name, SpotLight]}).unwrap(), row => ({
    name: row.get(Name).value,
    range: row.get(SpotLight).range,
    direction: Array.from(row.get(SpotLight).direction),
  })).filter(row => row.name.startsWith('PDR_GALLERY_'));
  const apertures = installed.filter(row => row.name.startsWith('PDR_GALLERY_APERTURE_'));
  expect(apertures).toHaveLength(34);
  expect(apertures.every(row => row.range >= 5.0 && row.range <= 6.0 && Math.abs(row.direction[0]) < 1e-6 && row.direction[1] === -1)).toBe(true);
  expect(scatterVisible).toBe(false);
  lights.dispose();
  expect(lights.read().emitters).toEqual([]);
  expect(Array.from(world.get(stage, Transform).unwrap().pos)).toEqual([-1, 7, -38]);
  expect(world.get(stage, SpotLight).unwrap().intensity).toBe(70);
});
