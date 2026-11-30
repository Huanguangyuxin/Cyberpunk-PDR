import {UPPER_DECK_RISE} from './pdr-upper-level';
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {Materials, MeshFilter, MeshRenderer, Visibility, VisibilityStateValue} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import type {AssetHandle} from '@forgeax/engine/types';

/**
 * D189 folded blackened-metal portal frames (Item 2: replaces simplistic flat
 * grey-gold coplanar boxes with crisp folded architectural dark steel casings).
 *
 * Operates after `phase2.mountPortalJambs()` and `phase2.mountUpperJambs()`
 * without modifying `pdr-phase2-ring.ts` or any portal threshold collider.
 * All stepped returns are non-coplanar (>= 4 mm separation) with 45-deg beveled
 * folds and a recessed hooded warm channel below Bloom clip threshold so edges
 * remain crisp without stair-step aliasing.
 */

type Vec2 = [number, number];
type Vec3 = [number, number, number];
type Finish = 'blackenedSteel' | 'gunmetalLiner' | 'smokedBronze' | 'warmChannel';

interface Batch {
  position: number[];
  normal: number[];
  uv: number[];
  tangent: number[];
  indices: number[];
}

const FINISHES: readonly Finish[] = ['blackenedSteel', 'gunmetalLiner', 'smokedBronze', 'warmChannel'];
const LEGACY_PORTAL_PATTERN = /^PDR\/P2R_(?:PORTAL|UPPER)_[WE]_/;

const emptyBatch = (): Batch => ({position: [], normal: [], uv: [], tangent: [], indices: []});
const sub = (a: Vec3, b: Vec3): Vec3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a: Vec3, b: Vec3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: Vec3, b: Vec3): Vec3 => [
  a[1] * b[2] - a[2] * b[1],
  a[2] * b[0] - a[0] * b[2],
  a[0] * b[1] - a[1] * b[0],
];
const unit = (v: Vec3): Vec3 => {
  const n = Math.hypot(v[0], v[1], v[2]) || 1;
  return [v[0] / n, v[1] / n, v[2] / n];
};

/** Convex prism extrusion with split faces for crisp sheet-metal fold highlights. */
function extrude(batch: Batch, outline: Vec2[], map: (a: number, b: number, t: number) => Vec3) {
  const rings = [0, 1].map(t => outline.map(p => map(p[0], p[1], t)));
  const center: Vec3 = [0, 0, 0];
  for (const p of rings.flat()) {
    center[0] += p[0] / (outline.length * 2);
    center[1] += p[1] / (outline.length * 2);
    center[2] += p[2] / (outline.length * 2);
  }
  const emitFace = (pts: Vec3[]) => {
    let normal = cross(sub(pts[1], pts[0]), sub(pts[2], pts[0]));
    let ordered = pts;
    if (dot(normal, sub(pts[0], center)) < 0) {
      ordered = pts.slice().reverse();
      normal = cross(sub(ordered[1], ordered[0]), sub(ordered[2], ordered[0]));
    }
    normal = unit(normal);
    const tangent = unit(sub(ordered[1], ordered[0]));
    const bitangent = cross(normal, tangent);
    const first = batch.position.length / 3;
    for (const p of ordered) {
      batch.position.push(p[0], p[1], p[2]);
      batch.normal.push(normal[0], normal[1], normal[2]);
      batch.tangent.push(tangent[0], tangent[1], tangent[2], 1);
      batch.uv.push(dot(p, tangent), dot(p, bitangent));
    }
    for (let i = 1; i < ordered.length - 1; i++) {
      batch.indices.push(first, first + i, first + i + 1);
    }
  };
  for (const ring of rings) emitFace(ring);
  for (let i = 0; i < outline.length; i++) {
    const next = (i + 1) % outline.length;
    emitFace([rings[0][i], rings[0][next], rings[1][next], rings[1][i]]);
  }
}

/** Chamfered rectangle profile in 2D for real folded sheet-metal edges (no razor 90-deg aliasing). */
function chamferRect(a0: number, a1: number, b0: number, b1: number, c: number): Vec2[] {
  const ch = Math.min(c, Math.abs(a1 - a0) * 0.35, Math.abs(b1 - b0) * 0.35);
  return [
    [a0 + ch, b0],
    [a1 - ch, b0],
    [a1, b0 + ch],
    [a1, b1 - ch],
    [a1 - ch, b1],
    [a0 + ch, b1],
    [a0, b1 - ch],
    [a0, b0 + ch],
  ];
}

