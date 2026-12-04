import fs from 'node:fs';
import path from 'node:path';
import {describe, expect, it} from 'vitest';
import {
  STEP4_BAR_WATERFALL_SCENE_GUID,
  STEP4_RETIRED_BAR_VISUALS,
  STEP4_SAMPLER_GUID,
  STEP4_WATER_HYDRO_PACK_GUID,
  STEP4_WATER_MACRO_NORMAL_GUID,
  barOuterGlazingMaterial,
  barWaterfallCausticsMaterial,
  mimeticPlungePoolMaterial,
  mimeticWaterCurtainMaterial,
} from '../pdr-step4-bar-waterfall';

describe('Step 4 High-Poly Mimetic Bar Water Curtain Wall & Sealed Protective Glass Enclosure', () => {
  it('registers 7-mesh PDR-Step4-Bar-Waterfall.glb with UASTC + mipmap compression and preserved GUIDs', () => {
    const metaPath = path.resolve(__dirname, '../PDR-Step4-Bar-Waterfall.glb.meta.json');
    const meta = JSON.parse(fs.readFileSync(metaPath, 'utf8'));
    expect(meta.importSettings.compressionMode).toBe('uastc');
    expect(meta.importSettings.mipmap).toBe(true);

    const guids = new Set<string>(meta.subAssets.map((s: {guid: string}) => s.guid));
    expect(guids.has(STEP4_BAR_WATERFALL_SCENE_GUID)).toBe(true);
    expect(guids.has(STEP4_WATER_MACRO_NORMAL_GUID)).toBe(true);
    expect(guids.has(STEP4_WATER_HYDRO_PACK_GUID)).toBe(true);
    expect(guids.has(STEP4_SAMPLER_GUID)).toBe(true);

    const nodeNames: string[] = meta.importSettings.diagnostics.nodeNames;
    expect(nodeNames).toEqual(expect.arrayContaining([
      'BW_BRONZE_MULLIONS',
      'BW_CAUSTIC_SKIRT',
      'BW_FLUTED_STONE_BACKING',
      'BW_MIMETIC_WATER_CURTAIN',
      'BW_PLUNGE_POOL',
      'BW_PROTECTIVE_GLASS_ENCLOSURE',
      'BW_WEIR_AND_TROUGH',
    ]));
  });

  it('builds 2-stage native transmission materials (RefractionLayer 0 water/pool + RefractionLayer 1 protective glass)', () => {
    const water = mimeticWaterCurtainMaterial();
    expect(water.colorSpace).toBe('linear');
    expect(water.passes.length).toBe(1);
    expect(water.passes[0].name).toBe('forward');
    expect(JSON.stringify(water.passes)).toContain('cyberpunk_pdr::mimetic_water_curtain_v10');
    expect((water.values as Record<string, unknown>).transmission).toBe(1);
    expect((water.values as Record<string, unknown>).ior).toBeCloseTo(1.333, 3);
    expect(water.parameters?.some(p => p.name === 'transmission' && p.optional === false)).toBe(true);

    const pool = mimeticPlungePoolMaterial();
    expect(pool.colorSpace).toBe('linear');
    expect(pool.passes.length).toBe(1);
    expect(JSON.stringify(pool.passes)).toContain('cyberpunk_pdr::mimetic_plunge_pool_v6');
    expect((pool.values as Record<string, unknown>).transmission).toBe(1);

    const glass = barOuterGlazingMaterial();
    expect(glass.colorSpace).toBe('linear');
    expect(glass.passes.length).toBe(1);
    expect(JSON.stringify(glass.passes)).toContain('cyberpunk_pdr::bar_protective_glass_v6');
    expect(JSON.stringify(glass.passes[0].renderState?.blend)).toContain('one-minus-src-alpha');

    const caustics = barWaterfallCausticsMaterial();
    expect(JSON.stringify(caustics.passes)).toContain('cyberpunk_pdr::bar_waterfall_caustics_v4');
    expect(caustics.passes.length).toBe(1);
  });

  it('retires all legacy low-poly bar facing meshes including 60-vert Y-layer clear glazing', () => {
    expect(STEP4_RETIRED_BAR_VISUALS).toContain('Cobalt kiln cast modules');
    expect(STEP4_RETIRED_BAR_VISUALS).toContain('Y-layer flowing water');
    expect(STEP4_RETIRED_BAR_VISUALS).toContain('Y-layer clear glazing');
  });
});
