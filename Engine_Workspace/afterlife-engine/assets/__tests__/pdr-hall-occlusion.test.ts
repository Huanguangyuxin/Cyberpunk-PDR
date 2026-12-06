import {describe,expect,it} from 'vitest';
import {hiddenByArchitecture,hiddenFromHall} from '../pdr-hall-occlusion';

describe('conservative hall and bidirectional corridor occlusion',()=>{
  it('hides small objects entirely behind solid walls on either side and behind solid rear stage wall',()=>{
    expect(hiddenFromHall(0,1.64,-32,[17,18,-33,-31])).toBe(true);
    expect(hiddenFromHall(0,1.64,-32,[-18,-17,-33,-31])).toBe(true);
    expect(hiddenFromHall(0,1.64,-20,[-6,6,-47.5,-45.2])).toBe(true);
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
  it('culls opposite-wing assets from 1F side corridors unless aligned with a portal or stairwell opening',()=>{
    // Standing in East Corridor at Z = -34 looking across: West Suite at Z = -34 is behind solid wall X = +14
    expect(hiddenByArchitecture(15.95,1.64,-34,[-18.2,-15.5,-35.0,-33.0])).toBe(true);
    // Standing in East Corridor right at portal Z = -21.2: sightline passes through East portal toward West portal!
    expect(hiddenByArchitecture(15.95,1.64,-21.2,[-18.2,-15.5,-21.8,-20.6])).toBe(false);
    // Standing in Rear Corridor behind solid stage wall Z = -44: Front-corridor asset is 100% occluded
    expect(hiddenByArchitecture(0,1.64,-46.0,[-4,4,1.2,3.2])).toBe(true);
  });
});