interface PortalSpec {
  readonly zMin: number;
  readonly zMax: number;
  readonly yFloor: number;
  readonly yHead: number;
  readonly wallInAbsX: number;
  readonly wallOutAbsX: number;
  readonly upperFasciaTop: number;
}

export const PORTAL_SPECS: readonly PortalSpec[] = [
  // 1F Main hall <-> Ring corridor portals (clear opening >= 2.74 m x 2.75 m)
  {zMin: -16.60, zMax: -13.80, yFloor: 0.012, yHead: 2.80, wallInAbsX: 13.78, wallOutAbsX: 14.38, upperFasciaTop: 3.16},
  // 2F Upper connector <-> Gallery portals (clear opening >= 2.34 m x 2.70 m)
  {zMin: -22.40, zMax: -20.00, yFloor: 3.65 + UPPER_DECK_RISE, yHead: 6.40, wallInAbsX: 13.78, wallOutAbsX: 14.38, upperFasciaTop: 6.62},
];

export function buildPortalFrameGeometry(): Record<Finish, Batch> {
  const b: Record<Finish, Batch> = {
    blackenedSteel: emptyBatch(),
    gunmetalLiner: emptyBatch(),
    smokedBronze: emptyBatch(),
    warmChannel: emptyBatch(),
  };

  for (const side of [-1, 1] as const) {
    for (const spec of PORTAL_SPECS) {
      const {zMin, zMax, yFloor, yHead, wallInAbsX, wallOutAbsX, upperFasciaTop} = spec;
      const xIn = wallInAbsX;
      const xOut = wallOutAbsX;
      const xMid = (xIn + xOut) * 0.5;
      const casingOuterW = 0.23; // outer folded blackened-steel architrave width
      const revealW = 0.032;     // clear inner folded reveal return

      // Helper to extrude a profile along Y from y0 to y1 in (absX, z) plane.
      const vert = (finish: Finish, polyXZ: Vec2[], y0: number, y1: number) =>
        extrude(b[finish], polyXZ, (ax, z, t) => [side * ax, y0 + t * (y1 - y0), z]);

      // Helper to extrude a profile along Z from z0 to z1 in (absX, y) plane.
      const spanZ = (finish: Finish, polyXY: Vec2[], z0: number, z1: number) =>
        extrude(b[finish], polyXY, (ax, y, t) => [side * ax, y, z0 + t * (z1 - z0)]);

      // 1. Both side jambs (north zMin and south zMax)
      for (const [zEdge, dir] of [[zMin, -1], [zMax, 1]] as const) {
        const zOuterA = Math.min(zEdge + dir * 0.008, zEdge + dir * casingOuterW);
        const zOuterB = Math.max(zEdge + dir * 0.008, zEdge + dir * casingOuterW);
        const zInnerA = Math.min(zEdge - dir * revealW, zEdge + dir * 0.006);
        const zInnerB = Math.max(zEdge - dir * revealW, zEdge + dir * 0.006);

        // Close the full half-metre overcut behind the narrow folded face.
        const zBackingEnd = zEdge + dir * 0.505;
        vert('blackenedSteel', chamferRect(xIn + 0.024, xOut - 0.024, Math.min(zEdge,zBackingEnd), Math.max(zEdge,zBackingEnd), 0.004), yFloor, upperFasciaTop);
        // (a) Hall-side folded blackened-steel architrave casing (protrudes 38 mm into hall with 8 mm bevel fold)
        vert('blackenedSteel', chamferRect(xIn - 0.038, xIn + 0.012, zOuterA, zOuterB, 0.009), yFloor, yHead + 0.21);
        // (b) Corridor-side folded blackened-steel architrave casing (protrudes 34 mm into ring corridor)
        vert('blackenedSteel', chamferRect(xOut - 0.012, xOut + 0.034, zOuterA, zOuterB, 0.009), yFloor, yHead + 0.21);

        // (c) Stepped dark-gunmetal deep jamb liner wrapping full wall thickness (non-coplanar +6 mm inner step)
        vert('gunmetalLiner', chamferRect(xIn - 0.016, xOut + 0.016, zInnerA, zInnerB, 0.006), yFloor, yHead + 0.015);

        // (d) Central folded architectural shadow-rib + hooded light baffle along mid-wall depth
        const zRibA = Math.min(zEdge - dir * (revealW + 0.012), zEdge - dir * (revealW - 0.002));
        const zRibB = Math.max(zEdge - dir * (revealW + 0.012), zEdge - dir * (revealW - 0.002));
        // Twin baffle cheeks framing the recessed warm light groove (hides raw LED from oblique angles)
        vert('blackenedSteel', chamferRect(xMid - 0.056, xMid - 0.012, zRibA, zRibB, 0.003), yFloor + 0.16, yHead - 0.03);
        vert('blackenedSteel', chamferRect(xMid + 0.012, xMid + 0.056, zRibA, zRibB, 0.003), yFloor + 0.16, yHead - 0.03);

        // (e) Recessed warm amber reveal channel tucked cleanly inside the baffle pocket (width 16 mm)
        const zLedA = Math.min(zEdge - dir * (revealW + 0.004), zEdge - dir * (revealW - 0.003));
        const zLedB = Math.max(zEdge - dir * (revealW + 0.004), zEdge - dir * (revealW - 0.003));
        vert('warmChannel', chamferRect(xMid - 0.008, xMid + 0.008, zLedA, zLedB, 0.002), yFloor + 0.17, yHead - 0.04);

        // (f) Subtle smoked-bronze folded micro-fillet inset (14 mm bead along hall & corridor inner step)
        const zFilA = Math.min(zEdge + dir * 0.004, zEdge + dir * 0.020);
        const zFilB = Math.max(zEdge + dir * 0.004, zEdge + dir * 0.020);
        vert('smokedBronze', chamferRect(xIn - 0.046, xIn - 0.034, zFilA, zFilB, 0.003), yFloor + 0.17, yHead + 0.025);
        vert('smokedBronze', chamferRect(xOut + 0.030, xOut + 0.042, zFilA, zFilB, 0.003), yFloor + 0.17, yHead + 0.025);

        // (g) Folded blackened-steel plinth base shoe anchoring jamb to floor threshold
        const zShoeA = Math.min(zEdge - dir * (revealW + 0.004), zEdge + dir * (casingOuterW + 0.014));
        const zShoeB = Math.max(zEdge - dir * (revealW + 0.004), zEdge + dir * (casingOuterW + 0.014));
        vert('blackenedSteel', chamferRect(xIn - 0.050, xOut + 0.046, zShoeA, zShoeB, 0.006), yFloor, yFloor + 0.165);
      }

      // 2. Folded blackened-steel header lintel + stepped dark soffit + recessed head baffle
      const zSpanMin = zMin - casingOuterW;
      const zSpanMax = zMax + casingOuterW;
      const zClearMin = zMin + revealW;
      const zClearMax = zMax - revealW;

      // (a) Hall-side & corridor-side folded blackened-steel head architrave beams
      spanZ('blackenedSteel', chamferRect(xIn - 0.044, xIn + 0.014, yHead + 0.004, yHead + 0.22, 0.009), zSpanMin, zSpanMax);
      spanZ('blackenedSteel', chamferRect(xOut - 0.014, xOut + 0.040, yHead + 0.004, yHead + 0.22, 0.009), zSpanMin, zSpanMax);

      // (b) Upper blackened-steel spandrel fascia closing clean to ceiling/deck
      if (upperFasciaTop > yHead + 0.225) {
        spanZ('blackenedSteel', chamferRect(xIn - 0.024, xOut + 0.020, yHead + 0.215, upperFasciaTop, 0.005), zSpanMin + 0.01, zSpanMax - 0.01);
      }

      // (c) Stepped dark-gunmetal header soffit spanning the wall depth
      spanZ('gunmetalLiner', chamferRect(xIn - 0.018, xOut + 0.018, yHead - 0.028, yHead + 0.014, 0.005), zClearMin - 0.036, zClearMax + 0.036);

      // (d) Twin overhead baffle flanges + recessed warm header diffuser
      spanZ('blackenedSteel', chamferRect(xMid - 0.056, xMid - 0.012, yHead - 0.040, yHead - 0.024, 0.003), zClearMin, zClearMax);
      spanZ('blackenedSteel', chamferRect(xMid + 0.012, xMid + 0.056, yHead - 0.040, yHead - 0.024, 0.003), zClearMin, zClearMax);
      spanZ('warmChannel', chamferRect(xMid - 0.008, xMid + 0.008, yHead - 0.034, yHead - 0.025, 0.002), zClearMin + 0.02, zClearMax - 0.02);

      // (e) Subtle smoked-bronze horizontal micro-fillet bead along header bottom lip
      spanZ('smokedBronze', chamferRect(xIn - 0.050, xIn - 0.038, yHead + 0.008, yHead + 0.024, 0.003), zMin - 0.018, zMax + 0.018);
      spanZ('smokedBronze', chamferRect(xOut + 0.034, xOut + 0.046, yHead + 0.008, yHead + 0.024, 0.003), zMin - 0.018, zMax + 0.018);
    }
  }

  return b;
}

