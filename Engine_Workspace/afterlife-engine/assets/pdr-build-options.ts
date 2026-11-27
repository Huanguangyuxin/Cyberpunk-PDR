import type { DevKitAppOptions } from '@forgeax/engine/devkit/plugin-build';
import type { Plugin } from '@forgeax/engine/plugin';

export const buildOptions = {
  name: 'cyberpunk/desktop-asset-options',
  provide: ['devkitAppOptions'],
  apply(ctx, config) { ctx.provide('devkitAppOptions', config); },
} satisfies Plugin.Object<DevKitAppOptions>;
