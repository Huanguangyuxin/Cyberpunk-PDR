/**
 * Step 7 v26 Multi-Zone Cyberpunk Nightclub Spatial Soundscape (`pdr-club-audio.ts`):
 *
 * Implements full-club 8-zone acoustic propagation, portal-distance & multi-wall stage-PA
 * attenuation, private VIP suite vacuum-tube Hi-Fi music handover, 2F semi-private VIP velvet
 * ambience, street-vestibule Night City rain, and automatic sliding / hinged door SFX:
 *
 *  1. Stage Clubbing Music (`舞台的蹦迪声音` — Black Sapphire style + Portal/Wall Attenuation):
 *     - Full-range 18.5 kHz in dancefloor -> 6.8–8.8 kHz in foyer -> continuous distance-from-portal
 *       attenuation across all 5 hall exit portals (`Main Entrance + 1F W/E + 2F W/E`) into the outer
 *       ring corridor & enclosed stairwells (`320–950 Hz`) -> `205 Hz` distant pulse in the street
 *       vestibule -> near-total double-wall isolation (`0.012` @ `185 Hz`) inside closed 1F private suites!
 *  2. 1F Outer Private VIP Suites (`W04 / W01 / E01 / E04` — `私密包厢专属胆机音乐` + 自动移门联动):
 *     - Dedicated `suite_vip_lounge_loop.flac` (warm vacuum-tube chill IDM / neo-jazz lounge) anchored
 *       in 3D on the active suite's glowing 4-tube `S6_SUITE_MEDIA_CONSOLES` amplifier + room stereo bed.
 *     - Coupled to each suite's real automatic reeded-glass pocket door (`fraction`, `target`): sliding
 *       open triggers `door_suite_slide_open.flac` and briefly lets faint corridor bass peek in; sliding
 *       shut triggers `door_suite_slide_close.flac` and seals the suite in intimate lounge tranquility.
 *  3. 2F Semi-Private VIP Rooms (`VIP_W1 / W2 / E1 / E2` — `二楼 VIP 半包厢隔墙柔化 + 丝绒氛围垫音`):
 *     - Crossing `|X| > 10.45 m` behind the 2F partition wall attenuates main-hall rave by ~60% and
 *       softens highs to `2.45–4.2 kHz` (strongest near the open quilted-oxblood door, softest at seating)
 *       while fading in `vip_2f_velvet_pad_loop.flac`.
 *  4. Street Entrance Vestibule (`Z = +3.6..+7.3 m` — `门廊夜之城门外夜雨底噪` + 正门玻璃门开合音效):
 *     - 3D `street_night_rain_loop.flac` behind the `Z = 7.08 m` armored double doors + `F`-key glass door SFX.
 *  5. Club Ambient Room Tone, Bar Dual-Emitter Waterfall, Casino Synchronized Smart-Shoe Electro SFX,
 *     and Surface-Aware Stone/Carpet Player Footsteps.
 */
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import {
  AUDIO_ENGINE_RESOURCE_KEY,
  AudioListener,
  AudioSource,
  type AudioBackend,
} from '@forgeax/engine/audio';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {GlobalTransform, Name, Transform} from '@forgeax/engine/scene';
import type {AssetHandle} from '@forgeax/engine/types';
import {sampleSettlement} from './pdr-roulette-cycle';
import type {SuiteDoorReadout} from './pdr-suite-doors';

export const CLUB_AUDIO_GUIDS = {
  barWaterfallLoop: '01a23cbc-19c9-7ddd-ab7f-b4b0a3c87f57',
  casinoCardDeal01: '01a23cbc-23a9-7040-91ae-23c1b7e58a92',
  casinoCardDeal02: '01a23cbc-2d9a-7581-83e5-5ce91841ddfc',
  casinoChipPulse: '01a23cbc-378a-7c6e-bf3c-c2281faf15ae',
  casinoHoloReveal: '01a23cbc-417e-75ec-aa0e-7ee446cfd39c',
  clubCyberAmbience: '01a23cbc-4b59-7052-8a5f-216f84bcf7c6',
  footstepCarpet: [
    '01a23cbc-5530-7ddf-8ad2-6bf18bc0091b',
    '01a23cbc-5f1b-7464-9743-7b93615ff238',
    '01a23cbc-6927-7e21-b5be-d90d9c82d66c',
    '01a23cbc-7319-787c-906f-165cd4627073',
  ] as const,
  footstepGlass: [
    '01a23d30-0d9e-7dc7-b4fd-52df19e67a48',
    '01a23d30-1759-7f36-aa32-eb4cf3e50d0d',
    '01a23d30-2107-74bc-8df4-cd47cde08ef3',
    '01a23d30-2abb-7da2-b35c-0d933cc5b01d',
  ] as const,
  footstepMetal: [
    '01a23d30-3490-79de-a2aa-6bfecd293012',
    '01a23d30-3e2c-7a50-b9d8-eef4576bd097',
    '01a23d30-47dd-75d3-85c8-170aa84fb108',
    '01a23d30-51b1-7deb-83b9-eea4789280b2',
  ] as const,
  footstepStone: [
    '01a23cbc-7cf6-7b4e-8da8-51032eec1678',
    '01a23cbc-86cd-705f-a020-6cd6ceca07d8',
    '01a23cbc-90a0-74d6-bff5-cd80ed4b0577',
    '01a23cbc-9a82-73ab-908f-1df26cc06952',
  ] as const,
  footstepWood: [
    '01a23d30-5b63-7f7c-b609-79212115478a',
    '01a23d30-6543-7cdc-b47c-3233b6a5b706',
    '01a23d30-6f16-76bf-9a9c-ecb18badc319',
    '01a23d30-78e3-73d5-a84f-158f8701f95f',
  ] as const,
  footstepLeather: [
    '01a23f0c-d79e-76b2-8852-1ecb6db8fbd6',
    '01a23f0c-e4ae-7396-8f05-4edd6c1ba75c',
  ] as const,
  jumpTakeoff: '01a23f0c-f1d0-7d29-8cc9-4a01b99098a0',
  landStone: '01a23f0c-fef8-74d4-990f-a5db7b7e19d1',
  landCarpet: '01a23f0d-0c04-74d5-b16f-68f1fe182f77',
  landWood: '01a23f0d-190c-7702-a430-5e35504f830a',
  landMetal: '01a23f0d-260b-7c20-b52e-2acb98ebeab8',
  landGlass: '01a23f0d-3307-7cd9-8a86-d3cc738d2246',
  landLeather: '01a23f0d-4023-7848-97e5-712402ee139b',
  stageBlackSapphireMain: '01a23cbc-a464-74d9-af78-f3ec41f3b5db',
  suiteVipLoungeLoop: '01a23d00-4434-7ac1-8801-e5d11a1d4ce9',
  vip2fVelvetPadLoop: '01a23d00-4ec8-7186-89f6-b4fed15d1aad',
  streetNightRainLoop: '01a23d00-58fb-7cab-b9e6-0eaee46672c5',
  doorSuiteSlideOpen: '01a23d00-62f6-70fe-b760-9e836ed72a4f',
  doorSuiteSlideClose: '01a23d00-6d0b-7a99-acaf-0914a6602ef2',
} as const;

export interface ClubAudioGuidConfig {
  readonly barWaterfallLoop: string;
  readonly casinoCardDeal01: string;
  readonly casinoCardDeal02: string;
  readonly casinoChipPulse: string;
  readonly casinoHoloReveal: string;
  readonly clubCyberAmbience: string;
  readonly footstepCarpet: readonly string[];
  readonly footstepGlass: readonly string[];
  readonly footstepLeather: readonly string[];
  readonly footstepMetal: readonly string[];
  readonly footstepStone: readonly string[];
  readonly footstepWood: readonly string[];
  readonly jumpTakeoff: string;
  readonly landStone: string;
  readonly landCarpet: string;
  readonly landWood: string;
  readonly landMetal: string;
  readonly landGlass: string;
  readonly landLeather: string;
  readonly stageBlackSapphireMain: string;
  readonly suiteVipLoungeLoop: string;
  readonly vip2fVelvetPadLoop: string;
  readonly streetNightRainLoop: string;
  readonly doorSuiteSlideOpen: string;
  readonly doorSuiteSlideClose: string;
}

export function clubAudioAssetRefs() {
  return {
    barWaterfallLoop: {$asset: CLUB_AUDIO_GUIDS.barWaterfallLoop},
    casinoCardDeal01: {$asset: CLUB_AUDIO_GUIDS.casinoCardDeal01},
    casinoCardDeal02: {$asset: CLUB_AUDIO_GUIDS.casinoCardDeal02},
    casinoChipPulse: {$asset: CLUB_AUDIO_GUIDS.casinoChipPulse},
    casinoHoloReveal: {$asset: CLUB_AUDIO_GUIDS.casinoHoloReveal},
    clubCyberAmbience: {$asset: CLUB_AUDIO_GUIDS.clubCyberAmbience},
    footstepCarpet: CLUB_AUDIO_GUIDS.footstepCarpet.map(guid => ({$asset: guid})),
    footstepGlass: CLUB_AUDIO_GUIDS.footstepGlass.map(guid => ({$asset: guid})),
    footstepLeather: CLUB_AUDIO_GUIDS.footstepLeather.map(guid => ({$asset: guid})),
    footstepMetal: CLUB_AUDIO_GUIDS.footstepMetal.map(guid => ({$asset: guid})),
    footstepStone: CLUB_AUDIO_GUIDS.footstepStone.map(guid => ({$asset: guid})),
    footstepWood: CLUB_AUDIO_GUIDS.footstepWood.map(guid => ({$asset: guid})),
    jumpTakeoff: {$asset: CLUB_AUDIO_GUIDS.jumpTakeoff},
    landStone: {$asset: CLUB_AUDIO_GUIDS.landStone},
    landCarpet: {$asset: CLUB_AUDIO_GUIDS.landCarpet},
    landWood: {$asset: CLUB_AUDIO_GUIDS.landWood},
    landMetal: {$asset: CLUB_AUDIO_GUIDS.landMetal},
    landGlass: {$asset: CLUB_AUDIO_GUIDS.landGlass},
    landLeather: {$asset: CLUB_AUDIO_GUIDS.landLeather},
    stageBlackSapphireMain: {$asset: CLUB_AUDIO_GUIDS.stageBlackSapphireMain},
    suiteVipLoungeLoop: {$asset: CLUB_AUDIO_GUIDS.suiteVipLoungeLoop},
    vip2fVelvetPadLoop: {$asset: CLUB_AUDIO_GUIDS.vip2fVelvetPadLoop},
    streetNightRainLoop: {$asset: CLUB_AUDIO_GUIDS.streetNightRainLoop},
    doorSuiteSlideOpen: {$asset: CLUB_AUDIO_GUIDS.doorSuiteSlideOpen},
    doorSuiteSlideClose: {$asset: CLUB_AUDIO_GUIDS.doorSuiteSlideClose},
  };
}

