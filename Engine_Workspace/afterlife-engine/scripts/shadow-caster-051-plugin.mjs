// Source guard for ForgeAX Engine Render 0.5.1 (chunk-LTDAUZDQ.mjs).
// `authoredShadowRequiresPreparation` skips pre-warming visible residual CPU
// ShadowCaster pipelines for `forgeax::default-shadow-caster`, while
// `resolveShadowMaterialPipeline` passes "validated" at draw time and refuses
// on-demand shader module creation on a miss, crashing `spot-shadow-0`.
// Passing `preparation ? "validated" : "immediate"` still reuses any completed
// validated module first (line 63369) and falls back to immediate creation only
// when pre-warming skipped the residual variant.
const CANDIDATES = [
  [
    'const mode = preparation || stock ? "validated" : "immediate";',
    'const mode = preparation ? "validated" : "immediate";',
  ],
  [
    'preparation || entryShadowShaderId === SHADOW_CASTER_SHADER_ID ? "validated" : "immediate",',
    'preparation ? "validated" : "immediate",',
  ],
];

export function patchResidualShadowCasterMode(source) {
  for (const [target, replacement] of CANDIDATES) {
    const index = source.indexOf(target);
    if (index < 0) continue;
    if (source.indexOf(target, index + target.length) >= 0) {
      throw new Error('ForgeAX ShadowCaster lookup matched multiple times; review adapter.');
    }
    return source.slice(0, index) + replacement + source.slice(index + target.length);
  }
  return null;
}

export function shadowCaster051Plugin() {
  return {
    name: 'afterlife-shadow-caster-051',
    enforce: 'pre',
    transform(source, id) {
      const path = id.split('?')[0].replaceAll('\\', '/');
      if (!path.includes('/@forgeax/engine-render/dist/')) return null;
      if (!source.includes('function resolveShadowMaterialPipeline(')) return null;
      const patched = patchResidualShadowCasterMode(source);
      if (patched === null) {
        if (CANDIDATES.some(([, repl]) => source.includes(repl))) return null;
        this.error('ForgeAX resolveShadowMaterialPipeline changed. Review the ShadowCaster adapter.');
      }
      return { code: patched, map: null };
    },
  };
}
