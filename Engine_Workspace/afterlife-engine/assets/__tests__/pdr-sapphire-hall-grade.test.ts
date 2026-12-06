import {halfFloat} from '@forgeax/engine/math';
import {expect,it} from 'vitest';
import {hallGradeVolume,hallGradeTexture,ringGradeVolume,ringGradeTexture} from '../pdr-sapphire-hall-grade';

it('confines the corridor white balance to the 1F ring and keeps it disjoint from the hall grade',()=>{
  expect(ringGradeVolume([-15.93,1.58,-20])).toBe(1);
  expect(ringGradeVolume([0,1.58,1.98])).toBe(1);
  expect(ringGradeVolume([0,1.72,-30.4])).toBe(0);
  expect(ringGradeVolume([-15.93,5.2,-20])).toBe(0);
  for (const p of [[-13.6,1.6,-20],[-14.3,1.6,-20],[13.5,1.6,-30],[0,1.6,0.3]]) {
    expect(hallGradeVolume(p) > 0 && ringGradeVolume(p) > 0).toBe(false);
  }
  const lut=new Uint16Array(ringGradeTexture().data.buffer);
  const read=(r:number,g:number,b:number)=>Array.from(lut.slice(4*(r+32*(g+32*b)),4*(r+32*(g+32*b))+4),bits=>Math.round(255*halfFloat.f16ToF32(bits)));
  const white=read(31,31,31);
  expect(white[1]).toBe(255);
  expect(white[0]).toBeLessThan(white[2]);
  expect(white[2]).toBeLessThan(white[1]);
});

it('confines the display grade to the main hall with a feathered boundary',()=>{
  expect(hallGradeVolume([0,1.72,-30.4])).toBe(1);
  expect(hallGradeVolume([-8.91,1.69,-2.1])).toBe(0);
  expect(hallGradeVolume([16,1.64,-30])).toBe(0);
  expect(hallGradeVolume([0,1.64,-15.65])).toBeCloseTo(.5);
});

it('keeps display black neutral and applies independent, monotone RGB gains',()=>{
  const texture=hallGradeTexture();
  expect(texture.format).toBe('rgba16float');
  expect(texture.shape).toEqual({viewDimension:'3d',extent:{width:32,height:32,depth:32}});
  expect(texture.mips.kind).toBe('none');
  expect(texture.data.byteLength).toBe(32**3*8);
  const lut=new Uint16Array(texture.data.buffer);
  const read=(r:number,g:number,b:number)=>Array.from(lut.slice(4*(r+32*(g+32*b)),4*(r+32*(g+32*b))+4),bits=>Math.round(255*halfFloat.f16ToF32(bits)));
  expect(read(0,0,0)).toEqual([0,0,0,255]);
  expect(read(31,0,0)).toEqual([253,0,0,255]);
  expect(read(0,31,0)).toEqual([0,242,0,255]);
  expect(read(0,0,31)).toEqual([0,0,255,255]);
  for (let i=1;i<32;i++) {
    const previous=read(i-1,i-1,i-1),next=read(i,i,i);
    for(let c=0;c<3;c++) expect(next[c]).toBeGreaterThan(previous[c]);
  }
});
