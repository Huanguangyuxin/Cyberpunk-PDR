import {expect, it} from 'vitest';
import {World} from '@forgeax/engine/ecs';
import {RectAreaLight} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import {installClubLighting} from '../pdr-club-lighting';

it('installs the amber coves at the glass and leaves the upper-gallery light in place', () => {
  const world = new World();
  const upper = world.spawn(
    {component: Name, data: {value: 'L31_GAL_W'}},
    {component: Transform, data: {pos: [-1, 7, -28]}},
    {component: RectAreaLight, data: {intensity: 8, width: 6.08, height: 1.08}},
  ).unwrap();
  const lights = installClubLighting(world);
  const west = Array.from(world.query({read: [Name, Transform, RectAreaLight]}).unwrap(), row => ({
    name: row.get(Name).value,
    pos: Array.from(row.get(Transform).pos),
    width: row.get(RectAreaLight).width,
    length: row.get(RectAreaLight).height,
    color: Array.from(row.get(RectAreaLight).color),
    range: row.get(RectAreaLight).range,
  })).filter(row => row.name.startsWith('PDR_COVE_WEST_'));

  expect(west).toHaveLength(8);
  expect(west[0].pos[2] - west[0].length / 2).toBeCloseTo(-44.297);
  expect(west[7].pos[2] + west[7].length / 2).toBeCloseTo(.297);
  for (const row of west) {
    expect(row.pos[0]).toBeCloseTo(-17.289);
    expect(row.pos[1]).toBeCloseTo(2.930);
    expect(row.width).toBeCloseTo(.024);
    expect(row.color[2]).toBeCloseTo(.22);
    expect(row.range).toBeLessThan(5);
  }
  for (const code of ['W04', 'W01', 'E01', 'E04']) {
    expect(lights.read().slots.find(row => row.name === `PDR_${code}_MEDIA_DIFFUSER`)?.intensity).toBe(42);
  }
  lights.dispose();
  expect(lights.read().slots).toEqual([]);
  expect(Array.from(world.get(upper, Transform).unwrap().pos)).toEqual([-1, 7, -28]);
  expect(world.get(upper, RectAreaLight).unwrap().intensity).toBe(8);
});
