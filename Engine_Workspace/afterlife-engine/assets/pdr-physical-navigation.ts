import {defineSystem, FixedTime, FixedUpdate, Update, type World, type EntityHandle} from '@forgeax/engine/ecs';
import {INPUT_SNAPSHOT_RESOURCE_KEY, type InputSnapshot} from '@forgeax/engine/input';
import {vec3} from '@forgeax/engine/math';
import {Name, Transform} from '@forgeax/engine/scene';
import {CharacterController, Collider, ColliderShapeValue, PhysicsSimulation, PhysicsSync, PhysicsWorldResource, RigidBody, RigidBodyTypeValue, type PhysicsWorld} from '@forgeax/engine/physics';

export const BODY = Object.freeze({height:1.75, radius:.28, halfHeight:.595, skin:.015,
  eyeHeight:1.64, step:.20, snap:.25, speed:3.2, runSpeed:5.6, jumpSpeed:5.0, gravity:18.0, maxFallSpeed:20.0});
export const centerAboveFeet = BODY.height/2 + BODY.skin;
const GROUND_CONTACT_PROBE_SPEED = -0.8;
const MAX_DROPPED_CATCHUP_STEPS = 6;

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

const ENTRANCE_HINGE_X = 1.032;
const ENTRANCE_HINGE_Z = 0.15;
const ENTRANCE_LEAF_LEN = 1.032;
const ENTRANCE_LEAF_HALF_THICK = 0.056;

type LeafHit = {t: number; na: number; nc: number};

function firstRectHit(
  a: number, c: number, da: number, dc: number,
  a0: number, a1: number, c0: number, c1: number, rad: number,
): LeafHit | undefined {
  let best: LeafHit | undefined;
  const record = (t: number, na: number, nc: number) => {
    if (t >= -1e-8 && t <= 1 && da * na + dc * nc < -1e-10 && (!best || t < best.t)) {
      best = {t: Math.max(0, t), na, nc};
    }
  };
  const clipVal = (v: number, lo: number, hi: number) => Math.max(lo, Math.min(hi, v));
  const oa = a - clipVal(a, a0, a1);
  const oc = c - clipVal(c, c0, c1);
  const dist = Math.hypot(oa, oc);
  if (dist < rad - 1e-7) {
    if (dist > 1e-8) record(0, oa / dist, oc / dist);
    else {
      const faces: [number, number, number][] = [
        [a - a0, -1, 0], [a1 - a, 1, 0], [c - c0, 0, -1], [c1 - c, 0, 1],
      ];
      const face = faces.reduce((p, q) => (p[0] < q[0] ? p : q));
      record(0, face[1], face[2]);
    }
    return best;
  }
  if (Math.abs(da) > 1e-10) {
    for (const [edge, n] of [[a0, -1], [a1, 1]] as const) {
      const t = (edge + n * rad - a) / da;
      const along = c + t * dc;
      if (along >= c0 && along <= c1) record(t, n, 0);
    }
  }
  if (Math.abs(dc) > 1e-10) {
    for (const [edge, n] of [[c0, -1], [c1, 1]] as const) {
      const t = (edge + n * rad - c) / dc;
      const along = a + t * da;
      if (along >= a0 && along <= a1) record(t, 0, n);
    }
  }
  const speed2 = da * da + dc * dc;
  if (speed2 > 1e-14) {
    for (const [ca, sa] of [[a0, -1], [a1, 1]] as const) {
      for (const [cc, sc] of [[c0, -1], [c1, 1]] as const) {
        const ra = a - ca;
        const rc = c - cc;
        const radial = ra * da + rc * dc;
        const disc = radial * radial - speed2 * (ra * ra + rc * rc - rad * rad);
        if (disc < 0) continue;
        const t = (-radial - Math.sqrt(disc)) / speed2;
        const na = (ra + t * da) / rad;
        const nc = (rc + t * dc) / rad;
        if (na * sa >= -1e-7 && nc * sc >= -1e-7) record(t, na, nc);
      }
    }
  }
  return best;
}

/**
 * Exact continuous 2D capsule-vs-OBB sweep collision against BOTH hinged
 * AFTERIMAGE glass entrance door leaves (`PDR/INNER_DOOR_W` & `PDR/INNER_DOOR_E`)
 * across ALL swing angles `doorAngle ∈ [0, 85°]` — preventing the player from
 * walking through the open glass door panes as well as the closed doorway!
 */
