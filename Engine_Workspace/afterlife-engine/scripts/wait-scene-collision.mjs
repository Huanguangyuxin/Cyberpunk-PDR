// Poll the same worker resource used by the first-person controller. Worker
// contexts can disappear during a reload; never reuse a previous page's status.
export async function waitForSceneCollision(page,timeoutMs=160000){
  const deadline=Date.now()+timeoutMs;
  let last=null;
  while(Date.now()<deadline){
    if(page.isClosed())throw Error('Page closed before collision became ready');
    const fatal=page.locator('#forgeax-fatal');
    if(await fatal.isVisible())throw Error((await fatal.innerText()).slice(-3500));
    for(const worker of page.workers()){
      const collision=await worker.evaluate(()=>{
        const state=globalThis.__pdrD189Calibration?.readCollision?.();
        if(!state)return null;
        return {ready:state.ready,admitted:state.admitted,expected:state.expected,pending:state.pending};
      }).catch(error=>{
        if(/closed|destroyed|detached/i.test(error.message))return null;
        throw error;
      });
      if(!collision)continue;
      last=collision;
      if(collision.ready===true && Number.isSafeInteger(collision.expected) &&
          collision.expected>0 && collision.admitted===collision.expected && collision.pending===0)
        return {worker,collision};
    }
    await page.waitForTimeout(300);
  }
  throw Error('Timed out waiting for all physical collision bodies; last worker status '+JSON.stringify(last));
}
