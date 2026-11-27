import {defineSystem, FixedTime, FixedUpdate, type World, type EntityHandle} from '@forgeax/engine/ecs';
import {INPUT_SNAPSHOT_RESOURCE_KEY, type InputSnapshot} from '@forgeax/engine/input';
import {vec3} from '@forgeax/engine/math';
import {Name, Transform} from '@forgeax/engine/scene';
import {CharacterController, Collider, ColliderShapeValue, PhysicsSimulation, PhysicsSync, PhysicsWorldResource, RigidBody, RigidBodyTypeValue} from '@forgeax/engine/physics';

export const BODY = Object.freeze({height:1.75, radius:.28, halfHeight:.595, skin:.015,
  eyeHeight:1.64, step:.20, snap:.25, speed:1.4, runSpeed:2.8, jumpSpeed:4.2, gravity:9.81});
export const centerAboveFeet = BODY.height/2 + BODY.skin;

// Original imported meshes retained for authored switch states or fixture anchoring.
// Their obsolete projections must not create static bodies in front of the installed finishes.
const retiredColliderMeshes = new Set([
  'FIX_ROOF_LIGHT_BANDS', 'FIX_SOFFIT_PENDANTS', 'BAR_CANOPY',
  'STAGE_MOVING_HEAD_3', 'STAGE_MOVING_HEAD_4', 'ARCH_FLOOR_INLAY',
]);

// Keep actual solid geometry, including stair treads/railings and every furniture part.
// Calibration overlays, projected laser rays, water and printed decals are not solids.
export function isSolidMesh(name:string): boolean {
  return !retiredColliderMeshes.has(name) && !name.startsWith('CALIB/') && !name.includes('SIMULATED_RAY') &&
    name !== 'WATER_SURFACE' && !name.includes('_BTL_LIQ_') && !name.startsWith('GRAPHIC_') &&
    !/POSTER_(OVERLAYER|REMNANT|TAPE)|_PRINT_FACE|DECAL/i.test(name);
}
export function horizontalIntent(right:number,forward:number,yaw:number) {
  const n=Math.max(1,Math.hypot(right,forward));
  return {x:(Math.cos(yaw)*right-Math.sin(yaw)*forward)/n,
    z:(-Math.sin(yaw)*right-Math.cos(yaw)*forward)/n};
}
export function shouldMouseLook(input: Pick<InputSnapshot['mouse'],'pointerLocked'|'button'>) {
  return input.pointerLocked || input.button(2);
}

/** Native Rapier is the only displacement/collision authority. Camera follows the capsule. */
/** Closed-door kinematic barrier for the D189 phase-2 AFTERIMAGE inner door.
 *  The leaves are deliberately not trimesh colliders (the swing would have to
 *  rebuild a body every frame), so the controller clamps its own horizontal
 *  intent instead. `halfWidth` confines the barrier to the real wall opening;
 *  `clearance` is the capsule radius plus a little skin. Pass null when the
 *  door is open so the hall -> ring passage stays completely walkable. */
export interface DoorBarrier {z:number;halfWidth:number;clearance:number}

