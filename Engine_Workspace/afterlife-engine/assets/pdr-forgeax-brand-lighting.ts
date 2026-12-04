/** Stage plaque, ceiling bands and directional light inside the upper booths. */
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {EntityHandle, World} from '@forgeax/engine/ecs';
import {MeshFilter, MeshRenderer, PointLight, RectAreaLight, SpotLight} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import type {AssetHandle} from '@forgeax/engine/types';

import {stageWingWash,wingWashColor,wingWashCone} from './pdr-stage-wing-wash';

type RGB = readonly [number, number, number];

export const brandAmbient = {
  irradiance: [0.14, 0.16, 0.24],
  sky: [0.24, 0.36, 0.62],
};

const violet: RGB = [.07, .29, 1];
const iceBlue: RGB = [.09, .38, 1];
const frameRed: RGB = [1, .085, .035];
const vipLight: RGB = [1, .78, .64];
const vipStripRadiance = 26;
const lampAmber: RGB = [1, .45, .16];
const coral: RGB = [1, .29, .20];
const coralLight: RGB = [1, .43, .36];
const houseBandNumbers = new Set([12, 13, 14, 18, 19, 20, 21, 23, 26]);
const plaqueBounceNumbers = new Set([31, 32]);
const plaqueFaceSlot = 'D077_Official_ForgeAX_E8692C';
const plaqueGlowGain = 3.65;
const plaqueEmission: RGB = [1, .073, .018];

// D112 candidate: front-strip radiance 825 (was1500) retains wall diffuse gradients.
// Source dimensions/colors/positions, other24 lights, exposure/Bloom/ambient unchanged.
// D108: Reuse existing light slots as finite, downward-facing luminous strips.
// R8 coordinates follow the installed bronze optic profiles. The lighting plane
// sits below the physical diffuser, so the new lining does not mask its own light.
// Rect intensity is source radiance scale, NOT the candela used by Point/Spot.
const stripSources = new Map<number, {pos:RGB; width:number; height:number; intensity:number; range:number; mount:string; color?:RGB; rotation?:readonly [number,number,number,number]}>([
  [2,{pos:[12.196407,3.069895,-6.718037],width:4.5509,height:.034,intensity:385,range:5.6,color:[1,.64,.36],rotation:[.489329,-.468608,.529535,.510448],mount:'Amber opal on upper canopy folded lip'}],
  [3,{pos:[12.091407,2.714585,-11.688037],width:4.5325,height:.034,intensity:310,range:5,color:[1,.64,.36],rotation:[.489309,-.468587,.529553,.510467],mount:'Amber opal on lower canopy folded lip'}],
  [13,{pos:[0,7.411,-.2305],width:16,height:.029,intensity:165,range:23,color:[.20,.64,1],mount:'Arrival ceiling concealed cyan return'}],
  [18,{pos:[0,3.305,-20.65],width:16,height:.14,intensity:145,range:13,color:[.14,.58,1],mount:'Bridge south soffit bay electric cyan'}],
  [4, {pos:[13.711,2.405,-8.35],width:.046,height:1.84,intensity:215,range:2.25,color:[1,.56,.28],mount:'Bottle shelf upper opal channel'}],
  [5, {pos:[13.711,2.405,-12.55],width:.046,height:1.84,intensity:225,range:2.25,color:[1,.56,.28],mount:'Bottle shelf upper opal channel'}],
  [6,{pos:[-13.44,6.480,-7.375],width:13.5,height:.095,intensity:260,range:7.4,color:[.38,.72,1],rotation:[0.424264,-0.565685,0.424264,0.565685],mount:'West portrait overhead shielded wall washer'}],
  [7,{pos:[-8.15,7.419,-19.277],width:10.1,height:.046,intensity:310,range:11,color:[.28,.66,1],mount:'Arrival ceiling north return west segment'}],
  [8, {pos:[-13.777,7.419,-5.10],width:.046,height:8.8,intensity:220,range:18,color:[1,.38,.44],mount:'Arrival ceiling west cove south segment'}],
  [9, {pos:[-13.777,7.419,-14.41],width:.046,height:8.8,intensity:220,range:18,color:[1,.38,.44],mount:'Arrival ceiling west cove north segment'}],
  [10,{pos:[13.777,7.419,-5.10],width:.046,height:8.8,intensity:220,range:18,color:[1,.38,.44],mount:'Arrival ceiling east cove south segment'}],
  [11,{pos:[13.777,7.419,-14.41],width:.046,height:8.8,intensity:300,range:11,color:[1,.42,.36],mount:'Arrival ceiling east cove north segment'}],
  [15,{pos:[-10.68,7.005,-38.55],width:6.08,height:1.08,intensity:vipStripRadiance,range:6.8,color:[1,.76,.48],rotation:[0.3241069,-0.6284542,0.3241069,0.6284542],mount:'VIP_W2_SHELL gallery valance grazer'}],
  [16,{pos:[-12.15,2.92,-35.30],width:.28,height:3.60,intensity:42,range:7.2,color:[1,.68,.36],mount:'1F West north booth bay concealed longitudinal warm soffit grazer'}],
  [17,{pos:[12.15,2.92,-35.30],width:.28,height:3.60,intensity:42,range:7.2,color:[1,.68,.36],mount:'1F East north booth bay concealed longitudinal warm soffit grazer'}],
  [28,{pos:[10.68,7.005,-38.55],width:6.08,height:1.08,intensity:vipStripRadiance,range:6.8,color:[1,.76,.48],rotation:[0.6284542,-0.3241069,0.6284542,0.3241069],mount:'VIP_E2_SHELL gallery valance grazer'}],
  [29,{pos:[-12.15,2.92,-24.65],width:.28,height:3.50,intensity:40,range:7.2,color:[1,.68,.36],mount:'1F West south booth bay concealed longitudinal warm soffit grazer'}],
  [30,{pos:[12.15,2.92,-24.65],width:.28,height:3.50,intensity:40,range:7.2,color:[1,.68,.36],mount:'1F East south booth bay concealed longitudinal warm soffit grazer'}],
  // D113: retire the two8cd plaque bounce slots; match real missing VIP1 emitters.
  [31,{pos:[-10.68,7.005,-28.35],width:6.08,height:1.08,intensity:vipStripRadiance,range:6.8,color:[1,.76,.48],rotation:[0.3241069,-0.6284542,0.3241069,0.6284542],mount:'VIP_W1_SHELL gallery valance grazer; reused source31'}],
  [32,{pos:[10.68,7.005,-28.35],width:6.08,height:1.08,intensity:vipStripRadiance,range:6.8,color:[1,.76,.48],rotation:[0.6284542,-0.3241069,0.6284542,0.3241069],mount:'VIP_E1_SHELL gallery valance grazer; reused source32'}],
]);

