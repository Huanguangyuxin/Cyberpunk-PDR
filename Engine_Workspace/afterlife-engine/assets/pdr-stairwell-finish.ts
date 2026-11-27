import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {
  Materials,
  MeshFilter,
  MeshRenderer,
  SpotLight,
  Visibility,
  VisibilityStateValue,
} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import type {AssetHandle} from '@forgeax/engine/types';

/**
 * D189 enclosed stairwell architectural finish & wall-hugging warm lighting
 * (Item 3: readable treads, wall-hugging warm grazing coves, architectural
 * wall trim, and louvered ceiling baffles replacing the abrupt
 * bare white ceiling strip).
 *
 * Strictly preserves all frozen stair tread, landing, wall and pocket colliders
 * (`P2R_STAIR_*`, `P2R_POCKET_*`, `P2R_CONNECTOR_*`) and keeps all local warm
 * spotlights mathematically bounded inside the enclosed stair pockets.
 */

type Vec2 = [number, number];
type Vec3 = [number, number, number];
type Finish = 'blackenedSteel' | 'brushedBronze' | 'warmWallGlow' | 'nosingAmber' | 'baffleOpal';

interface Batch {
  position: number[];
  normal: number[];
  uv: number[];
  tangent: number[];
  indices: number[];
}

export const STAIR_CONTRACT = {
  innerWallAbsX: 17.85,
  outerWallAbsX: 20.95,
  pocketCeilingY: 6.40,
  deckY: 3.65,
  nSteps: 22,
  treadDepth: 0.29,
  riserHeight: 3.65 / 22,
  stepZ0: -12.82,
  landingBottomZMax: -9.50,
  landingTopZMin: -22.40,
} as const;

const FINISHES: readonly Finish[] = [
  'blackenedSteel',
  'brushedBronze',
  'warmWallGlow',
  'nosingAmber',
  'baffleOpal',
];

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

function addBox(batch: Batch, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) {
  const xa = Math.min(x0, x1);
  const xb = Math.max(x0, x1);
  const ya = Math.min(y0, y1);
  const yb = Math.max(y0, y1);
  const za = Math.min(z0, z1);
  const zb = Math.max(z0, z1);
  extrude(batch, [[xa, za], [xb, za], [xb, zb], [xa, zb]], (x, z, t) => [x, ya + t * (yb - ya), z]);
}

/** Extrude a sloped light-trough segment between (z0, y0) and (z1, y1) at [absX0, absX1] with thickness h. */
function addSlopedBar(
  batch: Batch,
  side: 1 | -1,
  absX0: number,
  absX1: number,
  z0: number,
  y0: number,
  z1: number,
  y1: number,
  height: number,
) {
  const halfH = height * 0.5;
  const xa = Math.min(side * absX0, side * absX1);
  const xb = Math.max(side * absX0, side * absX1);
  const profile: Vec2[] = [
    [z0, y0 - halfH],
    [z1, y1 - halfH],
    [z1, y1 + halfH],
    [z0, y0 + halfH],
  ];
  extrude(batch, profile, (z, y, t) => [xa + t * (xb - xa), y, z]);
}

export interface StairLightSpec {
  readonly name: string;
  readonly pos: Vec3;
  readonly direction: Vec3;
  readonly color: Vec3;
  readonly intensity: number;
  readonly range: number;
  readonly innerConeDeg: number;
  readonly outerConeDeg: number;
}

