import {createBoxGeometry} from '@forgeax/engine/geometry';
import {expect, it} from 'vitest';
import {extendLowerWall, upperFitoutRise} from '../pdr-upper-gallery-fitout';
import {UPPER_DECK_RISE} from '../pdr-upper-level';

it('carries the gallery finish and its lighting together while keeping the arrival, fixed roof and ground finish in place', () => {
  for (const name of ['SF_BRIDGE_TRUSS','SF_BRIDGE_BALUSTRADE','WB018_ROOF_LIGHT_BANDS_COOL',
    'Landing threshold east','D113_CARPET_VIP_E1/BODY','Inside door head','L18_PORTAL']) {
    expect(upperFitoutRise(name)).toBe(UPPER_DECK_RISE);
  }
  for(const name of ['D115_CARPET_EAST_01/BODY','ARCH_ROOF_SLAB','SF_ENTRANCE_PORTAL','BAR_STOOL_01','L13_ENTRY']) {
    expect(upperFitoutRise(name)).toBe(0);
  }
  const grazer = upperFitoutRise('Gallery grazer valance');
  expect(upperFitoutRise('L15_VIP_W2')).toBe(grazer);
  expect(7.534 - (7.142 + grazer)).toBeCloseTo(.020);
});

it('lengthens only the lower wainscot without moving its foot, the high wall, or the source mesh', () => {
  const box=createBoxGeometry(1,1,1).unwrap();
  const elevations=[.099,3.521,7.609,9.191];
  const positions=Float32Array.from(box.attributes.position as Float32Array, (v,i) =>
    i%3===1 ? elevations[Math.floor(i/3)%4] : i%3===2 ? -30 : v);
  const mesh={...box,attributes:{...box.attributes,position:positions}};
  const installed=extendLowerWall('SF_WALL_HALL_EAST',mesh);
  const pos=installed.attributes.position as Float32Array;
  expect([pos[1],pos[4],pos[7],pos[10]].map(v=>Number(v.toFixed(3)))).toEqual([.099,3.521+UPPER_DECK_RISE,7.609,9.191]);
  expect(positions[4]).toBeCloseTo(3.521);
});
