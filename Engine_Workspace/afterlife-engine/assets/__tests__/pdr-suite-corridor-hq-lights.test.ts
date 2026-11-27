import {expect, it} from 'vitest';
import {World} from '@forgeax/engine/ecs';
import {installSuiteHqLights} from '../pdr-suite-corridor-hq-lights';

it('keeps the four suite accent sets installed without adding spotlights in front of plant glass', () => {
  const world = new World();
  const lights = installSuiteHqLights(world);
  const {fixtures, total, active} = lights.read();
  expect(total).toBe(16);
  expect(active).toBe(total);
  for (const code of ['W04', 'W01', 'E01', 'E04']) {
    expect(fixtures.filter(light => light.name.startsWith(`HQ_${code}_`))).toHaveLength(4);
  }
  expect(fixtures.every(light => Math.abs(light.pos[0]) > 17.6 && light.intensity > 0)).toBe(true);
  lights.dispose();
  expect(lights.read().total).toBe(0);
});