export function installPhysicalNavigation(world:World, initialEye:readonly number[],
  view:()=>{active:boolean;yaw:number;eyeHeight:number;camera:EntityHandle;suiteConstraint?:(position:ArrayLike<number>, delta:[number,number,number])=>void;doorBarrier?:DoorBarrier|null}) {
  const entity=world.spawn(
    {component:Name,data:{value:'PDR/first-person-capsule-1.75m'}},
    {component:Transform,data:{pos:[initialEye[0],initialEye[1]-BODY.eyeHeight+centerAboveFeet,initialEye[2]]}},
    {component:RigidBody,data:{type:RigidBodyTypeValue.kinematic,lockRotation:true}},
    {component:Collider,data:{shape:ColliderShapeValue.capsule,radius:BODY.radius,halfHeight:BODY.halfHeight}},
    {component:CharacterController,data:{offset:BODY.skin,maxSlopeClimbDeg:45,minSlopeSlideDeg:46,
      autoStepMaxHeight:BODY.step,autoStepMinWidth:.15,snapToGroundDist:BODY.snap}},
  ).unwrap();
  let velocityY=0,jumpPending=false,jumpHeld=false,jumps=0,landings=0,ticks=0;
  let pendingReset: number[]|null=null;
  let diagnostic:{right:number;forward:number;sprint:boolean;jump:boolean;remaining:number}|null=null;
  let lastInput={right:0,forward:0,sprint:false,jump:false},lastDelta=[0,0,0],lastSource='none';
  let blockedTicks=0;
  const trace:Record<string,unknown>[]=[];
  const reset=(eye:readonly number[],eyeHeight:number)=>{
    pendingReset=[eye[0],eye[1]-eyeHeight+centerAboveFeet,eye[2]];
    velocityY=0;jumpPending=false;jumpHeld=false;diagnostic=null;
  };
  const sample=(input:InputSnapshot)=>{
    lastInput={right:Number(input.keyboard.downCode('KeyD'))-Number(input.keyboard.downCode('KeyA')),
      forward:Number(input.keyboard.downCode('KeyW'))-Number(input.keyboard.downCode('KeyS')),
      sprint:input.keyboard.downCode('ShiftLeft')||input.keyboard.downCode('ShiftRight'),
      jump:input.keyboard.downCode('Space')||input.keyboard.justPressedCode('Space')};
    if(lastInput.jump&&!jumpHeld) {jumpPending=true;lastSource='keyboard-Space';}
    jumpHeld=lastInput.jump;
  };
  const position=()=>world.get(entity,Transform).unwrap().pos;
  const read=()=>{
    const p=Array.from(position());
    const grounded=world.get(entity,CharacterController).unwrap().grounded;
    const physics=world.hasResource(PhysicsWorldResource)?world.getResource(PhysicsWorldResource):null;
    return {backend:'ForgeaX native Rapier3D',ready:physics?.hasBody(entity)??false,entity,
      body:BODY,position:p,feetY:p[1]-centerAboveFeet,grounded,velocityY,jumps,landings,ticks,
      blockedTicks,lastInput:{...lastInput},lastDelta:[...lastDelta],lastSource,
      surface:'native triangle-mesh collision; no floor sampler',trace:trace.slice()};
  };
  const walkSystem=defineSystem({name:'cyberpunk-physical-first-person',queries:[],
    after:[PhysicsSync],before:[PhysicsSimulation],fn:()=>{
      const v=view();if(!v.active||!world.hasResource(PhysicsWorldResource))return;
      const pw=world.getResource(PhysicsWorldResource);if(!pw.hasBody(entity))return;
      const dt=world.getResource(FixedTime).delta;
      if(pendingReset){pw.teleport(entity,vec3.create(pendingReset[0],pendingReset[1],pendingReset[2]));pendingReset=null;}
      let controls=lastInput;
      if(diagnostic&&diagnostic.remaining>0){controls=diagnostic;diagnostic.remaining--;
        if(diagnostic.jump){jumpPending=true;diagnostic.jump=false;lastSource='engine-diagnostic';}}
      else if(diagnostic)diagnostic=null;
      const wasGrounded=world.get(entity,CharacterController).unwrap().grounded;
      if(jumpPending&&wasGrounded){velocityY=BODY.jumpSpeed;jumps++;}
      jumpPending=false;
      if(wasGrounded&&velocityY<0)velocityY=0;
      const verticalDelta=velocityY*dt-.5*BODY.gravity*dt*dt;
      velocityY-=BODY.gravity*dt;
      const motion=horizontalIntent(controls.right,controls.forward,v.yaw);
      const speed=controls.sprint?BODY.runSpeed:BODY.speed;
      const desired:[number,number,number]=[motion.x*speed*dt,verticalDelta,motion.z*speed*dt];
      // D189 phase 2: while the inner door is shut, do not let the capsule
      // cross its plane from either side. Clamp the INTENT rather than the
      // result, so the native Rapier3D solver still owns the final motion and
      // gravity / ground snap / autostep behave exactly as before.
      v.suiteConstraint?.(world.get(entity,Transform).unwrap().pos,desired);
      const barrier=v.doorBarrier;
      if(barrier){
        const from=world.get(entity,Transform).unwrap().pos;
        if(Math.abs(from[0])<barrier.halfWidth){
          const side=from[2]<barrier.z?-1:1;
          const limit=barrier.z+side*barrier.clearance;
          if(side<0&&desired[2]>0&&from[2]+desired[2]>limit)
            desired[2]=Math.max(0,limit-from[2]);
          else if(side>0&&desired[2]<0&&from[2]+desired[2]<limit)
            desired[2]=Math.min(0,limit-from[2]);
        }
      }
      const actual=pw.moveAndSlide(entity,vec3.create(...desired));lastDelta=Array.from(actual);
      const grounded=world.get(entity,CharacterController).unwrap().grounded;
      if(grounded&&velocityY<0){velocityY=0;if(!wasGrounded)landings++;}
      // A ceiling may stop ascent; never keep pressing an upward velocity into it.
      if(verticalDelta>0&&actual[1]<verticalDelta*.2)velocityY=Math.min(0,velocityY);
      if(Math.hypot(desired[0],desired[2])>.001&&Math.hypot(actual[0],actual[2])<Math.hypot(desired[0],desired[2])*.3)blockedTicks++;
      const p=world.get(entity,Transform).unwrap().pos;
      world.set(v.camera,Transform,{pos:[p[0],p[1]-centerAboveFeet+v.eyeHeight,p[2]]}).unwrap();
      ticks++;
      if(ticks%3===0){trace.push({tick:ticks,p:Array.from(p),feetY:p[1]-centerAboveFeet,grounded,
        vy:velocityY,desired,actual:Array.from(actual),source:lastSource});if(trace.length>1200)trace.shift();}
    }});
  world.addSystem(FixedUpdate,walkSystem).unwrap();
  return {entity,sample,reset,read,position,
    clearInput:()=>{lastInput={right:0,forward:0,sprint:false,jump:false};jumpPending=false;jumpHeld=false;},
    requestJump:()=>{jumpPending=true;lastSource='engine-diagnostic';},
    // Explicit diagnostic intent uses this SAME fixed system and native solver, never teleports per step.
    diagnostic:(right:number,forward:number,ticks:number,jump=false,sprint=false)=>{
      diagnostic={right,forward,remaining:Math.min(1800,Math.max(1,Math.floor(ticks))),jump,sprint};
    },
    clearTrace:()=>{trace.length=0;blockedTicks=0;jumps=0;landings=0;},
    dispose:()=>{world.removeSystem(FixedUpdate,walkSystem).unwrap();world.despawn(entity).unwrap();},
  };
}
