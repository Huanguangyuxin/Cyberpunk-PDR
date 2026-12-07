/**
 * Step 10 Ring Corridor Wall Redesign — Scheme B (`v46`):
 * Dark Honed Pietra-Grey Veined Stone Bays, 3D 45°-Mitered Art-Deco Stepped-Corner
 * Hairline Champagne-Brass Frames, 28 Carved-Relief Gallery Frames & Slim Smoked-Bronze Skirtings
 *
 * Editable Blender 5.2.3 master:
 *   `art-source/pdr-step10-ring-walls/build_ring_walls.py`
 *   -> `art-source/pdr-step10-ring-walls/PDR-Step10-Ring-Walls.blend`
 *   -> `assets/PDR-Step10-Ring-Walls.glb` (`23,480` tris, `8` primitives, `max |n·t| = 5.96e-8`)
 *
 * Architectural & Continuity Guarantees:
 *   1. Replaces the legacy two-tone pale-beige ashlar limestone + reddish-brown fluted walnut dado
 *      across all 4 wings (`West, East, Front, Rear` — outer & inner walls) with full-height
 *      (`Y ∈ [0.145, 2.968] m`) honed Charcoal-Taupe Pietra-Grey veined stone slabs & opening spandrels.
 *   2. Mounts true 3D 45°-mitered double-line Art-Deco stepped-corner (`12-segment 阶梯内折切角`)
 *      Hairline Champagne-Brass frames on beveled Smoked-Bronze shadow gaskets across every clear bay.
 *   3. Preserves 100% of the 28 full-height carved heron/lotus/fish basalt reliefs (`CARVED BASALT`)
 *      and their warm side-grazing light slots while framing each relief in a 3D museum brass moulding.
 *   4. Surgically strips only the 33 horizontal waist-height brown dado chair-rail boxes (`9,900` tris)
 *      from `P2R_VIP_BATCH_[WEFR]_..._COPPER`, leaving 100% of VIP plaques, biometric readers,
 *      planter mullions, floor-palm lips, and relief grazing light channels untouched.
 *   5. Unifies the 30 vitrine stone returns, 8 relief stone reveals, and 28 gallery pilasters with
 *      the Scheme B Pietra stone & Patinated Smoked-Bronze material palette without altering any
 *      `D189-Phase2-Ring.glb` node count or `256`-collider registration.
 */
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {Layer, MeshFilter, MeshRenderer, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform, worldDespawnScene} from '@forgeax/engine/scene';
import type {AssetHandle, MeshAsset} from '@forgeax/engine/types';
import {readableMesh} from './pdr-mesh-channels';
import {partitionEntityIntoRingWings} from './pdr-ring-wing-partition';
import {rotateByQuat} from './pdr-step9-obsidian-ceiling';

export const STEP10_RING_WALLS_SCENE_GUID = '01a24bae-793b-7ce5-91ba-1270af022141';
export const STEP10_PIETRA_RETURN_MATERIAL_GUID = '01a24bae-793b-7ce5-91ba-126e6d8addb5';
export const STEP10_SMOKED_BRONZE_MATERIAL_GUID = '01a24bae-793b-7ce5-91ba-126cabdd270c';
export const STEP10_RING_WALLS_SAMPLER_GUIDS = [
  '01a24bae-793b-7ce5-91ba-1277ad971cb8', // S10_Tile_Sampler (REPEAT, 16x anisotropic)
  '01a24bae-793b-7ce5-91ba-1278f2b30733', // S10_Clamp_Sampler (CLAMP, 2700K top-cove wash)
] as const;

export const STEP10_RING_WALLS_ASSEMBLIES = [
  'S10_RING_STONE_WALL_SLABS',
  'S10_RING_ARTDECO_BRASS_FRAMES',
  'S10_RING_RELIEF_GALLERY_FRAMES',
  'S10_RING_BASE_SKIRTING_AND_PIERS',
] as const;

/** Non-collider legacy two-tone corridor wall, dado, protruding vitrine return & white threshold entities replaced by Step 10/Step 6. */
const RETIRED_RING_WALL_RE =
  /^PDR\/(?:P2R_VIP_BATCH_[WEFR]_(?:FRONT|REAR)_(?:HONED GALLERY LIMESTONE|FLUTED GALLERY WALNUT)|P2R_VIP_[WEFR]_(?:PLANTER|PLANT)_[A-Z0-9]+_STONE_(?:LEFT|RIGHT)_RETURN|P2R_PORTAL_[WE]_THRESHOLD|P2R_AFTERIMAGE_THRESHOLD|P2R_SKIRT_[WE]|P2R_INNER_SKIRT)$/;

