import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {Materials} from '@forgeax/engine/render';
import type {World} from '@forgeax/engine/ecs';
import {MeshFilter, MeshRenderer} from '@forgeax/engine/render';
import {Name} from '@forgeax/engine/scene';
import type {AssetHandle} from '@forgeax/engine/types';

/**
 * D189 moving moire & line-ripple mitigation (Item 5) — preserves TAA and real
 * macro detail while addressing all 4 root-cause axes:
 *
 *   1. Sampling: 11 active GLB samplers across 8 GLBs (262 textures, including
 *      `Club_Upper_WB015_bcf6514f.glb` and `D189-VIP-Portals.glb`) were omitted
 *      from `config.finishSamplers` and remained at `maxAnisotropy: 1`.
 *   2. UV / high-frequency periodic normal & roughness aliasing: strongly
 *      directional striped/brushed/fluted/cassette architectural surfaces
 *      gallery walnut`, `D181_W2_SatinGraphiteTile`, `D180_T1_DarkBrushedSteel`,
 *      etc.) have 3x-31x higher vertical/horizontal micro-gradient energy that
 *      creates sub-pixel GGX specular beating under TAA sub-pixel jitter.
 *   3. Thin grazing metal geometry: railing chrome & narrow metallic portal
 *      mullions (`WB015_M_CHROME`, `M03 satin folded nickel`) shimmer when their
 *      roughness is too narrow for grazing sub-pixel resolution.
 *   4. Transparent layers: handled in `pdr-glass-guards.ts` (calmer laminated
 *      guardrail roughness 0.085 -> 0.13) without weakening hero cocktail glass.
 */

export const EXTRA_FINISH_SAMPLERS = [
  // Club_Upper_WB015_bcf6514f.glb (213 textures)
  '01a18cc0-f159-7553-a50c-52c159caf512',
  '01a18cc0-f159-7553-a50c-52c220f2a531',
  '01a1be65-c947-7e80-98cb-4b38d48db76d',
  // PDR-Step6-Architectural-Props.glb (brushed metal & vertical reeded glass normal maps)
  '01a23b7c-5d89-7a59-bb06-69932aa0eac4',
  // WB018_lizzie_badb10cd.glb (20 textures)
  '01a19ac5-5ad3-745b-a280-3f3fd8fa7d72',
  '01a1be65-d15a-708c-94c4-47a83856648d',
  // D189-Afterimage-Booths.glb (15 textures)
  '01a1f2ee-20e8-77a4-9858-950baae797f1',
  // D189-Stage-Side-Booth.glb (high-poly Voronoi hide & brushed metal textures)
  '01a24e92-3f0e-78ef-9e50-fbd1ff360545',
  // D189-Inner-Door.glb (18 textures)
  '01a21108-aa95-7b0b-97eb-9f1af162d7de',
  // PDR_Fixtures_D051.glb (9 textures)
  '01a1be65-d978-7088-95d4-9fd535de013f',
  // PDR_Carpets_D113.glb (5 textures)
  '01a1bf45-9bff-7c0d-8252-411c3b524c9e',
  // D189-Phase2-Ring.glb foyer optical display sampler
  '3dcce482-4212-5a60-afd5-ec70d5d21ba4',
] as const;

export interface SpecularAaTarget {
  readonly label: string;
  readonly guid: string;
  /** Maximum normalScale magnitude along X/Y (preserves macro seams while taming sub-pixel normal aliasing). */
  readonly maxNormalScale?: number;
  /** Minimum physical roughness floor for non-ORM metallic/glossy surfaces (keeps GGX lobe Nyquist-safe). */
  readonly minRoughness?: number;
}

/**
 * Exact imported material GUIDs for the periodic high-frequency striped,
 * brushed, fluted and thin-chrome architectural finishes. Never touches
 * emissive signage, logos, decals, or hero cocktail glass.
 */
