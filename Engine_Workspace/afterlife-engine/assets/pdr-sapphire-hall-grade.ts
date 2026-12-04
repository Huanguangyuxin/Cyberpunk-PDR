import {halfFloat} from '@forgeax/engine/math';
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {World,EntityHandle} from '@forgeax/engine/ecs';
import {Camera} from '@forgeax/engine/render';
import {Transform} from '@forgeax/engine/scene';
import type {AssetHandle} from '@forgeax/engine/types';

const gain = [.982715, .889133, 1.015385] as const;
const size = 32;

export function hallGradeVolume(position: ArrayLike<number>) {
  const [x,y,z] = [position[0],position[1],position[2]];
  const inside = Math.min(13.5 - Math.abs(x), -15 - z, z + 44, y + .2, 9.7 - y);
  return Math.min(1, Math.max(0, inside / 1.3));
}

// Native LUTs are indexed in display sRGB. Keep neutral display black (0 -> 0)
// and full-scale RGB gains while deepening lower-midtone shadows for Cyberpunk contrast.
export function makeHallGrade() {
  const ramps = gain.map(channel => Array.from({length:size}, (_,i) => {
    const v = i / (size - 1);
    const baseLinear = v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
    const contrasted = baseLinear < .22 ? Math.pow(baseLinear / .22, 1.07) * .22 : baseLinear;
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

export function hallGradeTexture() {
  return {kind:'texture',shape:{viewDimension:'3d',extent:{width:size,height:size,depth:size}},
    format:'rgba16float',colorSpace:'linear',mips:{kind:'none'},data:makeHallGrade()} as const;
}

export function installHallGrade(world:World, assets:AssetRegistry) {
  const lut = assets.create(hallGradeTexture()).unwrap();
  const originals = new Map<EntityHandle,{colorLut:AssetHandle<'texture'>;colorLutStrength:number}>();
  let lastCamera:EntityHandle|null = null;
  let strength = 0;
  return {
    update(entity:EntityHandle, elapsedSeconds:number) {
      const target = hallGradeVolume(world.get(entity,Transform).unwrap().pos);
      const switched = entity !== lastCamera;
      if (!originals.has(entity)) {
        const camera = world.get(entity,Camera).unwrap();
        originals.set(entity,{colorLut:camera.colorLut,colorLutStrength:camera.colorLutStrength});
      }
      const step = Math.max(0,elapsedSeconds)/1.5;
      const next = switched ? target : strength + Math.sign(target-strength)*Math.min(Math.abs(target-strength),step);
      if (switched || next !== strength) {
        world.set(entity,Camera,{colorLut:lut,colorLutStrength:next}).unwrap();
        lastCamera = entity;
        strength = next;
      }
    },
    read:()=>({strength,gain:[...gain],grid:size,transitionSeconds:1.5}),
    dispose() {
      for(const [entity,fields] of originals) world.set(entity,Camera,fields).unwrap();
      assets.release(lut).unwrap();
    },
  };
}