function fixtureColor(number: number): RGB {
  if (number === 23 || number === 26) return [1,.64,.36];
  if (number === 24) return [.42, .52, 1];
  if (number === 25) return [1, .47, .20];
  if (number >= 22 && number <= 27) return number % 2 === 0 ? coralLight : coral;
  if (number <= 3) return [1, .79, .53]; // Bar counter and glassware.
  if (number <= 14) return number === 13 ? [.18,.62,1] : [.22,.52,.96]; // Foyer cool electric-blue wash.
  if (number === 18) return [.12, .62, 1]; // Bridge electric-cyan threshold.
  if (number === 19 || number === 20) return wingWashColor;
  if (number === 21) return [.12, .35, 1]; // Local rose accent at the dance floor.
  return [.80, .89, 1];
}

interface FixtureAdjustment {
  readonly pos?: RGB;
  readonly intensity?: number;
  readonly direction?: RGB;
  readonly range?: number;
  readonly cone?: readonly [inner: number, outer: number];
}

// Y-up metres from the matching GLB emitter surfaces. Place each punctual
// source just outside the visible diffuser instead of inside opaque housing.
// D083: Ceiling light bands (L12-14, L18-21, L23, L26) are the primary illumination
// force with wide, even wash cones; local point/spot lights stay understated so they
// never create overexposed hotspots on nearby surfaces or in volumetric fog.
const fixtureAdjustments = new Map<number, FixtureAdjustment>([
  // D095: Front-hall East bar canopy spots (L01..L03) + Front-hall flush ceiling light-band wash (L04..L14 at y = 8.45m)
  [1, {pos:[11.58,2.68,-6.70], direction:[-.55,-.835,0], intensity:39, range:5.0, cone:[34,56]}],
  [2, {pos:[11.58,2.68,-8.90], direction:[-.55,-.835,0], intensity:47, range:5.0, cone:[34,56]}],
  [3, {pos:[11.58,2.68,-12.20], direction:[-.55,-.835,0], intensity:39, range:5.0, cone:[34,56]}],
  [4, {pos:[8.2,8.45,-4.5], intensity:1150, range:24.0}],
  [5, {pos:[8.2,8.45,-15.5], intensity:1220, range:24.0}],
  [6, {pos:[-11.5,8.45,-3.5], intensity:1100, range:24.0}],
  [7, {pos:[-11.5,8.45,-9.5], intensity:1100, range:24.0}],
  [8, {pos:[-11.5,8.45,-16.0], intensity:1220, range:24.0}],
  [9, {pos:[-8.2,8.45,-3.5], intensity:1080, range:24.0}],
  [10, {pos:[-8.2,8.45,-9.5], intensity:1080, range:24.0}],
  [11, {pos:[-8.2,8.45,-15.5], intensity:1150, range:24.0}],
  // D095: Place L12..L14 at y = 8.45m (just below the flush ceiling light bands at y = 8.58m) with wide 54..82 deg wash cones
  [12, {pos:[-6.5,7.502,-3.5], direction:[.10,-.96,-.26], intensity:290, range:22, cone:[44,72]}],
  [13, {pos:[0,7.411,-.2305], direction:[-.14,-.98,-.10], intensity:320, range:22, cone:[44,72]}],
  [14, {pos:[-5,7.502,-14.8], direction:[.10,-.96,-.24], intensity:290, range:22, cone:[44,72]}],
  [15, {pos:[-12.305,6.562,-38.3], intensity:85, range:9.0, cone:[40,68]}],
  // D095: L16 & L17 sit under the raised West & East 2nd-floor soffits (y = 2.86m, z = -37.2m)
  // with wide 62..88 deg downward/inward cones to wash the northern ground-floor booths & round tables.
  [16, {pos:[-10.45,2.86,-37.2], direction:[.22,-.975,0], intensity:240, range:15.0, cone:[50,78]}],
  [17, {pos:[10.45,2.86,-37.2], direction:[-.22,-.975,0], intensity:240, range:15.0, cone:[50,78]}],
  // D095: L18_PORTAL sits directly under the raised 2nd-floor bridge soffit (y = 2.94m, z = -21.20m)
  // to illuminate the ground-floor bridge underpass and central transition zone without shadow cast blockage.
  [18, {pos:[0,2.94,-21.20], direction:[0,-.985,-.17], intensity:320, range:20, cone:[52,78]}],
  ...stageWingWash.map(wash => [wash.slot, {pos:wash.position,direction:wash.direction,
    intensity:1150,range:7.4,cone:wingWashCone}] as const),
  [21, {intensity:0}], // The centre dance floor has no third blue luminaire.
  [22, {intensity:1650, range:19, cone:[20,36]}],
  [23, {pos:[-4.8,6.68,-40.45], direction:[0.12,-.80,-.58], intensity:330, range:23, cone:[44,72]}],
  [24, {intensity:3600, range:24, cone:[6.5,13.5]}],
  [25, {intensity:3600, range:24, cone:[6.5,13.5]}],
  [26, {pos:[4.8,6.68,-40.45], direction:[-0.12,-.80,-.58], intensity:330, range:23, cone:[44,72]}],
  [27, {intensity:1600, range:19, cone:[20,36]}],
  [28, {pos:[12.305,6.562,-38.3], intensity:85, range:9.0, cone:[40,68]}],
  // D095: L29_DEEP_W & L30_DEEP_E sit under the raised West & East 2nd-floor gallery soffits (y = 2.86m, z = -27.8m)
  // with wide 16.5m reach to eliminate ground-floor shadows under the 2nd-floor decks.
  [29, {pos:[-10.45,2.86,-27.8], intensity:320, range:15.5}],
  [30, {pos:[10.45,2.86,-27.8], intensity:320, range:15.5}],
  // Two retired gallery slots now sit behind the opaque plaque enclosure
  // (rear z=-43.65), in the gap to the stage wall (z=-43.94).
  [31, {pos:[-1.10,3.35,-43.70], intensity:8, range:1.35}],
  [32, {pos:[1.10,3.35,-43.70], intensity:8, range:1.35}],
]);

