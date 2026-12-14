import {resolve} from 'node:path';
export async function measureRoutes(page,worker,collision,report,out,guard){
  // Settle pointer lock at the entrance before positioning the first walk.
  await worker.evaluate(()=>globalThis.__pdrD189Calibration.resetPhysical([0,1.64,-14],0));
  await page.waitForTimeout(1800);
  const c=()=>worker.evaluate(()=>globalThis.__pdrD189Calibration.readNavigation().physical.position);
  report.walk=[];
  for(const [name,eye] of [['west',[-10.14,1.64,-23.57]],['east',[10.14,1.64,-23.57]],['bar',[8.23,1.64,-6.13]],['stage',[0,1.64,-31.47]]]){
    await worker.evaluate(p=>globalThis.__pdrD189Calibration.resetPhysical(p,0),eye);
    await page.waitForTimeout(1100);
    await guard.ready(name);
    const yaw=await worker.evaluate(()=>globalThis.__pdrD189Calibration.readNavigation().yaw);
    const start=await c();
    await worker.evaluate(trace=>{
      const ctx=GPUCanvasContext.prototype, original=ctx.getCurrentTexture, times=[],track=[];
      const nav=()=>globalThis.__pdrD189Calibration.readNavigation().physical;
      const blocked=nav().blockedTicks;
      let last;
      ctx.getCurrentTexture=function(...args){
        const texture=original.apply(this,args);
        if(texture.width>900 && texture!==last){times.push(performance.now());last=texture;
          if(trace){const r=nav();track.push([r.ticks,...r.position,r.blockedTicks-blocked])}}
        return texture;
      };
      globalThis.__stopRouteSample=()=>{ctx.getCurrentTexture=original;return {frameTimes:times,track,blockedTicks:nav().blockedTicks-blocked};};
    },process.env.PDR_COMBINED_WALK==='1');
    const now=Date.now();
    await page.keyboard.down('w');await page.waitForTimeout(1250);await page.keyboard.up('w');
    const elapsed=Date.now()-now;
    const {frameTimes,track,blockedTicks}=await worker.evaluate(()=>{
      const result=globalThis.__stopRouteSample();
      delete globalThis.__stopRouteSample;
      return result;
    });
    const intervals=frameTimes.slice(1).map((v,i)=>v-frameTimes[i]);
    const maxGapMs=intervals.length?Math.max(...intervals):null;
    await page.waitForTimeout(500);const finish=await c();
    const dz=start[2]-finish[2];
    const finalYaw=await worker.evaluate(()=>globalThis.__pdrD189Calibration.readNavigation().yaw);
    report.walk.push({name,eye,yaw,finalYaw,start,finish,elapsed,dz,frameTimes,maxGapMs,track,blockedTicks});
    console.log(name,dz);
    await page.screenshot({path:resolve(out,name+'.png')});
  }
  if(report.errors.length||collision.admitted!==256||report.walk.some(m=>m.dz<3.2||Math.abs(m.yaw)>.1||Math.abs(m.finalYaw)>.1))throw new Error('Inspect route failures');
}