export type AcousticZoneName =
  | 'dancefloor'
  | 'mid-hall'
  | 'foyer-salon'
  | 'upper-gallery'
  | 'vip-2f-room'
  | 'outer-corridor'
  | 'street-vestibule'
  | 'private-suite';

export type FootstepSurfaceKind = 'carpet' | 'glass' | 'leather' | 'metal' | 'stone' | 'wood';

const BAR_EMITTER_SOUTH: readonly [number, number, number] = [9.05, 0.62, -6.80];
const BAR_EMITTER_NORTH: readonly [number, number, number] = [9.05, 0.62, -10.80];
const STAGE_PA_CENTER: readonly [number, number, number] = [0.00, 2.40, -38.80];
const STREET_RAIN_EMITTER: readonly [number, number, number] = [0.00, 1.55, 7.08];
const MAIN_ENTRANCE_DOOR_POS: readonly [number, number, number] = [0.00, 1.40, 0.15];
const BACCARAT_SHOE_POS: readonly [number, number, number] = [-10.58, 1.08, -6.80];
const ROULETTE_POS: readonly (readonly [number, number, number])[] = [
  [-9.18, 1.06, -3.48],
  [-9.18, 1.06, -10.12],
];

// Exact world positions of the 4 Outer Private VIP Suite Vacuum-Tube Hi-Fi Consoles & Sliding Doors!
export const OUTER_VIP_SUITES = {
  W04: {id: 'W04', doorPos: [-18.00, 1.25, -6.00] as const, consolePos: [-21.26, 0.96, -8.574] as const},
  W01: {id: 'W01', doorPos: [-18.00, 1.25, -28.20] as const, consolePos: [-21.26, 0.96, -35.924] as const},
  E01: {id: 'E01', doorPos: [18.00, 1.25, -26.40] as const, consolePos: [21.26, 0.96, -23.296] as const},
  E04: {id: 'E04', doorPos: [18.00, 1.25, -41.40] as const, consolePos: [21.26, 0.96, -35.066] as const},
} as const;

// 5 Architectural Portals connecting Main Hall <-> Outer Ring / Stairwells / Vestibule
const HALL_SIDE_PORTALS: readonly (readonly [number, number, number])[] = [
  [-14.10, 1.45, -15.20],
  [14.10, 1.45, -15.20],
  [-14.10, 5.20, -21.00],
  [14.10, 5.20, -21.00],
];

// 4 2F Semi-Private VIP Room Open Quilted-Oxblood Doorways (`|X| = 10.45 m`)
const VIP_2F_DOORWAYS: readonly (readonly [number, number, number])[] = [
  [-10.45, 5.15, -24.10],
  [-10.45, 5.15, -34.60],
  [10.45, 5.15, -24.10],
  [10.45, 5.15, -34.60],
];

const BACCARAT_CUES = [
  {phase: 0.03, kind: 'deal-punto-1' as const},
  {phase: 0.08, kind: 'deal-punto-2' as const},
  {phase: 0.13, kind: 'holo-reveal' as const},
  {phase: 0.47, kind: 'deal-banco-1' as const},
  {phase: 0.52, kind: 'deal-banco-2' as const},
  {phase: 0.57, kind: 'holo-reveal' as const},
  {phase: 0.80, kind: 'chip-settle' as const},
] as const;

// Natural human indoor walking & brisk-stride cadence constants (`v54`, aligned to BODY.speed=3.2 / runSpeed=5.6):
//   - Normal walk (`3.20 m/s`): 1.98 m stride -> ~0.619 s/step (~97 BPM calm indoor walk; min interval 0.55 s)
//   - Shift sprint (`5.60 m/s`): 2.64 m stride -> ~0.471 s/step (~127 BPM brisk stride; min interval 0.44 s)
export const WALK_STRIDE_METRES = 1.98;
export const SPRINT_STRIDE_METRES = 2.64;
export const WALK_MIN_INTERVAL_SEC = 0.55;
export const SPRINT_MIN_INTERVAL_SEC = 0.44;
export const IDLE_PRELOAD_METRES = 1.25;

function clamp01(x: number): number {
  return x <= 0 ? 0 : x >= 1 ? 1 : x;
}

function smoothFalloff(dist: number, innerRadius: number, outerRadius: number): number {
  const t = clamp01((outerRadius - dist) / Math.max(0.01, outerRadius - innerRadius));
  return t * t * (3 - 2 * t);
}

/**
 * Classify exact visible floor OR elevated jumpable object/counter/furniture material under `(x, feetY, z)`:
 *   - `metal`   : East Bar folded-pewter guest countertop (`y = 1.11 m`), 304 stainless prep island (`y = 0.90 m`),
 *                 bronze bar plinth (`y = 0.27 m`), DJ console & stage wedge monitors, & entrance steel dust-grille
 *   - `leather` : Cushioned leather bar stools (`y = 0.76 m`), 1F/2F VIP tufted leather booths (`BOOTH_D* / U*`),
 *                 West Casino tufted oxblood bucket chairs & C-banquettes, Ring Corridor ink-leather benches, & suite sofas
 *   - `glass`   : 1F Illuminated Dancefloor (`ARCH_DANCE_FLOOR`), West Casino anti-glare optical glass gaming tables,
 *                 & 2F woven-gold-mesh glass guardrails
 *   - `wood`    : Outer Ring Corridor (`回廊`) `SAWN SMOKED OAK` floorboards, North Stage timber deck, tour horn
 *                 speaker cabinets (`SPK_W/E`), Ring fluted walnut wainscot ledges, & 1F suite walnut media consoles
 *   - `carpet`  : Outer Ring Corridor central `CHARCOAL TWILL` runner, West Casino `SF_CASINO_PLINTH`, 1F Suite
 *                 `W04/W01/E01/E04_RUG` wool rugs, & 2F `0.48`-scaled VIP area rugs
 *   - `stone`   : Main Hall dark basalt/marble paving, obsidian booth/VIP/credenza tabletops, terrazzo stairwells &
 *                 thresholds, 2F `dryTile` bridge/galleries, suite limestone, & Street Vestibule basalt
 */
