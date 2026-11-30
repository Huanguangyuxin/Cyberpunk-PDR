import {describe,expect,it,vi} from 'vitest';
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import {loadFixtureMeshes} from '../pdr-fixtures-d051';

function fixture(indices:number[]) {
  const result=<T>(value:T)=>({unwrap:()=>value});
  const mesh={
    materialSlots:[{slotName:'retired'}, {slotName:'scan face',defaultMaterial:'scan'}, {slotName:'rim',defaultMaterial:'rim'}],
    submeshes:indices.map(materialSlot=>({materialSlot})),
  };
  const registry={
    parseGuid:(guid:string)=>guid,
    load:vi.fn(async(guid:string)=>result(({chip:10,scan:21,rim:22} as Record<string,number>)[guid])),
    read:()=>result(mesh),
    release:vi.fn(()=>result(undefined)),
  };
  return {registry,assets:registry as unknown as AssetRegistry};
}

describe('imported fixtures with retired material slots',()=>{
  it('preserves live submesh indices when an unused leading slot has been retired',async()=>{
    const {assets,registry}=fixture([1,2]);
    const set=await loadFixtureMeshes(assets,['chip']);
    expect(set.rows[0].materials).toEqual([21,21,22]);
    set.dispose();
    expect(registry.release.mock.calls.flat()).toEqual([10,21,22]);
  });
  it('rejects a used empty slot and releases the partially loaded mesh',async()=>{
    const {assets,registry}=fixture([0,1]);
    await expect(loadFixtureMeshes(assets,['chip'])).rejects.toThrow('uses empty material slot 0');
    expect(registry.release).toHaveBeenCalledWith(10);
  });
});