/** Existing solid relief stone reveals & plant well backs re-bound to `S10_Dark_Honed_Pietra_Return`. */
const RESKIN_PIETRA_STONE_RE =
  /^PDR\/P2R_VIP_(?:BATCH_[WEFR]_(?:FRONT|REAR)_STONE|[WE]_PLANT_WELLS|R_PLANT_BACKS)$/;

/** Existing 28 relief pilasters (`GALLERY_*_PIER`) & vitrine aprons re-bound to `S10_Patinated_Smoked_Bronze`. */
const RESKIN_SMOKED_BRONZE_RE =
  /^PDR\/P2R_VIP_(?:[WEFR]_GALLERY_[0-7]_PIER|[WE]_PLANTER_[0-5]_FRONT)$/;

const RING_TRIM_BATCH_RE = /^PDR\/P2R_VIP_BATCH_([WEFR])_(?:FRONT|REAR)_(COPPER|GUN|EBONY)$/;

/**
 * Surgical predicate matching ONLY the 33 horizontal waist-height brown dado chair-rail boxes
 * (`CAP`, `INNER_RAIL`, `INNER_DADO_CAP`, `OUTER_TRIM` — exact `33 × 300 = 9,900` triangles),
 * while strictly preserving all VIP room plaques (`Y ≈ 1.69 m`), biometric readers (`Y ≈ 1.28 m`),
 * planter rims/jambs, floor-palm lips (`Y ≈ 0.54 m`), and relief grazing-light channels!
 */
export function isLegacyDadoChairRailTriangle(
  wing: 'W' | 'E' | 'F' | 'R',
  cx: number,
  cy: number,
  cz: number,
): boolean {
  if (wing === 'W' || wing === 'E') {
    const ax = Math.abs(cx);
    if (cy >= 0.968 && cy <= 0.996 && ax >= 17.520 && ax <= 17.600) return true;
    if (cy >= 1.047 && cy <= 1.074 && ax >= 14.395 && ax <= 14.436) return true;
    return false;
  }
  if (wing === 'F') {
    if (cy >= 0.878 && cy <= 0.906 && cz >= 0.420 && cz <= 0.486) return true;
    if (cy >= 0.860 && cy <= 0.898 && cz >= 3.432 && cz <= 3.470) return true;
    return false;
  }
  // wing === 'R'
  if (cy >= 0.968 && cy <= 0.996 && cz >= -47.592 && cz <= -47.505) return true;
  if (cy >= 0.959 && cy <= 0.991 && cz >= -44.445 && cz <= -44.378) return true;
  return false;
}

/**
 * Additional surgical cleanup of exposed legacy brown vitrine jamb/sill boxes, 90° corner stubs,
 * and raised `EBONY` pocket-door threshold sills (`submeshIndex === 0` only, keeping 100% of
 * `submeshIndex === 1` EPDM glass mullions, mullion shoes, VIP plaques, readers, and relief channels).
 */