export function classifyFootstepSurface(x: number, feetY: number, z: number): FootstepSurfaceKind {
  const absX = Math.abs(x);

  // 1. Upper 2nd Floor (`feetY > 3.2 m`, deck floor at `feetY ≈ 4.05 m`)
  if (feetY > 3.2) {
    // Elevated props & guardrails on 2F (`feetY >= 4.35 m`)
    if (feetY >= 4.35) {
      // 2F Woven-Gold-Mesh Glass Guardrails along bridge & side gallery inner edges
      if (z >= -43.75 && z <= -19.40 && (absX <= 10.80 || z >= -25.40)) {
        return 'glass';
      }
      // 2F VIP Round Obsidian Lounge Tables (`VIP_*_LOUNGE_TABLE`)
      if (absX >= 11.55 && absX <= 12.45 && ((z <= -31.58 && z >= -32.45) || (z <= -42.00 && z >= -42.88)) && feetY >= 4.60) {
        return 'stone';
      }
      // 2F Corner Fluted Stone Planters (`DECOR_PLANT_10..13`)
      if (absX >= 12.90 && (z <= -43.05 || (z <= -32.40 && z >= -33.30))) {
        return 'stone';
      }
      // 2F Tufted Leather Booths (`BOOTH_U*`) & Oxblood Leather Bucket Chairs (`VIP_*_LOUNGE_CHAIR_*`)
      if (absX >= 11.00) {
        return 'leather';
      }
    }
    if (absX >= 11.58 && absX <= 12.97) {
      if ((z <= -26.75 && z >= -30.90) || (z <= -36.98 && z >= -41.32)) {
        return 'carpet';
      }
    }
    return 'stone';
  }

  // 2. Enclosed West/East Stairwell pockets & treads (`P2R Pale grey terrazzo`) -> `stone`
  if (absX > 17.64 && absX <= 21.25 && z <= -9.45 && z >= -22.50) {
    return 'stone';
  }

  // 3. 1F Outer Private VIP Suites (`|X| > 17.80`)
  if (absX > 17.80) {
    // Elevated furniture inside 1F Private Suites (`feetY >= 0.30 m`)
    if (feetY >= 0.30) {
      // 6-Bay Fluted Walnut Media Consoles (`S6_SUITE_MEDIA_CONSOLES`) & Executive Desks
      const onMediaOrDesk =
        (absX <= 23.48 && feetY >= 0.62) ||
        (absX >= 24.05 && absX <= 25.00 && ((z <= -37.50 && z >= -40.30) || (z <= -30.20 && z >= -33.00)) && feetY >= 0.62) ||
        ((z >= -1.25 || z <= -45.55 || (z <= -34.55 && z >= -36.30)) && feetY >= 0.62);
      if (onMediaOrDesk) {
        return 'wood';
      }
      // Low Obsidian Coffee Tables (`W04, E01, W01, E04`) & Perimeter Planter Sills (`W04` sill `x <= -30.0`, `W01/E01/E04` sills `|X| >= 26.85`)
      const onW04CoffeeTable = x >= -28.55 && x <= -27.65 && z <= -3.20 && z >= -5.85 && feetY <= 0.46;
      if (x <= -30.0 || (absX >= 26.85 && z <= -23.0) || onW04CoffeeTable || (absX >= 23.00 && absX <= 25.65 && feetY <= 0.46)) {
        return 'stone';
      }
      // Bull-Hide / Claret / Teal Leather Sofas & Lounge Armchairs
      return 'leather';
    }
    const onW04Rug = x >= -30.04 && x <= -26.08 && z <= -1.79 && z >= -7.26;
    const onW01Rug = x >= -25.37 && x <= -21.41 && z <= -24.87 && z >= -30.33;
    const onE01Rug = x >= 23.18 && x <= 27.14 && z <= -26.00 && z >= -31.47;
    const onE04Rug = x >= 21.41 && x <= 25.37 && z <= -40.11 && z >= -45.57;
    return onW04Rug || onW01Rug || onE01Rug || onE04Rug ? 'carpet' : 'stone';
  }

  // 4. Street Entrance Vestibule (`z > 3.58`: `Street | Threshold basalt`) -> `stone`
  if (z > 3.58) {
    return 'stone';
  }

  // 5. 1F Outer Ring Corridor (`回廊`: `SAWN SMOKED OAK` wooden planks + `CHARCOAL TWILL` runner + leather benches)
  if (z >= 0.28 || absX >= 14.28 || z <= -44.28) {
    if (feetY >= 0.30) {
      const onRingLeather =
        (z >= 2.85 && absX >= 6.50 && absX <= 10.15) ||
        (z <= -47.05 && ((x >= -10.95 && x <= -7.75) || (x >= 5.15 && x <= 8.75))) ||
        (x <= -17.05 && z <= -23.45 && z >= -42.65);
      return onRingLeather ? 'leather' : 'wood';
    }
    if (absX < 14.32 && z <= -13.80 && z >= -16.60) {
      return 'stone';
    }
    const onSideTwill = absX >= 15.27 && absX <= 16.63 && z >= -46.63 && z <= 2.63;
    const onFrontTwill = z >= 1.27 && z <= 2.63 && absX <= 16.63;
    const onRearTwill = z >= -46.63 && z <= -45.27 && absX <= 16.63;
    if (onSideTwill || onFrontTwill || onRearTwill) {
      return 'carpet';
    }
    return 'wood';
  }

  // 6. East Bar Elevated Objects: Cushioned Leather Stools (`leather`, incl. footrest 0.45m, seat 0.76m, & backrest 1.08m)
  //    vs Folded-Pewter Guest Counter (`1.11m`), 304 Stainless Prep Island (`0.90m`), & Champagne-Bronze Plinth (`metal`)!
  if (x >= 8.80 && x <= 14.05 && z >= -14.20 && z <= -3.55 && feetY >= 0.18) {
    if (x <= 9.60 && z >= -13.50 && z <= -5.50 && feetY >= 0.35) {
      return 'leather';
    }
    if (x > 9.55) {
      return 'metal';
    }
  }

  // 7. 1F Main Hall 6 VIP Booths (`BOOTH_DW1/3/5` & `DE1/3/5`): Obsidian Tables (`stone`) vs Leather Banquettes (`leather`)
  if (absX >= 11.00 && z <= -23.10 && z >= -36.90 && feetY >= 0.30) {
    const onBoothTable =
      absX >= 11.80 &&
      absX <= 12.95 &&
      ((z <= -24.08 && z >= -25.22) || (z <= -29.12 && z >= -30.28) || (z <= -34.72 && z >= -35.88)) &&
      feetY >= 0.65;
    return onBoothTable ? 'stone' : 'leather';
  }

  // 8. North Stage & Tour Audio Gear: DJ Console & Wedge Monitors (`metal`), Tour Horn Subwoofers (`wood`), Stage Deck (`wood`)
  if (z < -38.05) {
    if (absX <= 1.40 && z <= -40.30 && feetY >= 0.90) {
      return 'metal';
    }
    if (absX >= 2.05 && absX <= 2.95 && z <= -38.95 && z >= -39.75 && feetY >= 0.68) {
      return 'metal';
    }
    if (absX >= 6.65 && absX <= 7.95 && z <= -39.00 && z >= -40.20 && feetY >= 0.45) {
      return 'wood';
    }
    if (absX <= 6.05) {
      return 'wood';
    }
  }

  // 9. Main Entrance flush brushed-steel dust-grille mat (`SF_ENTRANCE_PORTAL` 18 steel scraper bars)
  if (absX <= 1.68 && z >= -1.56 && z <= -0.14) {
    return 'metal';
  }

  // 10. 1F Illuminated Laminated-Glass Dancefloor (`ARCH_DANCE_FLOOR`)
  if (absX <= 7.06 && z <= -24.54 && z >= -37.66) {
    return 'glass';
  }

  // 11. West Raised Casino Salon (`SF_CASINO_PLINTH` at `feetY ≈ 0.25 m` + elevated tables, credenza, & leather seating!)
  if (x <= -6.48 && x >= -13.93 && z <= -0.98 && z >= -12.62) {
    if (feetY >= 0.50) {
      // 3 Anti-Glare Optical Glass Gaming Tables (`VIP Punto Banco` `(-10.58, -6.80)` & v22 Roulette `(-9.18, -3.48 / -10.12)`)
      const onBaccaratGlass = x >= -11.20 && x <= -9.98 && z <= -5.60 && z >= -7.98 && feetY >= 0.92;
      const onRouletteGlass =
        (x >= -12.80 && x <= -8.30 && ((z <= -1.50 && z >= -4.85) || (z <= -8.75 && z >= -11.55)) && feetY >= 0.92);
      if (onBaccaratGlass || onRouletteGlass) {
        return 'glass';
      }
      // Sunburst Obsidian Champagne Credenza & VIP Oval Obsidian Cocktail Tables
      const onCredenza = x <= -12.65 && z <= -5.45 && z >= -8.15 && feetY >= 0.72;
      const onOvalTable =
        x >= -13.20 && x <= -11.30 && ((z <= -2.15 && z >= -4.45) || (z <= -9.15 && z >= -11.45)) && feetY <= 0.84;
      if (onCredenza || onOvalTable) {
        return 'stone';
      }
      // 9 Tufted Oxblood Leather Bucket Chairs & Twin C-Shaped Leather Banquettes
      return 'leather';
    }
    return 'carpet';
  }

  // 12. All remaining Main Hall floors (`Split basalt bar and booth apron`, central marble promenade) -> `stone`
  return 'stone';
}

export interface ZoneAcousticTargets {
  readonly zone: AcousticZoneName;
  readonly activeSuiteId: keyof typeof OUTER_VIP_SUITES | null;
  readonly stageStereoGain: number;
  readonly stageSpatialGain: number;
  readonly stageCutoffHz: number;
  readonly ambienceGain: number;
  readonly suiteStereoGain: number;
  readonly suiteSpatialGain: number;
  readonly vip2fPadGain: number;
  readonly streetRainGain: number;
}

function nearestSuiteForListener(
  x: number,
  z: number,
): {id: keyof typeof OUTER_VIP_SUITES; doorDist: number; consolePos: readonly [number, number, number]} {
  let bestId: keyof typeof OUTER_VIP_SUITES = 'W04';
  let bestDist = Infinity;
  for (const key of ['W04', 'W01', 'E01', 'E04'] as const) {
    const s = OUTER_VIP_SUITES[key];
    const d = Math.hypot(x - s.doorPos[0], z - s.doorPos[2]);
    if (d < bestDist) {
      bestDist = d;
      bestId = key;
    }
  }
  return {id: bestId, doorDist: bestDist, consolePos: OUTER_VIP_SUITES[bestId].consolePos};
}

/**
 * Full 8-zone acoustic evaluation with continuous portal-distance attenuation,
 * double-walled 1F Private Suite isolation + Hi-Fi Lounge handover, 2F VIP room
 * semi-isolation, and Street Vestibule Night-City rain!
 */