export function constrainHingedEntranceDoors(
  p: ArrayLike<number>,
  delta: [number, number, number],
  doorAngle: number,
) {
  const halfH = BODY.halfHeight + BODY.radius;
  if (p[1] + halfH < 0.02 || p[1] - halfH > 2.68) return;
  if (Math.abs(p[0]) > 2.5 && Math.abs(p[0] + delta[0]) > 2.5) return;
  if (Math.abs(p[2] - 0.65) > 2.5 && Math.abs(p[2] + delta[2] - 0.65) > 2.5) return;

  const rad = BODY.radius + BODY.skin;
  const halfLen = ENTRANCE_LEAF_LEN * 0.5;
  const cosA = Math.cos(doorAngle);
  const sinA = Math.sin(doorAngle);

  const leaves = [-1, 1].map(sign => {
    const hx = sign * ENTRANCE_HINGE_X;
    const hz = ENTRANCE_HINGE_Z;
    const ux = -sign * cosA;
    const uz = sinA;
    const nx = -uz;
    const nz = ux;
    return {mx: hx + halfLen * ux, mz: hz + halfLen * uz, ux, uz, nx, nz};
  });

  let x = p[0];
  let z = p[2];
  let dx = delta[0];
  let dz = delta[2];

  for (let pass = 0; pass < 3; pass++) {
    let earliest: {t: number; wx: number; wz: number} | undefined;
    for (const lf of leaves) {
      const rx = x - lf.mx;
      const rz = z - lf.mz;
      const a = rx * lf.ux + rz * lf.uz;
      const c = rx * lf.nx + rz * lf.nz;
      const da = dx * lf.ux + dz * lf.uz;
      const dc = dx * lf.nx + dz * lf.nz;
      const hit = firstRectHit(a, c, da, dc, -halfLen, halfLen, -ENTRANCE_LEAF_HALF_THICK, ENTRANCE_LEAF_HALF_THICK, rad);
      if (hit && (!earliest || hit.t < earliest.t)) {
        earliest = {
          t: hit.t,
          wx: hit.na * lf.ux + hit.nc * lf.nx,
          wz: hit.na * lf.uz + hit.nc * lf.nz,
        };
      }
    }
    if (!earliest) {
      x += dx;
      z += dz;
      break;
    }
    x += dx * earliest.t;
    z += dz * earliest.t;
    dx *= 1 - earliest.t;
    dz *= 1 - earliest.t;
    const inward = dx * earliest.wx + dz * earliest.wz;
    dx -= inward * earliest.wx;
    dz -= inward * earliest.wz;
    if (Math.hypot(dx, dz) < 1e-8) break;
  }

  delta[0] = x - p[0];
  delta[2] = z - p[2];
}