export function buildStairwellLights(): StairLightSpec[] {
  const lights: StairLightSpec[] = [];
  const warmWall: Vec3 = [1.0, 0.68, 0.36];
  const warmLanding: Vec3 = [1.0, 0.72, 0.42];
  const {nSteps, treadDepth, riserHeight, stepZ0} = STAIR_CONTRACT;

  for (const side of [-1, 1] as const) {
    const tag = side < 0 ? 'W' : 'E';
    // 1. Three sloped wall-hugging grazing spots tucked along the outer wall
    //    at steps 4, 11, 18. Aim along the flight to overlap the three washes and avoid bright spots directly below the emitters.
    for (const [idx, step] of [4, 11, 18].entries()) {
      const z = stepZ0 - step * treadDepth;
      const treadY = (step + 1) * riserHeight;
      lights.push({
        name: `PDR/Stair/${tag}/WallGraze_${idx}`,
        pos: [side * 20.68, treadY + 0.72, z],
        direction: unit([-side * 0.48, -0.46, -0.74]),
        color: warmWall,
        intensity: 20,
        range: 4.35,
        innerConeDeg: 28,
        outerConeDeg: 66,
      });
    }

    // 2. Bottom landing warm architectural down-wash (strictly inside pocket)
    lights.push({
      name: `PDR/Stair/${tag}/LandingBottom`,
      pos: [side * 19.40, 2.95, -11.15],
      direction: unit([0, -0.96, -0.28]),
      color: warmLanding,
      intensity: 30,
      range: 3.8,
      innerConeDeg: 30,
      outerConeDeg: 54,
    });

    // 3. Top landing warm architectural down-wash (strictly inside pocket)
    lights.push({
      name: `PDR/Stair/${tag}/LandingTop`,
      pos: [side * 19.40, 6.18, -20.85],
      direction: unit([0, -0.98, 0.18]),
      color: warmLanding,
      intensity: 32,
      range: 3.9,
      innerConeDeg: 30,
      outerConeDeg: 54,
    });

    // 4. Upper connector warm downlight (strictly bounded within |x| >= 14.30)
    lights.push({
      name: `PDR/Stair/${tag}/UpperConnector`,
      pos: [side * 16.25, 6.18, -21.20],
      direction: [0, -1, 0],
      color: warmLanding,
      intensity: 24,
      range: 3.25,
      innerConeDeg: 22,
      outerConeDeg: 38,
    });

    // Sanity anchor for top step math
    void nSteps;
  }

  return lights;
}

