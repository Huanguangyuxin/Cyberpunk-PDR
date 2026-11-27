import {describe,expect,it} from 'vitest';
import {hiddenFromHall} from '../pdr-hall-occlusion';

describe('conservative hall occlusion',()=>{
  it('hides small objects entirely behind solid walls on either side',()=>{
    expect(hiddenFromHall(0,1.64,-32,[17,18,-33,-31])).toBe(true);
    expect(hiddenFromHall(0,1.64,-32,[-18,-17,-33,-31])).toBe(true);
  });
  it('keeps sightlines through the union of upper and lower portals',()=>{
    for(const z of [-21,-15]){
      expect(hiddenFromHall(0,1.64,z,[18,19,z-.3,z+.3])).toBe(false);
      expect(hiddenFromHall(0,6,z,[-19,-18,z-.3,z+.3])).toBe(false);
    }
    expect(hiddenFromHall(0,1.64,-4,[-.5,.5,2,4])).toBe(false);
  });
  it('keeps a large object with even a partial view through a portal',()=>{
    expect(hiddenFromHall(0,1.64,-25,[15,18,-29,-20])).toBe(false);
  });
  it('restores objects outside the hall and in cutaway views',()=>{
    const asset=[18,19,-33,-31] as const;
    expect(hiddenFromHall(16,1.64,-32,asset)).toBe(false);
    expect(hiddenFromHall(0,1.64,1,asset)).toBe(false);
    expect(hiddenFromHall(0,100,-32,asset)).toBe(false);
  });
});
