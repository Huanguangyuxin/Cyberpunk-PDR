import test from 'node:test';
import assert from 'node:assert/strict';
import {waitForSceneCollision} from './wait-scene-collision.mjs';

test('accepts only a nonempty, fully admitted physics roster after worker startup',async()=>{
  const roster={ready:true,admitted:283,expected:283,pending:0};
  const states=[null,{...roster,expected:0,admitted:0},{...roster,pending:1},
    {...roster,admitted:282},{...roster,ready:false},roster];
  let tick=0;
  const worker={evaluate:async()=>states[tick]};
  const page={isClosed:()=>false,workers:()=>tick===0?[]:[worker],
    locator:()=>({isVisible:async()=>false}),waitForTimeout:async()=>{tick++;}};
  const result=await waitForSceneCollision(page,500);
  assert.equal(result.worker,worker);
  assert.deepEqual(result.collision,roster);
  assert.equal(tick,states.length-1);
});

test('surfaces a fatal startup message without waiting for a missing worker',async()=>{
  const page={isClosed:()=>false,locator:()=>({isVisible:async()=>true,innerText:async()=>'Engine startup failed'})};
  await assert.rejects(waitForSceneCollision(page,1000),/Engine startup failed/);
});