export function installPortalMetalFrames(world: World, assets: AssetRegistry) {
  const hiddenLegacy: {entity: EntityHandle; previous: number | undefined}[] = [];
  const ownedAssets: AssetHandle<'mesh' | 'material'>[] = [];
  const spawned: EntityHandle[] = [];

  const dispose = () => {
    while (spawned.length) {
      const entity = spawned.pop()!;
      if (world.hasComponent(entity, Name)) world.despawn(entity).unwrap();
    }
    while (ownedAssets.length) assets.release(ownedAssets.pop()!).unwrap();
    while (hiddenLegacy.length) {
      const item = hiddenLegacy.pop()!;
      if (!world.hasComponent(item.entity, Name)) continue;
      if (item.previous !== undefined) {
        world.set(item.entity, Visibility, {state: item.previous}).unwrap();
      } else if (world.hasComponent(item.entity, Visibility)) {
        world.removeComponent(item.entity, Visibility).unwrap();
      }
    }
  };

  let triangles = 0;
  try {
    // 1. Hide legacy crude grey-gold boxes without altering pdr-phase2-ring.ts or thresholds.
    const legacy = Array.from(world.query({read: [Name, MeshFilter]}).unwrap(), row => ({
      entity: row.entity, name: row.get(Name).value,
    })).filter(part => LEGACY_PORTAL_PATTERN.test(part.name));
    for (const {entity} of legacy) {
      const prev = world.get(entity, Visibility);
      hiddenLegacy.push({entity: entity, previous: prev.ok ? prev.value.state : undefined});
      if (prev.ok) world.set(entity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
      else world.addComponent(entity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
    }

    // 2. Mount genuine folded blackened-steel casings with beveled profiles.
    const geometry = buildPortalFrameGeometry();
    const palette: Record<Finish, Parameters<typeof Materials.standard>[0]> = {
      blackenedSteel: {
        baseColor: [0.051, 0.056, 0.064, 1],
        metallic: 0.73,
        roughness: 0.36,
        specular: 0.65,
      },
      gunmetalLiner: {
        baseColor: [0.086, 0.094, 0.102, 1],
        metallic: 0.77,
        roughness: 0.32,
        specular: 0.72,
      },
      smokedBronze: {
        baseColor: [0.245, 0.161, 0.086, 1],
        metallic: 0.82,
        roughness: 0.34,
        specular: 0.70,
      },
      warmChannel: {
        baseColor: [0.36, 0.21, 0.09, 1],
        metallic: 0.0,
        roughness: 0.48,
        emissive: [1.0, 0.62, 0.28],
        emissiveIntensity: 1.05,
      },
    };

    for (const finish of FINISHES) {
      const src = geometry[finish];
      const vertexCount = src.position.length / 3;
      const aabb = new Float32Array([Infinity, Infinity, Infinity, -Infinity, -Infinity, -Infinity]);
      for (let i = 0; i < src.position.length; i++) {
        const axis = i % 3;
        const v = src.position[i];
        if (v < aabb[axis]) aabb[axis] = v;
        if (v > aabb[axis + 3]) aabb[axis + 3] = v;
      }
      const attributes = {
        position: Float32Array.from(src.position),
        normal: Float32Array.from(src.normal),
        tangent: Float32Array.from(src.tangent),
        uv: Float32Array.from(src.uv),
        uv1: new Float32Array(vertexCount * 2),
      };
      const {vertices} = packInterleavedVertexAttributes(attributes, vertexCount).unwrap();
      const material = assets.create(Materials.standard(palette[finish])).unwrap();
      ownedAssets.push(material);
      const mesh = assets.create({
        kind: 'mesh',
        attributes,
        vertices,
        indices: Uint32Array.from(src.indices),
        aabb,
        submeshes: [{
          indexOffset: 0,
          indexCount: src.indices.length,
          vertexCount,
          topology: 'triangle-list',
          materialSlot: 0,
        }],
        materialSlots: [{slotName: `PortalFrame_${finish}`, defaultMaterial: material}],
      }).unwrap();
      ownedAssets.push(mesh);

      spawned.push(world.spawn(
        {component: Name, data: {value: `PDR/PortalMetalFrame/${finish}`}},
        {component: Transform, data: {}},
        {component: MeshFilter, data: {assetHandle: mesh}},
        {component: MeshRenderer, data: {materials: [material]}},
      ).unwrap());
      triangles += src.indices.length / 3;
    }
  } catch (error) {
    dispose();
    throw error;
  }

  return {
    read: () => ({
      hiddenLegacyParts: hiddenLegacy.length,
      mountedGroups: spawned.length,
      triangles,
      portalsCovered: PORTAL_SPECS.length * 2,
    }),
    dispose,
  };
}
