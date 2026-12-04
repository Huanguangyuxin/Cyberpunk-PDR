// Keep the published CLI in charge of cooking, serving, optimized bundles and manifests.
// Add the project host transform when that CLI invokes Vite's public build/server API.
import { registerHooks } from 'node:module';
import { routeVerifiedPreviewRanges } from './preview-bundle-ranges.mjs';
const plugin = new URL('./native-display-plugin.mjs', import.meta.url).href;
const capture = new URL('./subsurface-capture-plugin.mjs', import.meta.url).href;
const shadow051 = new URL('./shadow-caster-051-plugin.mjs', import.meta.url).href;
const stability051 = new URL('./render-051-stability-plugin.mjs', import.meta.url).href;
const windows = new URL('./bundle-window-plugin.mjs', import.meta.url).href;
registerHooks({
  load(url, context, next) {
    const loaded = next(url, context);
    if (url.endsWith('/@forgeax/engine-shader-compiler/dist/index.mjs')) {
      const source = typeof loaded.source === 'string' ? loaded.source : Buffer.from(loaded.source).toString();
      for (const fnName of ['freezeDecodedVariant', 'freezeSnapshot']) {
        const target = `      const decoded = ${fnName}(\n        deserialize(inflateSync(previous.payload, { maxOutputLength: MAX_RETAINED_BYTES }))\n      );`;
        const replacement = `      const decoded = previous.decoded ??= ${fnName}(\n        deserialize(inflateSync(previous.payload, { maxOutputLength: MAX_RETAINED_BYTES }))\n      );`;
        if (source.includes(target)) {
          return { ...loaded, source: source.replace(target, () => replacement) };
        }
      }
      return loaded;
    }
    if (!url.includes('/@forgeax/engine-devkit/dist/') || !url.endsWith('.mjs')) return loaded;
    const source = typeof loaded.source === 'string' ? loaded.source : Buffer.from(loaded.source).toString();
    const corrected = routeVerifiedPreviewRanges(source);
    return corrected === source ? loaded : { ...loaded, source: corrected };
  },
  resolve(specifier, context, next) {
    const resolved = next(specifier, context);
    if (specifier !== 'vite' || !context.parentURL?.includes('/@forgeax/engine-devkit/dist/')) return resolved;
    const vite = JSON.stringify(resolved.url);
    const code = `export * from ${vite};
      import * as vite from ${vite};
      import { nativeDisplayPlugin } from ${JSON.stringify(plugin)};
      import { subsurfaceCapturePlugin } from ${JSON.stringify(capture)};
      import { shadowCaster051Plugin } from ${JSON.stringify(shadow051)};
      import { render051StabilityPlugin } from ${JSON.stringify(stability051)};
      import { bundleWindowPlugin } from ${JSON.stringify(windows)};
      const attach = config => ({
        ...config,
        plugins:[bundleWindowPlugin(), nativeDisplayPlugin(), subsurfaceCapturePlugin(), shadowCaster051Plugin(), render051StabilityPlugin(), ...(config?.plugins ?? [])],
        worker: {
          ...config?.worker,
          plugins: () => [bundleWindowPlugin(), subsurfaceCapturePlugin(), shadowCaster051Plugin(), render051StabilityPlugin(), ...(config?.worker?.plugins?.() ?? [])],
        },
      });
      export const build = c => vite.build(attach(c));
      export const createServer = c => vite.createServer(attach(c));`;
    return { url: 'data:text/javascript;charset=utf-8,'+encodeURIComponent(code), shortCircuit:true };
  },
});