function tuneFixtures(world: World) {
  const points = Array.from(world.query({read: [Name, Transform, PointLight]}).unwrap(), row => ({
    entity: row.entity, name: row.get(Name).value, kind: 'point' as const,
    pos: Array.from(row.get(Transform).pos),
    quat: Array.from(row.get(Transform).quat),
    pointData: {...row.get(PointLight),color:Array.from(row.get(PointLight).color)},
    intensity: row.get(PointLight).intensity, range: row.get(PointLight).range, color: Array.from(row.get(PointLight).color),
  }));
  const spots = Array.from(world.query({read: [Name, Transform, SpotLight]}).unwrap(), row => ({
    entity: row.entity, name: row.get(Name).value, kind: 'spot' as const,
    pos: Array.from(row.get(Transform).pos),
    quat: Array.from(row.get(Transform).quat),
    spotData: {...row.get(SpotLight),color:Array.from(row.get(SpotLight).color),direction:Array.from(row.get(SpotLight).direction)},
    intensity: row.get(SpotLight).intensity, range: row.get(SpotLight).range, color: Array.from(row.get(SpotLight).color),
    direction: Array.from(row.get(SpotLight).direction),
    innerConeDeg: row.get(SpotLight).innerConeDeg, outerConeDeg: row.get(SpotLight).outerConeDeg,
  }));
  const fixtures = [...points, ...spots];
  const numbers = fixtures.map(fixture => Number(/^L(\d{2})_/.exec(fixture.name)?.[1]));
  if (fixtures.length !== 32 || new Set(numbers).size !== 32 || numbers.some(n => !(n >= 1 && n <= 32))) {
    throw new Error('D078 requires the existing 32 named fixtures');
  }
  const convertedStrips = new Set<EntityHandle>();
  for (const [index, fixture] of fixtures.entries()) {
    const number = numbers[index];
    const strip = stripSources.get(number);
    if (strip) {
      world.removeComponent(fixture.entity,fixture.kind === 'point' ? PointLight : SpotLight).unwrap();
      try {
        world.addComponent(fixture.entity,{component:RectAreaLight,data:{
          color:[...(strip.color ?? (number <= 11 ? (number === 8 || number === 9 || number === 10 || number === 11 ? [1, .20, .095] : [.25, .50, 1]) : [.08, .32, 1]))],intensity:strip.intensity,range:strip.range,width:strip.width,height:strip.height,
        }}).unwrap();
        world.set(fixture.entity,Transform,{pos:[...strip.pos],quat:strip.rotation ? [...strip.rotation] : [Math.SQRT1_2,0,0,Math.SQRT1_2]}).unwrap();
      } catch (error) {
        if(world.hasComponent(fixture.entity,RectAreaLight))world.removeComponent(fixture.entity,RectAreaLight).unwrap();
        if(fixture.kind==='point')world.addComponent(fixture.entity,{component:PointLight,data:fixture.pointData}).unwrap();
        else world.addComponent(fixture.entity,{component:SpotLight,data:fixture.spotData}).unwrap();
        throw error;
      }
      convertedStrips.add(fixture.entity);
      continue;
    }
    const adjustment = fixtureAdjustments.get(number);
    const pos = adjustment?.pos ?? (number >= 6 && number <= 11 ? [fixture.pos[0], .722, fixture.pos[2]] : undefined);
    if (pos) world.set(fixture.entity, Transform, {pos: [...pos]}).unwrap();
    const patch = {color: [...(plaqueBounceNumbers.has(number) ? coral : fixtureColor(number))], range: adjustment?.range ?? (number >= 6 && number <= 11 ? 3.5 : fixture.range),
      intensity: adjustment?.intensity ?? (number >= 6 && number <= 11 ? 6 : fixture.intensity)};
    if (fixture.kind === 'spot') {
      world.set(fixture.entity, SpotLight, {...patch, direction: adjustment?.direction ? [...adjustment.direction] : fixture.direction,
        innerConeDeg: adjustment?.cone?.[0] ?? fixture.innerConeDeg,
        outerConeDeg: adjustment?.cone?.[1] ?? fixture.outerConeDeg}).unwrap();
    } else {
      world.set(fixture.entity, PointLight, patch).unwrap();
    }
  }
  const restore = () => {
    for (const fixture of fixtures) {
      world.set(fixture.entity, Transform, {pos: fixture.pos,quat:fixture.quat}).unwrap();
      const patch = {color: fixture.color, intensity: fixture.intensity, range: fixture.range};
      if (convertedStrips.has(fixture.entity)) {
        if(world.hasComponent(fixture.entity,RectAreaLight))world.removeComponent(fixture.entity,RectAreaLight).unwrap();
        if(fixture.kind==='point')world.addComponent(fixture.entity,{component:PointLight,data:fixture.pointData}).unwrap();
        else world.addComponent(fixture.entity,{component:SpotLight,data:fixture.spotData}).unwrap();
      } else if (fixture.kind === 'spot') world.set(fixture.entity, SpotLight, {...patch, direction: fixture.direction, innerConeDeg: fixture.innerConeDeg, outerConeDeg: fixture.outerConeDeg}).unwrap();
      else world.set(fixture.entity, PointLight, patch).unwrap();
    }
  };
  if (convertedStrips.size !== stripSources.size) throw new Error('Missing architectural area emitters');
  const houseBands = spots.filter(spot => houseBandNumbers.has(Number(spot.name.slice(1,3))) && !convertedStrips.has(spot.entity));
  const plaqueBounce = points.filter(point => plaqueBounceNumbers.has(Number(point.name.slice(1,3))) && !convertedStrips.has(point.entity));
  const read = () => ({
    nativeCount:fixtures.length,
    retiredPlaqueBounceSlots:[31,32],
    strips:fixtures.filter(point=>convertedStrips.has(point.entity)).map(point=>{
      const light=world.get(point.entity,RectAreaLight);
      const strip=stripSources.get(Number(point.name.slice(1,3)))!;
      return {name:point.name,kind:'native LTC rectangle',mount:strip.mount,
        intensity:light.ok?light.value.intensity:0,units:'radiance scale (not cd)',
        width:light.ok?light.value.width:strip.width,height:light.ok?light.value.height:strip.height,
        pos:Array.from(world.get(point.entity,Transform).unwrap().pos)};
    }),
    main:houseBands.map(spot => ({name:spot.name,
      intensity:world.get(spot.entity,SpotLight).unwrap().intensity,
      pos:Array.from(world.get(spot.entity,Transform).unwrap().pos)})),
    upperBooths:points.filter(point => [15,28,31,32].includes(Number(point.name.slice(1,3)))).map(point => {
      const light = world.get(point.entity,RectAreaLight);
      const strip=stripSources.get(Number(point.name.slice(1,3)))!;
      return {name:point.name,kind:'ceiling strip',mount:strip.mount,intensity:light.ok?light.value.intensity:0,range:light.ok?light.value.range:strip.range};
    }),
    plaqueBounce:plaqueBounce.map(point => ({
      name:point.name,intensity:world.get(point.entity,PointLight).unwrap().intensity,
      pos:Array.from(world.get(point.entity,Transform).unwrap().pos),
    })),
  });
  const muteHouseBands = () => {
    for (const spot of houseBands) world.set(spot.entity,SpotLight,{intensity:0}).unwrap();
    for (const entity of convertedStrips) world.set(entity,RectAreaLight,{intensity:0}).unwrap();
  };
  const mutePlaqueBounce = () => {
    for (const point of plaqueBounce) world.set(point.entity,PointLight,{intensity:0}).unwrap();
  };
  const muteVipLights=()=>{for(const entity of convertedStrips){const n=Number(world.get(entity,Name).unwrap().value.slice(1,3));if([15,28,31,32].includes(n))world.set(entity,RectAreaLight,{intensity:0}).unwrap();}};
  return {restore,read,muteHouseBands,mutePlaqueBounce,muteVipLights};
}
// Graphic neon and labels retain their own identity. Architectural LEDs get
// both a hue and a luminance ceiling; old HDR bulbs could clip to white.
type Practical = readonly [color: RGB, targetEmission: number];
const practicals = new Map<string, Practical>([
  ['M_STEP_LED', [iceBlue, 3.8]],
  ['M_OPAL_PINK_DIM', [lampAmber, 1.55]],
  ['M_OPAL_PINK', [lampAmber, 1.7]],
  ['WB015_M_STEP_LED', [iceBlue, 3.8]],
  ['WB015_M_PLINTH_PINK', [[1, .68, .34], 1.85]],
  ['WB015_M_FRAME_PINK', [[1, .66, .32], 1.35]],
  ['WB015_M_COVE_BLUE', [iceBlue, 2.2]],
  ['WB015_M_UPLIGHT', [[1, .70, .38], 1.65]],
  ['M18_BASE_LED_PINK', [[1, .70, .38], 1.75]],
  ['M18_TALL_PANEL_PINK', [coral, 3.2]],
  ['M18_BAND_COOL', [[1,.76,.55], 1.9]],
  ['M18_BAND_COOL_DIM', [iceBlue, 3.4]],
]);

