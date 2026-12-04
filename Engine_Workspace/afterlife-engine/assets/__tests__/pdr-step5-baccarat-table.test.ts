import fs from 'node:fs';
import path from 'node:path';
import {AssetRegistry} from '@forgeax/engine/assets-runtime';
import {World} from '@forgeax/engine/ecs';
import {createBoxGeometry, packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {Materials, MeshFilter, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import {ok, type AssetHandle, type MeshAsset} from '@forgeax/engine/types';
import {describe, expect, it} from 'vitest';
import {CASINO_ROULETTE_TABLES} from '../pdr-roulette-settlement';
import {readableMesh} from '../pdr-mesh-channels';
import {
  CASINO_PIT_TABLE_MOVES,
  STEP5_BACCARAT_SCENE_GUID,
  STEP5_RETIRED_COLLIDERS,
  STEP5_SAMPLER_GUID,
  STEP5_SOLID_COLLIDERS,
  baccaratHoloBeamMaterial,
  baccaratHoloFieldMaterial,
  installStep5BaccaratTable,
} from '../pdr-step5-baccarat-table';

describe('Step 5 Staggered Casino Salon, VIP Cocktail Booths & Multi-Layer 3D Holograms', () => {
  it('registers 16-mesh PDR-Step5-Baccarat-Table.glb with UASTC + mipmap compression and valid GUIDs', () => {
    const metaPath = path.resolve(__dirname, '../PDR-Step5-Baccarat-Table.glb.meta.json');
    const meta = JSON.parse(fs.readFileSync(metaPath, 'utf8'));
    expect(meta.importSettings.compressionMode).toBe('uastc');
    expect(meta.importSettings.mipmap).toBe(true);

    const guids = new Set<string>(meta.subAssets.map((s: {guid: string}) => s.guid));
    expect(guids.has(STEP5_BACCARAT_SCENE_GUID)).toBe(true);
    expect(guids.has(STEP5_SAMPLER_GUID)).toBe(true);

    const nodeNames: string[] = meta.importSettings.diagnostics.nodeNames;
    expect(nodeNames).toEqual(expect.arrayContaining([
      'BC_CASINO_LOUNGE_SEATING',
      'BC_TABLETOP_LAYOUT',
      'BC_DEALER_HARDWARE',
      'BC_PLAYER_BETS',
      'BC_HOLO_CARD_P1',
      'BC_HOLO_CARD_P2',
      'BC_HOLO_CARD_B1',
      'BC_HOLO_CARD_B2',
      'BC_HOLO_CROWN_OUTER',
      'BC_HOLO_CROWN_INNER',
      'BC_HOLO_CROWN_CORE',
      'BC_HOLO_SCORE_P',
      'BC_HOLO_SCORE_B',
      'BC_HOLO_FAN_PUNTO',
      'BC_HOLO_FAN_CROWN',
      'BC_HOLO_FAN_BANCO',
    ]));
  });

  it('keeps roulette settlement table poses locked to the staggered V-chevron table moves', () => {
    expect(STEP5_SOLID_COLLIDERS).toEqual(['BC_CASINO_LOUNGE_SEATING']);
    expect(STEP5_RETIRED_COLLIDERS).toEqual(['SF_CASINO_BANQUETTE']);
    expect(CASINO_ROULETTE_TABLES[0]).toMatchObject({
      x: CASINO_PIT_TABLE_MOVES[0].nextX,
      z: CASINO_PIT_TABLE_MOVES[0].nextZ,
      yaw: CASINO_PIT_TABLE_MOVES[0].yaw,
    });
    expect(CASINO_ROULETTE_TABLES[1]).toMatchObject({
      x: CASINO_PIT_TABLE_MOVES[2].nextX,
      z: CASINO_PIT_TABLE_MOVES[2].nextZ,
      yaw: CASINO_PIT_TABLE_MOVES[2].yaw,
    });
  });

  it('retires SF_CASINO_BANQUETTE, strips legacy chairs, relocates 3 tables with collider sync, and rolls back cleanly', async () => {
    const world = new World();
    const registry = new AssetRegistry();
    world.bindAssets(registry).unwrap();

    const base = createBoxGeometry(1, 1, 1).unwrap();
    // Tri 0: South roulette pedestal at (-9.55, 0.50, -3.35) -> must relocate to (-9.18, 0.50, -3.48)
    // Tri 1: Middle baccarat pedestal at (-9.25, 0.50, -6.80) -> must relocate to (-10.58, 0.50, -6.80)
    // Tri 2: Legacy colliding chair at (-9.07, 0.65, -4.83) -> must be stripped!
    const positions = new Float32Array([
      -9.55, 0.50, -3.35, -9.50, 0.50, -3.35, -9.55, 0.55, -3.30,
      -9.25, 0.50, -6.80, -9.20, 0.50, -6.80, -9.25, 0.55, -6.75,
      -9.07, 0.65, -4.83, -9.00, 0.65, -4.83, -9.07, 0.70, -4.78,
    ]);
    const normals = new Float32Array(27).fill(0);
    for (let i = 0; i < 9; i++) normals[i * 3 + 1] = 1;
    const uvs = new Float32Array(18).fill(0);
    const indices = new Uint32Array([0, 1, 2, 3, 4, 5, 6, 7, 8]);
    const attributes = {position: positions, normal: normals, uv0: uvs};
    const packed = packInterleavedVertexAttributes(attributes, 9).unwrap();
    const origMesh: MeshAsset = {
      ...base,
      attributes,
      vertices: packed.vertices,
      indices,
      submeshes: [{...base.submeshes[0], indexOffset: 0, indexCount: 9, vertexCount: 9, materialSlot: 0}],
    };
    const origHandle: AssetHandle<'mesh'> = registry.create(origMesh).unwrap();
    const matHandle = registry.create(Materials.standard({baseColor: [1, 1, 1, 1]})).unwrap();

    const banqEntity = world.spawn({component: Name, data: {value: 'SF_CASINO_BANQUETTE'}}).unwrap();
    const tablesEntity = world.spawn(
      {component: Name, data: {value: 'SF_CASINO_TABLES'}},
      {component: Transform, data: {pos: [0, 0, 0], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
      {component: MeshFilter, data: {assetHandle: origHandle}},
    ).unwrap();
    const hallCollisionSources = new Map<number, AssetHandle<'mesh'>>([[tablesEntity, origHandle]]);

    const adapter = {
      parseGuid: (g: string) => g,
      read: (h: any) => registry.read(h),
      create: (d: any) => registry.create(d),
      copy: (h: any) => registry.copy(h),
      update: (h: any, p: any) => registry.update(h, p),
      load: async (_g: string, kind: string) => ok(kind === 'material' ? matHandle : (777 as any)),
      release: (h: any) => (h === 777 || h === matHandle ? ok(undefined) : registry.release(h)),
      instantiate: (_scene: any, w: World) => ok(w.spawn({component: Name, data: {value: 'BC_ROOT'}}).unwrap()),
    } as any;

    const mod = await installStep5BaccaratTable(world, adapter, {
      sceneGuid: 'scene-guid',
      holoFieldCyanGuid: 'm1',
      holoFieldCoralGuid: 'm2',
      holoBeamCyanGuid: 'm3',
      holoBeamGoldGuid: 'm4',
      holoBeamCoralGuid: 'm5',
      hallCollisionSources,
    });

    expect(mod.read().retiredBanquette).toBe(true);
    expect(mod.read().strippedLegacyChairTris).toBe(1);
    expect(world.get(banqEntity, Visibility).unwrap().state).toBe(VisibilityStateValue.hidden);

    const nextHandle = world.get(tablesEntity, MeshFilter).unwrap().assetHandle;
    expect(nextHandle).not.toBe(origHandle);
    expect(hallCollisionSources.get(tablesEntity)).toBe(nextHandle);
    const updated = readableMesh(registry.read(nextHandle).unwrap() as MeshAsset);
    expect(updated.indices?.length).toBe(6); // 2 table tris kept, 1 colliding chair tri stripped
    const pOut = updated.attributes.position as Float32Array;
    expect(pOut[0]).toBeCloseTo(-9.18, 4);
    expect(pOut[2]).toBeCloseTo(-3.48, 4);
    expect(pOut[9]).toBeCloseTo(-10.58, 4);
    expect(pOut[11]).toBeCloseTo(-6.80, 4);

    mod.dispose();
    expect(world.get(banqEntity, Visibility).unwrap().state).toBe(VisibilityStateValue.inherited);
    expect(world.get(tablesEntity, MeshFilter).unwrap().assetHandle).toBe(origHandle);
    expect(hallCollisionSources.get(tablesEntity)).toBe(origHandle);
  });

  it('builds linear Forward-OIT 3D holographic scan-field and projector beam materials', () => {
    const cyanField = baccaratHoloFieldMaterial('cyan');
    const coralField = baccaratHoloFieldMaterial('coral');
    expect(cyanField.colorSpace).toBe('linear');
    expect(cyanField.passes.length).toBe(1);
    expect(cyanField.passes[0].name).toBe('forward');
    expect(JSON.stringify(cyanField.passes)).toContain('cyberpunk_pdr::baccarat_holo_field_v2');
    expect(coralField.passes.length).toBe(1);

    for (const p of ['cyan', 'gold', 'coral'] as const) {
      const beam = baccaratHoloBeamMaterial(p);
      expect(beam.colorSpace).toBe('linear');
      expect(beam.passes.length).toBe(1);
      expect(JSON.stringify(beam.passes)).toContain('cyberpunk_pdr::baccarat_holo_beam_v2');
    }
  });
});
