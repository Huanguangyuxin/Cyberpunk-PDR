from pathlib import Path
import os
S=Path(os.environ['S'])/'assets'
def read(name):
 global file
 file=name+'.ts'
 return (Path('assets')/file).read_text()
def write(s):
 (S/file).write_text(s)
s=read('pdr-botanical-motion')
i=s.rindex('/**',0,s.index('export function deformBotanical'))
s=s[:i]+"""// UV1 is immutable on each donor. Both phase variants share its double-precision weights.
function windWeights(uv: Float32Array) {
  const w = new Float64Array(7 * (uv.length >> 1));
  for (let i = 0, k = 0; i < uv.length; i += 2, k += 7) {
    const s = uv[i];
    if (s <= .0005) continue;
    w[k] = Math.pow(s, 1.85);
    w[k+1] = Math.cos(1.55*s);
    w[k+2] = Math.sin(1.55*s);
    w[k+3] = Math.cos(2.35*s);
    w[k+4] = Math.sin(2.35*s);
    w[k+5] = Math.pow(s, 1.15);
    w[k+6] = 1.85 * Math.pow(s, .85);
  }
  return w;
}

function windState(weights: Float64Array) {
  return {weights, fSin1: new Float32Array(32), fCos1: new Float32Array(32),
    fSin2: new Float32Array(32), fCos2: new Float32Array(32), fFlutBase: new Float32Array(32)};
}

"""+s[i:]
s=s.replace('  elapsed: number,\n): number {','  elapsed: number,\n  state = windState(windWeights(uv1)),\n): number {')
s=s[:s.index('  const fSin1 = new')]+"""  const {weights,fSin1,fCos1,fSin2,fCos2,fFlutBase} = state;
"""+s[s.index('  for (let f = 0; f < 32;'):];s=s[:s.index('    const bendW =')]+"""    const k = v * 7;
    const bendW = weights[k];
    const cLag1 = weights[k+1], sLag1 = weights[k+2];
"""+s[s.index('    const sinTheta1 ='):]
s=s[:s.index('    const lag2 =')]+"""    const cLag2 = weights[k+3], sLag2 = weights[k+4];
"""+s[s.index('    const sinTheta2 ='):]
s=s.replace('const sFlut = Math.pow(s, 1.15)','const sFlut = weights[k+5]').replace('const slopeScale = 1.85 * Math.pow(s, 0.85)','const slopeScale = weights[k+6]').replace('maxDisp;', 'maxDisp;')
for a in ['d','n','t']:
 x,y,z=[a+b for b in 'xyz']
 s=s.replace(f'Math.hypot({x}, {y}, {z})', f'Math.sqrt({x}*{x} + {y}*{y} + {z}*{z})' if a!='d' else 'dx*dx + dy*dy + dz*dz')
s=s.replace('maxDisp =','maxDispSq =').replace('dispMag','dispSq').replace('> maxDisp)', '> maxDispSq)').replace('return maxDisp;', 'return Math.sqrt(maxDispSq);')
s=s.replace('interface RuntimeDeformVariant {',"""type WindWrite = {attribute: 'position' | 'normal' | 'tangent'; first: number; values: Float32Array};
interface RuntimeDeformVariant {
  readonly state: ReturnType<typeof windState>;
  readonly writes: [WindWrite, ...WindWrite[]];
  readonly footprints: [number,number,number,number][];""")
s=s.replace('      for (const variantIdx','      const weights = windWeights(uv1);\n      for (const variantIdx').replace('          placements: [],',"""          placements: [], footprints: [], state: windState(weights),
          writes: [
            {attribute: 'position', first: 0, values: outPos},
            {attribute: 'normal', first: 0, values: outNorm},
            ...(outTan ? [{attribute: 'tangent' as const, first: 0, values: outTan}] : []),
          ],""").replace('    const MAX_BREEZE',"""    for (const v of variantList) {
      for (const [x,,z] of v.placements) v.footprints.push([x-.95,x+.95,z-.95,z+.95]);
    }
    const MAX_BREEZE""").replace('[px - 0.95, px + 0.95, pz - 0.95, pz + 0.95]','v.footprints[i]').replace('            elapsed,\n          );','            elapsed, v.state,\n          );')
