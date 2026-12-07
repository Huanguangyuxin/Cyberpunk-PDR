import {describe,it,expect} from 'vitest';
import {createWorldContext, World} from '@forgeax/engine/ecs';
import {Collider, ColliderShapeValue, PhysicsWorldResource, type PhysicsWorld} from '@forgeax/engine/physics';
import rapier3d from '@forgeax/engine/physics-rapier3d';
import {Name, Transform} from '@forgeax/engine/scene';
import {BODY,horizontalIntent,installPhysicalNavigation,isSolidMesh,shouldMouseLook} from '../pdr-physical-navigation';
import {WALK} from '../pdr-navigation';

describe('physical inspection input and collision policy',()=>{
  it('turns with a locked mouse without holding RMB; unlocked hover cannot turn',()=>{
    expect(shouldMouseLook({pointerLocked:true,button:()=>false})).toBe(true);
    expect(shouldMouseLook({pointerLocked:false,button:()=>true})).toBe(true);
    expect(shouldMouseLook({pointerLocked:false,button:()=>false})).toBe(false);
  });
  it('has genuine opposite strafing at arbitrary camera yaw without diagonal acceleration',()=>{
    for(const yaw of [0,.7,Math.PI/2,Math.PI]){
      const a=horizontalIntent(-1,0,yaw),d=horizontalIntent(1,0,yaw),w=horizontalIntent(0,1,yaw);
      expect(a.x).toBeCloseTo(-d.x);expect(a.z).toBeCloseTo(-d.z);
      expect(d.x*w.x+d.z*w.z).toBeCloseTo(0);
      const diagonal=horizontalIntent(1,1,yaw);expect(Math.hypot(diagonal.x,diagonal.z)).toBeCloseTo(1);
    }
  });
  it('keeps real walls, railings, stair treads, all furniture while excluding non-solid overlays',()=>{
    for(const n of ['WALL_EAST','STAIR_MAIN_MEZZ/flight_1_lower_east/tread-01',
      'STAIR_MAIN_MEZZ/handrail','BAR-S01/seat','SOC-C01-1/leg','WATER_INNER_CURB'])expect(isSolidMesh(n)).toBe(true);
    for(const n of ['CALIB/CUBE_1M','LASER-01/SIMULATED_RAY_08','WATER_SURFACE','V4_BACKBAR_BTL_LIQ_01','GRAPHIC_STAGE_WALLPAPER/print','FIX_ROOF_LIGHT_BANDS','FIX_SOFFIT_PENDANTS','BAR_CANOPY',
      'STAGE_MOVING_HEAD_3','STAGE_MOVING_HEAD_4','ARCH_FLOOR_INLAY'])expect(isSolidMesh(n)).toBe(false);
    expect(2*(BODY.radius+BODY.halfHeight)).toBeCloseTo(1.75);
    expect(BODY.step).toBeGreaterThan(.1625);expect(BODY.step).toBeLessThan(.30);
    expect(BODY.speed).toBe(3.2);
    expect(BODY.runSpeed).toBe(5.6);
    expect(BODY.gravity).toBe(18.0);
    expect(BODY.jumpSpeed).toBe(5.0);
    expect(WALK.speed).toBe(BODY.speed);
    expect(WALK.sprintSpeed).toBe(BODY.runSpeed);
    expect(WALK.gravity).toBe(BODY.gravity);
    expect(WALK.jumpSpeed).toBe(BODY.jumpSpeed);
  });

  it('aligns Rapier3D world gravity, brisk 3.2/5.6 m/s walking, and wall-clock jump arc across 60 Hz and 10 Hz',async()=>{
    const world=new World();
    const ctx=await createWorldContext(world,[rapier3d]);
    try {
      world.spawn(
        {component:Name,data:{value:'Floor'}},
        {component:Transform,data:{pos:[0,-0.5,0]}},
        {component:Collider,data:{shape:ColliderShapeValue.cuboid,halfExtents:[80,0.5,80]}},
      ).unwrap();
      const cam=world.spawn({component:Name,data:{value:'Cam'}},{component:Transform,data:{pos:[0,1.64,0]}}).unwrap();
      const nav=installPhysicalNavigation(world,[0,1.64,0],()=>({active:true,yaw:0,eyeHeight:1.64,camera:cam}));

      for(let i=0;i<12;i++)world.update(1/60).unwrap();
      const pw=world.getResource(PhysicsWorldResource) as PhysicsWorld & {currentGravity?:{x:number;y:number;z:number}};
      expect(pw.currentGravity?.y).toBeCloseTo(-BODY.gravity,5);

      // 1) 60 Hz jump: apex = v0^2 / (2g) ≈ 0.694 m, airborne ≈ 0.556 s, clean zero-snap touchdown
      nav.clearTrace();
      nav.requestJump();
      let peak60=0,airborne60=0;
      for(let i=1;i<=45;i++){
        world.update(1/60).unwrap();
        const r=nav.read();
        peak60=Math.max(peak60,r.feetY);
        if(!r.grounded)airborne60+=1/60;
      }
      expect(peak60).toBeCloseTo(BODY.jumpSpeed**2/(2*BODY.gravity),2);
      expect(airborne60).toBeGreaterThan(0.50);
      expect(airborne60).toBeLessThan(0.60);
      expect(nav.read().grounded).toBe(true);
      expect(Math.abs(nav.read().feetY)).toBeLessThan(0.002);
      expect(nav.read().landings).toBe(1);

      // 2) 10 Hz heavy-frame jump (100 ms/frame): wall-clock landing time & walk distance stay aligned with 60 Hz!
      nav.reset([0,1.64,0],1.64);
      for(let i=0;i<6;i++)world.update(1/60).unwrap();
      nav.clearTrace();
      nav.diagnostic(0,1,60,true,false);
      let peak10=0,landedWallSec10=0;
      for(let f=1;f<=10;f++){
        world.update(0.10).unwrap();
        const r=nav.read();
        peak10=Math.max(peak10,r.feetY);
        if(r.grounded&&landedWallSec10===0&&f>=2)landedWallSec10=f*0.10;
      }
      expect(peak10).toBeGreaterThan(0.65);
      expect(peak10).toBeLessThan(0.73);
      expect(landedWallSec10).toBeCloseTo(0.60,2); // lands on the very first 100 ms frame >= 0.556 s!
      expect(nav.read().position[2]).toBeCloseTo(-BODY.speed*1.0,2); // 3.20 m walked in 1.00 s wall-clock even at 10 FPS!

      // 3) Shift sprint speed = 5.60 m/s
      nav.reset([0,1.64,0],1.64);
      for(let i=0;i<4;i++)world.update(1/60).unwrap();
      nav.diagnostic(0,1,60,false,true);
      for(let i=0;i<60;i++)world.update(1/60).unwrap();
      expect(nav.read().position[2]).toBeCloseTo(-BODY.runSpeed*1.0,2);
    } finally {
      await ctx.fiber.dispose();
    }
  });
});
