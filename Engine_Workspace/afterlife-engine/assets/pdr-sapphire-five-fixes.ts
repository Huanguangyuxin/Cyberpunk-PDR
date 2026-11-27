import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {World} from '@forgeax/engine/ecs';
import {installMoireMitigation} from './pdr-moire-mitigation';
import {installPortalMetalFrames} from './pdr-portal-metal-frame';
import {installStairwellFinish} from './pdr-stairwell-finish';

export async function installSapphireFiveFixes(world: World, assets: AssetRegistry) {
  let moire: Awaited<ReturnType<typeof installMoireMitigation>> | undefined;
  let portals: ReturnType<typeof installPortalMetalFrames> | undefined;
  let stairwell: ReturnType<typeof installStairwellFinish> | undefined;

  const dispose = () => {
    stairwell?.dispose();
    portals?.dispose();
    moire?.dispose();
  };

  try {
    moire = await installMoireMitigation(world, assets);
    portals = installPortalMetalFrames(world, assets);
    stairwell = installStairwellFinish(world, assets);
  } catch (error) {
    dispose();
    throw error;
  }

  return {
    read: () => ({
      moire: moire!.read(),
      portals: portals!.read(),
      stairwell: stairwell!.read(),
    }),
    dispose,
  };
}