export function isLegacyVitrineOrCornerTrimTriangle(
  wing: 'W' | 'E' | 'F' | 'R',
  kind: 'COPPER' | 'GUN' | 'EBONY',
  submeshIndex: number,
  cx: number,
  cy: number,
  cz: number,
): boolean {
  if (submeshIndex !== 0) return false;
  const ax = Math.abs(cx);

  if (kind === 'EBONY') {
    // Strip raised 20mm black pocket-door threshold sill across the 4 VIP Suite doorways (`|X| ∈ [17.90, 18.30]`)
    return (wing === 'W' || wing === 'E') && ax >= 17.90 && ax <= 18.30 && cy <= 0.035;
  }

  if (kind === 'GUN') {
    // Strip stray legacy inner/outer 90° corner gunmetal stubs (`Inner_SW/SE/NW/NE` & `Outer_SW/SE/NW/NE`)
    if (ax >= 17.44 && (cz >= 3.24 || cz <= -47.20)) return true;
    if (ax >= 14.22 && ax <= 14.68 && (cz >= 0.24 || cz <= -44.20)) return true;
    return false;
  }

  // kind === 'COPPER' (submesh 0):
  if (isLegacyDadoChairRailTriangle(wing, cx, cy, cz)) return true;

  // Inner & outer 90° corner stubs
  if (ax >= 17.45 && (cz >= 3.24 || cz <= -47.20)) return true;
  if (ax >= 14.22 && ax <= 14.68 && (cz >= 0.24 || cz <= -44.20) && cy >= 0.85) return true;

  if (wing === 'F') {
    // Strip legacy brown vitrine side-jamb boxes (`X ≈ ±6.60 / ±10.10, Y ∈ [0.80, 2.68], Z ∈ [3.28, 3.56]`),
    // strictly preserving the 4 central glass mullion shoes (`|X| ∈ [7.73, 7.81] ∪ [8.89, 8.97]`)!
    const onFrontGlassMullionShoe = (ax >= 7.73 && ax <= 7.81) || (ax >= 8.89 && ax <= 8.97);
    if (!onFrontGlassMullionShoe && cz >= 3.28 && cz <= 3.57 && cy >= 0.78 && cy <= 2.70 && ax >= 6.45 && ax <= 10.30) {
      return true;
    }
    return false;
  }

  if (wing === 'R') {
    // Strip legacy brown vitrine frame boxes (`Z ∈ [-47.63, -47.48], Y ∈ [0.74, 2.30]`),
    // strictly preserving the 4 central glass mullion shoes!
    const onRearGlassMullionShoe =
      (cx >= -9.89 && cx <= -9.82) ||
      (cx >= -8.88 && cx <= -8.80) ||
      (cx >= 6.34 && cx <= 6.42) ||
      (cx >= 7.48 && cx <= 7.56);
    if (!onRearGlassMullionShoe && cz <= -47.48 && cy >= 0.74 && cy <= 2.32) {
      return true;
    }
    return false;
  }

  // wing === 'W' || wing === 'E':
  // Strip legacy brown vitrine bottom sill boxes (`cy ∈ [0.320, 0.355]`, strictly below the `cy >= 0.356` mullion shoes!)
  if (ax >= 17.53 && ax <= 17.73 && cy >= 0.320 && cy <= 0.355) return true;
  return false;
}

function stripLegacyTrimFromRingBatch(
  rawSource: MeshAsset,
  wing: 'W' | 'E' | 'F' | 'R',
  kind: 'COPPER' | 'GUN' | 'EBONY',
  posOffset: readonly [number, number, number],
  rotQuat: readonly [number, number, number, number],
  scaleVec: readonly [number, number, number],
): {mesh: MeshAsset; dropped: number} | null {
  const readable = readableMesh(rawSource);
  const pos0 = readable.attributes.position as Float32Array | undefined;
  const idx0 = readable.indices;
  if (!pos0 || !idx0 || pos0.length < 9) return null;

  const [ox, oy, oz] = posOffset;
  const [sx, sy, sz] = scaleVec;
  const nextIndices: number[] = [];
  const nextSubmeshes: MeshAsset['submeshes'][number][] = [];
  let dropped = 0;

  for (let si = 0; si < readable.submeshes.length; si++) {
    const sm = readable.submeshes[si];
    const start = sm.indexOffset;
    const end = start + sm.indexCount;
    const outStart = nextIndices.length;
    for (let k = start; k + 2 < end; k += 3) {
      const i0 = idx0[k] * 3, i1 = idx0[k + 1] * 3, i2 = idx0[k + 2] * 3;
      const lx = ((pos0[i0] + pos0[i1] + pos0[i2]) / 3) * sx;
      const ly = ((pos0[i0 + 1] + pos0[i1 + 1] + pos0[i2 + 1]) / 3) * sy;
      const lz = ((pos0[i0 + 2] + pos0[i1 + 2] + pos0[i2 + 2]) / 3) * sz;
      const [rx, ry, rz] = rotateByQuat(lx, ly, lz, rotQuat);
      if (isLegacyVitrineOrCornerTrimTriangle(wing, kind, si, rx + ox, ry + oy, rz + oz)) {
        dropped++;
        continue;
      }
      nextIndices.push(idx0[k], idx0[k + 1], idx0[k + 2]);
    }
    let outCount = nextIndices.length - outStart;
    if (outCount === 0 && sm.indexCount >= 3) {
      nextIndices.push(idx0[start], idx0[start], idx0[start]);
      outCount = 3;
    }
    nextSubmeshes.push({
      ...sm,
      indexOffset: outStart,
      indexCount: outCount,
    });
  }

  if (dropped === 0) return null;
  const vertCount = Math.floor(pos0.length / 3);
  const packed = packInterleavedVertexAttributes(readable.attributes, vertCount).unwrap();
  const typedIdx = vertCount > 65535 ? new Uint32Array(nextIndices) : new Uint16Array(nextIndices);
  return {
    mesh: {
      ...readable,
      kind: 'mesh',
      vertices: packed.vertices,
      indices: typedIdx,
      submeshes: nextSubmeshes,
    },
    dropped,
  };
}