export function evaluateClubAcoustics(
  x: number,
  y: number,
  z: number,
  entranceDoorOpenOrAngle: boolean | number,
  suiteOpenFractions?: Readonly<Record<string, number>>,
): ZoneAcousticTargets {
  const entranceOpen01 =
    typeof entranceDoorOpenOrAngle === 'number'
      ? clamp01(entranceDoorOpenOrAngle / 1.48)
      : entranceDoorOpenOrAngle
        ? 1.0
        : 0.0;

  const nearestSuite = nearestSuiteForListener(x, z);
  const suiteDoorOpen01 = clamp01(suiteOpenFractions?.[nearestSuite.id] ?? 0);

  // --- 1. 1F Outer Private VIP Suites (`W04, W01, E01, E04`: `|X| > 17.75 m, y < 3.8 m`) ---
  if (Math.abs(x) > 17.75 && y < 3.8 && z < 0.2 && z > -47.2) {
    const depthInside = clamp01((Math.abs(x) - 17.75) / 1.8);
    // Double-walled isolation: when pocket door closes (`suiteDoorOpen01 = 0`), main hall drops to 0.012 @ 185 Hz!
    const doorBleed = suiteDoorOpen01 * smoothFalloff(nearestSuite.doorDist, 0.8, 5.0);
    return {
      zone: 'private-suite',
      activeSuiteId: nearestSuite.id,
      stageStereoGain: 0.012 + 0.058 * doorBleed * (1 - 0.35 * depthInside),
      stageSpatialGain: 0.04 + 0.14 * doorBleed,
      stageCutoffHz: Math.round(185 + 210 * doorBleed),
      ambienceGain: 0.05,
      suiteStereoGain: 0.36 + 0.18 * depthInside,
      suiteSpatialGain: 1.45,
      vip2fPadGain: 0,
      streetRainGain: 0,
    };
  }

  // --- 2. Street Entrance Vestibule (`Z > 3.55 m, |X| <= 3.35 m`) ---
  if (z > 3.55 && Math.abs(x) <= 3.35) {
    const northProgress = clamp01((z - 3.55) / 3.45);
    const doorLineSight = entranceOpen01 * (1 - 0.65 * northProgress);
    const dRain = Math.hypot(x - STREET_RAIN_EMITTER[0], y - STREET_RAIN_EMITTER[1], z - STREET_RAIN_EMITTER[2]);
    return {
      zone: 'street-vestibule',
      activeSuiteId: null,
      stageStereoGain: 0.032 + 0.024 * doorLineSight,
      stageSpatialGain: 0.06 + 0.12 * doorLineSight,
      stageCutoffHz: Math.round(205 + 185 * doorLineSight),
      ambienceGain: 0.08,
      suiteStereoGain: 0,
      suiteSpatialGain: 0,
      vip2fPadGain: 0,
      streetRainGain: 1.55 * smoothFalloff(dRain, 2.2, 8.5),
    };
  }

  // --- 3. Outer Ring Corridor & Enclosed Stairwells (`outside Main Hall shell`) ---
  if (z > 0.18 || Math.abs(x) > 14.12 || z < -44.12) {
    // Compute continuous bleed from the nearest open Main Hall portal!
    let maxPortalBleed = 0;
    if (entranceOpen01 > 0.02) {
      const dMain = Math.hypot(x - MAIN_ENTRANCE_DOOR_POS[0], (y - MAIN_ENTRANCE_DOOR_POS[1]) * 1.4, z - MAIN_ENTRANCE_DOOR_POS[2]);
      maxPortalBleed = Math.max(maxPortalBleed, entranceOpen01 * smoothFalloff(dMain, 0.4, 6.2));
    }
    for (const p of HALL_SIDE_PORTALS) {
      const dSide = Math.hypot(x - p[0], (y - p[1]) * 1.35, z - p[2]);
      maxPortalBleed = Math.max(maxPortalBleed, smoothFalloff(dSide, 0.5, 6.8));
    }
    // Distance attenuation further away into deep rear/corner ring corridor (`0.13 -> 0.065`)
    let minAnyPortalDist = Math.hypot(x, y - 1.4, z - 0.15);
    for (const p of HALL_SIDE_PORTALS) {
      minAnyPortalDist = Math.min(minAnyPortalDist, Math.hypot(x - p[0], y - p[1], z - p[2]));
    }
    const farCorridorDecay = smoothFalloff(minAnyPortalDist, 2.5, 22.0);
    const baseWallBed = 0.062 + 0.068 * farCorridorDecay;

    // If standing in corridor right outside an OPEN 1F private suite doorway, let warm suite Hi-Fi music invite the player in!
    const suiteInvite = y < 3.5 ? suiteDoorOpen01 * smoothFalloff(nearestSuite.doorDist, 0.4, 3.6) : 0;
    const dRain = Math.hypot(x - STREET_RAIN_EMITTER[0], y - STREET_RAIN_EMITTER[1], z - STREET_RAIN_EMITTER[2]);

    return {
      zone: 'outer-corridor',
      activeSuiteId: suiteInvite > 0.02 ? nearestSuite.id : null,
      stageStereoGain: (baseWallBed + 0.165 * maxPortalBleed) * (1 - 0.45 * suiteInvite),
      stageSpatialGain: 0.18 + 0.52 * maxPortalBleed,
      stageCutoffHz:
        entranceOpen01 <= 0.05 && z > 0.18 && Math.abs(x) < 4.5
          ? 230
          : Math.round(285 + 95 * farCorridorDecay + 3850 * maxPortalBleed),
      ambienceGain: 0.08,
      suiteStereoGain: 0.24 * suiteInvite,
      suiteSpatialGain: 0.95 * suiteInvite,
      vip2fPadGain: 0,
      streetRainGain: z > 0.5 ? 1.20 * smoothFalloff(dRain, 2.2, 7.2) : 0,
    };
  }

  // --- 4. 2F Semi-Private VIP Rooms (`VIP_W1/W2/E1/E2`: `y > 3.6 m, |X| > 10.45 m, Z ∈ [-44.0, -23.1]`) ---
  if (y > 3.6 && Math.abs(x) > 10.45 && z <= -23.1 && z >= -44.0) {
    let doorBleed2F = 0;
    for (const dp of VIP_2F_DOORWAYS) {
      if (Math.sign(dp[0]) !== Math.sign(x)) continue;
      const d = Math.hypot(x - dp[0], z - dp[2]);
      doorBleed2F = Math.max(doorBleed2F, smoothFalloff(d, 0.5, 4.2));
    }
    const roomDepth = clamp01((Math.abs(x) - 10.45) / 2.2);
    return {
      zone: 'vip-2f-room',
      activeSuiteId: null,
      stageStereoGain: 0.17 + 0.20 * doorBleed2F * (1 - 0.35 * roomDepth),
      stageSpatialGain: 0.42 + 0.45 * doorBleed2F,
      stageCutoffHz: Math.round(2450 + 5200 * doorBleed2F),
      ambienceGain: 0.08,
      suiteStereoGain: 0,
      suiteSpatialGain: 0,
      vip2fPadGain: 0.20 + 0.16 * roomDepth,
      streetRainGain: 0,
    };
  }

  // --- 5. 2F Open Bridge & Side Galleries (`y > 3.6 m` overlooking Main Hall) ---
  if (y > 3.6) {
    const northness = clamp01((-z - 14.0) / 22.0);
    return {
      zone: 'upper-gallery',
      activeSuiteId: null,
      stageStereoGain: 0.44 + 0.18 * northness,
      stageSpatialGain: 1.05 + 0.30 * northness,
      stageCutoffHz: Math.round(11500 + 6000 * northness),
      ambienceGain: 0.10,
      suiteStereoGain: 0,
      suiteSpatialGain: 0,
      vip2fPadGain: 0.04,
      streetRainGain: 0,
    };
  }

  // --- 6. 1F Dancefloor & Stage Front (`Z <= -22 m`) ---
  if (z <= -22.0) {
    const stageClose = clamp01((-z - 22.0) / 14.0);
    return {
      zone: 'dancefloor',
      activeSuiteId: null,
      stageStereoGain: 0.58 + 0.12 * stageClose,
      stageSpatialGain: 1.35,
      stageCutoffHz: 18500,
      ambienceGain: 0.09,
      suiteStereoGain: 0,
      suiteSpatialGain: 0,
      vip2fPadGain: 0,
      streetRainGain: 0,
    };
  }

  // --- 7. 1F Mid-Hall Booths & Under-Bridge (`Z ∈ (-22, -13]`) ---
  if (z <= -13.0) {
    const blend = clamp01((-z - 13.0) / 9.0);
    return {
      zone: 'mid-hall',
      activeSuiteId: null,
      stageStereoGain: 0.38 + 0.20 * blend,
      stageSpatialGain: 0.95 + 0.40 * blend,
      stageCutoffHz: Math.round(8800 + 9700 * blend),
      ambienceGain: 0.10,
      suiteStereoGain: 0,
      suiteSpatialGain: 0,
      vip2fPadGain: 0,
      streetRainGain: 0,
    };
  }

  // --- 8. 1F Foyer, East Bar Waterfall & West Casino Salon (`Z ∈ (-13, +0.18]`) ---
  const depth01 = clamp01(-z / 13.0);
  return {
    zone: 'foyer-salon',
    activeSuiteId: null,
    stageStereoGain: 0.26 + 0.12 * depth01,
    stageSpatialGain: 0.70 + 0.25 * depth01,
    stageCutoffHz: Math.round(6800 + 2000 * depth01),
    ambienceGain: 0.10,
    suiteStereoGain: 0,
    suiteSpatialGain: 0,
    vip2fPadGain: 0,
    streetRainGain: 0,
  };
}

export interface ClubAudioTickInput {
  readonly dt: number;
  readonly elapsed: number;
  readonly rouletteElapsed: number;
  readonly cameraPos: ArrayLike<number>;
  readonly cameraQuat: ArrayLike<number>;
  readonly firstPersonActive: boolean;
  /** True only after `#forgeax-loading` is hidden AND scene collision is ready. */
  readonly sceneEntered?: boolean;
  readonly capsulePos?: ArrayLike<number>;
  readonly capsuleFeetY?: number;
  readonly capsuleGrounded?: boolean;
  readonly capsuleJumps?: number;
  readonly capsuleLandings?: number;
  readonly capsuleLandingSpeed?: number;
  readonly sprint?: boolean;
  readonly entranceDoorAngle: number;
  readonly entranceDoorTargetOpen?: boolean;
  readonly suites?: readonly SuiteDoorReadout[];
}

