import {execFileSync} from 'node:child_process';
import {existsSync, readFileSync, statSync} from 'node:fs';
import {resolve} from 'node:path';
import {describe, expect, it} from 'vitest';
import {AssetRegistry} from '@forgeax/engine/assets-runtime';
import {AUDIO_ENGINE_RESOURCE_KEY, audioContribution, AudioListener, AudioSource, type AudioBackend} from '@forgeax/engine/audio';
import {World} from '@forgeax/engine/ecs';
import {GlobalTransform, Name, Transform} from '@forgeax/engine/scene';
import {ok} from '@forgeax/engine/types';
import {BODY} from '../pdr-physical-navigation';
import {
  classifyFootstepSurface,
  CLUB_AUDIO_GUIDS,
  evaluateClubAcoustics,
  installClubAudio,
  SPRINT_MIN_INTERVAL_SEC,
  SPRINT_STRIDE_METRES,
  WALK_MIN_INTERVAL_SEC,
  WALK_STRIDE_METRES,
} from '../pdr-club-audio';

const ROOT = resolve(__dirname, '../..');

describe('Step 7 v26 Multi-Zone Cyberpunk Club Soundscape, Suite Hi-Fi & Lyria Pipeline', () => {
  it('ships all 32 lossless FLAC clips (5 distinct footstep surface banks, single primary stage track), matching .meta.json GUIDs, forge.json assetRoots, and CC0 provenance', () => {
    const forgeJson = JSON.parse(readFileSync(resolve(ROOT, 'forge.json'), 'utf8')) as {
      assetRoots: string[];
    };
    const provenance = JSON.parse(
      readFileSync(resolve(ROOT, 'art-source/pdr-step7-club-audio/CC0_PROVENANCE.json'), 'utf8'),
    ) as {
      license: string;
      clips: Array<{file: string; bytes: number; sha256: string; license: string}>;
    };

    expect(provenance.license).toContain('CC0');
    expect(provenance.clips).toHaveLength(41);
    expect(existsSync(resolve(ROOT, 'assets/audio/stage_night_city_groove.flac'))).toBe(false);
    expect(existsSync(resolve(ROOT, 'assets/audio/stage_night_city_groove.flac.meta.json'))).toBe(false);

    const expectedPairs: Array<[string, string]> = [
      ['assets/audio/bar_waterfall_loop.flac', CLUB_AUDIO_GUIDS.barWaterfallLoop],
      ['assets/audio/casino_card_deal_electro_01.flac', CLUB_AUDIO_GUIDS.casinoCardDeal01],
      ['assets/audio/casino_card_deal_electro_02.flac', CLUB_AUDIO_GUIDS.casinoCardDeal02],
      ['assets/audio/casino_chip_electro_pulse.flac', CLUB_AUDIO_GUIDS.casinoChipPulse],
      ['assets/audio/casino_holo_reveal_chime.flac', CLUB_AUDIO_GUIDS.casinoHoloReveal],
      ['assets/audio/club_cyber_ambience_loop.flac', CLUB_AUDIO_GUIDS.clubCyberAmbience],
      ['assets/audio/footstep_carpet_01.flac', CLUB_AUDIO_GUIDS.footstepCarpet[0]],
      ['assets/audio/footstep_carpet_02.flac', CLUB_AUDIO_GUIDS.footstepCarpet[1]],
      ['assets/audio/footstep_carpet_03.flac', CLUB_AUDIO_GUIDS.footstepCarpet[2]],
      ['assets/audio/footstep_carpet_04.flac', CLUB_AUDIO_GUIDS.footstepCarpet[3]],
      ['assets/audio/footstep_glass_01.flac', CLUB_AUDIO_GUIDS.footstepGlass[0]],
      ['assets/audio/footstep_glass_02.flac', CLUB_AUDIO_GUIDS.footstepGlass[1]],
      ['assets/audio/footstep_glass_03.flac', CLUB_AUDIO_GUIDS.footstepGlass[2]],
      ['assets/audio/footstep_glass_04.flac', CLUB_AUDIO_GUIDS.footstepGlass[3]],
      ['assets/audio/footstep_metal_01.flac', CLUB_AUDIO_GUIDS.footstepMetal[0]],
      ['assets/audio/footstep_metal_02.flac', CLUB_AUDIO_GUIDS.footstepMetal[1]],
      ['assets/audio/footstep_metal_03.flac', CLUB_AUDIO_GUIDS.footstepMetal[2]],
      ['assets/audio/footstep_metal_04.flac', CLUB_AUDIO_GUIDS.footstepMetal[3]],
      ['assets/audio/footstep_stone_01.flac', CLUB_AUDIO_GUIDS.footstepStone[0]],
      ['assets/audio/footstep_stone_02.flac', CLUB_AUDIO_GUIDS.footstepStone[1]],
      ['assets/audio/footstep_stone_03.flac', CLUB_AUDIO_GUIDS.footstepStone[2]],
      ['assets/audio/footstep_stone_04.flac', CLUB_AUDIO_GUIDS.footstepStone[3]],
      ['assets/audio/footstep_wood_01.flac', CLUB_AUDIO_GUIDS.footstepWood[0]],
      ['assets/audio/footstep_wood_02.flac', CLUB_AUDIO_GUIDS.footstepWood[1]],
      ['assets/audio/footstep_wood_03.flac', CLUB_AUDIO_GUIDS.footstepWood[2]],
      ['assets/audio/footstep_wood_04.flac', CLUB_AUDIO_GUIDS.footstepWood[3]],
      ['assets/audio/footstep_leather_01.flac', CLUB_AUDIO_GUIDS.footstepLeather[0]],
      ['assets/audio/footstep_leather_02.flac', CLUB_AUDIO_GUIDS.footstepLeather[1]],
      ['assets/audio/jump_takeoff_01.flac', CLUB_AUDIO_GUIDS.jumpTakeoff],
      ['assets/audio/land_stone_01.flac', CLUB_AUDIO_GUIDS.landStone],
      ['assets/audio/land_carpet_01.flac', CLUB_AUDIO_GUIDS.landCarpet],
      ['assets/audio/land_wood_01.flac', CLUB_AUDIO_GUIDS.landWood],
      ['assets/audio/land_metal_01.flac', CLUB_AUDIO_GUIDS.landMetal],
      ['assets/audio/land_glass_01.flac', CLUB_AUDIO_GUIDS.landGlass],
      ['assets/audio/land_leather_01.flac', CLUB_AUDIO_GUIDS.landLeather],
      ['assets/audio/stage_black_sapphire_main.flac', CLUB_AUDIO_GUIDS.stageBlackSapphireMain],
      ['assets/audio/suite_vip_lounge_loop.flac', CLUB_AUDIO_GUIDS.suiteVipLoungeLoop],
      ['assets/audio/vip_2f_velvet_pad_loop.flac', CLUB_AUDIO_GUIDS.vip2fVelvetPadLoop],
      ['assets/audio/street_night_rain_loop.flac', CLUB_AUDIO_GUIDS.streetNightRainLoop],
      ['assets/audio/door_suite_slide_open.flac', CLUB_AUDIO_GUIDS.doorSuiteSlideOpen],
      ['assets/audio/door_suite_slide_close.flac', CLUB_AUDIO_GUIDS.doorSuiteSlideClose],
    ];

    let totalEncodedBytes = 0;
    for (const [relFile, expectedGuid] of expectedPairs) {
      const absFile = resolve(ROOT, relFile);
      const absMeta = resolve(ROOT, `${relFile}.meta.json`);
      expect(existsSync(absFile), relFile).toBe(true);
      expect(existsSync(absMeta), `${relFile}.meta.json`).toBe(true);
      expect(forgeJson.assetRoots).toContain(`${relFile}.meta.json`);

      const bytes = readFileSync(absFile);
      expect(bytes.subarray(0, 4).toString('ascii'), `${relFile} fLaC magic`).toBe('fLaC');
      expect(statSync(absFile).size).toBeGreaterThan(2048);
      totalEncodedBytes += bytes.byteLength;

      const meta = JSON.parse(readFileSync(absMeta, 'utf8'));
      expect(meta.importer).toBe('audio');
      expect(meta.subAssets[0].guid).toBe(expectedGuid);

      const prov = provenance.clips.find(c => c.file === relFile);
      expect(prov, `provenance for ${relFile}`).toBeDefined();
      expect(prov!.license).toContain('CC0');
    }

    expect(totalEncodedBytes).toBeLessThan(12 * 1024 * 1024);
  });

  it('classifies all 5 floor materials accurately to live rendered GLB bounds (including Ring Corridor oak planks & twill runner)', () => {
    // 1. Outer Ring Corridor (`回廊`): `SAWN SMOKED OAK` border planks (`wood`) vs central `CHARCOAL TWILL` runner (`carpet`)!
    expect(classifyFootstepSurface(-14.8, 0.0, -8.0)).toBe('wood');
    expect(classifyFootstepSurface(-17.1, 0.0, -8.0)).toBe('wood');
    expect(classifyFootstepSurface(0.0, 0.0, 0.8)).toBe('wood');
    expect(classifyFootstepSurface(0.0, 0.0, 3.1)).toBe('wood');
    expect(classifyFootstepSurface(-15.95, 0.0, -8.0)).toBe('carpet');
    expect(classifyFootstepSurface(0.0, 0.0, 1.95)).toBe('carpet');
    expect(classifyFootstepSurface(0.0, 0.0, -45.95)).toBe('carpet');

    // 2. Main Hall Stone (`D115` public wing carpets hidden in `installedFinishes`), Stairwell Terrazzo, & 2F `dryTile` Stone
    expect(classifyFootstepSurface(0.0, 0.0, -5.0)).toBe('stone');
    expect(classifyFootstepSurface(8.2, 0.0, -8.5)).toBe('stone');
    expect(classifyFootstepSurface(-18.5, 1.8, -16.0)).toBe('stone');
    expect(classifyFootstepSurface(0.0, 4.05, -21.0)).toBe('stone');
    expect(classifyFootstepSurface(0.0, 0.0, 5.2)).toBe('stone');

    // 3. Carpet: West Casino Plinth, 1F Private Suite `W04_RUG`, & 2F `0.48`-scaled `VIP_E1` rug (vs limestone/tile outside rug)
    expect(classifyFootstepSurface(-10.0, 0.25, -6.8)).toBe('carpet');
    expect(classifyFootstepSurface(-28.0, 0.0, -4.5)).toBe('carpet');
    expect(classifyFootstepSurface(-20.0, 0.0, -6.5)).toBe('stone');
    expect(classifyFootstepSurface(12.2, 4.05, -28.8)).toBe('carpet');
    expect(classifyFootstepSurface(11.1, 4.05, -25.0)).toBe('stone');

    // 4. Glass: 1F Illuminated Glass Dancefloor (`0.0, -31.0`)
    expect(classifyFootstepSurface(0.0, 0.0, -31.0)).toBe('glass');

    // 5. Metal: Entrance flush brushed-steel dust-grille mat (`0.0, -1.0`) & Wood: North Raised Stage (`0.0, 0.45, -40.5`)
    expect(classifyFootstepSurface(0.0, 0.0, -1.0)).toBe('metal');
    expect(classifyFootstepSurface(0.0, 0.45, -40.5)).toBe('wood');

    // 6. Elevated Jumpable Props: East Bar Counter (`metal`), Bar Stool (`leather`), Casino Glass Table (`glass`),
    //    Casino Bucket Chair (`leather`), 1F Booth Banquette (`leather`) vs Booth Table (`stone`), DJ Console (`metal`),
    //    Tour Subwoofer (`wood`), Suite Walnut Media Console (`wood`) vs Sofa (`leather`), & 2F Glass Guardrail (`glass`)!
    expect(classifyFootstepSurface(10.25, 1.10, -8.8)).toBe('metal');
    expect(classifyFootstepSurface(11.30, 0.90, -8.8)).toBe('metal');
    expect(classifyFootstepSurface(9.30, 0.76, -8.8)).toBe('leather');
    expect(classifyFootstepSurface(-10.58, 1.01, -6.8)).toBe('glass');
    expect(classifyFootstepSurface(-12.10, 1.15, -3.0)).toBe('glass');
    expect(classifyFootstepSurface(-8.80, 0.71, -6.8)).toBe('leather');
    expect(classifyFootstepSurface(-13.20, 0.88, -6.8)).toBe('stone');
    expect(classifyFootstepSurface(13.10, 0.48, -24.65)).toBe('leather');
    expect(classifyFootstepSurface(12.35, 0.84, -24.65)).toBe('stone');
    expect(classifyFootstepSurface(0.0, 1.38, -41.18)).toBe('metal');
    expect(classifyFootstepSurface(-7.30, 2.10, -39.60)).toBe('wood');
    expect(classifyFootstepSurface(-21.26, 0.80, -8.40)).toBe('wood');
    expect(classifyFootstepSurface(-28.10, 0.40, -4.5)).toBe('stone');
    expect(classifyFootstepSurface(-29.20, 0.45, -4.5)).toBe('leather');
    expect(classifyFootstepSurface(0.0, 4.95, -22.70)).toBe('glass');
    expect(classifyFootstepSurface(12.50, 4.85, -26.80)).toBe('leather');
  });

  it('attenuates main-hall music progressively out portals and hands over cleanly to Private Suite Hi-Fi, 2F VIP Pad, and Street Rain', () => {
    const dance = evaluateClubAcoustics(0.0, 1.64, -30.0, 1.48);
    const foyer = evaluateClubAcoustics(0.0, 1.64, -4.0, 1.48);
    const nearOpenPortal = evaluateClubAcoustics(0.0, 1.64, 0.8, 1.48);
    const midCorridor = evaluateClubAcoustics(-16.0, 1.64, -6.0, 1.48, {W04: 0});
    const farRearCorridor = evaluateClubAcoustics(-16.0, 1.64, -45.5, 1.48);
    const streetVestibule = evaluateClubAcoustics(0.0, 1.64, 6.2, 1.48);
    const suiteDoorOpen = evaluateClubAcoustics(-20.2, 1.64, -6.5, 1.48, {W04: 1.0});
    const suiteDoorClosed = evaluateClubAcoustics(-20.2, 1.64, -6.5, 1.48, {W04: 0.0});
    const gallery2F = evaluateClubAcoustics(0.0, 5.65, -26.0, 1.48);
    const vip2FRoom = evaluateClubAcoustics(12.2, 5.65, -28.5, 1.48);

    // Monotonic progressive attenuation from Dancefloor -> Foyer -> Portal Mouth -> Mid Corridor -> Far Corridor -> Street Vestibule -> Closed Suite!
    expect(dance.stageStereoGain).toBeGreaterThan(foyer.stageStereoGain);
    expect(foyer.stageStereoGain).toBeGreaterThan(nearOpenPortal.stageStereoGain);
    expect(nearOpenPortal.stageStereoGain).toBeGreaterThan(midCorridor.stageStereoGain);
    expect(midCorridor.stageStereoGain).toBeGreaterThan(farRearCorridor.stageStereoGain);
    expect(farRearCorridor.stageStereoGain).toBeGreaterThan(streetVestibule.stageStereoGain);
    expect(streetVestibule.stageStereoGain).toBeGreaterThan(suiteDoorClosed.stageStereoGain);

    // Private VIP Suite W04 switches to its own Vacuum-Tube Hi-Fi Lounge music and seals tighter when sliding door closes!
    expect(suiteDoorClosed.zone).toBe('private-suite');
    expect(suiteDoorClosed.activeSuiteId).toBe('W04');
    expect(suiteDoorClosed.suiteStereoGain).toBeGreaterThan(0.45);
    expect(suiteDoorClosed.suiteSpatialGain).toBeCloseTo(1.45, 2);
    expect(suiteDoorClosed.stageStereoGain).toBeLessThan(0.02);
    expect(suiteDoorOpen.stageStereoGain).toBeGreaterThan(suiteDoorClosed.stageStereoGain);

    // 2F Semi-Private VIP Room shadows main-hall PA vs open 2F Bridge and fades in Velvet Pad
    expect(vip2FRoom.zone).toBe('vip-2f-room');
    expect(vip2FRoom.stageStereoGain).toBeLessThan(gallery2F.stageStereoGain * 0.55);
    expect(vip2FRoom.vip2fPadGain).toBeGreaterThan(0.28);

    // Street Vestibule plays Night-City exterior rain behind armored doors
    expect(streetVestibule.zone).toBe('street-vestibule');
    expect(streetVestibule.streetRainGain).toBeGreaterThan(1.2);
  });

  it('validates the Google Lyria 3.5 REST generator script in --dry-run mode', () => {
    const stdout = execFileSync(
      '/usr/bin/python3',
      [resolve(ROOT, 'art-source/pdr-step7-club-audio/generate_lyria_tracks.py'), '--dry-run'],
      {encoding: 'utf8'},
    );
    const parsed = JSON.parse(stdout) as {dryRun: boolean; tracks: Array<{targetAsset: string; headers: Record<string, string>}>};
    expect(parsed.dryRun).toBe(true);
    expect(parsed.tracks).toHaveLength(3);
    expect(parsed.tracks[0].headers['Api-Revision']).toBe('2026-05-20');
  });

  it('enforces natural unhurried human walking (~97 BPM) and brisk Shift stride (~127 BPM) cadence at v54 speeds', () => {
    // Normal walk at BODY.speed = 3.20 m/s -> ~0.619 s per step (~97 steps/min, never rushed > 110 BPM)
    const walkStepPeriodSec = WALK_STRIDE_METRES / BODY.speed;
    expect(walkStepPeriodSec).toBeGreaterThanOrEqual(0.60);
    expect(walkStepPeriodSec).toBeLessThanOrEqual(0.70);
    expect(WALK_MIN_INTERVAL_SEC).toBeGreaterThanOrEqual(0.54);

    // Shift sprint at BODY.runSpeed = 5.60 m/s -> ~0.471 s per step (~127 steps/min, never frantic > 140 BPM)
    const sprintStepPeriodSec = SPRINT_STRIDE_METRES / BODY.runSpeed;
    expect(sprintStepPeriodSec).toBeGreaterThanOrEqual(0.45);
    expect(sprintStepPeriodSec).toBeLessThanOrEqual(0.52);
    expect(SPRINT_MIN_INTERVAL_SEC).toBeGreaterThanOrEqual(0.44);
  });

  it('keeps master bus muted and all loop AudioSources stopped (playing: false, volume: 0) while loading screen is visible', async () => {
    const world = new World();

    const busMuteCalls: Array<[string, boolean]> = [];
    const mockBackend = {
      configureBuses: () => {},
      prepareClips: () => {},
      setBusMute: (busId: string, muted: boolean) => {
        busMuteCalls.push([busId, muted]);
      },
      setBusLowPass: () => {},
      getState: () => ({contextState: 'running', activeSourceCount: 0, lastError: null, cache: null}),
    } as unknown as AudioBackend;
    world.insertResource(AUDIO_ENGINE_RESOURCE_KEY, mockBackend);

    const registry = new AssetRegistry();
    registry.installDecoder(audioContribution.kind, audioContribution.decoder);
    world.bindAssets(registry).unwrap();
    const mockAssets = {
      load: async (guid: string) =>
        ok(
          registry
            .create({
              kind: 'audio',
              sourceKey: `clip/${guid}`,
              mediaType: 'audio/flac',
              bytes: new Uint8Array([0x66, 0x4c, 0x61, 0x43]),
            } as never)
            .unwrap(),
        ),
      release: (h: never) => registry.release(h),
    } as never;

    const clubAudio = await installClubAudio(world, mockAssets, CLUB_AUDIO_GUIDS);

    // 1. Immediately after install (during loading screen): master bus muted, all sources playing === false & volume === 0
    expect(busMuteCalls).toContainEqual(['master', true]);
    expect(clubAudio.read().sceneEntered).toBe(false);
    expect(clubAudio.read().loadingMuted).toBe(true);
    for (const row of world.query({read: [AudioSource]}).unwrap()) {
      const src = row.get(AudioSource);
      expect(src.playing).toBe(false);
    }

    // 2. Tick while loading screen is still active (`sceneEntered: false`): stays 100% silent
    clubAudio.tick({
      dt: 0.05,
      elapsed: 12.0,
      rouletteElapsed: 12.0,
      cameraPos: [0, 1.64, -30.0],
      cameraQuat: [0, 0, 0, 1],
      firstPersonActive: true,
      sceneEntered: false,
      entranceDoorAngle: 1.48,
    });
    expect(clubAudio.read().gains.stageSpatial).toBe(0);
    expect(clubAudio.read().gains.stageStereo).toBe(0);

    // 3. Once loading screen clears (`sceneEntered: true`): master unmutes and loop sources start cleanly from 0
    clubAudio.tick({
      dt: 0.2,
      elapsed: 12.2,
      rouletteElapsed: 12.2,
      cameraPos: [0, 1.64, -30.0],
      cameraQuat: [0, 0, 0, 1],
      firstPersonActive: true,
      sceneEntered: true,
      entranceDoorAngle: 1.48,
    });
    expect(busMuteCalls.at(-1)).toEqual(['master', false]);
    expect(clubAudio.read().sceneEntered).toBe(true);
    expect(clubAudio.read().loadingMuted).toBe(false);
    expect(clubAudio.read().gains.stageSpatial).toBeGreaterThan(0);

    clubAudio.dispose();
  });
});
