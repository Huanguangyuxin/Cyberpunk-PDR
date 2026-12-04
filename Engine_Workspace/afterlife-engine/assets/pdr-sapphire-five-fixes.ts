import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {World} from '@forgeax/engine/ecs';
import {installMoireMitigation} from './pdr-moire-mitigation';
import {installStairwellFinish} from './pdr-stairwell-finish';

export async function installSapphireFiveFixes(world: World, assets: AssetRegistry) {
  let moire: Awaited<ReturnType<typeof installMoireMitigation>> | undefined;
  let stairwell: ReturnType<typeof installStairwellFinish> | undefined;

  const dispose = () => {
    stairwell?.dispose();
    moire?.dispose();
  };

  try {
    moire = await installMoireMitigation(world, assets);
    stairwell = installStairwellFinish(world, assets);
  } catch (error) {
    dispose();
    throw error;
  }

  return {
    read: () => ({
      moire: moire!.read(),
      portals: {source: 'S6_SIDE_PORTAL_FRAMES', mountedGroups: 1},
      stairwell: stairwell!.read(),
    }),
    dispose,
  };
}
