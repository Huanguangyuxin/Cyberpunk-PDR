import {expect, it, vi} from 'vitest';
import {Name} from '@forgeax/engine/scene';
import {MeshFilter} from '@forgeax/engine/render';
import {installCobaltFlow} from '../pdr-cobalt-flow';

// Fail the registry's range preparation, before it commits a new mesh revision.
async function failingFlow(code:string, expected:string) {
  const ok=<T>(value:T)=>({ok:true,value,unwrap:()=>value});
  const writeRange=vi.fn(()=>({ok:false,error:Object.assign(new Error(expected),{code,expected})}));
  const names=['Cobalt kiln cast modules','Y-layer flowing water','Y-layer clear glazing'];
  const slots=['Rear cobalt','Cavity water film','Low iron front glazing'];
  const world={
    query:()=>ok(names.map((value,i)=>({entity:i+1,get:(component:unknown)=>
      component===Name?{value}:component===MeshFilter?{assetHandle:i+1}:{materials:[4]}}))),
    get:()=>ok({materials:[4]}),set:()=>ok(undefined),
  };
  const registry={
    read:(id:number)=>ok({values:{},materialSlots:[{slotName:slots[id-1],defaultMaterial:4}]}),
    parseGuid:(guid:string)=>guid,load:async()=>ok(4),copy:()=>ok(4),release:()=>ok(undefined),
    update:()=>ok(undefined),create:()=>ok(5),writeRange,
  };
  const flow=await installCobaltFlow(world as unknown as Parameters<typeof installCobaltFlow>[0],
    registry as unknown as Parameters<typeof installCobaltFlow>[1],'water','glass');
  return {flow,writeRange};
}

it.each([
  ['asset-invalid-value','Array buffer allocation failed'],
  ['asset-budget-exceeded','range capture bytes'],
])('keeps the last good bubble mesh when range allocation fails with %s',async(code,expected)=>{
  const {flow,writeRange}=await failingFlow(code,expected);
  flow.setPhase(1);
  flow.setPhase(2);
  expect(writeRange).toHaveBeenCalledTimes(1);
  expect(flow.read(2)).toMatchObject({updates:0,allocationPaused:true});
});

it('reports malformed mesh writes to the caller',async()=>{
  const {flow}=await failingFlow('asset-invalid-value','invalid vertex range');
  expect(()=>flow.setPhase(1)).toThrow('invalid vertex range');
});
