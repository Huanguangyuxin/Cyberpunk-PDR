import {describe,it,expect} from 'vitest';
import {keyboardStatus,doorStatus,ENTRY,NAV_CHANNEL,type NavigationStatus} from '../pdr-navigation-status';
const ready:NavigationStatus={channel:NAV_CHANNEL,kind:'status',collisionReady:true,admitted:1834,total:1834,
  firstPerson:true,freeMove:true,focusAcknowledged:true,keyboardAllowed:true,mouseLook:false,mouseLocked:false,grounded:true,position:[...ENTRY.eye]};
describe('navigation HUD truthful readiness',()=>{
  it('cannot promise input without canvas focus, collision adoption and a current source acknowledgement',()=>{
    expect(keyboardStatus(false,ready,true)).toContain('未接收');
    expect(keyboardStatus(true,ready,false)).toContain('等待场景');
    expect(keyboardStatus(true,{...ready,collisionReady:false},true)).toContain('碰撞加载');
    expect(keyboardStatus(true,{...ready,keyboardAllowed:false},true)).toContain('等待输入同步');
    expect(keyboardStatus(true,ready,true)).toContain('已就绪');
  });
  it('explains fixed viewpoints and defines an entrance spawn at human eye height',()=>{
    expect(keyboardStatus(true,{...ready,freeMove:false},true)).toContain('按 R 回门口');
    expect(ENTRY.eye).toEqual([0,1.64,-1.1]);
  });
});
describe('D189 phase 2 entrance door readout',()=>{
  const door={mounted:true,target:true,open:true,settled:true,angle:85*Math.PI/180,nearby:true};
  it('does not claim an open passage before the leaves are mounted',()=>{
    expect(doorStatus(null)).toContain('加载中');
    expect(doorStatus({...door,mounted:false})).toContain('加载中');
  });
  it('reports the settled state and the nearby interaction hint',()=>{
    expect(doorStatus(door)).toContain('已开启');
    expect(doorStatus(door)).toContain('按 F 关门');
    expect(doorStatus({...door,target:false,open:false,angle:0})).toContain('已关闭');
    expect(doorStatus({...door,target:false,open:false,angle:0})).toContain('按 F 开门');
  });
  it('identifies the nearby suite and explains why its open doorway must stay clear',()=>{
    expect(doorStatus({...door,label:'E01 包厢门',automatic:true,target:false,open:false}))
      .toBe('E01 包厢门：已关闭 · 靠近自动开启，离开自动关闭');
    expect(doorStatus({...door,label:'W04 包厢门',automatic:true,closingObstructed:true}))
      .toBe('W04 包厢门：已开启 · 通道敞开 · 靠近自动开启，离开自动关闭');
  });
  it('distinguishes an in-flight swing and stays readable from far away',()=>{
    expect(doorStatus({...door,target:false,open:false,settled:false,angle:1})).toContain('关闭中');
    expect(doorStatus({...door,nearby:false})).not.toContain('F');
    expect(doorStatus({...door,closingObstructed:true})).toContain('离开门扇范围');
  });
});