export async function installClubAudio(
  world: World,
  assets: AssetRegistry,
  guids: ClubAudioGuidConfig,
) {
  const handlesToRelease: AssetHandle<'audio'>[] = [];
  const spawnedEntities: EntityHandle[] = [];

  async function loadClip(guid: string): Promise<AssetHandle<'audio'>> {
    const loaded = await assets.load(guid, 'audio');
    if (!loaded.ok) throw loaded.error;
    handlesToRelease.push(loaded.value);
    return loaded.value;
  }

  let disposed = false;
  const dispose = () => {
    if (disposed) return;
    disposed = true;
    if (world.hasResource(AUDIO_ENGINE_RESOURCE_KEY)) {
      const backend = world.getResource(AUDIO_ENGINE_RESOURCE_KEY);
      backend.setBusLowPass('stage-club', 'club-walls', null);
    }
    for (const e of spawnedEntities) {
      if (world.hasComponent(e, Name)) world.despawn(e).unwrap();
    }
    spawnedEntities.length = 0;
    for (const h of handlesToRelease) {
      assets.release(h).unwrap();
    }
    handlesToRelease.length = 0;
  };

  try {
    const [
      stageMainClip,
      suiteLoungeClip,
      vip2fPadClip,
      streetRainClip,
      doorOpenClip,
      doorCloseClip,
      ambienceClip,
      barWaterClip,
      cardDeal01Clip,
      cardDeal02Clip,
      holoRevealClip,
      chipPulseClip,
      jumpTakeoffClip,
      landStoneClip,
      landCarpetClip,
      landWoodClip,
      landMetalClip,
      landGlassClip,
      landLeatherClip,
      ...stepClips
    ] = await Promise.all([
      loadClip(guids.stageBlackSapphireMain),
      loadClip(guids.suiteVipLoungeLoop),
      loadClip(guids.vip2fVelvetPadLoop),
      loadClip(guids.streetNightRainLoop),
      loadClip(guids.doorSuiteSlideOpen),
      loadClip(guids.doorSuiteSlideClose),
      loadClip(guids.clubCyberAmbience),
      loadClip(guids.barWaterfallLoop),
      loadClip(guids.casinoCardDeal01),
      loadClip(guids.casinoCardDeal02),
      loadClip(guids.casinoHoloReveal),
      loadClip(guids.casinoChipPulse),
      loadClip(guids.jumpTakeoff),
      loadClip(guids.landStone),
      loadClip(guids.landCarpet),
      loadClip(guids.landWood),
      loadClip(guids.landMetal),
      loadClip(guids.landGlass),
      loadClip(guids.landLeather),
      ...guids.footstepStone.map(loadClip),
      ...guids.footstepCarpet.map(loadClip),
      ...guids.footstepGlass.map(loadClip),
      ...guids.footstepMetal.map(loadClip),
      ...guids.footstepWood.map(loadClip),
      ...guids.footstepLeather.map(loadClip),
    ]);

    const stoneClips = stepClips.slice(0, 4);
    const carpetClips = stepClips.slice(4, 8);
    const glassClips = stepClips.slice(8, 12);
    const metalClips = stepClips.slice(12, 16);
    const woodClips = stepClips.slice(16, 20);
    const leatherClips = stepClips.slice(20, 22);
    const surfaceClipsMap: Record<FootstepSurfaceKind, readonly AssetHandle<'audio'>[]> = {
      stone: stoneClips,
      carpet: carpetClips,
      glass: glassClips,
      metal: metalClips,
      wood: woodClips,
      leather: leatherClips,
    };
    const landClipsMap: Record<FootstepSurfaceKind, AssetHandle<'audio'>> = {
      stone: landStoneClip,
      carpet: landCarpetClip,
      glass: landGlassClip,
      metal: landMetalClip,
      wood: landWoodClip,
      leather: landLeatherClip,
    };

    const backend: AudioBackend | null = world.hasResource(AUDIO_ENGINE_RESOURCE_KEY)
      ? world.getResource(AUDIO_ENGINE_RESOURCE_KEY)
      : null;

    if (backend) {
      backend.configureBuses([
        {id: 'master', parent: null, volume: 1.0},
        {id: 'music', parent: 'master', volume: 1.0},
        {id: 'stage-club', parent: 'music', volume: 1.0},
        {id: 'suite-music', parent: 'music', volume: 1.0},
        {id: 'vip2f-music', parent: 'music', volume: 1.0},
        {id: 'sfx', parent: 'master', volume: 1.0},
        {id: 'ambience', parent: 'sfx', volume: 1.0},
        {id: 'bar-water', parent: 'sfx', volume: 1.0},
        {id: 'casino', parent: 'sfx', volume: 1.0},
        {id: 'doors', parent: 'sfx', volume: 1.0},
        {id: 'footsteps', parent: 'sfx', volume: 1.0},
      ]);
      backend.prepareClips?.('cyberpunk-pdr-step7-audio-v26', assets, handlesToRelease);
      // Keep master bus strictly muted throughout the loading screen until sceneEntered becomes true.
      backend.setBusMute('master', true);
    }

    // 1. Single active AudioListener
    const listenerEntity = world.spawn(
      {component: Name, data: {value: 'PDR/AUDIO_LISTENER'}},
      {component: Transform, data: {pos: [0, 1.64, -1.1], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
      {component: GlobalTransform, data: {}},
      {component: AudioListener, data: {}},
    ).unwrap();
    spawnedEntities.push(listenerEntity);

    // 2. Main Hall Stage Clubbing Music (Single Primary Track: Black Sapphire Synth-Club, CC0)
    const stageTrackInfo = {
      id: 'black-sapphire-main',
      title: 'Cyberpunk Beauty (Black Sapphire Synth-Club, CC0)',
    } as const;

    const stageStereoEntity = world.spawn(
      {component: Name, data: {value: 'PDR/AUDIO/STAGE_STEREO_MAIN'}},
      {
        component: AudioSource,
        data: {
          clip: stageMainClip,
          playing: false,
          paused: false,
          loop: true,
          volume: 0.0,
          playbackRate: 1.0,
          fromPosition: 0,
          spatialBlend: 0,
          coneInnerAngle: 360,
          coneOuterAngle: 360,
          coneOuterGain: 1,
          bus: 'stage-club',
        },
      },
    ).unwrap();
    spawnedEntities.push(stageStereoEntity);

    const stageSpatialEntity = world.spawn(
      {component: Name, data: {value: 'PDR/AUDIO/STAGE_PA_3D_MAIN'}},
      {component: Transform, data: {pos: [...STAGE_PA_CENTER], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
      {component: GlobalTransform, data: {}},
      {
        component: AudioSource,
        data: {
          clip: stageMainClip,
          playing: false,
          paused: false,
          loop: true,
          volume: 0.0,
          playbackRate: 1.0,
          fromPosition: 0,
          spatialBlend: 1,
          coneInnerAngle: 150,
          coneOuterAngle: 280,
          coneOuterGain: 0.45,
          bus: 'stage-club',
        },
      },
    ).unwrap();
    spawnedEntities.push(stageSpatialEntity);

    // 3. 1F Private VIP Suite Vacuum-Tube Hi-Fi Lounge Music (`stereo bed + 3D console emitter`)
    const suiteStereoEntity = world.spawn(
      {component: Name, data: {value: 'PDR/AUDIO/SUITE_VIP_LOUNGE_STEREO'}},
      {
        component: AudioSource,
        data: {
          clip: suiteLoungeClip,
          playing: false,
          paused: false,
          loop: true,
          volume: 0.0,
          playbackRate: 1.0,
          fromPosition: 0,
          spatialBlend: 0,
          coneInnerAngle: 360,
          coneOuterAngle: 360,
          coneOuterGain: 1,
          bus: 'suite-music',
        },
      },
    ).unwrap();
    spawnedEntities.push(suiteStereoEntity);

    const suiteConsole3DEntity = world.spawn(
      {component: Name, data: {value: 'PDR/AUDIO/SUITE_VIP_CONSOLE_3D'}},
      {component: Transform, data: {pos: [...OUTER_VIP_SUITES.W04.consolePos], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
      {component: GlobalTransform, data: {}},
      {
        component: AudioSource,
        data: {
          clip: suiteLoungeClip,
          playing: false,
          paused: false,
          loop: true,
          volume: 0.0,
          playbackRate: 1.0,
          fromPosition: 0,
          spatialBlend: 1,
          coneInnerAngle: 360,
          coneOuterAngle: 360,
          coneOuterGain: 1,
          bus: 'suite-music',
        },
      },
    ).unwrap();
    spawnedEntities.push(suiteConsole3DEntity);

    // 4. 2F Semi-Private VIP Velvet Synth Pad
    const vip2fPadEntity = world.spawn(
      {component: Name, data: {value: 'PDR/AUDIO/VIP_2F_VELVET_PAD'}},
      {
        component: AudioSource,
        data: {
          clip: vip2fPadClip,
          playing: false,
          paused: false,
          loop: true,
          volume: 0.0,
          playbackRate: 1.0,
          fromPosition: 0,
          spatialBlend: 0,
          coneInnerAngle: 360,
          coneOuterAngle: 360,
          coneOuterGain: 1,
          bus: 'vip2f-music',
        },
      },
    ).unwrap();
    spawnedEntities.push(vip2fPadEntity);

    // 5. Street Vestibule Night-City Rain Behind Armored Doors (`[0, 1.55, 7.08]`)
    const streetRainEntity = world.spawn(
      {component: Name, data: {value: 'PDR/AUDIO/STREET_NIGHT_RAIN_3D'}},
      {component: Transform, data: {pos: [...STREET_RAIN_EMITTER], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
      {component: GlobalTransform, data: {}},
      {
        component: AudioSource,
        data: {
          clip: streetRainClip,
          playing: false,
          paused: false,
          loop: true,
          volume: 0.0,
          playbackRate: 1.0,
          fromPosition: 0,
          spatialBlend: 1,
          coneInnerAngle: 360,
          coneOuterAngle: 360,
          coneOuterGain: 1,
          bus: 'ambience',
        },
      },
    ).unwrap();
    spawnedEntities.push(streetRainEntity);

    // 6. Club Cyberpunk Ambient Room Tone
    const ambienceEntity = world.spawn(
      {component: Name, data: {value: 'PDR/AUDIO/CLUB_AMBIENCE_LOOP'}},
      {
        component: AudioSource,
        data: {
          clip: ambienceClip,
          playing: false,
          paused: false,
          loop: true,
          volume: 0.0,
          playbackRate: 1.0,
          fromPosition: 0,
          spatialBlend: 0,
          coneInnerAngle: 360,
          coneOuterAngle: 360,
          coneOuterGain: 1,
          bus: 'ambience',
        },
      },
    ).unwrap();
    spawnedEntities.push(ambienceEntity);

    // 7. Bar Waterfall Dual 3D Emitters
    const barSouthEntity = world.spawn(
      {component: Name, data: {value: 'PDR/AUDIO/BAR_WATERFALL_SOUTH'}},
      {component: Transform, data: {pos: [...BAR_EMITTER_SOUTH], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
      {component: GlobalTransform, data: {}},
      {
        component: AudioSource,
        data: {
          clip: barWaterClip,
          playing: false,
          paused: false,
          loop: true,
          volume: 0.0,
          playbackRate: 1.0,
          fromPosition: 0.0,
          spatialBlend: 1,
          coneInnerAngle: 360,
          coneOuterAngle: 360,
          coneOuterGain: 1,
          bus: 'bar-water',
        },
      },
    ).unwrap();
    spawnedEntities.push(barSouthEntity);

    const barNorthEntity = world.spawn(
      {component: Name, data: {value: 'PDR/AUDIO/BAR_WATERFALL_NORTH'}},
      {component: Transform, data: {pos: [...BAR_EMITTER_NORTH], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
      {component: GlobalTransform, data: {}},
      {
        component: AudioSource,
        data: {
          clip: barWaterClip,
          playing: false,
          paused: false,
          loop: true,
          volume: 0.0,
          playbackRate: 1.03,
          fromPosition: 6.0,
          spatialBlend: 1,
          coneInnerAngle: 360,
          coneOuterAngle: 360,
          coneOuterGain: 1,
          bus: 'bar-water',
        },
      },
    ).unwrap();
    spawnedEntities.push(barNorthEntity);

    // 8. 4-Voice Footstep Pool + 4-Voice Casino Pool + 3-Voice Door SFX Pool
    const footstepPool = Array.from({length: 4}, (_, i) => {
      const e = world.spawn(
        {component: Name, data: {value: `PDR/AUDIO/FOOTSTEP_VOICE_${i}`}},
        {
          component: AudioSource,
          data: {
            clip: stoneClips[0],
            playing: false,
            paused: false,
            loop: false,
            volume: 0.44,
            playbackRate: 1.0,
            fromPosition: 0,
            spatialBlend: 0,
            coneInnerAngle: 360,
            coneOuterAngle: 360,
            coneOuterGain: 1,
            bus: 'footsteps',
          },
        },
      ).unwrap();
      spawnedEntities.push(e);
      return e;
    });

    const casinoPool = Array.from({length: 4}, (_, i) => {
      const e = world.spawn(
        {component: Name, data: {value: `PDR/AUDIO/CASINO_VOICE_${i}`}},
        {component: Transform, data: {pos: [...BACCARAT_SHOE_POS], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
        {component: GlobalTransform, data: {}},
        {
          component: AudioSource,
          data: {
            clip: cardDeal01Clip,
            playing: false,
            paused: false,
            loop: false,
            volume: 1.2,
            playbackRate: 1.0,
            fromPosition: 0,
            spatialBlend: 1,
            coneInnerAngle: 360,
            coneOuterAngle: 360,
            coneOuterGain: 1,
            bus: 'casino',
          },
        },
      ).unwrap();
      spawnedEntities.push(e);
      return e;
    });

    const doorPool = Array.from({length: 3}, (_, i) => {
      const e = world.spawn(
        {component: Name, data: {value: `PDR/AUDIO/DOOR_VOICE_${i}`}},
        {component: Transform, data: {pos: [...MAIN_ENTRANCE_DOOR_POS], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
        {component: GlobalTransform, data: {}},
        {
          component: AudioSource,
          data: {
            clip: doorOpenClip,
            playing: false,
            paused: false,
            loop: false,
            volume: 1.35,
            playbackRate: 1.0,
            fromPosition: 0,
            // 0.42 preserves 3D stereo directionality while avoiding 1/d crush at 2.5m doorway distance!
            spatialBlend: 0.42,
            coneInnerAngle: 360,
            coneOuterAngle: 360,
            coneOuterGain: 1,
            bus: 'doors',
          },
        },
      ).unwrap();
      spawnedEntities.push(e);
      return e;
    });

    const jumpLandPool = Array.from({length: 3}, (_, i) => {
      const e = world.spawn(
        {component: Name, data: {value: `PDR/AUDIO/JUMP_LAND_VOICE_${i}`}},
        {
          component: AudioSource,
          data: {
            clip: landStoneClip,
            playing: false,
            paused: false,
            loop: false,
            volume: 0.52,
            playbackRate: 1.0,
            fromPosition: 0,
            spatialBlend: 0,
            coneInnerAngle: 360,
            coneOuterAngle: 360,
            coneOuterGain: 1,
            bus: 'footsteps',
          },
        },
      ).unwrap();
      spawnedEntities.push(e);
      return e;
    });

    // Runtime state & telemetry (silent & stopped until loading screen clears via setSceneEntered(true))
    let muted = false;
    let sceneEntered = false;
    let currentZone: AcousticZoneName = 'foyer-salon';
    let currentActiveSuite: string | null = null;
    let lastAnchoredSuite: keyof typeof OUTER_VIP_SUITES = 'W04';
    let smoothedStereoGain = 0.0;
    let smoothedSpatialGain = 0.0;
    let smoothedCutoffHz = 7000;
    let smoothedAmbienceGain = 0.0;
    let smoothedSuiteStereoGain = 0.0;
    let smoothedSuiteSpatialGain = 0.0;
    let smoothedVip2fPadGain = 0.0;
    let smoothedStreetRainGain = 0.0;
    let smoothedBarSouthGain = 0.0;
    let smoothedBarNorthGain = 0.0;
    let lastAppliedCutoff = -1;

    const loopEntities: readonly {entity: EntityHandle; fromPosition: number}[] = [
      {entity: stageStereoEntity, fromPosition: 0},
      {entity: stageSpatialEntity, fromPosition: 0},
      {entity: suiteStereoEntity, fromPosition: 0},
      {entity: suiteConsole3DEntity, fromPosition: 0},
      {entity: vip2fPadEntity, fromPosition: 0},
      {entity: streetRainEntity, fromPosition: 0},
      {entity: ambienceEntity, fromPosition: 0},
      {entity: barSouthEntity, fromPosition: 0},
      {entity: barNorthEntity, fromPosition: 6.0},
    ];

    // Subtle, unobtrusive footstep tracking across all 6 physical surfaces + dedicated jump/landing
    let stepCursor = 0;
    let jumpLandCursor = 0;
    const surfaceVarIdx: Record<FootstepSurfaceKind, number> = {
      stone: 0,
      carpet: 0,
      glass: 0,
      metal: 0,
      wood: 0,
      leather: 0,
    };
    const surfaceWalkVol: Record<FootstepSurfaceKind, number> = {
      stone: 0.27,
      carpet: 0.25,
      glass: 0.27,
      metal: 0.26,
      wood: 0.28,
      leather: 0.26,
    };
    let stepAccumMetres = IDLE_PRELOAD_METRES;
    let stepCooldownSec = 0;
    let idleTimerSec = 0;
    let prevTickElapsedSec = Number.NaN;
    let prevCapsuleX = Number.NaN;
    let prevCapsuleZ = Number.NaN;
    let prevGrounded = true;
    let prevCapsuleJumps: number | undefined;
    let prevCapsuleLandings: number | undefined;
    let footstepEvents = 0;
    let jumpEvents = 0;
    let landingEvents = 0;
    let lastFootstepSurface: FootstepSurfaceKind = 'stone';
    let lastLandingSurface: FootstepSurfaceKind = 'stone';
    const footstepCountsBySurface: Record<FootstepSurfaceKind, number> = {
      stone: 0,
      carpet: 0,
      glass: 0,
      metal: 0,
      wood: 0,
      leather: 0,
    };
    const landingCountsBySurface: Record<FootstepSurfaceKind, number> = {
      stone: 0,
      carpet: 0,
      glass: 0,
      metal: 0,
      wood: 0,
      leather: 0,
    };

    // Casino event tracking
    let casinoCursor = 0;
    let prevBaccaratCycle = -1;
    let prevRouletteLanded: [number, number] = [0, 0];
    let prevRoulettePhase: [string, string] = ['idle', 'idle'];
    let casinoEvents = 0;
    let lastCasinoCue = 'none';

    // Automatic sliding suite door & hinged main entrance door tracking
    let doorCursor = 0;
    const prevSuiteTargets = new Map<string, boolean>();
    let prevEntranceTarget: boolean | undefined;
    let doorEvents = 0;
    let lastDoorCue = 'none';
    const suiteFractionsRecord: Record<string, number> = {W04: 0, W01: 0, E01: 0, E04: 0};

    function emitFootstep(surface: FootstepSurfaceKind, volume: number, rate: number) {
      const slot = stepCursor;
      const nextSlot = (stepCursor + 1) % footstepPool.length;
      stepCursor = nextSlot;

      world.set(footstepPool[nextSlot], AudioSource, {playing: false}).unwrap();
      const bank = surfaceClipsMap[surface];
      const clip = bank[surfaceVarIdx[surface]++ % bank.length];

      world.set(footstepPool[slot], AudioSource, {
        clip,
        playing: true,
        loop: false,
        paused: false,
        volume,
        playbackRate: rate,
        fromPosition: 0,
      }).unwrap();
      footstepEvents++;
      footstepCountsBySurface[surface]++;
      lastFootstepSurface = surface;
    }

    function emitJumpTakeoff() {
      const slot = jumpLandCursor;
      const nextSlot = (jumpLandCursor + 1) % jumpLandPool.length;
      jumpLandCursor = nextSlot;

      world.set(jumpLandPool[nextSlot], AudioSource, {playing: false}).unwrap();
      world.set(jumpLandPool[slot], AudioSource, {
        clip: jumpTakeoffClip,
        playing: true,
        loop: false,
        paused: false,
        volume: 0.42,
        playbackRate: 0.97 + ((jumpEvents * 29) % 7) * 0.01,
        fromPosition: 0,
      }).unwrap();
      jumpEvents++;
    }

    function emitSurfaceLanding(surface: FootstepSurfaceKind, impactSpeed = 3.6) {
      const slot = jumpLandCursor;
      const nextSlot = (jumpLandCursor + 1) % jumpLandPool.length;
      jumpLandCursor = nextSlot;

      const impact01 = clamp01((impactSpeed - 1.2) / 3.6);
      const vol = 0.44 + 0.24 * impact01;
      const rate = 0.96 + ((landingEvents * 23) % 7) * 0.012;

      world.set(jumpLandPool[nextSlot], AudioSource, {playing: false}).unwrap();
      world.set(jumpLandPool[slot], AudioSource, {
        clip: landClipsMap[surface],
        playing: true,
        loop: false,
        paused: false,
        volume: vol,
        playbackRate: rate,
        fromPosition: 0,
      }).unwrap();
      landingEvents++;
      landingCountsBySurface[surface]++;
      lastLandingSurface = surface;
      lastFootstepSurface = surface;
    }

    function emitDoorCue(
      label: string,
      opening: boolean,
      pos: readonly [number, number, number],
      listenerPos: ArrayLike<number>,
      rate = 1.0,
    ) {
      const dist = Math.hypot(listenerPos[0] - pos[0], listenerPos[1] - pos[1], listenerPos[2] - pos[2]);
      const prox = smoothFalloff(dist, 4.5, 14.0);
      if (prox <= 0.02) return;

      const slot = doorCursor;
      const nextSlot = (doorCursor + 1) % doorPool.length;
      doorCursor = nextSlot;

      world.set(doorPool[nextSlot], AudioSource, {playing: false}).unwrap();
      world.set(doorPool[slot], Transform, {pos: [pos[0], pos[1], pos[2]]}).unwrap();
      world.set(doorPool[slot], AudioSource, {
        clip: opening ? doorOpenClip : doorCloseClip,
        playing: true,
        loop: false,
        paused: false,
        volume: 1.35 * prox,
        playbackRate: rate,
        fromPosition: 0,
      }).unwrap();
      doorEvents++;
      lastDoorCue = label;
    }

    function emitCasinoCue(
      kind: 'deal-punto-1' | 'deal-punto-2' | 'deal-banco-1' | 'deal-banco-2' | 'holo-reveal' | 'chip-settle',
      pos: readonly [number, number, number],
      listenerPos: ArrayLike<number>,
      forceAudible = false,
    ) {
      // Strict wall occlusion: NEVER bleed casino table cues through the West concrete wall (`x < -13.95`)
      // into the Outer Ring Corridor (`回廊`), out the entrance (`z > 0.05`), or across to the East Bar (`x > -2.0`)!
      if (
        !forceAudible &&
        (listenerPos[0] > -2.0 ||
          listenerPos[0] < -13.95 ||
          listenerPos[2] > 0.05 ||
          listenerPos[2] < -15.5 ||
          listenerPos[1] > 3.4)
      ) {
        return;
      }

      const dist = Math.hypot(listenerPos[0] - pos[0], listenerPos[1] - pos[1], listenerPos[2] - pos[2]);
      const prox = forceAudible ? 1.0 : smoothFalloff(dist, 1.8, 7.5);
      if (prox <= 0.02) return;

      const slot = casinoCursor;
      const nextSlot = (casinoCursor + 1) % casinoPool.length;
      casinoCursor = nextSlot;

      world.set(casinoPool[nextSlot], AudioSource, {playing: false}).unwrap();
      world.set(casinoPool[slot], Transform, {pos: [pos[0], pos[1], pos[2]]}).unwrap();

      let clip = cardDeal01Clip;
      let baseVol = 0.85;
      let rate = 1.0;
      if (kind === 'deal-punto-1' || kind === 'deal-punto-2') {
        clip = cardDeal01Clip;
        baseVol = 0.88;
        rate = kind === 'deal-punto-1' ? 0.98 : 1.03;
      } else if (kind === 'deal-banco-1' || kind === 'deal-banco-2') {
        clip = cardDeal02Clip;
        baseVol = 0.88;
        rate = kind === 'deal-banco-1' ? 0.99 : 1.04;
      } else if (kind === 'holo-reveal') {
        clip = holoRevealClip;
        baseVol = 0.72;
        rate = 1.0;
      } else {
        clip = chipPulseClip;
        baseVol = 0.78;
        rate = 0.98 + 0.04 * ((casinoEvents % 3) * 0.5);
      }

      world.set(casinoPool[slot], AudioSource, {
        clip,
        playing: true,
        loop: false,
        paused: false,
        volume: baseVol * prox,
        playbackRate: rate,
        fromPosition: 0,
      }).unwrap();
      casinoEvents++;
      lastCasinoCue = kind;
    }

    function setMuted(nextMuted: boolean) {
      muted = Boolean(nextMuted);
      if (backend) {
        backend.setBusMute('master', muted || !sceneEntered);
      }
      return muted;
    }

    function setSceneEntered(entered: boolean) {
      if (disposed) return sceneEntered;
      const next = Boolean(entered);
      if (next === sceneEntered) return sceneEntered;
      sceneEntered = next;
      if (!sceneEntered) {
        smoothedStereoGain = 0;
        smoothedSpatialGain = 0;
        smoothedAmbienceGain = 0;
        smoothedSuiteStereoGain = 0;
        smoothedSuiteSpatialGain = 0;
        smoothedVip2fPadGain = 0;
        smoothedStreetRainGain = 0;
        smoothedBarSouthGain = 0;
        smoothedBarNorthGain = 0;
        for (const {entity} of loopEntities) {
          world.set(entity, AudioSource, {playing: false, volume: 0}).unwrap();
        }
        for (const e of [...footstepPool, ...casinoPool, ...doorPool, ...jumpLandPool]) {
          world.set(e, AudioSource, {playing: false, volume: 0}).unwrap();
        }
        if (backend) {
          backend.setBusMute('master', true);
        }
      } else {
        if (backend) {
          backend.setBusMute('master', muted);
        }
        for (const {entity, fromPosition} of loopEntities) {
          world.set(entity, AudioSource, {
            playing: true,
            paused: false,
            volume: 0,
            fromPosition,
          }).unwrap();
        }
      }
      return sceneEntered;
    }

    function tick(input: ClubAudioTickInput) {
      if (disposed) return;
      if (input.sceneEntered !== undefined) {
        setSceneEntered(input.sceneEntered);
      }
      const dt = Math.min(0.1, Math.max(0, input.dt));
      const lx = input.cameraPos[0];
      const ly = input.cameraPos[1];
      const lz = input.cameraPos[2];

      // 1. Sync single AudioListener
      world.set(listenerEntity, Transform, {
        pos: [lx, ly, lz],
        quat: [input.cameraQuat[0], input.cameraQuat[1], input.cameraQuat[2], input.cameraQuat[3]],
      }).unwrap();

      // While loading screen is active (`!sceneEntered`), keep all music & SFX strictly silent
      // while baseline-syncing state trackers so no queued SFX burst fires upon entering!
      if (!sceneEntered) {
        if (input.suites) {
          for (const s of input.suites) {
            const rawId = (s as SuiteDoorReadout & {id?: string}).id ?? s.label.replace(/^VIP\s+/i, '').trim();
            const key = rawId as keyof typeof OUTER_VIP_SUITES;
            if (key in OUTER_VIP_SUITES) {
              suiteFractionsRecord[key] = s.fraction;
              prevSuiteTargets.set(key, s.target);
            }
          }
        }
        if (input.entranceDoorTargetOpen !== undefined) {
          prevEntranceTarget = input.entranceDoorTargetOpen;
        }
        prevTickElapsedSec = input.elapsed;
        if (input.firstPersonActive && input.capsulePos) {
          prevCapsuleX = input.capsulePos[0];
          prevCapsuleZ = input.capsulePos[2];
          prevGrounded = input.capsuleGrounded ?? true;
          prevCapsuleJumps = input.capsuleJumps;
          prevCapsuleLandings = input.capsuleLandings;
        }
        prevBaccaratCycle = ((Math.max(0, input.elapsed) % 14.0) + 14.0) / 14.0 % 1.0;
        for (const tableIdx of [0, 1] as const) {
          const st = sampleSettlement(input.rouletteElapsed, tableIdx);
          prevRouletteLanded[tableIdx] = st.landed;
          prevRoulettePhase[tableIdx] = st.phase;
        }
        return;
      }

      // 2. Track automatic sliding suite doors (`W04, W01, E01, E04`) & hinged main entrance glass doors!
      if (input.suites) {
        for (const s of input.suites) {
          const rawId = (s as SuiteDoorReadout & {id?: string}).id ?? s.label.replace(/^VIP\s+/i, '').trim();
          const key = rawId as keyof typeof OUTER_VIP_SUITES;
          if (key in OUTER_VIP_SUITES) {
            suiteFractionsRecord[key] = s.fraction;
            const prevT = prevSuiteTargets.get(key);
            if (prevT !== undefined && prevT !== s.target) {
              emitDoorCue(
                `suite-${key}-${s.target ? 'open' : 'close'}`,
                s.target,
                OUTER_VIP_SUITES[key].doorPos,
                input.cameraPos,
                1.0,
              );
            }
            prevSuiteTargets.set(key, s.target);
          }
        }
      }
      if (input.entranceDoorTargetOpen !== undefined) {
        if (prevEntranceTarget !== undefined && prevEntranceTarget !== input.entranceDoorTargetOpen) {
          emitDoorCue(
            `entrance-glass-${input.entranceDoorTargetOpen ? 'open' : 'close'}`,
            input.entranceDoorTargetOpen,
            MAIN_ENTRANCE_DOOR_POS,
            input.cameraPos,
            0.88,
          );
        }
        prevEntranceTarget = input.entranceDoorTargetOpen;
      }

      // 3. Evaluate 8-zone acoustics (portal distance attenuation, suite Hi-Fi handover, 2F VIP, street rain)
      const target = evaluateClubAcoustics(lx, ly, lz, input.entranceDoorAngle, suiteFractionsRecord);
      currentZone = target.zone;
      currentActiveSuite = target.activeSuiteId;

      if (target.activeSuiteId && target.activeSuiteId !== lastAnchoredSuite) {
        lastAnchoredSuite = target.activeSuiteId;
        const cPos = OUTER_VIP_SUITES[lastAnchoredSuite].consolePos;
        world.set(suiteConsole3DEntity, Transform, {pos: [cPos[0], cPos[1], cPos[2]]}).unwrap();
      }

      const alpha = 1 - Math.exp(-dt * 4.8);
      smoothedStereoGain += (target.stageStereoGain - smoothedStereoGain) * alpha;
      smoothedSpatialGain += (target.stageSpatialGain - smoothedSpatialGain) * alpha;
      smoothedCutoffHz += (target.stageCutoffHz - smoothedCutoffHz) * alpha;
      smoothedAmbienceGain += (target.ambienceGain - smoothedAmbienceGain) * alpha;
      smoothedSuiteStereoGain += (target.suiteStereoGain - smoothedSuiteStereoGain) * alpha;
      smoothedSuiteSpatialGain += (target.suiteSpatialGain - smoothedSuiteSpatialGain) * alpha;
      smoothedVip2fPadGain += (target.vip2fPadGain - smoothedVip2fPadGain) * alpha;
      smoothedStreetRainGain += (target.streetRainGain - smoothedStreetRainGain) * alpha;

      const q = (v: number) => Math.round(v * 250) / 250;
      world.set(stageStereoEntity, AudioSource, {volume: q(smoothedStereoGain)}).unwrap();
      world.set(stageSpatialEntity, AudioSource, {volume: q(smoothedSpatialGain)}).unwrap();
      world.set(ambienceEntity, AudioSource, {volume: q(smoothedAmbienceGain)}).unwrap();
      world.set(suiteStereoEntity, AudioSource, {volume: q(smoothedSuiteStereoGain)}).unwrap();
      world.set(suiteConsole3DEntity, AudioSource, {volume: q(smoothedSuiteSpatialGain)}).unwrap();
      world.set(vip2fPadEntity, AudioSource, {volume: q(smoothedVip2fPadGain)}).unwrap();
      world.set(streetRainEntity, AudioSource, {volume: q(smoothedStreetRainGain)}).unwrap();

      const qCutoff = Math.round(smoothedCutoffHz / 20) * 20;
      if (backend && Math.abs(qCutoff - lastAppliedCutoff) >= 20) {
        lastAppliedCutoff = qCutoff;
        backend.setBusLowPass(
          'stage-club',
          'club-walls',
          qCutoff >= 18200 ? null : {cutoffHz: Math.max(180, qCutoff), q: 0.707},
        );
      }

      // 4. Bar Waterfall dual-emitter proximity envelope
      const dBarS = Math.hypot(lx - BAR_EMITTER_SOUTH[0], ly - BAR_EMITTER_SOUTH[1], lz - BAR_EMITTER_SOUTH[2]);
      const dBarN = Math.hypot(lx - BAR_EMITTER_NORTH[0], ly - BAR_EMITTER_NORTH[1], lz - BAR_EMITTER_NORTH[2]);
      const targetBarS = 1.75 * smoothFalloff(dBarS, 3.8, 16.5);
      const targetBarN = 1.75 * smoothFalloff(dBarN, 3.8, 16.5);
      smoothedBarSouthGain += (targetBarS - smoothedBarSouthGain) * alpha;
      smoothedBarNorthGain += (targetBarN - smoothedBarNorthGain) * alpha;
      world.set(barSouthEntity, AudioSource, {volume: q(smoothedBarSouthGain)}).unwrap();
      world.set(barNorthEntity, AudioSource, {volume: q(smoothedBarNorthGain)}).unwrap();

      // 5. Multi-Material Player Footsteps, Jump Push-Off, & Surface-Specific Landings (`stone / carpet / glass / metal / wood / leather`)
      const elapsedDelta =
        Number.isFinite(prevTickElapsedSec) && Number.isFinite(input.elapsed) && input.elapsed >= prevTickElapsedSec
          ? Math.min(0.25, input.elapsed - prevTickElapsedSec)
          : dt;
      prevTickElapsedSec = input.elapsed;
      const realDt = elapsedDelta > 0 ? elapsedDelta : dt;

      stepCooldownSec = Math.max(0, stepCooldownSec - realDt);
      const useCapsule = input.firstPersonActive && Boolean(input.capsulePos);
      const nearWalkLevel = (ly >= 0.85 && ly <= 4.10) || (ly >= 4.35 && ly <= 7.20);
      if (useCapsule || nearWalkLevel) {
        const cx = useCapsule ? input.capsulePos![0] : lx;
        const cz = useCapsule ? input.capsulePos![2] : lz;
        const feetY = useCapsule ? (input.capsuleFeetY ?? 0) : Math.max(0, ly - 1.64);
        const grounded = useCapsule ? (input.capsuleGrounded ?? true) : true;
        const stepDist =
          Number.isFinite(prevCapsuleX) && Number.isFinite(prevCapsuleZ)
            ? Math.hypot(cx - prevCapsuleX, cz - prevCapsuleZ)
            : 0;
        const isTeleport = stepDist > 1.5;

        if (isTeleport) {
          stepAccumMetres = IDLE_PRELOAD_METRES;
          idleTimerSec = 0;
          prevCapsuleJumps = input.capsuleJumps;
          prevCapsuleLandings = input.capsuleLandings;
        } else {
          // 5a. Jump Takeoff (`Space` push-off from FixedUpdate counter)
          if (input.capsuleJumps !== undefined) {
            if (prevCapsuleJumps !== undefined && input.capsuleJumps > prevCapsuleJumps) {
              emitJumpTakeoff();
              stepCooldownSec = Math.max(stepCooldownSec, 0.24);
            }
            prevCapsuleJumps = input.capsuleJumps;
          }

          // 5b. Surface-Specific Two-Foot Landing (from floor jump, jumping UP onto bar/furniture, or dropping DOWN!)
          let landedNow = false;
          if (input.capsuleLandings !== undefined) {
            if (prevCapsuleLandings !== undefined && input.capsuleLandings > prevCapsuleLandings) {
              landedNow = true;
            }
            prevCapsuleLandings = input.capsuleLandings;
          } else if (grounded && !prevGrounded) {
            landedNow = true;
          }

          if (landedNow) {
            const surf = classifyFootstepSurface(cx, feetY, cz);
            emitSurfaceLanding(surf, input.capsuleLandingSpeed ?? 3.6);
            stepAccumMetres = 0;
            idleTimerSec = 0;
            stepCooldownSec = 0.42;
          } else if (
            Number.isFinite(prevCapsuleX) &&
            Number.isFinite(prevCapsuleZ) &&
            grounded &&
            stepDist > 0.0008
          ) {
            idleTimerSec = 0;
            const stride = input.sprint ? SPRINT_STRIDE_METRES : WALK_STRIDE_METRES;
            stepAccumMetres = Math.min(stepAccumMetres + stepDist, stride * 1.15);
            if (stepAccumMetres >= stride && stepCooldownSec <= 0) {
              stepAccumMetres = Math.max(0, stepAccumMetres - stride);
              const surf = classifyFootstepSurface(cx, feetY, cz);
              const jitter = 0.96 + ((footstepEvents * 37) % 9) * 0.01;
              const vol = surfaceWalkVol[surf] + (input.sprint ? 0.07 : 0);
              emitFootstep(surf, vol, jitter);
              stepCooldownSec = input.sprint ? SPRINT_MIN_INTERVAL_SEC : WALK_MIN_INTERVAL_SEC;
            }
          } else if (stepDist <= 0.0008) {
            idleTimerSec += realDt;
            if (idleTimerSec >= 0.25) {
              stepAccumMetres = IDLE_PRELOAD_METRES;
            }
          }
        }

        prevCapsuleX = cx;
        prevCapsuleZ = cz;
        prevGrounded = grounded;
      }

      // 6. Casino VIP Punto Banco Smart-Shoe Card Dealing & 3D Hologram Cues (`14.0s` cycle)
      const cycle01 = ((Math.max(0, input.elapsed) % 14.0) + 14.0) / 14.0 % 1.0;
      if (prevBaccaratCycle >= 0) {
        for (const cue of BACCARAT_CUES) {
          const crossed =
            cycle01 >= prevBaccaratCycle
              ? prevBaccaratCycle < cue.phase && cycle01 >= cue.phase
              : prevBaccaratCycle < cue.phase || cycle01 >= cue.phase;
          if (crossed) {
            emitCasinoCue(cue.kind, BACCARAT_SHOE_POS, input.cameraPos);
          }
        }
      }
      prevBaccaratCycle = cycle01;

      // 7. South & North Roulette Optical Chip Landing & Credit Post Cues
      for (const tableIdx of [0, 1] as const) {
        const st = sampleSettlement(input.rouletteElapsed, tableIdx);
        if (st.landed > prevRouletteLanded[tableIdx]) {
          emitCasinoCue('chip-settle', ROULETTE_POS[tableIdx], input.cameraPos);
        } else if (st.phase === 'posted' && prevRoulettePhase[tableIdx] !== 'posted') {
          emitCasinoCue('holo-reveal', ROULETTE_POS[tableIdx], input.cameraPos);
        }
        prevRouletteLanded[tableIdx] = st.landed;
        prevRoulettePhase[tableIdx] = st.phase;
      }
    }

    return {
      tick,
      setMuted,
      setSceneEntered,
      toggleMute: () => setMuted(!muted),
      triggerDiagnosticStep: (surface: FootstepSurfaceKind = 'stone') => {
        emitFootstep(surface, surfaceWalkVol[surface], 1.0);
        return {footstepEvents, lastFootstepSurface, footstepCountsBySurface: {...footstepCountsBySurface}};
      },
      triggerDiagnosticCasinoDeal: () => {
        const listenerPos = world.get(listenerEntity, Transform).unwrap().pos;
        emitCasinoCue('deal-punto-1', BACCARAT_SHOE_POS, listenerPos, true);
        return {casinoEvents, lastCasinoCue};
      },
      read: () => {
        const backendState = backend ? backend.getState() : null;
        return {
          installed: true,
          muted,
          sceneEntered,
          loadingMuted: !sceneEntered,
          activeTrack: stageTrackInfo.id,
          activeTrackTitle: stageTrackInfo.title,
          zone: currentZone,
          activeSuiteId: currentActiveSuite,
          suiteDoorFractions: {...suiteFractionsRecord},
          gains: {
            stageStereo: Number(smoothedStereoGain.toFixed(3)),
            stageSpatial: Number(smoothedSpatialGain.toFixed(3)),
            stageLowPassCutoffHz: lastAppliedCutoff,
            ambience: Number(smoothedAmbienceGain.toFixed(3)),
            suiteVipLoungeStereo: Number(smoothedSuiteStereoGain.toFixed(3)),
            suiteVipConsole3D: Number(smoothedSuiteSpatialGain.toFixed(3)),
            vip2fVelvetPad: Number(smoothedVip2fPadGain.toFixed(3)),
            streetNightRain: Number(smoothedStreetRainGain.toFixed(3)),
            barWaterfallSouth: Number(smoothedBarSouthGain.toFixed(3)),
            barWaterfallNorth: Number(smoothedBarNorthGain.toFixed(3)),
          },
          telemetry: {
            footstepEvents,
            lastFootstepSurface,
            footstepCountsBySurface: {...footstepCountsBySurface},
            jumpEvents,
            landingEvents,
            lastLandingSurface,
            landingCountsBySurface: {...landingCountsBySurface},
            casinoEvents,
            lastCasinoCue,
            doorEvents,
            lastDoorCue,
          },
          engineAudio: backendState
            ? {
                contextState: backendState.contextState,
                activeSourceCount: backendState.activeSourceCount,
                lastError: backendState.lastError ? backendState.lastError.code : null,
                cache: backendState.cache ?? null,
              }
            : null,
        };
      },
      dispose,
    };
  } catch (err) {
    dispose();
    throw err;
  }
}
