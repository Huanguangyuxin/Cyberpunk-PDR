/**
 * Step 8 Reference-Led High-Poly Botanicals & Root-Pinned Biomechanical Breeze (`v31`):
 *
 * Editable Blender 5.2.3 master & layered 4-species PBR venation textures:
 *   - `art-source/pdr-step8-botanicals/generate_botanical_textures.py`
 *   - `art-source/pdr-step8-botanicals/build_botanicals.py`
 *   - `art-source/pdr-step8-botanicals/PDR-Step8-Botanicals.blend`
 *   - `assets/PDR-Step8-Botanicals.glb` (`33,868` tris, `5` donor archetypes, `TEXCOORD_0` + `TEXCOORD_1`)
 *
 * Key Upgrades over `v30`:
 *   1. Retires all legacy faceted origami foliage, floating bark chips, fallen-leaf scraps, and
 *      placeholder service palms (`ORANGERY LIVING BLADES`, `LIVING PETIOLE AND FIBRE`,
 *      `ORCHID BARK CHIPS`, `FALLEN LEAF OCHRE CUTICLE`, `*_FALLEN_LEAVES`, `FERN LIVE LEAF`,
 *      `JADE LIVE LEAF`, `LEAF_DARK`, `SILL_11_FRONDS_jade`, `P2R_CLUB_SERVICE_PALMS`, and old
 *      `S3_LUXURY_PLANTER` submesh-5 fronds), while keeping clean dark humus/soil beds.
 *   2. Places 45 millimeter-verified high-poly botanical specimens across all 31 planters/terrariums/sills:
 *      - 8x Ring Corridor freestanding stone pots -> `S8_PALM_FLOOR_SLIM` (*Howea forsteriana* Kentia Palm)
 *      - 7x Ring Corridor floor-bed glass wall terrariums -> `S8_TERRARIUM_TALL_SPECIMEN` (*Strelitzia* + *Monstera*)
 *      - 8x Ring Corridor bench-backed raised glass terrariums (12x modules) -> `S8_TERRARIUM_BENCH_SPECIMEN`
 *      - 4x 1F VIP Suite window sills (`W04, E01, W01, E04`, 14x modules) -> `S8_SUITE_SILL_SANSEVIERIA`
 *      - 4x 2F VIP luxury planters (`DECOR_PLANT_10..13`) -> `S8_2F_VIP_PALM_CROWN`
 *   3. Replaces procedural rigid-chunk `Transform.quat` tilting with true biomechanical per-vertex wind
 *      deformation via `assets.writeRange` (`10` phase-independent runtime archetype variants at `30 Hz`):
 *      - Soil, moss, river pebbles & root collars (`uv1.x === 0`) remain 100.000% pinned (`0.000 mm` shift).
 *      - Stems & rachises flex along a smooth cantilever curve (`s^1.85`) with base-to-tip travelling-wave
 *        phase lag (`-1.55 * s`) and non-periodic multi-sine turbulent draft swells (`3` incommensurate frequencies).
 *      - Individual fronds (`floor(uv1.y)`) move out of phase on the same plant, while outer leaflet blades
 *        (`uv1.y - frondId - 0.5`) exhibit delicate aerodynamic margin flutter with live unit normals & tangents.
 *   4. Preserves the `E04` corridor room-number plaque `+0.082 m` world-Z centering shift AND shifts
 *      `R_FLOOR_PALM_1_PLANTER` (`+soil`) `-0.220 m` in world-X clear of `R_GALLERY_4_PIER`.
 */
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {quat} from '@forgeax/engine/math';
import {Layer, MeshFilter, MeshRenderer, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import type {AssetHandle, MeshAsset} from '@forgeax/engine/types';
import {hiddenByArchitecture} from './pdr-hall-occlusion';
import {readableMesh} from './pdr-mesh-channels';

export const STEP8_SAMPLER_GUID = '01a23fcb-730e-783e-95a7-ff5020fcdb9c';
export const STEP8_FOLIAGE_MAT_GUID = '01a23fcb-730e-783e-95a7-ff47045628bd';
export const STEP8_SUBSTRATE_MAT_GUID = '01a23fcb-730e-783e-95a7-ff4852d0e0d5';

export const STEP8_BOTANICAL_MESH_GUIDS = {
  palm2fCrown: '01a23fcb-730d-7dcb-8e77-710dd26d2951',
  palmFloorSlim: '01a23fcb-730e-783e-95a7-ff43d2347245',
  suiteSillSansevieria: '01a23fcb-730e-783e-95a7-ff442ecdeb2b',
  terrariumBench: '01a23fcb-730e-783e-95a7-ff45676da4b4',
  terrariumTall: '01a23fcb-730e-783e-95a7-ff468e849a32',
} as const;

export interface Step8BotanicalGuidConfig {
  readonly palm2fCrown: string;
  readonly palmFloorSlim: string;
  readonly suiteSillSansevieria: string;
  readonly terrariumBench: string;
  readonly terrariumTall: string;
  readonly foliageMaterial: string;
  readonly substrateMaterial: string;
}

export function step8BotanicalAssetRefs() {
  return {
    palm2fCrown: {$asset: STEP8_BOTANICAL_MESH_GUIDS.palm2fCrown},
    palmFloorSlim: {$asset: STEP8_BOTANICAL_MESH_GUIDS.palmFloorSlim},
    suiteSillSansevieria: {$asset: STEP8_BOTANICAL_MESH_GUIDS.suiteSillSansevieria},
    terrariumBench: {$asset: STEP8_BOTANICAL_MESH_GUIDS.terrariumBench},
    terrariumTall: {$asset: STEP8_BOTANICAL_MESH_GUIDS.terrariumTall},
    foliageMaterial: {$asset: STEP8_FOLIAGE_MAT_GUID},
    substrateMaterial: {$asset: STEP8_SUBSTRATE_MAT_GUID},
  };
}

export type BotanicalArchetypeKey =
  | 'palmFloorSlim'
  | 'terrariumTall'
  | 'terrariumBench'
  | 'suiteSillSansevieria'
  | 'palm2fCrown';

export interface BotanicalWindProfile {
  readonly ampX: number;
  readonly ampY: number;
  readonly ampZ: number;
  readonly ampFlutter: number;
  readonly baseOmega: number;
  readonly variantSeed: number;
}

export interface BotanicalPlacementSpec {
  readonly id: string;
  readonly archetype: BotanicalArchetypeKey;
  readonly variant: 0 | 1;
  readonly pos: readonly [number, number, number];
  readonly yawRad: number;
  readonly scale: readonly [number, number, number];
  /** Verified safe interior obstacle-free world box `[minX, maxX, minY, maxY, minZ, maxZ]`. */
  readonly safeWorldBox: readonly [number, number, number, number, number, number];
}

export interface BotanicalMotionSummary {
  readonly e04PlaqueMeshesShifted: number;
  readonly e04PlaqueVerticesShifted: number;
  readonly rFloorPalmPotVerticesShifted: number;
  readonly retiredLegacyBotanicalEntities: number;
  readonly spawnedHighPolySpecimens: number;
  readonly activeDeformingVariants: number;
  readonly lastActiveVariants?: number;
  readonly updates: number;
  readonly maxTipDisplacementM: number;
  readonly lastElapsed: number;
  readonly lastError: unknown;
}

const PI = Math.PI;
const E04_PLAQUE_SHIFT_Z = 0.082;
const R_PALM_1_SHIFT_X = -0.220;

export const BOTANICAL_WIND_PROFILES: Record<BotanicalArchetypeKey, Omit<BotanicalWindProfile, 'variantSeed'>> = {
  palmFloorSlim: {
    ampX: 0.0075,
    ampY: 0.0055,
    ampZ: 0.0135,
    ampFlutter: 0.0085,
    baseOmega: 0.92,
  },
  terrariumTall: {
    ampX: 0.0105,
    ampY: 0.0050,
    ampZ: 0.0052,
    ampFlutter: 0.0070,
    baseOmega: 0.84,
  },
  terrariumBench: {
    ampX: 0.0095,
    ampY: 0.0045,
    ampZ: 0.0048,
    ampFlutter: 0.0065,
    baseOmega: 0.88,
  },
  suiteSillSansevieria: {
    ampX: 0.0060,
    ampY: 0.0024,
    ampZ: 0.0042,
    ampFlutter: 0.0048,
    baseOmega: 0.78,
  },
  palm2fCrown: {
    ampX: 0.0110,
    ampY: 0.0055,
    ampZ: 0.0110,
    ampFlutter: 0.0080,
    baseOmega: 0.96,
  },
};

/**
 * All 41 1F & Suite high-poly botanical specimen placements (`+ 4` 2F VIP crowns attached at runtime = `45` total).
 * Local `-Z` of each terrarium/sill donor is the front showcase face (`+PI/2` faces `-X`, `-PI/2` faces `+X`,
 * `0` faces `-Z`, `PI` faces `+Z`).
 */
export const BOTANICAL_1F_PLACEMENTS: readonly BotanicalPlacementSpec[] = [
  // 1. 8x Ring Corridor Freestanding Floor Kentia Palms
  {id: 'E_FLOOR_PALM_0', archetype: 'palmFloorSlim', variant: 0, pos: [14.620, 0.535, -4.050], yawRad: 0, scale: [1, 1, 1], safeWorldBox: [14.44, 14.82, 0.50, 2.40, -4.42, -3.68]},
  {id: 'E_FLOOR_PALM_1', archetype: 'palmFloorSlim', variant: 1, pos: [14.620, 0.535, -27.140], yawRad: PI, scale: [1, 0.96, 1], safeWorldBox: [14.44, 14.82, 0.50, 2.40, -27.52, -26.76]},
  {id: 'E_FLOOR_PALM_2', archetype: 'palmFloorSlim', variant: 0, pos: [14.620, 0.535, -38.450], yawRad: 0, scale: [1, 0.94, 1], safeWorldBox: [14.44, 14.82, 0.50, 2.40, -38.82, -38.08]},
  {id: 'W_FLOOR_PALM_0', archetype: 'palmFloorSlim', variant: 1, pos: [-14.620, 0.535, -4.050], yawRad: PI, scale: [1, 1, 1], safeWorldBox: [-14.82, -14.44, 0.50, 2.40, -4.42, -3.68]},
  {id: 'W_FLOOR_PALM_1', archetype: 'palmFloorSlim', variant: 0, pos: [-14.620, 0.535, -27.140], yawRad: 0, scale: [1, 0.96, 1], safeWorldBox: [-14.82, -14.44, 0.50, 2.40, -27.52, -26.76]},
  {id: 'W_FLOOR_PALM_2', archetype: 'palmFloorSlim', variant: 1, pos: [-14.620, 0.535, -38.450], yawRad: PI, scale: [1, 0.94, 1], safeWorldBox: [-14.82, -14.44, 0.50, 2.40, -38.82, -38.08]},
  {id: 'R_FLOOR_PALM_0', archetype: 'palmFloorSlim', variant: 0, pos: [-8.700, 0.565, -44.625], yawRad: PI * 0.5, scale: [1, 1, 1], safeWorldBox: [-9.08, -8.32, 0.52, 2.45, -44.82, -44.44]},
  {id: 'R_FLOOR_PALM_1', archetype: 'palmFloorSlim', variant: 1, pos: [6.280, 0.565, -44.625], yawRad: -PI * 0.5, scale: [1, 0.96, 1], safeWorldBox: [5.90, 6.62, 0.52, 2.45, -44.82, -44.44]},

  // 2. 7x Tall Floor-Bed Glass Wall Terrariums (`E_1..4` face `-X` via `+PI/2`; `W_0,2,3` face `+X` via `-PI/2`)
  {id: 'E_PLANTER_1', archetype: 'terrariumTall', variant: 0, pos: [17.810, 0.455, -23.900], yawRad: PI * 0.5, scale: [1.00, 1.00, 1.0], safeWorldBox: [17.66, 17.96, 0.42, 2.30, -24.64, -23.16]},
  {id: 'E_PLANTER_2', archetype: 'terrariumTall', variant: 1, pos: [17.810, 0.455, -28.950], yawRad: PI * 0.5, scale: [0.96, 0.97, 1.0], safeWorldBox: [17.66, 17.96, 0.42, 2.30, -29.64, -28.26]},
  {id: 'E_PLANTER_3', archetype: 'terrariumTall', variant: 0, pos: [17.810, 0.455, -33.950], yawRad: PI * 0.5, scale: [0.96, 1.00, 1.0], safeWorldBox: [17.66, 17.96, 0.42, 2.30, -34.64, -33.26]},
  {id: 'E_PLANTER_4', archetype: 'terrariumTall', variant: 1, pos: [17.810, 0.455, -38.950], yawRad: PI * 0.5, scale: [0.96, 0.96, 1.0], safeWorldBox: [17.66, 17.96, 0.42, 2.30, -39.64, -38.26]},
  {id: 'W_PLANTER_0', archetype: 'terrariumTall', variant: 0, pos: [-17.810, 0.455, -1.750], yawRad: -PI * 0.5, scale: [0.96, 0.98, 1.0], safeWorldBox: [-17.96, -17.66, 0.42, 2.30, -2.44, -1.06]},
  {id: 'W_PLANTER_2', archetype: 'terrariumTall', variant: 1, pos: [-17.810, 0.455, -30.700], yawRad: -PI * 0.5, scale: [0.92, 0.96, 1.0], safeWorldBox: [-17.96, -17.66, 0.42, 2.30, -31.34, -30.06]},
  {id: 'W_PLANTER_3', archetype: 'terrariumTall', variant: 0, pos: [-17.810, 0.455, -35.700], yawRad: -PI * 0.5, scale: [0.92, 1.00, 1.0], safeWorldBox: [-17.96, -17.66, 0.42, 2.30, -36.34, -35.06]},

  // 3. 12x Bench-Backed Raised Glass Wall Terrarium Specimens (`E_0, E_5, W_1 x2, W_4, F_EAST x2, F_WEST x2, R_0 x2, R_1 x2`)
  {id: 'E_PLANTER_0', archetype: 'terrariumBench', variant: 0, pos: [17.810, 1.095, -6.350], yawRad: PI * 0.5, scale: [1.15, 1.12, 1.0], safeWorldBox: [17.66, 17.96, 1.06, 2.30, -7.12, -5.58]},
  {id: 'E_PLANTER_5', archetype: 'terrariumBench', variant: 1, pos: [17.810, 1.095, -43.950], yawRad: PI * 0.5, scale: [1.15, 1.12, 1.0], safeWorldBox: [17.66, 17.96, 1.06, 2.30, -44.72, -43.18]},
  {id: 'W_PLANTER_1_A', archetype: 'terrariumBench', variant: 0, pos: [-17.810, 1.095, -24.100], yawRad: -PI * 0.5, scale: [0.85, 1.10, 1.0], safeWorldBox: [-17.96, -17.66, 1.06, 2.30, -25.52, -23.58]},
  {id: 'W_PLANTER_1_B', archetype: 'terrariumBench', variant: 1, pos: [-17.810, 1.095, -25.000], yawRad: -PI * 0.5, scale: [0.85, 1.02, 1.0], safeWorldBox: [-17.96, -17.66, 1.06, 2.30, -25.52, -23.58]},
  {id: 'W_PLANTER_4', archetype: 'terrariumBench', variant: 0, pos: [-17.810, 1.095, -41.800], yawRad: -PI * 0.5, scale: [1.10, 1.10, 1.0], safeWorldBox: [-17.96, -17.66, 1.06, 2.30, -42.52, -41.08]},
  {id: 'F_PLANT_EAST_A', archetype: 'terrariumBench', variant: 0, pos: [7.550, 1.110, 3.432], yawRad: 0, scale: [1.35, 1.25, 0.95], safeWorldBox: [6.68, 10.02, 1.08, 2.55, 3.33, 3.53]},
  {id: 'F_PLANT_EAST_B', archetype: 'terrariumBench', variant: 1, pos: [9.150, 1.110, 3.432], yawRad: 0, scale: [1.35, 1.18, 0.95], safeWorldBox: [6.68, 10.02, 1.08, 2.55, 3.33, 3.53]},
  {id: 'F_PLANT_WEST_A', archetype: 'terrariumBench', variant: 1, pos: [-9.150, 1.110, 3.432], yawRad: 0, scale: [1.35, 1.22, 0.95], safeWorldBox: [-10.02, -6.68, 1.08, 2.55, 3.33, 3.53]},
  {id: 'F_PLANT_WEST_B', archetype: 'terrariumBench', variant: 0, pos: [-7.550, 1.110, 3.432], yawRad: 0, scale: [1.35, 1.16, 0.95], safeWorldBox: [-10.02, -6.68, 1.08, 2.55, 3.33, 3.53]},
  {id: 'R_PLANT_0_A', archetype: 'terrariumBench', variant: 0, pos: [-10.020, 1.120, -47.785], yawRad: PI, scale: [1.22, 1.05, 1.0], safeWorldBox: [-10.80, -7.90, 1.08, 2.20, -47.94, -47.62]},
  {id: 'R_PLANT_0_B', archetype: 'terrariumBench', variant: 1, pos: [-8.680, 1.120, -47.785], yawRad: PI, scale: [1.22, 1.00, 1.0], safeWorldBox: [-10.80, -7.90, 1.08, 2.20, -47.94, -47.62]},
  {id: 'R_PLANT_1_A', archetype: 'terrariumBench', variant: 1, pos: [6.150, 1.120, -47.785], yawRad: PI, scale: [1.35, 1.05, 1.0], safeWorldBox: [5.30, 8.60, 1.08, 2.20, -47.94, -47.62]},
  {id: 'R_PLANT_1_B', archetype: 'terrariumBench', variant: 0, pos: [7.750, 1.120, -47.785], yawRad: PI, scale: [1.35, 1.00, 1.0], safeWorldBox: [5.30, 8.60, 1.08, 2.20, -47.94, -47.62]},

  // 4. 14x 1F VIP Suite Interior Sill Planters (`W04 x4`, `E01 x4`, `W01 x3`, `E04 x3`)
  {id: 'W04_SILL_0', archetype: 'suiteSillSansevieria', variant: 0, pos: [-30.235, 0.526, -7.250], yawRad: -PI * 0.5, scale: [1.15, 1.08, 1.0], safeWorldBox: [-30.38, -29.95, 0.50, 2.20, -8.10, -0.95]},
  {id: 'W04_SILL_1', archetype: 'suiteSillSansevieria', variant: 1, pos: [-30.235, 0.526, -5.450], yawRad: -PI * 0.5, scale: [1.20, 1.15, 1.0], safeWorldBox: [-30.38, -29.95, 0.50, 2.20, -8.10, -0.95]},
  {id: 'W04_SILL_2', archetype: 'suiteSillSansevieria', variant: 0, pos: [-30.235, 0.526, -3.600], yawRad: -PI * 0.5, scale: [1.20, 1.12, 1.0], safeWorldBox: [-30.38, -29.95, 0.50, 2.20, -8.10, -0.95]},
  {id: 'W04_SILL_3', archetype: 'suiteSillSansevieria', variant: 1, pos: [-30.235, 0.526, -1.750], yawRad: -PI * 0.5, scale: [1.15, 1.06, 1.0], safeWorldBox: [-30.38, -29.95, 0.50, 2.20, -8.10, -0.95]},
  {id: 'E01_SILL_0', archetype: 'suiteSillSansevieria', variant: 0, pos: [27.335, 0.526, -32.600], yawRad: PI * 0.5, scale: [1.25, 1.10, 1.0], safeWorldBox: [27.05, 27.48, 0.50, 2.20, -33.70, -23.75]},
  {id: 'E01_SILL_1', archetype: 'suiteSillSansevieria', variant: 1, pos: [27.335, 0.526, -30.050], yawRad: PI * 0.5, scale: [1.30, 1.16, 1.0], safeWorldBox: [27.05, 27.48, 0.50, 2.20, -33.70, -23.75]},
  {id: 'E01_SILL_2', archetype: 'suiteSillSansevieria', variant: 0, pos: [27.335, 0.526, -27.400], yawRad: PI * 0.5, scale: [1.30, 1.14, 1.0], safeWorldBox: [27.05, 27.48, 0.50, 2.20, -33.70, -23.75]},
  {id: 'E01_SILL_3', archetype: 'suiteSillSansevieria', variant: 1, pos: [27.335, 0.526, -24.850], yawRad: PI * 0.5, scale: [1.25, 1.08, 1.0], safeWorldBox: [27.05, 27.48, 0.50, 2.20, -33.70, -23.75]},
  {id: 'W01_SILL_A', archetype: 'suiteSillSansevieria', variant: 0, pos: [-27.065, 0.526, -30.350], yawRad: -PI * 0.5, scale: [0.95, 1.02, 0.90], safeWorldBox: [-27.22, -26.90, 0.50, 1.80, -31.15, -28.20]},
  {id: 'W01_SILL_B', archetype: 'suiteSillSansevieria', variant: 1, pos: [-27.065, 0.526, -29.000], yawRad: -PI * 0.5, scale: [0.95, 0.98, 0.90], safeWorldBox: [-27.22, -26.90, 0.50, 1.80, -31.15, -28.20]},
  {id: 'W01_SILL_C', archetype: 'suiteSillSansevieria', variant: 0, pos: [-27.065, 0.526, -24.420], yawRad: -PI * 0.5, scale: [0.72, 0.92, 0.90], safeWorldBox: [-27.22, -26.90, 0.50, 1.80, -24.95, -23.88]},
  {id: 'E04_SILL_A', archetype: 'suiteSillSansevieria', variant: 1, pos: [27.065, 0.526, -41.430], yawRad: PI * 0.5, scale: [0.95, 1.02, 0.90], safeWorldBox: [26.90, 27.22, 0.50, 1.80, -42.25, -39.30]},
  {id: 'E04_SILL_B', archetype: 'suiteSillSansevieria', variant: 0, pos: [27.065, 0.526, -40.080], yawRad: PI * 0.5, scale: [0.95, 0.98, 0.90], safeWorldBox: [26.90, 27.22, 0.50, 1.80, -42.25, -39.30]},
  {id: 'E04_SILL_C', archetype: 'suiteSillSansevieria', variant: 1, pos: [27.065, 0.526, -45.750], yawRad: PI * 0.5, scale: [0.58, 0.88, 0.90], safeWorldBox: [26.90, 27.22, 0.50, 1.80, -46.05, -45.45]},
];

const RETIRED_LEGACY_BOTANICAL_RE =
  /(?:ORANGERY LIVING BLADES|LIVING PETIOLE AND FIBRE|ORCHID BARK CHIPS|WEATHERED CAMBIUM AND AERIAL ROOT|FALLEN LEAF OCHRE CUTICLE|_FALLEN_LEAVES$|FERN LIVE LEAF|JADE LIVE LEAF|LEAF_DARK|SILL_11_FRONDS_jade|P2R_CLUB_SERVICE_PALMS)/;

const E04_PLAQUE_BATCH_RE =
  /^PDR\/P2R_VIP_(?:BATCH_E04_INTERIOR_(?:CHAMPAGNE OPAL|COPPER)|BATCH_E_REAR_(?:CHAMPAGNE OPAL|COPPER|CYAN DIODE|GUN|RECESSED SCREEN GLASS|EBONY|MACHINED CHAMPAGNE BRASS|SMOKED GRAPHITE|GALLERY AMBER DIFFUSER|WARM FLUTED OPAL)|E_E04_)/;

function hash01(seed: number): number {
  const x = Math.sin(seed * 127.1 + 311.7) * 43758.5453123;
  return x - Math.floor(x);
}

function computeAabb(pos: Float32Array): [number, number, number, number, number, number] {
  let minX = Infinity, minY = Infinity, minZ = Infinity;
  let maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;
  for (let i = 0; i < pos.length; i += 3) {
    const x = pos[i], y = pos[i + 1], z = pos[i + 2];
    if (x < minX) minX = x;
    if (y < minY) minY = y;
    if (z < minZ) minZ = z;
    if (x > maxX) maxX = x;
    if (y > maxY) maxY = y;
    if (z > maxZ) maxZ = z;
  }
  if (!Number.isFinite(minX)) return [0, 0, 0, 0, 0, 0];
  return [minX, minY, minZ, maxX, maxY, maxZ];
}

function rotateVecByQuat(
  v: readonly [number, number, number],
  q: readonly [number, number, number, number],
): [number, number, number] {
  const [vx, vy, vz] = v;
  const [qx, qy, qz, qw] = q;
  const tx = 2 * (qy * vz - qz * vy);
  const ty = 2 * (qz * vx - qx * vz);
  const tz = 2 * (qx * vy - qy * vx);
  return [
    vx + qw * tx + (qy * tz - qz * ty),
    vy + qw * ty + (qz * tx - qx * tz),
    vz + qw * tz + (qx * ty - qy * tx),
  ];
}

function buildMeshAssetFromBuffers(
  template: MeshAsset,
  attributes: Record<string, Float32Array>,
  indices: Uint16Array | Uint32Array,
  submeshes: MeshAsset['submeshes'],
): MeshAsset {
  const pos = attributes.position;
  const vertCount = Math.floor(pos.length / 3);
  const packed = packInterleavedVertexAttributes(
    attributes as MeshAsset['attributes'],
    vertCount,
  ).unwrap();
  return {
    kind: 'mesh',
    attributes: attributes as MeshAsset['attributes'],
    vertices: packed.vertices,
    indices,
    aabb: new Float32Array(computeAabb(pos)),
    submeshes,
    materialSlots: template.materialSlots.map(slot => ({...slot})),
  };
}

function extractSubmeshSubset(
  rawSource: MeshAsset,
  keepSubmeshPredicate: (submeshIndex: number) => boolean,
): MeshAsset | null {
  const readable = readableMesh(rawSource);
  const pos0 = readable.attributes.position as Float32Array | undefined;
  const idx0 = readable.indices;
  if (!pos0 || !idx0 || pos0.length < 9) return null;

  const vertCount = pos0.length / 3;
  const attrEntries = Object.entries(readable.attributes).filter(
    ([, v]) => ArrayBuffer.isView(v) && (v as Float32Array).length > 0,
  ) as [string, Float32Array][];
  const comps = attrEntries.map(([name, arr]) => ({
    name,
    arr,
    stride: Math.round(arr.length / vertCount),
  }));
  if (comps.some(c => c.stride <= 0 || c.stride * vertCount !== c.arr.length)) return null;

  const remap = new Int32Array(vertCount).fill(-1);
  const usedVerts: number[] = [];
  const newIndices: number[] = [];
  const newSubmeshes: MeshAsset['submeshes'][number][] = [];

  for (let si = 0; si < readable.submeshes.length; si++) {
    if (!keepSubmeshPredicate(si)) continue;
    const sm = readable.submeshes[si];
    const start = sm.indexOffset;
    const end = start + sm.indexCount;
    const outStart = newIndices.length;
    for (let k = start; k < end; k++) {
      const oldV = idx0[k];
      let nv = remap[oldV];
      if (nv < 0) {
        nv = usedVerts.length;
        remap[oldV] = nv;
        usedVerts.push(oldV);
      }
      newIndices.push(nv);
    }
    const count = newIndices.length - outStart;
    if (count > 0) {
      newSubmeshes.push({...sm, indexOffset: outStart, indexCount: count});
    }
  }
  if (newSubmeshes.length === 0 || usedVerts.length === 0) return null;

  const outAttrs: Record<string, Float32Array> = {};
  for (const c of comps) {
    const out = new Float32Array(usedVerts.length * c.stride);
    for (let ni = 0; ni < usedVerts.length; ni++) {
      const oi = usedVerts[ni] * c.stride;
      for (let s = 0; s < c.stride; s++) out[ni * c.stride + s] = c.arr[oi + s];
    }
    outAttrs[c.name] = out;
  }
  const indexArray =
    usedVerts.length > 65535 ? new Uint32Array(newIndices) : new Uint16Array(newIndices);
  return buildMeshAssetFromBuffers(readable, outAttrs, indexArray, newSubmeshes);
}

/**
 * Pure biomechanical wind deformation kernel (`O(N)` zero-allocation typed-array pass):
 *   - `s = uv1[2*v]`: exact stem/rachis arc-length in `[0, 1]` (`0` = pinned in soil!).
 *   - `frondId = floor(uv1[2*v + 1])`: independent eigenmode index per frond/leaf on the same plant.
 *   - `flutter = uv1[2*v + 1] - frondId - 0.5`: signed distance from midrib/rachis (`0` on stem -> welded!).
 *
 * Returns maximum displacement magnitude in metres across all vertices.
 */
export function deformBotanicalMeshInPlace(
  pos0: Float32Array,
  norm0: Float32Array,
  tan0: Float32Array | undefined,
  uv1: Float32Array,
  outPos: Float32Array,
  outNorm: Float32Array,
  outTan: Float32Array | undefined,
  profile: BotanicalWindProfile,
  elapsed: number,
): number {
  const psi = profile.variantSeed * 2.173;
  // Non-periodic 3-frequency turbulent indoor HVAC draft swell (`gust in [0.34, 1.00]`):
  const gRaw =
    0.50 * Math.sin(0.37 * elapsed + psi) +
    0.32 * Math.sin(0.61 * elapsed - 1.7 * psi + 1.1) +
    0.18 * Math.sin(0.97 * elapsed + 2.3 * psi + 2.4);
  const gust = 0.34 + 0.66 * Math.pow(Math.max(0, 0.5 + 0.5 * gRaw), 1.25);

  const vertCount = Math.floor(pos0.length / 3);
  let maxDisp = 0;

  // Precompute per-frond harmonic states (`frondId in 0..31`) to avoid repeated trig per vertex!
  const fSin1 = new Float32Array(32);
  const fCos1 = new Float32Array(32);
  const fSin2 = new Float32Array(32);
  const fCos2 = new Float32Array(32);
  const fFlutBase = new Float32Array(32);
  for (let f = 0; f < 32; f++) {
    const h = hash01(f * 19.31 + profile.variantSeed * 7.13);
    const omegaF = profile.baseOmega * (0.80 + 0.40 * h);
    const phiF = f * 2.399963 + psi * 1.618034;
    const a1 = omegaF * elapsed + phiF;
    const a2 = omegaF * 1.63 * elapsed - 0.8 * phiF + 0.9;
    fSin1[f] = Math.sin(a1);
    fCos1[f] = Math.cos(a1);
    fSin2[f] = Math.sin(a2);
    fCos2[f] = Math.cos(a2);
    fFlutBase[f] = omegaF * 2.45 * elapsed + phiF * 1.9;
  }

  for (let v = 0; v < vertCount; v++) {
    const i3 = v * 3;
    const s = uv1[v * 2];
    if (s <= 0.0005) {
      // Soil, pebbles, moss & root collars: 100.000% locked at rest!
      outPos[i3] = pos0[i3];
      outPos[i3 + 1] = pos0[i3 + 1];
      outPos[i3 + 2] = pos0[i3 + 2];
      outNorm[i3] = norm0[i3];
      outNorm[i3 + 1] = norm0[i3 + 1];
      outNorm[i3 + 2] = norm0[i3 + 2];
      if (outTan && tan0) {
        const i4 = v * 4;
        outTan[i4] = tan0[i4];
        outTan[i4 + 1] = tan0[i4 + 1];
        outTan[i4 + 2] = tan0[i4 + 2];
        outTan[i4 + 3] = tan0[i4 + 3];
      }
      continue;
    }

    const rawY = uv1[v * 2 + 1];
    const fid = Math.max(0, Math.min(31, Math.floor(rawY)));
    const flutter = Math.max(-0.46, Math.min(0.46, rawY - fid - 0.5));

    // Cantilever beam deflection (`s^1.85`: zero shift and zero slope at root s=0!)
    const bendW = Math.pow(s, 1.85);
    // Travelling wave lag `-1.55 * s` via angle-subtraction identity `sin(a - lag)`:
    const lag1 = 1.55 * s;
    const cLag1 = Math.cos(lag1), sLag1 = Math.sin(lag1);
    const sinTheta1 = fSin1[fid] * cLag1 - fCos1[fid] * sLag1;
    const cosTheta1 = fCos1[fid] * cLag1 + fSin1[fid] * sLag1;

    const lag2 = 2.35 * s;
    const cLag2 = Math.cos(lag2), sLag2 = Math.sin(lag2);
    const sinTheta2 = fSin2[fid] * cLag2 - fCos2[fid] * sLag2;
    const cosTheta2 = fCos2[fid] * cLag2 + fSin2[fid] * sLag2;

    const waveX = 0.72 * sinTheta1 + 0.28 * sinTheta2;
    const waveZ = 0.68 * cosTheta1 + 0.32 * sinTheta2;
    const waveY = 0.64 * sinTheta1 - 0.36 * cosTheta2;

    let dx = profile.ampX * gust * bendW * waveX;
    let dy = profile.ampY * gust * bendW * waveY;
    let dz = profile.ampZ * gust * bendW * waveZ;

    // Secondary aerodynamic leaflet/margin flutter (`0` along rachis/midrib where `flutter == 0` -> zero seam!)
    if (Math.abs(flutter) > 1e-4) {
      const sFlut = Math.pow(s, 1.15);
      const thFlut = fFlutBase[fid] - 3.8 * s + 5.2 * flutter;
      const flutEnv = profile.ampFlutter * (0.42 + 0.58 * gust) * sFlut;
      dy += flutEnv * flutter * Math.sin(thFlut);
      dx += 0.42 * flutEnv * Math.abs(flutter) * Math.cos(thFlut);
    }

    outPos[i3] = pos0[i3] + dx;
    outPos[i3 + 1] = pos0[i3 + 1] + dy;
    outPos[i3 + 2] = pos0[i3 + 2] + dz;

    const dispMag = Math.hypot(dx, dy, dz);
    if (dispMag > maxDisp) maxDisp = dispMag;

    // Gentle normal tilt from local cantilever bending gradient so waxy highlights shimmer smoothly!
    const slopeScale = 1.85 * Math.pow(s, 0.85);
    let nx = norm0[i3] - slopeScale * dx * 2.4;
    let ny = norm0[i3 + 1] - slopeScale * dy * 1.6;
    let nz = norm0[i3 + 2] - slopeScale * dz * 2.4;
    const nLen = Math.hypot(nx, ny, nz) || 1;
    nx /= nLen;
    ny /= nLen;
    nz /= nLen;
    outNorm[i3] = nx;
    outNorm[i3 + 1] = ny;
    outNorm[i3 + 2] = nz;

    if (outTan && tan0) {
      const i4 = v * 4;
      const tx0 = tan0[i4], ty0 = tan0[i4 + 1], tz0 = tan0[i4 + 2];
      const dot = tx0 * nx + ty0 * ny + tz0 * nz;
      let tx = tx0 - dot * nx;
      let ty = ty0 - dot * ny;
      let tz = tz0 - dot * nz;
      const tLen = Math.hypot(tx, ty, tz);
      if (tLen > 1e-6) {
        tx /= tLen;
        ty /= tLen;
        tz /= tLen;
      } else if (Math.abs(ny) < 0.9) {
        const inv = 1 / Math.hypot(nz, nx);
        tx = -nz * inv;
        ty = 0;
        tz = nx * inv;
      } else {
        tx = 1;
        ty = 0;
        tz = 0;
      }
      outTan[i4] = tx;
      outTan[i4 + 1] = ty;
      outTan[i4 + 2] = tz;
      outTan[i4 + 3] = tan0[i4 + 3];
    }
  }

  return maxDisp;
}

interface RuntimeDeformVariant {
  readonly key: string;
  readonly profile: BotanicalWindProfile;
  readonly handle: AssetHandle<'mesh'>;
  readonly pos0: Float32Array;
  readonly norm0: Float32Array;
  readonly tan0?: Float32Array;
  readonly uv1: Float32Array;
  readonly outPos: Float32Array;
  readonly outNorm: Float32Array;
  readonly outTan?: Float32Array;
  readonly placements: Array<readonly [number, number, number]>;
}

export async function installBotanicalMotion(
  world: World,
  assets: AssetRegistry,
  guids: Step8BotanicalGuidConfig,
) {
  const loadedHandles: AssetHandle<'mesh' | 'material'>[] = [];
  const createdMeshes: AssetHandle<'mesh'>[] = [];
  const spawnedEntities: EntityHandle[] = [];
  const undoCallbacks: Array<() => void> = [];

  let e04PlaqueMeshesShifted = 0;
  let e04PlaqueVerticesShifted = 0;
  let rFloorPalmPotVerticesShifted = 0;
  let retiredLegacyBotanicalEntities = 0;
  let updates = 0;
  let lastElapsed = -1;
  let maxTipDisplacementM = 0;
  let lastError: unknown = null;

  const hideEntity = (entity: EntityHandle) => {
    const before = world.get(entity, Visibility);
    const prevState = before.ok ? before.value.state : VisibilityStateValue.inherited;
    const existed = before.ok;
    if (existed) {
      world.set(entity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
    } else {
      world.addComponent(entity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
    }
    undoCallbacks.push(() => {
      if (!world.hasComponent(entity, Name)) return;
      if (existed) {
        world.set(entity, Visibility, {state: prevState}).unwrap();
      } else if (world.hasComponent(entity, Visibility)) {
        world.removeComponent(entity, Visibility).unwrap();
      }
    });
  };

  const swapMesh = (entity: EntityHandle, newMesh: MeshAsset) => {
    const prevHandle = world.get(entity, MeshFilter).unwrap().assetHandle;
    const handle = assets.create(newMesh).unwrap();
    createdMeshes.push(handle);
    world.set(entity, MeshFilter, {assetHandle: handle}).unwrap();
    undoCallbacks.push(() => {
      if (world.hasComponent(entity, MeshFilter)) {
        world.set(entity, MeshFilter, {assetHandle: prevHandle}).unwrap();
      }
    });
  };

  const dispose = () => {
    for (const ent of spawnedEntities) {
      if (world.hasComponent(ent, Name)) world.despawn(ent).unwrap();
    }
    spawnedEntities.length = 0;
    for (let i = undoCallbacks.length - 1; i >= 0; i--) undoCallbacks[i]();
    undoCallbacks.length = 0;
    for (const h of createdMeshes) assets.release(h).unwrap();
    createdMeshes.length = 0;
    for (const h of loadedHandles) assets.release(h).unwrap();
    loadedHandles.length = 0;
  };

  try {
    // 1. Load Step 8 Botanical Donor Meshes & Layered PBR Materials
    async function loadMesh(guid: string): Promise<MeshAsset> {
      const h = (await assets.load(assets.parseGuid(guid), 'mesh')).unwrap();
      loadedHandles.push(h);
      return readableMesh(assets.read(h).unwrap() as MeshAsset);
    }
    async function loadMat(guid: string): Promise<AssetHandle<'material'>> {
      const h = (await assets.load(assets.parseGuid(guid), 'material')).unwrap();
      loadedHandles.push(h);
      return h;
    }

    const [
      donorPalmFloor,
      donorTerrariumTall,
      donorTerrariumBench,
      donorSuiteSill,
      donorPalm2f,
      foliageMat,
      substrateMat,
    ] = await Promise.all([
      loadMesh(guids.palmFloorSlim),
      loadMesh(guids.terrariumTall),
      loadMesh(guids.terrariumBench),
      loadMesh(guids.suiteSillSansevieria),
      loadMesh(guids.palm2fCrown),
      loadMat(guids.foliageMaterial),
      loadMat(guids.substrateMaterial),
    ]);

    const donorByArchetype: Record<BotanicalArchetypeKey, MeshAsset> = {
      palmFloorSlim: donorPalmFloor,
      terrariumTall: donorTerrariumTall,
      terrariumBench: donorTerrariumBench,
      suiteSillSansevieria: donorSuiteSill,
      palm2fCrown: donorPalm2f,
    };

    // Create 10 phase-independent runtime deformable mesh variants (2 per archetype)
    const variants = new Map<string, RuntimeDeformVariant>();
    const archetypeKeys: readonly BotanicalArchetypeKey[] = [
      'palmFloorSlim',
      'terrariumTall',
      'terrariumBench',
      'suiteSillSansevieria',
      'palm2fCrown',
    ];
    let seedCounter = 1;
    for (const arch of archetypeKeys) {
      const src = donorByArchetype[arch];
      const pos0 = src.attributes.position as Float32Array;
      const norm0 = src.attributes.normal as Float32Array;
      const tan0 = src.attributes.tangent instanceof Float32Array ? src.attributes.tangent : undefined;
      const uv1 = src.attributes.uv1 as Float32Array | undefined;
      if (!pos0 || !norm0 || !uv1) {
        throw new Error(`Step 8 botanical donor ${arch} requires position, normal, and uv1 (TEXCOORD_1)`);
      }

      for (const variantIdx of [0, 1] as const) {
        const key = `${arch}:${variantIdx}`;
        const outPos = new Float32Array(pos0);
        const outNorm = new Float32Array(norm0);
        const outTan = tan0 ? new Float32Array(tan0) : undefined;
        const runtimeAttrs: Record<string, Float32Array> = {};
        for (const [k, val] of Object.entries(src.attributes)) {
          if (val instanceof Float32Array && val.length > 0) runtimeAttrs[k] = val;
        }
        runtimeAttrs.position = outPos;
        runtimeAttrs.normal = outNorm;
        if (outTan) runtimeAttrs.tangent = outTan;
        const runtimeMesh = buildMeshAssetFromBuffers(
          src,
          runtimeAttrs,
          src.indices!,
          src.submeshes,
        );
        const handle = assets.create(runtimeMesh).unwrap();
        createdMeshes.push(handle);
        const baseProf = BOTANICAL_WIND_PROFILES[arch];
        variants.set(key, {
          key,
          profile: {...baseProf, variantSeed: seedCounter++},
          handle,
          pos0,
          norm0,
          tan0,
          uv1,
          outPos,
          outNorm,
          outTan,
          placements: [],
        });
      }
    }

    const matSlotsFor = (arch: BotanicalArchetypeKey): AssetHandle<'material'>[] =>
      donorByArchetype[arch].materialSlots.map((slot, slotIdx) =>
        String(slot.defaultMaterial ?? '') === guids.substrateMaterial || slotIdx === 1
          ? substrateMat
          : foliageMat,
      );

    // 2. Scan existing entities:
    //    - Shift `E04` corridor plaque `+0.082 m` in world-Z (handling rotated 3D letters!)
    //    - Shift `R_FLOOR_PALM_1_PLANTER` (+ its soil mound) `-0.220 m` in world-X clear of `R_GALLERY_4_PIER`!
    //    - Hide all ugly/clipping legacy `D189-Phase2-Ring` foliage/bark/fallen-leaf entities!
    //    - Strip old `submesh 5` fronds from 2F `PDR/HP3/DECOR_PLANT_10..13` and attach `S8_2F_VIP_PALM_CROWN`!
    const rows = Array.from(
      world.query({read: [Name, Transform, MeshFilter, MeshRenderer]}).unwrap(),
      row => ({
        entity: row.entity,
        name: row.get(Name).value,
        pos: Array.from(row.get(Transform).pos) as [number, number, number],
        quat: Array.from(row.get(Transform).quat) as [number, number, number, number],
        scale: Array.from(row.get(Transform).scale) as [number, number, number],
        mesh: row.get(MeshFilter).assetHandle,
      }),
    );

    for (const row of rows) {
      // A. Retire legacy low-poly/origami botanical meshes & floating bark chips
      if (RETIRED_LEGACY_BOTANICAL_RE.test(row.name)) {
        hideEntity(row.entity);
        retiredLegacyBotanicalEntities++;
        continue;
      }

      // B. Strip old submesh 5 fronds from 2F `PDR/HP3/DECOR_PLANT_10..13` & spawn high-poly `palm2fCrown`
      const hp3Match = /^PDR\/HP3\/DECOR_PLANT_1([0-3])$/.exec(row.name);
      if (hp3Match) {
        const idx = Number(hp3Match[1]);
        const meshRes = assets.read(row.mesh);
        if (meshRes.ok && meshRes.value.kind === 'mesh') {
          const srcMesh = meshRes.value as MeshAsset;
          if (srcMesh.submeshes.length > 5) {
            const potOnly = extractSubmeshSubset(srcMesh, si => si !== 5);
            if (potOnly) swapMesh(row.entity, potOnly);
          }
        }
        const varKey = `palm2fCrown:${(idx % 2) as 0 | 1}`;
        const variantObj = variants.get(varKey)!;
        const rotOffset = rotateVecByQuat([0, 0.548 * row.scale[1], 0], row.quat);
        const crownPos: [number, number, number] = [
          row.pos[0] + rotOffset[0],
          row.pos[1] + rotOffset[1],
          row.pos[2] + rotOffset[2],
        ];
        variantObj.placements.push(crownPos);
        const crownEntity = world.spawn(
          {component: Name, data: {value: `PDR/STEP8_BOTANICAL/2F_VIP_${idx}`}},
          {
            component: Transform,
            data: {
              pos: crownPos,
              quat: row.quat,
              scale: row.scale,
            },
          },
          {component: Layer, data: {value: 0}},
          {component: MeshFilter, data: {assetHandle: variantObj.handle}},
          {component: MeshRenderer, data: {materials: matSlotsFor('palm2fCrown')}},
        ).unwrap();
        spawnedEntities.push(crownEntity);
        continue;
      }

      // C. Shift `E04` Corridor Plaque `+0.082 m` in Z & `R_FLOOR_PALM_1` Pot/Soil `-0.220 m` in X
      const isE04PlaqueCandidate = E04_PLAQUE_BATCH_RE.test(row.name);
      const isRPalm1PotOrSoil =
        row.name === 'PDR/P2R_VIP_R_FLOOR_PALM_1_PLANTER' ||
        row.name === 'PDR/P2R_VIP_BATCH_R_REAR_LOAM BARK AND MINERAL';
      if (!isE04PlaqueCandidate && !isRPalm1PotOrSoil) continue;

      const meshRes = assets.read(row.mesh);
      if (!meshRes.ok || meshRes.value.kind !== 'mesh') continue;
      const readable = readableMesh(meshRes.value as MeshAsset);
      const pos0 = readable.attributes.position as Float32Array | undefined;
      const idx0 = readable.indices;
      if (!pos0 || !idx0 || pos0.length < 9) continue;

      const pos = new Float32Array(pos0);
      const [ox, oy, oz] = row.pos;
      const [sx0, sy0, sz0] = row.scale;
      const invQuat: [number, number, number, number] = [-row.quat[0], -row.quat[1], -row.quat[2], row.quat[3]];
      let shiftedPlaque = 0;
      let shiftedPot = 0;

      if (isE04PlaqueCandidate) {
        const localDelta = rotateVecByQuat([0, 0, E04_PLAQUE_SHIFT_Z], invQuat);
        for (let i = 0; i < pos.length; i += 3) {
          const [rx, ry, rz] = rotateVecByQuat([pos[i] * sx0, pos[i + 1] * sy0, pos[i + 2] * sz0], row.quat);
          const wx = rx + ox, wy = ry + oy, wz = rz + oz;
          if (wx >= 17.43 && wx <= 17.615 && wy >= 1.02 && wy <= 1.92 && wz >= -43.02 && wz <= -42.73) {
            pos[i] += localDelta[0] / (sx0 || 1);
            pos[i + 1] += localDelta[1] / (sy0 || 1);
            pos[i + 2] += localDelta[2] / (sz0 || 1);
            shiftedPlaque++;
          }
        }
      }

      if (isRPalm1PotOrSoil) {
        const localDelta = rotateVecByQuat([R_PALM_1_SHIFT_X, 0, 0], invQuat);
        for (let i = 0; i < pos.length; i += 3) {
          const [rx, , rz] = rotateVecByQuat([pos[i] * sx0, pos[i + 1] * sy0, pos[i + 2] * sz0], row.quat);
          const wx = rx + ox, wz = rz + oz;
          if (wx >= 6.10 && wx <= 6.90 && wz >= -44.92 && wz <= -44.32) {
            pos[i] += localDelta[0] / (sx0 || 1);
            pos[i + 1] += localDelta[1] / (sy0 || 1);
            pos[i + 2] += localDelta[2] / (sz0 || 1);
            shiftedPot++;
          }
        }
      }

      if (shiftedPlaque > 0 || shiftedPot > 0) {
        if (shiftedPlaque > 0) {
          e04PlaqueMeshesShifted++;
          e04PlaqueVerticesShifted += shiftedPlaque;
        }
        if (shiftedPot > 0) {
          rFloorPalmPotVerticesShifted += shiftedPot;
        }
        const updatedAttrs: Record<string, Float32Array> = {};
        for (const [k, v] of Object.entries(readable.attributes)) {
          if (ArrayBuffer.isView(v) && (v as Float32Array).length > 0) {
            updatedAttrs[k] = k === 'position' ? pos : (v as Float32Array);
          }
        }
        swapMesh(row.entity, buildMeshAssetFromBuffers(readable, updatedAttrs, idx0, readable.submeshes));
      }
    }

    // 3. Spawn all 41 1F & Suite High-Poly Botanical Specimens
    for (const spec of BOTANICAL_1F_PLACEMENTS) {
      const varObj = variants.get(`${spec.archetype}:${spec.variant}`)!;
      varObj.placements.push(spec.pos);
      const q = Array.from(quat.fromEuler(quat.create(), 0, spec.yawRad, 0, 'YXZ')) as [number, number, number, number];
      const ent = world.spawn(
        {component: Name, data: {value: `PDR/STEP8_BOTANICAL/${spec.id}`}},
        {component: Transform, data: {pos: [...spec.pos], quat: q, scale: [...spec.scale]}},
        {component: Layer, data: {value: 0}},
        {component: MeshFilter, data: {assetHandle: varObj.handle}},
        {component: MeshRenderer, data: {materials: matSlotsFor(spec.archetype)}},
      ).unwrap();
      spawnedEntities.push(ent);
    }

    const variantList = [...variants.values()];
    const MAX_BREEZE_DIST_SQ = 16.5 * 16.5;
    let lastActiveVariants = variantList.length;

    const isVariantVisibleAndNear = (v: RuntimeDeformVariant, cam: ArrayLike<number>): boolean => {
      const cx = cam[0];
      const cy = cam[1];
      const cz = cam[2];
      if (!Number.isFinite(cx + cy + cz)) return true;
      for (let i = 0; i < v.placements.length; i++) {
        const [px, py, pz] = v.placements[i];
        const dx = px - cx;
        const dy = py - cy;
        const dz = pz - cz;
        if (dx * dx + dy * dy + dz * dz > MAX_BREEZE_DIST_SQ) continue;
        if (py < 3.6 && hiddenByArchitecture(cx, cy, cz, [px - 0.95, px + 0.95, pz - 0.95, pz + 0.95])) continue;
        return true;
      }
      return false;
    };

    return {
      tick(elapsed: number, cameraPos?: ArrayLike<number>) {
        if (lastError) return;
        // Smooth 30 Hz biomechanical mesh deformation update via `assets.writeRange` (zero RenderGraph rebuild!)
        if (lastElapsed >= 0 && elapsed - lastElapsed < 1 / 30) return;
        lastElapsed = elapsed;
        let peak = 0;
        let activeCount = 0;
        for (const v of variantList) {
          if (cameraPos !== undefined && v.placements.length > 0 && !isVariantVisibleAndNear(v, cameraPos)) {
            continue;
          }
          activeCount++;
          const d = deformBotanicalMeshInPlace(
            v.pos0,
            v.norm0,
            v.tan0,
            v.uv1,
            v.outPos,
            v.outNorm,
            v.outTan,
            v.profile,
            elapsed,
          );
          if (d > peak) peak = d;
          const writes: [
            {attribute: 'position' | 'normal' | 'tangent'; first: number; values: Float32Array},
            ...{attribute: 'position' | 'normal' | 'tangent'; first: number; values: Float32Array}[],
          ] = [
            {attribute: 'position', first: 0, values: v.outPos},
            {attribute: 'normal', first: 0, values: v.outNorm},
            ...(v.outTan ? [{attribute: 'tangent' as const, first: 0, values: v.outTan}] : []),
          ];
          const res = assets.writeRange(v.handle, writes);
          if (!res.ok) {
            lastError = {variant: v.key, code: res.error.code, message: res.error.message};
            return;
          }
        }
        lastActiveVariants = activeCount;
        if (activeCount > 0) {
          maxTipDisplacementM = peak;
          updates++;
        }
      },
      read(): BotanicalMotionSummary {
        return {
          e04PlaqueMeshesShifted,
          e04PlaqueVerticesShifted,
          rFloorPalmPotVerticesShifted,
          retiredLegacyBotanicalEntities,
          spawnedHighPolySpecimens: spawnedEntities.length,
          activeDeformingVariants: variantList.length,
          lastActiveVariants,
          updates,
          maxTipDisplacementM,
          lastElapsed,
          lastError,
        };
      },
      dispose,
    };
  } catch (error) {
    dispose();
    throw error;
  }
}
