import {readFileSync} from 'node:fs';
import {expect, it} from 'vitest';
import {SAPPHIRE_FOYER_SOLID_COLLIDERS} from '../pdr-step2-sapphire-foyer';
import {collisionSourceNames} from '../pdr-newlayout-collision-names';

type Primitive = {indices: number; material: number};
type Mesh = {name: string; primitives: Primitive[]};
const cases = [
  ['PDR-Step2-Sapphire-Foyer', 33, /^SF_BRIDGE_TRUSS_mesh$/, 24000],
  ['D189-Hall-Fittings', 24, /^Fan blade /, 4500],
  ['D189-Stage-Side-Booth', 5, /^D189 Stage Side Booth Module$/, 26000],
  ['PDR-R8-Bar-Stool', 0, /^R8_Tailored_Swivel_Stool$/, 8500],
] as const;

for (const [name, maps, pattern, max] of cases) {
  it(name + ' keeps the installed texture set and triangle budget', () => {
    const url = new URL('../'+name+'.glb', import.meta.url);
    const glb = readFileSync(url);
    const doc = JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)));
    const meta = JSON.parse(readFileSync(new URL(url.href+'.meta.json'),'utf8'));
    expect(meta.importSettings).toMatchObject({compressionMode:'uastc',mipmap:true});
    expect(doc.images?.length ?? 0).toBe(maps);
    expect(meta.subAssets.filter((a:{kind:string})=>a.kind==='texture')).toHaveLength(maps);
    const objects: Mesh[] = doc.meshes.filter((m:Mesh)=>pattern.test(m.name));
    expect(objects).toHaveLength(name==='D189-Hall-Fittings'?3:1);
    const geometry = objects.flatMap(m=>m.primitives);
    const faces = geometry.reduce((sum,p)=>sum+doc.accessors[p.indices].count/3,0);
    expect(faces).toBeGreaterThan(0);
    expect(faces).toBeLessThanOrEqual(max);
    const slots=geometry.map(p=>doc.materials[p.material].name);
    if(name==='PDR-R8-Bar-Stool') {
      expect(slots).toEqual(['M_STEEL_BLACK','M_CHROME','M_LEATHER_WINE']);
      expect(meta.subAssets.filter((a:{kind:string})=>a.kind==='sampler')).toHaveLength(0);
    }
    if(name==='D189-Hall-Fittings') expect(slots).toContain('Warm recessed marker');
    if(name==='D189-Stage-Side-Booth') expect(slots).toEqual(expect.arrayContaining(['HTB_Charcoal_Leather','HTB_Oxblood_Leather']));
  });
}
it('keeps the bridge hardware out of the trimesh roster',()=>{
  expect([...SAPPHIRE_FOYER_SOLID_COLLIDERS,...collisionSourceNames]).not.toContain('SF_BRIDGE_TRUSS');
  expect(SAPPHIRE_FOYER_SOLID_COLLIDERS).toContain('SF_BRIDGE_BALUSTRADE');
});