// These legacy materials have a different cooked specialization, including
// textured opal and moving-lens slots. Bind the matching already-cooked
// fixtures here instead of instantiating a new shader variant at runtime.
// D083/D084: Point-lamp bulbs and table lamps use soft dim opal (`M_OPAL_PINK_DIM`),
// pillar/panel strips (`WB015_M_OPAL_PINK`) use bright `M_OPAL_PINK` with Bloom,
// and overhead ceiling bands (`WB015_M_OPAL_WHITE`) use bright `M18_BAND_COOL`.
const sharedOpalSlots = new Map([
  ['M_BULB_WARM', 'M_OPAL_PINK_DIM'],
  ['M_LAMP_OPAL', 'M_OPAL_PINK_DIM'],
  ['WB015_M_BULB_WARM', 'M_OPAL_PINK_DIM'],
  ['WB015_M_LAMP_OPAL', 'M_OPAL_PINK_DIM'],
  ['WB015_M_OPAL_PINK', 'M_OPAL_PINK'],
  ['WB015_M_OPAL_PINK_DIM', 'M_OPAL_PINK_DIM'],
  ['WB015_M_LED_BLUE', 'M18_BAND_COOL_DIM'],
  ['WB015_M_OPAL_WHITE', 'M18_BAND_COOL'],
  ['D051_OPTICAL_APERTURE', 'stage-opal'],
]);