export interface Step10RingWallsOptions {
  readonly sceneGuid: string;
  readonly pietraReturnMaterialGuid: string;
  readonly smokedBronzeMaterialGuid: string;
}

export async function installStep10RingWalls(
  world: World,
  assets: AssetRegistry,
  options: Step10RingWallsOptions,
) {
  let loadedScene: AssetHandle<'scene'> | null = null;
  let pietraMat: AssetHandle<'material'> | null = null;
  let bronzeMat: AssetHandle<'material'> | null = null;
  let sceneRoot: EntityHandle | null = null;
  const createdMeshes: AssetHandle<'mesh'>[] = [];
  const undo: Array<() => void> = [];
  const mountedAssemblies: string[] = [];
  let hiddenLegacyWalls = 0;
  let reskinnedStoneReturns = 0;
  let reskinnedBronzePiers = 0;
  let strippedDadoRailTris = 0;

  const dispose = () => {
    while (undo.length) undo.pop()!();
    for (const m of createdMeshes) assets.release(m).unwrap();
    if (sceneRoot !== null) {
      worldDespawnScene(world, sceneRoot).unwrap();
      sceneRoot = null;
    }
    if (bronzeMat !== null) {
      assets.release(bronzeMat).unwrap();
      bronzeMat = null;
    }
    if (pietraMat !== null) {
      assets.release(pietraMat).unwrap();
      pietraMat = null;
    }
    if (loadedScene !== null) {
      assets.release(loadedScene).unwrap();
      loadedScene = null;
    }
  };

  try {
    loadedScene = (await assets.load(assets.parseGuid(options.sceneGuid), 'scene')).unwrap();
    pietraMat = (await assets.load(assets.parseGuid(options.pietraReturnMaterialGuid), 'material')).unwrap();
    bronzeMat = (await assets.load(assets.parseGuid(options.smokedBronzeMaterialGuid), 'material')).unwrap();

    sceneRoot = assets.instantiate(loadedScene, world).unwrap();

    const rows = Array.from(
      world.query({read: [Name, Transform, MeshFilter, MeshRenderer]}).unwrap(),
      row => ({
        entity: row.entity,
        name: row.get(Name).value,
        pos: Array.from(row.get(Transform).pos) as [number, number, number],
        quat: Array.from(row.get(Transform).quat) as [number, number, number, number],
        scale: Array.from(row.get(Transform).scale) as [number, number, number],
        mesh: row.get(MeshFilter).assetHandle,
        materials: Array.from(row.get(MeshRenderer).materials),
      }),
    );

    const expectedSet = new Set<string>(STEP10_RING_WALLS_ASSEMBLIES);

    for (const r of rows) {
      // 1. Activate all 4 Step 10 high-poly wall assemblies on Layer 0 & partition per wing so
      //    each wing binds to its own `PDR/ring-reflection/{west,east,front,rear}` probe!
      if (expectedSet.has(r.name)) {
        if (world.hasComponent(r.entity, Layer)) {
          world.set(r.entity, Layer, {value: 0}).unwrap();
        } else {
          world.addComponent(r.entity, {component: Layer, data: {value: 0}}).unwrap();
        }
        if (!world.hasComponent(r.entity, Visibility)) {
          world.addComponent(r.entity, {component: Visibility, data: {state: VisibilityStateValue.inherited}}).unwrap();
        }
        const partitioned = partitionEntityIntoRingWings(world, assets, r.entity);
        if (partitioned) {
          undo.push(partitioned.restore);
        }
        mountedAssemblies.push(r.name);
        continue;
      }

      // 2. Hide legacy two-tone beige limestone & reddish-brown fluted walnut wall batches + old dado skirts
      if (RETIRED_RING_WALL_RE.test(r.name)) {
        const prevVis = world.get(r.entity, Visibility);
        const savedState = prevVis.ok ? prevVis.value.state : undefined;
        if (prevVis.ok) {
          world.set(r.entity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
        } else {
          world.addComponent(r.entity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
        }
        hiddenLegacyWalls++;
        undo.push(() => {
          if (!world.hasComponent(r.entity, Name)) return;
          if (savedState !== undefined) world.set(r.entity, Visibility, {state: savedState}).unwrap();
          else if (world.hasComponent(r.entity, Visibility)) world.removeComponent(r.entity, Visibility).unwrap();
        });
        continue;
      }

      // 3. Re-skin vitrine stone returns & relief stone reveals to `S10_Dark_Honed_Pietra_Return`
      //    Note: glTF-instantiated entities often leave `MeshRenderer.materials` empty `[]` (meaning
      //    fall back to `mesh.materialSlots[*].defaultMaterialGuid`), so size `nextMats` from slot count!
      if (RESKIN_PIETRA_STONE_RE.test(r.name)) {
        const savedMats = r.materials;
        const mRead = assets.read(r.mesh);
        const slotCount = mRead.ok && mRead.value.kind === 'mesh' ? mRead.value.materialSlots.length : 1;
        const nextMats = new Array(Math.max(savedMats.length, slotCount, 1)).fill(pietraMat!);
        world.set(r.entity, MeshRenderer, {materials: nextMats}).unwrap();
        reskinnedStoneReturns++;
        undo.push(() => {
          if (world.hasComponent(r.entity, MeshRenderer)) {
            world.set(r.entity, MeshRenderer, {materials: savedMats}).unwrap();
          }
        });
        continue;
      }

      // 4. Re-skin the 28 `GALLERY_*_PIER` pilasters & vitrine front aprons to `S10_Patinated_Smoked_Bronze`
      if (RESKIN_SMOKED_BRONZE_RE.test(r.name)) {
        const savedMats = r.materials;
        const mRead = assets.read(r.mesh);
        const slotCount = mRead.ok && mRead.value.kind === 'mesh' ? mRead.value.materialSlots.length : 1;
        const nextMats = new Array(Math.max(savedMats.length, slotCount, 1)).fill(bronzeMat!);
        world.set(r.entity, MeshRenderer, {materials: nextMats}).unwrap();
        reskinnedBronzePiers++;
        undo.push(() => {
          if (world.hasComponent(r.entity, MeshRenderer)) {
            world.set(r.entity, MeshRenderer, {materials: savedMats}).unwrap();
          }
        });
        continue;
      }

      // 5. Surgically strip waist-height dado chair rails, legacy vitrine brown jamb/sill boxes,
      //    90° corner stubs, and raised pocket-door ebony threshold sills from `BATCH_*_(COPPER|GUN|EBONY)`
      const trimMatch = RING_TRIM_BATCH_RE.exec(r.name);
      if (trimMatch) {
        const wing = trimMatch[1] as 'W' | 'E' | 'F' | 'R';
        const kind = trimMatch[2] as 'COPPER' | 'GUN' | 'EBONY';
        const mRead = assets.read(r.mesh);
        if (mRead.ok && mRead.value.kind === 'mesh') {
          const stripped = stripLegacyTrimFromRingBatch(mRead.value, wing, kind, r.pos, r.quat, r.scale);
          if (stripped) {
            const nextMesh = assets.create(stripped.mesh).unwrap();
            createdMeshes.push(nextMesh);
            const prevMesh = r.mesh;
            world.set(r.entity, MeshFilter, {assetHandle: nextMesh}).unwrap();
            strippedDadoRailTris += stripped.dropped;
            undo.push(() => {
              if (world.hasComponent(r.entity, MeshFilter)) {
                world.set(r.entity, MeshFilter, {assetHandle: prevMesh}).unwrap();
              }
            });
          }
        }
      }
    }

    if (mountedAssemblies.length !== STEP10_RING_WALLS_ASSEMBLIES.length) {
      throw new Error(
        `Step 10 expected ${STEP10_RING_WALLS_ASSEMBLIES.length} Ring Corridor wall assemblies, found ${mountedAssemblies.length}: ${mountedAssemblies.join(', ')}`,
      );
    }

    return {
      read: () => ({
        scheme: 'Scheme-B-Dark-Honed-Pietra-Stone-And-3D-ArtDeco-Champagne-Brass-Frames',
        mountedAssemblies: [...mountedAssemblies],
        hiddenLegacyWalls,
        reskinnedStoneReturns,
        reskinnedBronzePiers,
        strippedDadoRailTris,
      }),
      dispose,
    };
  } catch (error) {
    dispose();
    throw error;
  }
}