s=s[:s.index('          const writes: [')]+s[s.index('          const res = assets.writeRange(v.handle, writes)'):].replace('v.handle, writes','v.handle, v.writes')
write(s)
s=read('pdr-liquid-motion')
s=s.replace(' const sourceCache=',""" // Only the optical base and exact thickness determine the final instance.
 const opticalInstances=new Map<string,AssetHandle<'material'>>();
 const sourceCache=""").replace('   material=assets.copy(opticalBases[type]).unwrap();const cooked=assets.read(material).unwrap();\n','').replace('   assets.update(material,{values:{...cooked.values,thickness:.30*depthScale}}).unwrap();materials.push(material);matCache.set(key,material);',"""   const thickness=.30*depthScale, opticalKey=type+':'+thickness;
   material=opticalInstances.get(opticalKey);
   if(!material){
    material=assets.copy(opticalBases[type]).unwrap();
    const cooked=assets.read(material).unwrap();
    assets.update(material,{values:{...cooked.values,thickness}}).unwrap();
    materials.push(material);
    opticalInstances.set(opticalKey,material);
   }
   matCache.set(key,material);""").replace('world.set(row.entity,MeshRenderer,{materials:row.source.materialSlots.map(()=>row.material)}).unwrap();','')
write(s)
s=read('pdr-roulette-digits')
s=s[:s.index('  // Each screen')]+"""  // Keep all ten assets resident, but only one renderer per cell.
  const cellDigits: [EntityHandle[], EntityHandle[]] = [[], []];
"""+s[s.index('  let disposed'):]
s=s[:s.index('      for (const col')]+"""      for (const entity of table) world.despawn(entity).unwrap();
    }
"""+s[s.index('    loaded.dispose()'):]
i=s.index('        const colEntities')
j=s.index('        cellDigits[table].push(colEntities);')
s=s[:i]+"""        const row = loaded.rows[activeDigit];
        cellDigits[table].push(world.spawn(
"""+s[s.index('            {component: Name'):j].replace('/d${d}','').replace('quat: qYaw, scale','quat: qYaw, scale: [1,1,1]').replace('        }\n','').replace('  ','',1)+s[j:].split('\n',1)[1]
i=s.index('          const prevDigit')
s=s[:i]+"""          const row = loaded.rows[Number(next[i])];
          const cell = cellDigits[table][i];
          world.set(cell, MeshFilter, {assetHandle: row.handle}).unwrap();
          const previous = loaded.rows[Number(amounts[table][i])].materials;
          if (row.materials.length !== previous.length || row.materials.some((m,j) => m !== previous[j])) {
            world.set(cell, MeshRenderer, {materials: row.materials}).unwrap();
          }
"""+s[s.index('        }\n      }\n      amounts'):];write(s)
s=read('pdr-newlayout.pack')
i=s.index('      let shadowRequests:')
s=s[:i]+"""      // Bounds of all four *square* shadow frusta, including every moving-head cue.
      // L24/25: tilt <=42.4° + atan(sqrt(2)*tan(13.5°)) <62°. L19/20 <52°.
      // Keep one extra metre for local motion, bevels and bias. Never affect receivers.
      const offStage: typeof fixtures = [];
      function outsideStage(entity: EntityHandle) {
        const filter = world.get(entity,MeshFilter);
        if (!filter.ok || !filter.value.assetHandle) return false;
        const data = assets.read(filter.value.assetHandle);
        if (!data.ok) return false;
        const b = (data.value as MeshAsset).aabb;
        if (!b || b.length !== 6) return false;
        // Evaluate the authored transform chain once. GlobalTransform may not have
        // propagated yet for freshly instantiated fixtures during installation.
        let x=(b[0]+b[3])/2, y=(b[1]+b[4])/2, z=(b[2]+b[5])/2;
        let radius=Math.hypot(b[3]-x,b[4]-y,b[5]-z);
        for (let depth=0; depth<32; depth++) {
          const local=world.get(entity,Transform);
          if (!local.ok) return false;
          const {pos,scale,quat:q}=local.value;
          const size=Math.max(Math.abs(scale[0]),Math.abs(scale[1]),Math.abs(scale[2]));
          if (size < .0001) return false;
          radius*=size;
          x*=scale[0]; y*=scale[1]; z*=scale[2];
          const u=2*(q[1]*z-q[2]*y), v=2*(q[2]*x-q[0]*z), w=2*(q[0]*y-q[1]*x);
          x+=pos[0]+q[3]*u+q[1]*w-q[2]*v;
          y+=pos[1]+q[3]*v+q[2]*u-q[0]*w;
          z+=pos[2]+q[3]*w+q[0]*v-q[1]*u;
          const relation=world.get(entity,ChildOf);
          if (!relation.ok || relation.value.parent===null) {
            if (!Number.isFinite(x+y+z+radius)) return false;
            const margin=radius+1;
            const low=y-margin;
            if (low>4.82) return true;
            const sweep=margin+1.90*(4.82-low);
            const wash=margin+1.30*Math.max(0,4.407-low);
            return (Math.abs(x)>2.2+sweep || Math.abs(z+39.6)>sweep) &&
                   (Math.abs(x)>6.04+wash || Math.abs(z+39.45)>wash);
          }
          entity=relation.value.parent;
        }
        return false;
      }
      if (fixedShadowNumbers.join(',')==='19,20,24,25') {
        for (const f of fixtures) {
          if (world.hasComponent(f.entity,ShadowParticipation)) continue;
          if (/CAT_|_LEAF_|MOVING_HEAD|PROJECTED_CHIP|MIRROR_BALL|STAGE|HUMAN|DANCER/i.test(f.name)) continue;
          if (!/^(DRINK_|FOYER_|S(?:6|9|10)_|BAR_|ARCH_|BC_|BW_|PDR\\/(?:P2R_|STEP8_|SF_|HP3|Entry|Portrait|Canopy|Shelf|Prep|Bridge|Threshold|Bar|Pass|Stemware|Cocktail|Service|Lounge|Portal|Landing|Backbar|Cabinet|Stair))/.test(f.name)) continue;
          if (!outsideStage(f.entity)) continue;
          world.addComponent(f.entity,{component:ShadowParticipation,data:{cast:false,receive:true}}).unwrap();
          offStage.push(f);
        }
      }
      yield () => {
        for (const {entity} of offStage) {
          if (world.hasComponent(entity,ShadowParticipation)) world.removeComponent(entity,ShadowParticipation).unwrap();
        }
      };
"""+s[i:]
s=s.replace('        readAllBounds:', '        readOffStageCasters: () => offStage.map(f=>f.name),\n        readAllBounds:')
write(s)
s=read('pdr-step6-architectural-props')
s=s.replace('  let reader:AssetHandle',"""  const finishes = new Map<AssetHandle<'material'>,AssetHandle<'material'>>();
  function finish(source:AssetHandle<'material'>, slot:string, mep:boolean) {
    const existing=finishes.get(source);
    if(existing)return existing;
    const patch = slot==='S6_Smoked_Reeded_Glass'
      ? {roughness:.32,specular:.20,baseColor:[.022,.034,.045,1]}
      : slot==='S6_Brushed_Champagne_Bronze'
      ? {roughness:.34,metallic:.72,baseColor:[.62,.385,.16,1]}
      : mep && slot==='S6_Folded_Blackened_Steel'
      ? {roughness:.60,metallic:.45,specular:.24}
      : null;
    if(!patch)return source;
    const h=assets.copy(source).unwrap();
    finishes.set(source,h);
    const values=assets.read(h).unwrap().values;
    assets.update(h,{values:{...values,...patch}}).unwrap();
    return h;
  }
  let reader:AssetHandle""").replace('    defaults.clear();','    defaults.clear();\n    for (const h of finishes.values()) assets.release(h).unwrap();\n    finishes.clear();').replace("        if(r.name.startsWith('S6_V61_VIP')){","        if(r.name.startsWith('S6_V61_')){\n          const mep=r.name.startsWith('S6_V61_MEP');").replace('if(index<0)throw','if(index<0 && r.name.startsWith(\'S6_V61_VIP\'))throw').replace('}else materials.push(handle);','}else materials.push(mep||slot.slotName!==\'S6_Folded_Blackened_Steel\'?finish(handle,slot.slotName,mep):handle);')
write(s)
s=s.replace("import type {AssetHandle, MeshAsset}", "import type {AssetHandle, MaterialValue, MeshAsset}").replace('    const patch = slot','    const patch:Record<string,MaterialValue>|null = slot').replace('roughness:.32,specular:.20','roughness:.31,clearcoat:.10,clearcoatRoughness:.33,specular:.19').replace('roughness:.60,metallic:.45','roughness:.60,clearcoat:.035,clearcoatRoughness:.5,metallic:.45').replace('metallic:.72,baseColor','metallic:.72,emissive:[1,.55,.20],emissiveIntensity:.047,baseColor').replace("    const existing=finishes.get(source);","    if(!mep && slot==='S6_Folded_Blackened_Steel')return source;\n    const existing=finishes.get(source);").replace("mep||slot.slotName!=='S6_Folded_Blackened_Steel'?finish(handle,slot.slotName,mep):handle","finish(handle,slot.slotName,mep)")
write(s)
