import fs from 'node:fs';
import {expect, test} from 'vitest';
import {STAGE_B_HIGHPOLY_SCENE_GUID, STAGE_B_SAMPLER_GUID, stageBHoloMaterial} from '../pdr-stage-b-cyberpunk';
import {isRetiredSapphireFoyerVisual} from '../pdr-step2-sapphire-foyer';

test('Stage B dynamic WGSL holographic materials declare phase, accent, and secondary uniforms', () => {
  const cyan = stageBHoloMaterial('cyan');
  const magenta = stageBHoloMaterial('magenta');
  expect(JSON.stringify(cyan.passes)).toContain('cyberpunk_pdr::stage_b_holo');
  expect(JSON.stringify(magenta.passes)).toContain('cyberpunk_pdr::stage_b_holo');
  expect(cyan.parameters?.map(p => p.name)).toEqual(expect.arrayContaining(['phase', 'accent', 'secondary']));
  expect(cyan.values?.phase).toBe(0);
  expect(magenta.values?.phase).toBe(0);
});

test('PDR-StageB-HighPoly.glb contains open-stage 1F fluted sconces, 6 booth holo armrests, 2F coves, and 05 floor inlay', () => {
  expect(fs.existsSync('assets/PDR-StageB-HighPoly.glb')).toBe(true);
  const meta = JSON.parse(fs.readFileSync('assets/PDR-StageB-HighPoly.glb.meta.json', 'utf8'));
  const sceneSub = meta.subAssets.find((s: {kind: string; guid: string}) => s.kind === 'scene');
  const samplerSub = meta.subAssets.find((s: {kind: string; guid: string}) => s.kind === 'sampler');
  expect(sceneSub?.guid).toBe(STAGE_B_HIGHPOLY_SCENE_GUID);
  expect(samplerSub?.guid).toBe(STAGE_B_SAMPLER_GUID);

  const nodeNames: string[] = meta.importSettings.diagnostics.nodeNames;
  expect(nodeNames.some(n => n.includes('STAGEB_Tower_') || n.includes('STAGEB_Arch_'))).toBe(false);
  expect(nodeNames).toEqual(expect.arrayContaining([
    'STAGEB_Sconces_1F',
    'STAGEB_BoothArmrest_Pads',
    'STAGEB_2FCoves',
    'STAGEB_FloorInlay',
    'STAGEB_BoothHolo_DW1_MainRing',
    'STAGEB_BoothHolo_DW3_MainRing',
    'STAGEB_BoothHolo_DW5_MainRing',
    'STAGEB_BoothHolo_DE1_MainRing',
    'STAGEB_BoothHolo_DE3_MainRing',
    'STAGEB_BoothHolo_DE5_MainRing',
  ]));

  expect(isRetiredSapphireFoyerVisual('RAIL_GAL_W')).toBe(true);
  expect(isRetiredSapphireFoyerVisual('RAIL_GAL_E')).toBe(true);
});