// D082: lift charcoal-crushed architectural, booth and foliage linear albedos
// (originally 0.5%-1.6% linear) into physically realistic dark surfaces so indirect
// and direct illumination remain readable without blowing out highlights.
// Note: M_LEATHER_WINE has staticSwitches={clearcoat:true} whose specialization is
// package-scoped, so keep it on its original asset handle and lift all non-switch slots.
type RGBA = readonly [number, number, number, number];
const darkSurfaceBaseColor = new Map<string, RGBA>([
  // D109: DCC owns rebuilt architectural/furniture PBR. Do not overwrite
  // its baseColor or multiply the original dark texture a second time.
  ['M_PLANT_LEAF', [2.2, 1.85, 2.1, 1]],
  ['WB015_M_PLANT_LEAF', [2.2, 1.85, 2.1, 1]],
  ['M_POT', [.08, .076, .094, 1]],
  ['WB015_M_POT', [.08, .076, .094, 1]],
  ['M_CONE', [.048, .046, .055, 1]],
]);

export async function installForgeAxBrandLighting(world: World, assets: AssetRegistry) {
  const fixtures = tuneFixtures(world);
  const setFrontStripBaseline=()=>{
    let count=0;
    for(const row of world.query({read:[Name,RectAreaLight]}).unwrap()){
      const n=Number(row.get(Name).value.match(/^L(\d+)_/)?.[1]);
      if(n>=4&&n<=11){world.set(row.entity,RectAreaLight,{intensity:1500}).unwrap();count++;}
    }
    if(count!==8)throw new Error('D112 expected8 front ceiling strips');
  };
  const created = new Map<string, AssetHandle<'material'>>();
  const saved: {entity: EntityHandle; materials: AssetHandle<'material'>[]}[] = [];
  const rows = Array.from(world.query({read: [Name, MeshFilter, MeshRenderer]}).unwrap(), row => ({
    entity: row.entity, name: row.get(Name).value, mesh: row.get(MeshFilter).assetHandle,
    materials: Array.from(row.get(MeshRenderer).materials),
  }));

  const dispose = () => {
    for (const row of saved.reverse()) world.set(row.entity, MeshRenderer, {materials: row.materials}).unwrap();
    for (const handle of created.values()) assets.release(handle).unwrap();
    fixtures.restore();
  };

  const vipEmitterNames:string[]=[];
  let vipStripMaterial:AssetHandle<'material'>|undefined;
  let plaqueFace: {entity: EntityHandle; materials: AssetHandle<'material'>[]} | undefined;
  try {
    let stageGraphicUpdated = false;
    for (const row of rows) {
      const source = assets.read(row.mesh);
      if (!source.ok || source.value.kind !== 'mesh') continue;
      const slots = source.value.materialSlots;
      const materials = slots.map((_, index) => (row.materials[index] ?? 0) as AssetHandle<'material'>);
      let changed = false;
      for (const [index, slot] of slots.entries()) {
        // D107: never overwrite ARCH_FLOOR_SLAB / ARCH_DANCE_FLOOR / ARCH_FLOOR_PATCHES wet materials
        // installed by installWetFloor — otherwise brandLighting replaces them with dry non-SSR materials!
        if (['ARCH_FLOOR_SLAB', 'ARCH_DANCE_FLOOR', 'ARCH_FLOOR_PATCHES'].includes(row.name)) continue;
        const stagePractical = row.name === 'STAGE_PLATFORM_DJ' &&
          ['M_OPAL_PINK','M_OPAL_PINK_DIM','M_STEP_LED'].includes(slot.slotName);
        const sconcePractical = (row.name.startsWith('WPANEL_') || row.name === 'BAR_COUNTER_L' || row.name.startsWith('ENTRY_POST_')) &&
          slot.slotName === 'M_OPAL_PINK';
        const shelfLight = row.name === 'BAR_BACK_BAR' && ['M_STEP_LED', 'M_OPAL_PINK_DIM'].includes(slot.slotName);
        const practical: Practical | undefined = shelfLight
          ? [lampAmber, slot.slotName === 'M_STEP_LED' ? 1.15 : 0.42]
          : stagePractical
          ? [slot.slotName === 'M_STEP_LED' ? iceBlue : lampAmber, slot.slotName === 'M_STEP_LED' ? 1.7 : slot.slotName === 'M_OPAL_PINK' ? 1.6 : 0.55]
          : sconcePractical
          ? [lampAmber, 1.5]
          : practicals.get(slot.slotName);
        // The bright pink directly under the official plaque is baked into
        // this booth-facing atlas region. Scope its material tint to the DJ.
        const isStageGraphic = row.name === 'STAGE_PLATFORM_DJ' && slot.slotName === 'M_BIG_POSTER';
        const isPlaqueFace = row.name === 'PDR_Official_ForgeAX_Orange_Face' && slot.slotName === plaqueFaceSlot;
        const darkLift = darkSurfaceBaseColor.get(slot.slotName);
        const sourceDonor = slot.slotName === 'D109_STAIR_COATED_STEEL';
        const ref = materials[index] || slot.defaultMaterial;
        if ((!practical && !isStageGraphic && !isPlaqueFace && !darkLift && !sourceDonor) || !ref) continue;
        const variant = isStageGraphic ? 'dj-fascia' : stagePractical
          ? slot.slotName === 'M_OPAL_PINK' ? 'stage-opal' : 'stage-' + slot.slotName
          : shelfLight ? 'bottle-shelf-' + slot.slotName
          : sconcePractical ? 'sconce-opal'
          : slot.slotName;
        const key = variant + ':' + ref;
        let replacement = created.get(key);
        if (replacement === undefined) {
          const isGuid = typeof ref === 'string';
          const original = isGuid
            ? (await assets.load(assets.parseGuid(ref), 'material')).unwrap()
            : ref as AssetHandle<'material'>;
          try {
            const material = assets.read(original).unwrap();
            if (material.kind !== 'material') throw new Error('D077 expected imported material ' + slot.slotName);
            if (practical && typeof material.values?.emissiveIntensity !== 'number') {
              throw new Error('D077 expected imported emissive material ' + slot.slotName);
            }
            const values = {...material.values};
            if (isStageGraphic) {
              if (!values.baseColorTexture) throw new Error('D077 DJ fascia atlas missing');
              values.baseColor = [.68, .79, .13, 1];
            } else if (isPlaqueFace) {
              if (typeof values.emissiveIntensity !== 'number') throw new Error('D081 plaque emission missing');
              // The original warm face was below the 2.2 scene-linear
              // luminance threshold despite its bright tone-mapped output.
              // Preserve the imported diffuse color. Calibrate the LED's
              // HDR tint against ACES so the highlight remains coral.
              values.emissive = [...plaqueEmission];
              values.emissiveIntensity *= plaqueGlowGain;
            } else if (practical) {
              const [color, target] = practical;
              values.emissive = [...color];
              values.emissiveIntensity = target;
            } else if (darkLift) {
              values.baseColor = [...darkLift];
            }
            replacement = assets.copy(original).unwrap();
            assets.update(replacement, {values}).unwrap();
            created.set(key, replacement);
          } finally {
            if (isGuid) assets.release(original).unwrap();
          }
        }
        if (isStageGraphic) stageGraphicUpdated = true;
        if (isPlaqueFace) plaqueFace = {entity:row.entity, materials:row.materials};
        materials[index] = replacement;
        changed = true;
      }
      if (changed) {
        saved.push({entity: row.entity, materials: row.materials});
        world.set(row.entity, MeshRenderer, {materials}).unwrap();
      }
    }
    if (!stageGraphicUpdated) throw new Error('D077 DJ fascia slot not found');
    if (!plaqueFace) throw new Error('D081 official plaque emissive slot not found');
    if (created.size < 8 || saved.length < 20) throw new Error('D078 architectural practicals did not resolve');

    const donorMaterials = new Map(Array.from(created, ([key, handle]) => [key.split(':', 1)[0], handle]));
    // Replacement seats carry their own lamps. The backbar still uses the same
    // cooked opal shader as the original booth plinth; derive the general bulb
    // material from it while keeping the shelves' private intensity untouched.
    if (!donorMaterials.has('M_OPAL_PINK_DIM')) {
      const shelf = donorMaterials.get('bottle-shelf-M_OPAL_PINK_DIM');
      if (shelf === undefined) throw new Error('Missing cooked backbar opal source');
      const dim = assets.copy(shelf).unwrap();
      created.set('M_OPAL_PINK_DIM', dim);
      const source = assets.read(dim).unwrap();
      const [color, intensity] = practicals.get('M_OPAL_PINK_DIM')!;
      assets.update(dim, {values:{...source.values,emissive:[...color],emissiveIntensity:intensity}}).unwrap();
      donorMaterials.set('M_OPAL_PINK_DIM', dim);
    }
    // The four VIP strips retain their own opal donor and use the same tint as their Rect lights.
    // Source DIM donor is already cooked and has no emissive texture. Leave all
    // other table lamps/bulbs at their existing .22 setting.
    const vipBase=donorMaterials.get('M_OPAL_PINK_DIM');
    if(vipBase===undefined)throw new Error('D113 cooked nontextured opal donor missing');
    vipStripMaterial=assets.copy(vipBase).unwrap();
    const vipData=assets.read(vipStripMaterial).unwrap();
    assets.update(vipStripMaterial,{values:{...vipData.values,baseColor:[.72,.77,.86,1],emissive:[...vipLight],emissiveIntensity:6.5}}).unwrap();
    created.set('vip-ceiling-strip',vipStripMaterial);
    donorMaterials.set('vip-ceiling-strip',vipStripMaterial);
    for (const row of rows) {
      const source = assets.read(row.mesh);
      if (!source.ok || source.value.kind !== 'mesh') continue;
      const original = Array.from(world.get(row.entity, MeshRenderer).unwrap().materials);
      const materials = source.value.materialSlots.map((_, index) => (original[index] ?? 0) as AssetHandle<'material'>);
      let changed = false;
      // D095: also brighten under-soffit pendant bulbs (`FIX_SOFFIT_PENDANTS`) so the 16 soffit club lamps glow visibly
      for (const [index, slot] of source.value.materialSlots.entries()) {
        const isUpperSconce = (row.name.startsWith('WPANEL_') || row.name.startsWith('VIP_')) && slot.slotName === 'WB015_M_OPAL_PINK';
        const isSoffitPendantBulb = row.name === 'FIX_SOFFIT_PENDANTS' && slot.slotName === 'M_BULB_WARM';
        const isVipCeiling=/^VIP_[EW][12]_SHELL$/.test(row.name)&&slot.slotName==='WB015_M_OPAL_PINK_DIM';
        if(isVipCeiling)vipEmitterNames.push(row.name);
        const donor = isVipCeiling ? 'vip-ceiling-strip' : isSoffitPendantBulb ? 'M_OPAL_PINK' : isUpperSconce ? 'sconce-opal' : sharedOpalSlots.get(slot.slotName);
        if (!donor) continue;
        const material = donorMaterials.get(donor);
        if (material === undefined) throw new Error('D078 cooked opal material missing ' + donor);
        materials[index] = material;
        changed = true;
      }
      if (changed) {
        saved.push({entity:row.entity, materials:original});
        world.set(row.entity, MeshRenderer, {materials}).unwrap();
      }
    }
    if(vipEmitterNames.length!==4||new Set(vipEmitterNames).size!==4)throw new Error('D113 expected four scoped VIP ceiling emitters');
  } catch (error) {
    dispose();
    throw error;
  }

  const resetPlaqueGlow = () => {
    if (!plaqueFace) throw new Error('D081 cannot reset an unbound plaque');
    world.set(plaqueFace.entity,MeshRenderer,{materials:plaqueFace.materials}).unwrap();
    fixtures.mutePlaqueBounce();
  };
  const read=()=>({...fixtures.read(),vipCeilings:{names:vipEmitterNames,sourceSlot:'WB015_M_OPAL_PINK_DIM',emissiveIntensity:vipStripMaterial?assets.read(vipStripMaterial).unwrap().values?.emissiveIntensity??null:null,scope:'only four shell ceiling strips; no other DIM bulb modified'}});
  const muteVipEmission=()=>{if(vipStripMaterial){const m=assets.read(vipStripMaterial).unwrap();assets.update(vipStripMaterial,{values:{...m.values,emissiveIntensity:0}}).unwrap();}};
  const emissions = new Map<AssetHandle<'material'>,number>();
  const setPracticalEmission = (enabled: boolean) => {
    if (!enabled && !emissions.size) {
      for (const handle of created.values()) {
        const {values} = assets.read(handle).unwrap();
        if (typeof values?.emissiveIntensity !== 'number' || values.emissiveIntensity <= 0) continue;
        emissions.set(handle, values.emissiveIntensity);
        assets.update(handle, {values:{...values,emissiveIntensity:0}}).unwrap();
      }
    } else if (enabled) {
      for (const [handle,emissiveIntensity] of emissions) {
        const {values} = assets.read(handle).unwrap();
        assets.update(handle, {values:{...values,emissiveIntensity}}).unwrap();
      }
      emissions.clear();
    }
  };
  return {dispose, read, setPracticalEmission, muteVipLights:fixtures.muteVipLights,muteVipEmission,setFrontStripBaseline, muteHouseBands:fixtures.muteHouseBands, resetPlaqueGlow, materials: new Map(Array.from(created, ([key, handle]) => [key.split(':', 1)[0], handle]))};
}
