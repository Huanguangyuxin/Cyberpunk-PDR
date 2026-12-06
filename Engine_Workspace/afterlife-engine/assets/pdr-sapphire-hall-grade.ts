import {halfFloat} from '@forgeax/engine/math';
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {World,EntityHandle} from '@forgeax/engine/ecs';
import {Camera} from '@forgeax/engine/render';
import {Transform} from '@forgeax/engine/scene';
import type {AssetHandle} from '@forgeax/engine/types';

const gain = [.982715, .889133, 1.015385] as const;
/**
 * 2026-12-06 corridor red-cast fix: warm-orange walnut/oak/limestone + amber practicals + the club-wide
 * blue skylight sum to salmon-pink in the 1F ring corridor (far wall hue ~2-6°, dado hue 19° sat .49).
 * A corridor-only white balance pulls red down and keeps green so stone reads warm-neutral again.
 */
const ringGain = [.86, 1.0, .90] as const;
const size = 32;

export function hallGradeVolume(position: ArrayLike<number>) {
  const [x,y,z] = [position[0],position[1],position[2]];
  const inside = Math.min(13.5 - Math.abs(x), -15 - z, z + 44, y + .2, 9.7 - y);
  return Math.min(1, Math.max(0, inside / 1.3));
}

/** 1F perimeter ring corridor (outside the hall walls, inside the outer ring walls), feathered 0.6 m. */
export function ringGradeVolume(position: ArrayLike<number>) {
  const [x,y,z] = [position[0],position[1],position[2]];
  const outerBox = Math.min(17.6 - Math.abs(x), 3.6 - z, z + 47.6, y + .2, 3.2 - y);
  const outsideHall = Math.max(Math.abs(x) - 14.3, z - 0.3, -44.3 - z);
  const inside = Math.min(outerBox, outsideHall);
  return Math.min(1, Math.max(0, inside / .6));
}

// Native LUTs are indexed in display sRGB. Keep neutral display black (0 -> 0)
// and full-scale RGB gains while deepening lower-midtone shadows for Cyberpunk contrast.
export function makeHallGrade(channels: readonly number[] = gain, shadowContrast = true) {
  const ramps = channels.map(channel => Array.from({length:size}, (_,i) => {
    const v = i / (size - 1);
    const baseLinear = v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
    const contrasted = shadowContrast && baseLinear < .22 ? Math.pow(baseLinear / .22, 1.07) * .22 : baseLinear;
    const linear = contrasted * channel;
    const encoded = linear <= .0031308 ? 12.92 * linear : 1.055 * linear ** (1/2.4) - .055;
    return halfFloat.f32ToF16(Math.min(1, encoded));
  }));
  const data = new Uint16Array(size ** 3 * 4);
  for(let b=0;b<size;b++) for(let g=0;g<size;g++) for(let r=0;r<size;r++) {
    const offset = 4 * (r + size * (g + size * b));
    data[offset] = ramps[0][r];
    data[offset+1] = ramps[1][g];
    data[offset+2] = ramps[2][b];
    data[offset+3] = 0x3c00;
  }
  return new Uint8Array(data.buffer);
}

export function hallGradeTexture(channels: readonly number[] = gain, shadowContrast = true) {
  return {kind:'texture',shape:{viewDimension:'3d',extent:{width:size,height:size,depth:size}},
    format:'rgba16float',colorSpace:'linear',mips:{kind:'none'},data:makeHallGrade(channels, shadowContrast)} as const;
}

export function ringGradeTexture() {
  return hallGradeTexture(ringGain, false);
}

export function installHallGrade(world:World, assets:AssetRegistry) {
  const lut = assets.create(hallGradeTexture()).unwrap();
  const ringLut = assets.create(ringGradeTexture()).unwrap();
  const originals = new Map<EntityHandle,{colorLut:AssetHandle<'texture'>;colorLutStrength:number}>();
  let lastCamera:EntityHandle|null = null;
  let strength = 0;
  let zone: 'hall'|'ring' = 'hall';
  return {
    update(entity:EntityHandle, elapsedSeconds:number) {
      const pos = world.get(entity,Transform).unwrap().pos;
      const hallTarget = hallGradeVolume(pos);
      const ringTarget = ringGradeVolume(pos);
      // The two feathered zones never overlap (hall fades out by |x| = 13.5 m, ring starts at 14.3 m),
      // so the LUT is swapped only while the current strength has ramped back to zero.
      const wantZone: 'hall'|'ring' = ringTarget > 0 ? 'ring' : hallTarget > 0 ? 'hall' : zone;
      const target = wantZone === zone ? (zone === 'ring' ? ringTarget : hallTarget) : 0;
      const switched = entity !== lastCamera;
      if (!originals.has(entity)) {
        const camera = world.get(entity,Camera).unwrap();
        originals.set(entity,{colorLut:camera.colorLut,colorLutStrength:camera.colorLutStrength});
      }
      if (switched) zone = wantZone;
      const finalTarget = switched ? (zone === 'ring' ? ringTarget : hallTarget) : target;
      const step = Math.max(0,elapsedSeconds)/1.5;
      let next = switched ? finalTarget : strength + Math.sign(finalTarget-strength)*Math.min(Math.abs(finalTarget-strength),step);
      let zoneChanged = false;
      if (!switched && wantZone !== zone && next <= 1e-4) { zone = wantZone; next = 0; zoneChanged = true; }
      if (switched || zoneChanged || next !== strength) {
        world.set(entity,Camera,{colorLut:zone === 'ring' ? ringLut : lut,colorLutStrength:next}).unwrap();
        lastCamera = entity;
        strength = next;
      }
    },
    read:()=>({strength,zone,gain:[...gain],ringGain:[...ringGain],grid:size,transitionSeconds:1.5}),
    dispose() {
      for(const [entity,fields] of originals) world.set(entity,Camera,fields).unwrap();
      assets.release(lut).unwrap();
      assets.release(ringLut).unwrap();
    },
  };
}