export const MOIRE_GUID_TARGETS: readonly SpecularAaTarget[] = [
  {label: 'M13 brushed charcoal technical panels', guid: '01a1f324-57a0-7a86-935e-cb5f02e13824', maxNormalScale: 0.46},
  {label: 'M03 satin folded nickel', guid: '01a1f2e9-c89e-79d5-aab1-94e880850638', maxNormalScale: 0.42},
  {label: 'VIP fluted gallery walnut', guid: '6c7a2d7a-230e-580d-9ceb-f6974b88cf97', maxNormalScale: 0.50},
  {label: 'D180_T1_DarkBrushedSteel', guid: '01a1e0f1-0b81-7437-aab4-5bbd1e0e0302', maxNormalScale: 0.36},
  {label: 'D180_W1_GraphiteAcousticRib', guid: '01a1e0f1-0b81-7437-aab4-5bbe507e970f', maxNormalScale: 0.34},
  {label: 'D180_W1b_BlackAnodizedPerf', guid: '01a1e0f1-0b81-7437-aab4-5bbce3827afb', maxNormalScale: 0.40},
  {label: 'D180_F1_BasaltAntiSlipTile', guid: '01a1e0f1-0b81-7437-aab4-5bc130d43605', maxNormalScale: 0.50},
  {label: 'D181_W2_SatinGraphiteTile', guid: '01a1e111-cbad-7225-8995-f9a5cb21b7a7', maxNormalScale: 0.32},
  {label: 'SF_Champagne_Bronze', guid: '01a21b34-64fc-778c-a42d-5feed700887b', minRoughness: 0.33},
  {label: 'SF_Mesh_Glass', guid: '01a21b34-64fc-778c-a42d-5ff2c73bc270', minRoughness: 0.29},
  {label: 'WB015_M_CHROME', guid: '01a18cc0-f159-7553-a50c-525e2463b8e6', minRoughness: 0.28},
  {label: 'M_CHROME (WB015)', guid: '01a18cc0-f159-7553-a50c-521faf9c38d5', minRoughness: 0.28},
  {label: 'M_CHROME (WB018)', guid: '01a19ac5-5ad3-745b-a280-3f2f6532bf2e', minRoughness: 0.28},
];

// Runtime-cloned materials produced earlier by `installFinishes` on these mesh slots
// no longer share the donor GUID handle; stabilize their normalScale as well.
const CLONED_SLOT_MAX_NORMAL: Readonly<Record<string, number>> = {
  WB015_M_FLOOR_TILE: 0.50,
  WB015_M_DANCE_TILE: 0.50,
  WB015_M_STEEL_NAVY: 0.38,
  WB015_M_STEEL_BLACK: 0.38,
  WB015_M_PLINTH_PINK: 0.38,
  WB015_M_FRAME_PINK: 0.38,
  M_STEEL_NAVY: 0.38,
  M_STEEL_BLACK: 0.38,
};

function clampNormalScale(
  current: unknown,
  maxScale: number,
): [number, number] | undefined {
  if (Array.isArray(current) && current.length >= 2) {
    const x = Number(current[0]);
    const y = Number(current[1]);
    if (!Number.isFinite(x) || !Number.isFinite(y)) return undefined;
    const nx = Math.sign(x || 1) * Math.min(Math.abs(x), maxScale);
    const ny = Math.sign(y || 1) * Math.min(Math.abs(y), maxScale);
    if (nx === x && ny === y) return undefined;
    return [nx, ny];
  }
  if (typeof current === 'number' && Number.isFinite(current)) {
    const n = Math.sign(current || 1) * Math.min(Math.abs(current), maxScale);
    if (n === current) return undefined;
    return [n, n];
  }
  return [maxScale, maxScale];
}