export function buildStairwellGeometry(): Record<Finish, Batch> {
  const b: Record<Finish, Batch> = {
    blackenedSteel: emptyBatch(),
    brushedBronze: emptyBatch(),
    warmWallGlow: emptyBatch(),
    nosingAmber: emptyBatch(),
    baffleOpal: emptyBatch(),
  };

  const {
    innerWallAbsX,
    outerWallAbsX,
    pocketCeilingY,
    deckY,
    nSteps,
    treadDepth,
    riserHeight,
    stepZ0,
  } = STAIR_CONTRACT;
  const stepZEnd = stepZ0 - nSteps * treadDepth; // -19.20

  for (const side of [-1, 1] as const) {
    // 1. Readable brushed-bronze step nosing trim + crisp warm under-lip step beads on all 22 treads
    for (let k = 0; k < nSteps; k++) {
      const zFront = stepZ0 - k * treadDepth;
      const yTop = (k + 1) * riserHeight;
      // Brushed bronze anti-slip top edge nosing cap (+1.5 mm above tread, clear of collider)
      addBox(
        b.brushedBronze,
        side * (innerWallAbsX + 0.02),
        side * (outerWallAbsX - 0.02),
        yTop - 0.010,
        yTop + 0.004,
        zFront - 0.036,
        zFront + 0.006,
      );
      // Warm amber step-lip diffuser recessed cleanly beneath nosing overhang
      addBox(
        b.nosingAmber,
        side * (innerWallAbsX + 0.09),
        side * (outerWallAbsX - 0.09),
        yTop - 0.022,
        yTop - 0.011,
        zFront + 0.002,
        zFront + 0.009,
      );
    }

    // The recessed outer-wall cove follows the pitch of the treads.
    addSlopedBar(
      b.blackenedSteel,
      side,
      outerWallAbsX - 0.056,
      outerWallAbsX,
      -10.30,
      0.74,
      stepZ0,
      0.74,
      0.038,
    );
    addSlopedBar(
      b.blackenedSteel,
      side,
      outerWallAbsX - 0.056,
      outerWallAbsX,
      stepZ0,
      0.74,
      stepZEnd,
      deckY + 0.74,
      0.038,
    );
    addSlopedBar(
      b.blackenedSteel,
      side,
      outerWallAbsX - 0.056,
      outerWallAbsX,
      stepZEnd,
      deckY + 0.74,
      -21.95,
      deckY + 0.74,
      0.038,
    );

    //    (b) Recessed warm linear wall-wash strip tucked under the blackened-steel hood
    addSlopedBar(
      b.warmWallGlow,
      side,
      outerWallAbsX - 0.036,
      outerWallAbsX - 0.012,
      -10.35,
      0.715,
      stepZ0,
      0.715,
      0.016,
    );
    addSlopedBar(
      b.warmWallGlow,
      side,
      outerWallAbsX - 0.036,
      outerWallAbsX - 0.012,
      stepZ0,
      0.715,
      stepZEnd,
      deckY + 0.715,
      0.016,
    );
    addSlopedBar(
      b.warmWallGlow,
      side,
      outerWallAbsX - 0.036,
      outerWallAbsX - 0.012,
      stepZEnd,
      deckY + 0.715,
      -21.90,
      deckY + 0.715,
      0.016,
    );

    //    (c) Architectural vertical pilasters & brushed-bronze edge reveals along the outer wall
    for (const pz of [-10.20, -12.65, -15.05, -17.45, -19.65, -22.00]) {
      const tFlight = Math.max(0, Math.min(1, (stepZ0 - pz) / (stepZ0 - stepZEnd)));
      const yBase = Math.max(0.015, tFlight * deckY - 0.02);
      // Blackened-steel pilaster rib
      addBox(
        b.blackenedSteel,
        side * (outerWallAbsX - 0.044),
        side * outerWallAbsX,
        yBase,
        pocketCeilingY - 0.06,
        pz - 0.065,
        pz + 0.065,
      );
      // Subtle brushed-bronze front inlay bead on pilaster
      addBox(
        b.brushedBronze,
        side * (outerWallAbsX - 0.049),
        side * (outerWallAbsX - 0.042),
        yBase + 0.12,
        pocketCeilingY - 0.16,
        pz - 0.010,
        pz + 0.010,
      );
    }

    //    (d) Three hooded architectural vertical landing/mid-flight wall sconces on the outer wall
    for (const [sz, syBot, syTop] of [
      [-11.35, 1.35, 2.35],
      [-16.25, 2.65, 3.65],
      [-20.85, 4.55, 5.55],
    ] as const) {
      // Twin blackened-steel side louvers framing the vertical warm slot
      addBox(b.blackenedSteel, side * (outerWallAbsX - 0.052), side * outerWallAbsX, syBot, syTop, sz - 0.064, sz - 0.026);
      addBox(b.blackenedSteel, side * (outerWallAbsX - 0.052), side * outerWallAbsX, syBot, syTop, sz + 0.026, sz + 0.064);
      addBox(b.brushedBronze, side * (outerWallAbsX - 0.056), side * outerWallAbsX, syBot - 0.022, syBot, sz - 0.064, sz + 0.064);
      addBox(b.brushedBronze, side * (outerWallAbsX - 0.056), side * outerWallAbsX, syTop, syTop + 0.022, sz - 0.064, sz + 0.064);
      addBox(b.warmWallGlow, side * (outerWallAbsX - 0.024), side * (outerWallAbsX - 0.008), syBot + 0.03, syTop - 0.03, sz - 0.018, sz + 0.018);
    }

    //    (e) Inner wall upper architectural dado & vertical rhythm trims (above y=3.20 where inner wall exists)
    addBox(
      b.blackenedSteel,
      side * innerWallAbsX,
      side * (innerWallAbsX + 0.032),
      pocketCeilingY - 0.14,
      pocketCeilingY,
      -22.35,
      -9.60,
    );
    for (const pz of [-13.50, -16.25, -19.00]) {
      addBox(
        b.blackenedSteel,
        side * innerWallAbsX,
        side * (innerWallAbsX + 0.036),
        3.22,
        pocketCeilingY - 0.14,
        pz - 0.055,
        pz + 0.055,
      );
    }

    // 4. Recessed blackened-steel louvered ceiling coffers replacing the harsh bare ceiling strip
    //    Three rhythmic baffled bays along the stairwell ceiling + one in the upper connector.
    for (const [cz0, cz1] of [
      [-12.10, -10.50],
      [-16.90, -15.10],
      [-21.55, -19.95],
    ] as const) {
      const cx0 = 19.12;
      const cx1 = 19.68;
      // Outer blackened-steel recessed bezel frame
      addBox(b.blackenedSteel, side * cx0, side * cx1, pocketCeilingY - 0.085, pocketCeilingY, cz0, cz0 + 0.045);
      addBox(b.blackenedSteel, side * cx0, side * cx1, pocketCeilingY - 0.085, pocketCeilingY, cz1 - 0.045, cz1);
      addBox(b.blackenedSteel, side * cx0, side * (cx0 + 0.050), pocketCeilingY - 0.085, pocketCeilingY, cz0, cz1);
      addBox(b.blackenedSteel, side * (cx1 - 0.050), side * cx1, pocketCeilingY - 0.085, pocketCeilingY, cz0, cz1);
      // Cross-louvers to prevent raw strip glare from steep stair angles
      const blades = 5;
      for (let m = 1; m < blades; m++) {
        const bz = cz0 + (cz1 - cz0) * (m / blades);
        addBox(b.blackenedSteel, side * (cx0 + 0.050), side * (cx1 - 0.050), pocketCeilingY - 0.080, pocketCeilingY - 0.022, bz - 0.012, bz + 0.012);
      }
      // Recessed warm opal diffuser tucked high inside the baffle box
      addBox(b.baffleOpal, side * (cx0 + 0.065), side * (cx1 - 0.065), pocketCeilingY - 0.028, pocketCeilingY - 0.014, cz0 + 0.06, cz1 - 0.06);
    }

    // Upper connector baffled ceiling luminaire (|x| = 15.65..16.85, z = -21.42..-20.98)
    addBox(b.blackenedSteel, side * 15.65, side * 16.85, pocketCeilingY - 0.075, pocketCeilingY, -21.42, -21.37);
    addBox(b.blackenedSteel, side * 15.65, side * 16.85, pocketCeilingY - 0.075, pocketCeilingY, -21.03, -20.98);
    addBox(b.blackenedSteel, side * 15.65, side * 15.70, pocketCeilingY - 0.075, pocketCeilingY, -21.42, -20.98);
    addBox(b.blackenedSteel, side * 16.80, side * 16.85, pocketCeilingY - 0.075, pocketCeilingY, -21.42, -20.98);
    for (const bx of [15.95, 16.25, 16.55]) {
      addBox(b.blackenedSteel, side * (bx - 0.012), side * (bx + 0.012), pocketCeilingY - 0.070, pocketCeilingY - 0.020, -21.37, -21.03);
    }
    addBox(b.baffleOpal, side * 15.72, side * 16.78, pocketCeilingY - 0.026, pocketCeilingY - 0.014, -21.35, -21.05);
  }

  return b;
}

