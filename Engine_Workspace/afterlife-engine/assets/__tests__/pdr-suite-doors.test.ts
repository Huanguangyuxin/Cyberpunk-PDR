import {describe,expect,it} from 'vitest';
import type {World} from '@forgeax/engine/ecs';
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import {Name,Transform} from '@forgeax/engine/scene';
import {constrainSuitePanels,mountSuiteDoors} from '../pdr-suite-doors';
import {BODY} from '../pdr-physical-navigation';

const capsule=BODY.radius+BODY.skin;
const rooms=[
  {id:'W04',x:-18.22,z:-6},{id:'W01',x:-18.22,z:-28.2},
  {id:'E01',x:18.22,z:-26.4},{id:'E04',x:18.22,z:-41.4},
];
function fixture(){
  const positions=new Map<string,number[]>();
  const geometry=new Map<string,Float32Array>();
  const rows=rooms.flatMap(({id,x,z})=>[0,1].flatMap(index=>
    ['','_LOWER_INSERT','_PANEL_SEAM'].map(suffix=>{
      const entity='PDR/P2R_VIP_'+id[0]+'_'+id+'_LEAF_'+index+suffix;
      const lo=index===0?-.010:-1.224,hi=index===0?1.224:-.002;
      const [x0,x1]=suffix?[-.036,.036]:[-.032,.032];
      geometry.set(entity,new Float32Array([x0,.016,lo,x1,2.316,hi]));
      return {entity,get:(component:unknown)=>component===Name?{value:entity}:
        component===Transform?{pos:[x,0,z]}:{assetHandle:entity}};
    })));
  const world={query:()=>({unwrap:()=>rows}),
    set:(id:string,_component:unknown,patch:{pos:number[]})=>({unwrap:()=>positions.set(id,patch.pos)})};
  const assets={read:(id:string)=>({unwrap:()=>({attributes:{position:geometry.get(id)}})})};
  return {doors:mountSuiteDoors(world as unknown as World,assets as unknown as AssetRegistry),positions};
}
const base={x0:-.036,x1:.036,z0:-1.224,z1:1.224};
describe('sliding suite panels',()=>{
  it('keeps the capsule out from both faces on fast steps and lets it slide along each face',()=>{
    for(const side of [-1,1]){
      const delta:[number,number,number]=[-side*3,.12,.50];
      constrainSuitePanels([side*1,.9,0],delta,[base]);
      expect(side*(side+delta[0])).toBeCloseTo(.036+capsule,6);
      expect(delta[1]).toBe(.12); expect(delta[2]).toBeCloseTo(.50,6);
      const slide:[number,number,number]=[-side*.04,0,.33];
      constrainSuitePanels([side*(.036+capsule),.9,0],slide,[base]);
      expect(slide[0]).toBeCloseTo(0,6); expect(slide[2]).toBeCloseTo(.33,6);
    }
  });
  it('uses the actual end of a moving leaf and preserves diagonal passage around its corner',()=>{
    const moving={...base,z0:.44,z1:1.7};
    const parallel:[number,number,number]=[0,0,1];
    constrainSuitePanels([0,.9,0],parallel,[moving]);
    expect(parallel[2]).toBeCloseTo(.44-capsule,6);
    const clear:[number,number,number]=[2,0,.035];
    constrainSuitePanels([-1,.9,-.4],clear,[moving]);
    expect(clear[0]).toBe(2); expect(clear[2]).toBeCloseTo(.035,10);
    const diagonal:[number,number,number]=[1.4,0,.8];
    constrainSuitePanels([-1,.9,-.15],diagonal,[moving]);
    const x=-1+diagonal[0],z=-.15+diagonal[2];
    const gap=Math.hypot(x-Math.max(moving.x0,Math.min(moving.x1,x)),z-Math.max(moving.z0,Math.min(moving.z1,z)));
    expect(gap).toBeGreaterThanOrEqual(capsule-1e-7);
  });
  it('addresses every room from both sides, moves all six named meshes and clears the open doorway',()=>{
    const {doors,positions}=fixture();
    for(const {id,x,z} of rooms){
      const sign=Math.sign(x),hall=[x-sign*2.3,.89,z],room=[x+sign*2.5,.89,z];
      const settle=(p:number[])=>{for(let i=0;i<8;i++)doors.advance(.1,p);};
      expect(doors.nearby(hall)?.label).toBe(id+' 包厢门');
      expect(doors.nearby(room)?.label).toBe(id+' 包厢门');
      expect(doors.nearby([x+sign*3.10,.89,z])).toBeUndefined();
      expect(doors.nearby([x,.89,z+1.75])).toBeUndefined();
      expect(doors.nearby(hall)?.open).toBe(false);
      const blocked:[number,number,number]=[sign*1.8,0,0];
      doors.constrain([x-sign,.89,z+.25],blocked);
      expect(Math.abs(blocked[0])).toBeCloseTo(1-.036-capsule,5);
      settle(hall);
      expect(doors.nearby(room)?.open).toBe(true);
      for(let i=0;i<2;i++)for(const suffix of ['','_LOWER_INSERT','_PANEL_SEAM']){
        const pos=positions.get('PDR/P2R_VIP_'+id[0]+'_'+id+'_LEAF_'+i+suffix)!;
        expect(pos[2]).toBeCloseTo(z+(i===0?1:-1)*1.255,5);
      }
      const through:[number,number,number]=[sign*2,0,0];
      doors.constrain([x-sign,.89,z],through);expect(Math.abs(through[0])).toBe(2);
      const outside=[x+sign*3.7,.89,z];
      settle(outside);expect(doors.nearby(hall)?.open).toBe(true);
      settle(outside);settle(outside);expect(doors.nearby(hall)?.fraction).toBe(0);
      settle(room);expect(doors.nearby(room)?.fraction).toBe(1);
      settle([x,5,z]);settle([x,5,z]);settle([x,5,z]);
      expect(doors.nearby(hall)?.fraction).toBe(0);
    }
  });
  it('holds open at the threshold and reverses closing when a person enters mid-travel',()=>{
    const {doors}=fixture(),{x,z}=rooms[0],clear=[x+2,.89,z],threshold=[x,.89,z];
    for(let i=0;i<30;i++)doors.advance(.1,threshold);
    expect(doors.nearby(threshold)?.open).toBe(true);
    expect(doors.nearby(threshold)?.closingObstructed).toBe(true);
    const far=[x+4,.89,z];
    for(let i=0;i<20 && doors.nearby(clear)?.target;i++)doors.advance(.1,far);
    expect(doors.nearby(clear)?.fraction).toBeCloseTo(.85,6);
    doors.advance(.1,threshold);expect(doors.nearby(clear)?.target).toBe(true);
    expect(doors.nearby(clear)?.fraction).toBeCloseTo(1,6);
  });
});