export async function installMoireMitigation(world: World, assets: AssetRegistry) {
  const restoredSamplers: {
    handle: AssetHandle<'sampler'>;
    previous: {
      minFilter: 'nearest' | 'linear';
      magFilter: 'nearest' | 'linear';
      mipmapFilter: 'nearest' | 'linear';
      maxAnisotropy: number;
    };
  }[] = [];
  const restoredMaterials: {
    handle: AssetHandle<'material'>;
    previous: NonNullable<ReturnType<typeof Materials.standard>['values']>;
    ownedLoad: boolean;
  }[] = [];
  const touchedHandles = new Set<number>();
  const stabilizedLabels: string[] = [];

  const dispose = () => {
    while (restoredMaterials.length) {
      const item = restoredMaterials.pop()!;
      assets.update(item.handle, {values: item.previous}).unwrap();
      if (item.ownedLoad) assets.release(item.handle).unwrap();
    }
    while (restoredSamplers.length) {
      const item = restoredSamplers.pop()!;
      assets.update(item.handle, item.previous).unwrap();
      assets.release(item.handle).unwrap();
    }
  };

  const applyRuleToHandle = (
    handle: AssetHandle<'material'>,
    label: string,
    maxNormalScale: number | undefined,
    minRoughness: number | undefined,
    ownedLoad: boolean,
  ): boolean => {
    if (touchedHandles.has(handle)) {
      if (ownedLoad) assets.release(handle).unwrap();
      return false;
    }
    const res = assets.read(handle);
    if (!res.ok || res.value.kind !== 'material') {
      if (ownedLoad) assets.release(handle).unwrap();
      return false;
    }
    const previous = {...(res.value.values ?? {})};
    const patch: {normalScale?: [number,number]; roughness?: number} = {};
    if (maxNormalScale !== undefined && previous.normalTexture) {
      const nextNormal = clampNormalScale(previous.normalScale, maxNormalScale);
      if (nextNormal) patch.normalScale = nextNormal;
    }
    if (minRoughness !== undefined && !previous.metallicRoughnessTexture) {
      const curRough = typeof previous.roughness === 'number' && Number.isFinite(previous.roughness)
        ? previous.roughness
        : 1;
      if (curRough < minRoughness) patch.roughness = minRoughness;
    }
    if (!Object.keys(patch).length) {
      if (ownedLoad) assets.release(handle).unwrap();
      return false;
    }
    assets.update(handle, {values: {...previous, ...patch}}).unwrap();
    touchedHandles.add(handle);
    restoredMaterials.push({handle, previous, ownedLoad});
    stabilizedLabels.push(label);
    return true;
  };

  try {
    // Axis 1: Upgrade all 11 omitted GLB samplers to trilinear + 16x anisotropy.
    for (const guid of EXTRA_FINISH_SAMPLERS) {
      const loaded = await assets.load(assets.parseGuid(guid), 'sampler');
      if (!loaded.ok) continue;
      const handle = loaded.value;
      const original = assets.read(handle).unwrap();
      const previous = {
        minFilter: (original.minFilter ?? 'nearest') as 'nearest' | 'linear',
        magFilter: (original.magFilter ?? 'nearest') as 'nearest' | 'linear',
        mipmapFilter: (original.mipmapFilter ?? 'nearest') as 'nearest' | 'linear',
        maxAnisotropy: original.maxAnisotropy ?? 1,
      };
      assets.update(handle, {
        minFilter: 'linear',
        magFilter: 'linear',
        mipmapFilter: 'linear',
        maxAnisotropy: 16,
      }).unwrap();
      restoredSamplers.push({handle, previous});
    }

    // Axis 2 & 3A: Direct GUID stabilization (covers wallRenewal, VIP portals,
    // Phase-2 fluted walnut, and WB015/WB018 railing chrome in place).
    for (const target of MOIRE_GUID_TARGETS) {
      const loaded = await assets.load(assets.parseGuid(target.guid), 'material');
      if (!loaded.ok) continue;
      applyRuleToHandle(loaded.value, target.label, target.maxNormalScale, target.minRoughness, true);
    }

    // Axis 2 & 3B: Runtime-cloned architectural finishes (created via `assets.copy`
    // in `installFinishes`, such as `ARCH_UPPER_DECK` dryTile and brushed steel).
    for (const row of world.query({read: [Name, MeshFilter, MeshRenderer]}).unwrap()) {
      const entityName = row.get(Name).value;
      const meshRes = assets.read(row.get(MeshFilter).assetHandle);
      if (!meshRes.ok || meshRes.value.kind !== 'mesh') continue;
      const bound = Array.from(row.get(MeshRenderer).materials);
      for (const [i, slot] of meshRes.value.materialSlots.entries()) {
        const maxNormal = CLONED_SLOT_MAX_NORMAL[slot.slotName];
        if (maxNormal === undefined) continue;
        const handle = bound[i];
        if (!handle || typeof handle !== 'number') continue;
        applyRuleToHandle(handle as AssetHandle<'material'>, `${entityName}:${slot.slotName}`, maxNormal, undefined, false);
      }
    }
  } catch (error) {
    dispose();
    throw error;
  }

  return {
    read: () => ({
      samplersUpgraded: restoredSamplers.length,
      expectedExtraSamplers: EXTRA_FINISH_SAMPLERS.length,
      stabilizedCount: stabilizedLabels.length,
      stabilizedMaterials: stabilizedLabels,
      taaPreserved: true,
    }),
    dispose,
  };
}