export function installStairwellFinish(world: World, assets: AssetRegistry) {
  const hiddenRawStrips: {entity: EntityHandle; previous: number | undefined}[] = [];
  const reboundNosings: {entity: EntityHandle; original: AssetHandle<'material'>[]}[] = [];
  const ownedAssets: AssetHandle<'mesh' | 'material'>[] = [];
  const spawned: EntityHandle[] = [];

  const dispose = () => {
    while (spawned.length) {
      const entity = spawned.pop()!;
      if (world.hasComponent(entity, Name)) world.despawn(entity).unwrap();
    }
    while (reboundNosings.length) {
      const item = reboundNosings.pop()!;
      if (world.hasComponent(item.entity, MeshRenderer)) {
        world.set(item.entity, MeshRenderer, {materials: item.original}).unwrap();
      }
    }
    while (ownedAssets.length) assets.release(ownedAssets.pop()!).unwrap();
    while (hiddenRawStrips.length) {
      const item = hiddenRawStrips.pop()!;
      if (!world.hasComponent(item.entity, Name)) continue;
      if (item.previous !== undefined) {
        world.set(item.entity, Visibility, {state: item.previous}).unwrap();
      } else if (world.hasComponent(item.entity, Visibility)) {
        world.removeComponent(item.entity, Visibility).unwrap();
      }
    }
  };

  let triangles = 0;
  let lightCount = 0;
  try {
    const nosingGlowMaterial = assets.create(Materials.standard({
      baseColor: [0.46, 0.27, 0.11, 1],
      metallic: 0.0,
      roughness: 0.42,
      emissive: [1.0, 0.68, 0.34],
      emissiveIntensity: 1.45,
    })).unwrap();
    ownedAssets.push(nosingGlowMaterial);

    // 1. Hide abrupt raw ceiling strips and upgrade existing step nosing lenses.
    const originals = Array.from(world.query({read: [Name, MeshFilter, MeshRenderer]}).unwrap(), row => ({
      entity: row.entity, name: row.get(Name).value.replace(/^PDR\//, ''),
    })).filter(part => /^P2R_STAIR_[WE]_/.test(part.name));
    for (const {entity, name} of originals) {
      if (/^P2R_STAIR_[WE]_LIGHT_(?:DIFFUSERS|HOUSINGS)$/.test(name)) {
        const prev = world.get(entity, Visibility);
        hiddenRawStrips.push({entity: entity, previous: prev.ok ? prev.value.state : undefined});
        if (prev.ok) world.set(entity, Visibility, {state: VisibilityStateValue.hidden}).unwrap();
        else world.addComponent(entity, {component: Visibility, data: {state: VisibilityStateValue.hidden}}).unwrap();
      } else if (/^P2R_STAIR_[WE]_NOSING_LENSES$/.test(name)) {
        const original = Array.from(world.get(entity,MeshRenderer).unwrap().materials);
        reboundNosings.push({entity: entity, original});
        world.set(entity, MeshRenderer, {materials: [nosingGlowMaterial]}).unwrap();
      }
    }

    // 2. Mount architectural stairwell trim, sconces and louvered baffles.
    const geometry = buildStairwellGeometry();
    const palette: Record<Finish, Parameters<typeof Materials.standard>[0]> = {
      blackenedSteel: {
        baseColor: [0.028, 0.031, 0.037, 1],
        metallic: 0.80,
        roughness: 0.40,
        specular: 0.58,
      },
      brushedBronze: {
        baseColor: [0.24, 0.165, 0.092, 1],
        metallic: 0.82,
        roughness: 0.34,
        specular: 0.70,
      },
      warmWallGlow: {
        baseColor: [0.42, 0.24, 0.10, 1],
        metallic: 0.0,
        roughness: 0.46,
        emissive: [1.0, 0.65, 0.30],
        emissiveIntensity: 1.25,
      },
      nosingAmber: {
        baseColor: [0.44, 0.26, 0.11, 1],
        metallic: 0.0,
        roughness: 0.44,
        emissive: [1.0, 0.68, 0.34],
        emissiveIntensity: 1.35,
      },
      baffleOpal: {
        baseColor: [0.38, 0.25, 0.14, 1],
        metallic: 0.0,
        roughness: 0.52,
        emissive: [1.0, 0.72, 0.42],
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
        materialSlots: [{slotName: `Stairwell_${finish}`, defaultMaterial: material}],
      }).unwrap();
      ownedAssets.push(mesh);

      spawned.push(world.spawn(
        {component: Name, data: {value: `PDR/StairwellFinish/${finish}`}},
        {component: Transform, data: {}},
        {component: MeshFilter, data: {assetHandle: mesh}},
        {component: MeshRenderer, data: {materials: [material]}},
      ).unwrap());
      triangles += src.indices.length / 3;
    }

    // 3. Spawn strictly pocket-bounded warm wall-hugging spotlights.
    for (const spec of buildStairwellLights()) {
      spawned.push(world.spawn(
        {component: Name, data: {value: spec.name}},
        {component: Transform, data: {pos: [...spec.pos], quat: [0, 0, 0, 1], scale: [1, 1, 1]}},
        {component: SpotLight, data: {
          color: [...spec.color],
          intensity: spec.intensity,
          range: spec.range,
          direction: [...spec.direction],
          innerConeDeg: spec.innerConeDeg,
          outerConeDeg: spec.outerConeDeg,
          castShadow: false,
        }},
      ).unwrap());
      lightCount++;
    }
  } catch (error) {
    dispose();
    throw error;
  }

  return {
    read: () => ({
      hiddenRawCeilingStrips: hiddenRawStrips.length,
      upgradedNosingLenses: reboundNosings.length,
      mountedGroups: FINISHES.length,
      triangles,
      localWarmLights: lightCount,
    }),
    dispose,
  };
}