export function installPhysicalNavigation(world:World, initialEye:readonly number[],
  view:()=>{active:boolean;yaw:number;eyeHeight:number;camera:EntityHandle;suiteConstraint?:(position:ArrayLike<number>, delta:[number,number,number])=>void;entranceDoorAngle?:()=>number;doorBarrier?:DoorBarrier|null}) {
  const entity=world.spawn(
    {component:Name,data:{value:'PDR/first-person-capsule-1.75m'}},
    {component:Transform,data:{pos:[initialEye[0],initialEye[1]-BODY.eyeHeight+centerAboveFeet,initialEye[2]]}},
    {component:RigidBody,data:{type:RigidBodyTypeValue.kinematic,lockRotation:true}},
    {component:Collider,data:{shape:ColliderShapeValue.capsule,radius:BODY.radius,halfHeight:BODY.halfHeight}},
    {component:CharacterController,data:{offset:BODY.skin,maxSlopeClimbDeg:45,minSlopeSlideDeg:46,
      autoStepMaxHeight:BODY.step,autoStepMinWidth:.15,snapToGroundDist:BODY.snap}},
  ).unwrap();
  let velocityY=0,jumpPending=false,jumpHeld=false,jumps=0,landings=0,ticks=0;
  let airborneTicks=0,lastGroundedFeetY=initialEye[1]-BODY.eyeHeight,lastLandingSpeed=0;
  let groundAssistActive=true,gravityAligned=false;
  let lastDroppedSeconds=world.hasResource(FixedTime)?world.getResource(FixedTime).droppedSeconds:0;
  let pendingReset: number[]|null=null;
  let diagnostic:{right:number;forward:number;sprint:boolean;jump:boolean;remaining:number}|null=null;
  let lastInput={right:0,forward:0,sprint:false,jump:false},lastDelta=[0,0,0],lastSource='none';
  let blockedTicks=0;
  const trace:Record<string,unknown>[]=[];
  const setGroundAssist=(enabled:boolean)=>{
    if(groundAssistActive===enabled)return;
    groundAssistActive=enabled;
    world.set(entity,CharacterController,enabled
      ? {autoStepMaxHeight:BODY.step,snapToGroundDist:BODY.snap}
      : {autoStepMaxHeight:0,snapToGroundDist:0}).unwrap();
  };
  const syncWorldGravity=(pw:PhysicsWorld)=>{
    if(gravityAligned)return;
    pw.setGravity(vec3.create(0,-BODY.gravity,0));
    gravityAligned=true;
  };
  const reset=(eye:readonly number[],eyeHeight:number)=>{
    pendingReset=[eye[0],eye[1]-eyeHeight+centerAboveFeet,eye[2]];
    velocityY=0;jumpPending=false;jumpHeld=false;diagnostic=null;airborneTicks=0;
    lastGroundedFeetY=eye[1]-eyeHeight;
    setGroundAssist(true);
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
  const stepController=(dt:number, v:ReturnType<typeof view>, pw:PhysicsWorld)=>{
    syncWorldGravity(pw);
    if(pendingReset){pw.teleport(entity,vec3.create(pendingReset[0],pendingReset[1],pendingReset[2]));pendingReset=null;}
    let controls=lastInput;
    if(diagnostic&&diagnostic.remaining>0){controls=diagnostic;diagnostic.remaining--;
      if(diagnostic.jump){jumpPending=true;diagnostic.jump=false;lastSource='engine-diagnostic';}}
    else if(diagnostic)diagnostic=null;
    const wasGrounded=world.get(entity,CharacterController).unwrap().grounded;
    const preFeetY=world.get(entity,Transform).unwrap().pos[1]-centerAboveFeet;
    const jumpTriggered=jumpPending&&wasGrounded&&velocityY<=0;
    if(jumpTriggered){velocityY=BODY.jumpSpeed;jumps++;lastGroundedFeetY=preFeetY;}
    jumpPending=false;
    const airborne=jumpTriggered||!wasGrounded||velocityY>0;
    setGroundAssist(!airborne);
    let verticalDelta:number;
    if(!airborne){
      velocityY=0;
      verticalDelta=GROUND_CONTACT_PROBE_SPEED*dt;
    }else{
      verticalDelta=velocityY*dt-.5*BODY.gravity*dt*dt;
      velocityY=Math.max(-BODY.maxFallSpeed,velocityY-BODY.gravity*dt);
    }
    const motion=horizontalIntent(controls.right,controls.forward,v.yaw);
    const speed=controls.sprint?BODY.runSpeed:BODY.speed;
    const desired:[number,number,number]=[motion.x*speed*dt,verticalDelta,motion.z*speed*dt];
    // D189 phase 2: while the inner door is shut, do not let the capsule
    // cross its plane from either side. Clamp the INTENT rather than the
    // result, so the native Rapier3D solver still owns the final motion and
    // gravity / ground snap / autostep behave exactly as before.
    v.suiteConstraint?.(world.get(entity,Transform).unwrap().pos,desired);
    if (v.entranceDoorAngle) {
      constrainHingedEntranceDoors(world.get(entity,Transform).unwrap().pos, desired, v.entranceDoorAngle());
    }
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
    const postFeetY=world.get(entity,Transform).unwrap().pos[1]-centerAboveFeet;
    if(!grounded||velocityY>0){
      airborneTicks++;
    } else {
      const heightDelta=Math.abs(postFeetY-lastGroundedFeetY);
      if(!wasGrounded&&(airborneTicks>=3||heightDelta>=0.16||velocityY<-1.0)){
        lastLandingSpeed=Math.max(Math.abs(velocityY),Math.sqrt(2*BODY.gravity*Math.max(0.08,heightDelta)));
        landings++;
      }
      if(velocityY<0)velocityY=0;
      airborneTicks=0;
      lastGroundedFeetY=postFeetY;
      setGroundAssist(true);
    }
    // A ceiling may stop ascent; never keep pressing an upward velocity into it.
    if(verticalDelta>0&&actual[1]<verticalDelta*.2)velocityY=Math.min(0,velocityY);
    if(Math.hypot(desired[0],desired[2])>.001&&Math.hypot(actual[0],actual[2])<Math.hypot(desired[0],desired[2])*.3)blockedTicks++;
    const p=world.get(entity,Transform).unwrap().pos;
    world.set(v.camera,Transform,{pos:[p[0],p[1]-centerAboveFeet+v.eyeHeight,p[2]]}).unwrap();
    ticks++;
    if(ticks%3===0){trace.push({tick:ticks,p:Array.from(p),feetY:p[1]-centerAboveFeet,grounded,
      vy:velocityY,desired,actual:Array.from(actual),source:lastSource});if(trace.length>1200)trace.shift();}
  };
  const walkSystem=defineSystem({name:'cyberpunk-physical-first-person',queries:[],
    after:[PhysicsSync],before:[PhysicsSimulation],fn:()=>{
      const v=view();if(!v.active||!world.hasResource(PhysicsWorldResource))return;
      const pw=world.getResource(PhysicsWorldResource);if(!pw.hasBody(entity))return;
      stepController(world.getResource(FixedTime).delta,v,pw);
    }});
  // Real wall-clock gravity & movement alignment on heavy WebGPU frames (<15 FPS):
  // FixedTime caps FixedUpdate at maxStepsPerUpdate=4 (66.7 ms) and records the excess
  // in FixedTime.droppedSeconds. Replay those exact 1/60 s substeps in the same frame
  // so jumping gravity and walking speed stay 1:1 aligned with real time at any FPS.
  const catchupSystem=defineSystem({name:'cyberpunk-physical-first-person-catchup',queries:[],
    after:[FixedUpdate],fn:()=>{
      if(!world.hasResource(FixedTime))return;
      const ft=world.getResource(FixedTime);
      const dropped=ft.droppedSeconds-lastDroppedSeconds;
      lastDroppedSeconds=ft.droppedSeconds;
      if(dropped<=1e-6)return;
      const v=view();if(!v.active||!world.hasResource(PhysicsWorldResource))return;
      const pw=world.getResource(PhysicsWorldResource);if(!pw.hasBody(entity))return;
      const extraSteps=Math.min(MAX_DROPPED_CATCHUP_STEPS,Math.round(dropped/ft.delta));
      for(let i=0;i<extraSteps;i++)stepController(ft.delta,v,pw);
    }});
  world.addSystem(FixedUpdate,walkSystem).unwrap();
  world.addSystem(Update,catchupSystem).unwrap();
  return {entity,sample,reset,read,position,
    motionSnapshot:()=>{const p=position();return {position:p,feetY:p[1]-centerAboveFeet,grounded:world.get(entity,CharacterController).unwrap().grounded,sprint:lastInput.sprint,jumps,landings,lastLandingSpeed};},
    clearInput:()=>{lastInput={right:0,forward:0,sprint:false,jump:false};jumpPending=false;jumpHeld=false;},
    requestJump:()=>{jumpPending=true;lastSource='engine-diagnostic';},
    // Explicit diagnostic intent uses this SAME fixed system and native solver, never teleports per step.
    diagnostic:(right:number,forward:number,ticks:number,jump=false,sprint=false)=>{
      diagnostic={right,forward,remaining:Math.min(1800,Math.max(1,Math.floor(ticks))),jump,sprint};
    },
    clearTrace:()=>{trace.length=0;blockedTicks=0;jumps=0;landings=0;lastLandingSpeed=0;},
    dispose:()=>{
      if(gravityAligned&&world.hasResource(PhysicsWorldResource))world.getResource(PhysicsWorldResource).setGravity(vec3.create(0,-9.81,0));
      world.removeSystem(Update,catchupSystem).unwrap();
      world.removeSystem(FixedUpdate,walkSystem).unwrap();
      world.despawn(entity).unwrap();
    },
  };
}
