from pathlib import Path
import os,json
S=Path(os.environ['S'])
layout=json.loads((Path(os.environ['EV'])/'layout.json').read_text())
def patch(name,changes):
 p=Path('assets')/name;s=p.read_text()
 for a,b in changes:
  assert s.count(a)==1,(a,s.count(a))
  s=s.replace(a,b)
 (S/p).write_text(s)
patch('pdr-step6-architectural-props.ts',[
 ("export const STEP6_WORLD_PLACED_NODES = [","export const STEP6_WORLD_PLACED_NODES = [\n"+'\n'.join("  '"+k+"'," for k in layout['stats'])),
 ("if (HIDE_LEGACY_COLLIDER_SEATS_RE.test(r.name)) {", """// Entirely dedicated to the former keypad, scanner glass and plaque LEDs.
      const oldFace = /^PDR\\/P2R_VIP_BATCH_(?:W_FRONT|W_REAR|E_REAR)_(?:CYAN DIODE|RECESSED SCREEN GLASS|CHAMPAGNE OPAL)$/.test(r.name);
      if (oldFace || HIDE_LEGACY_COLLIDER_SEATS_RE.test(r.name)) {"""),
 ("      if (dropFn) {","""      // Step 6 precedes the botanical E04 +82 mm correction. Test original room centres.
      // Both rotated embossed type and fixed casings are in shared material batches.
      if (/^PDR\\/P2R_VIP_BATCH_(?:(?:W_FRONT|W_REAR|E_REAR)_(?:COPPER|GUN)|[WE]0[14]_INTERIOR_(?:CHAMPAGNE OPAL|COPPER))$/.test(r.name)) {
        const prior = dropFn;
        dropFn = (si,x,y,z) => !!prior?.(si,x,y,z) ||
          (Math.abs(x) > 17.49 && Math.abs(x) < 17.556 && y > 1.06 && y < 1.84 &&
            (x < 0 ? Math.min(Math.abs(z+7.475),Math.abs(z+29.675))
                   : Math.min(Math.abs(z+27.875),Math.abs(z+42.875))) < .115);
      }
      if (dropFn) {""")])
patch('pdr-hall-occlusion.ts',[
 ('  const rows:Row[]=[];',"""  const rows:Row[]=[];
  // Only new, purely visual wing groups. The upper VIP jambs are inside the main hall footprint.
  const finishes:{entity:EntityHandle; name:string; upper:boolean; hidden:boolean; initial:VisibilityStateValue}[]=[];
  let priorRing=true,priorGallery=true;""".replace('initial:VisibilityStateValue','initial:number')),
 ('      if(!isOccludableOuterAssetName(name))continue;',"""      if(/^S6_V61_(VIP[12]|MEP|TRIM)__WING_(WEST|EAST|FRONT|REAR)$/.test(name)){
        if(world.hasComponent(r.entity,Collider)||world.hasComponent(r.entity,RigidBody))throw Error('Visual-only finish has a body: '+name);
        const old=world.get(r.entity,Visibility);
        if(!old.ok)throw Error('Step 6 did not initialize finish visibility: '+name);
        const initial=old.ok?old.value.state:VisibilityStateValue.inherited;
        if(initial!==VisibilityStateValue.hidden)finishes.push({entity:r.entity,name,upper:name.startsWith('S6_V61_VIP2'),hidden:false,initial});
        continue;
      }
      if(!isOccludableOuterAssetName(name))continue;"""),
 ('      for(const row of rows){',"""      const ring=cutaway||Math.abs(x)>=13.6||z>=-.45||z<=-43.55;
      const gallery=cutaway||(y>3.6&&Math.abs(x)>6.8&&z< -18);
      if(ring!==priorRing||gallery!==priorGallery){
        priorRing=ring; priorGallery=gallery;
        for(const f of finishes){
          const hidden=!(f.upper?gallery:ring);
          if(f.hidden===hidden)continue;
          world.set(f.entity,Visibility,{state:hidden?VisibilityStateValue.hidden:f.initial}).unwrap();
          f.hidden=hidden;
        }
      }
      for(const row of rows){"""),
 ('read:()=>({candidates:rows.length','read:()=>({finishCount:finishes.length,finishHidden:finishes.filter(f=>world.get(f.entity,Visibility).unwrap().state===VisibilityStateValue.hidden).length,candidates:rows.length'),
 ('dispose:()=>{for(const row','dispose:()=>{for(const f of finishes)if(f.hidden)world.set(f.entity,Visibility,{state:f.initial}).unwrap();for(const row')])
patch('__tests__/pdr-step6-architectural-props.test.ts',[('ships all 23','ships all 35'),('gltf.meshes).toHaveLength(23);',"""gltf.meshes).toHaveLength(35);
    const finishes=STEP6_WORLD_PLACED_NODES.filter(n=>n.startsWith('S6_V61_'));
    expect(finishes).toHaveLength(12);
    for(const name of finishes){
      expect(name).toMatch(/__WING_(EAST|WEST|FRONT|REAR)$/);
      expect(STEP6_SOLID_COLLIDER_NAMES).not.toContain(name);
      expect(gltf.nodes.some((n:{name:string})=>n.name===name)).toBe(true);
    }"""),('STEP6_WORLD_PLACED_NODES).toHaveLength(10)','STEP6_WORLD_PLACED_NODES).toHaveLength(22)')])
patch('pdr-step9-obsidian-ceiling.ts',[
 ('      // 1. Hide broken 2-piece',"""      // 18 mm clear plenum + 1.5 mm liner extend to 3.0045. Retain the original
      // collision handle and top face. Only the visual underside moves, by 6 mm.
      if (r.name === 'PDR/P2R_RING_CEILING' && options.hallCollisionSources) {
        const original = readableMesh(assets.read(r.mesh).unwrap());
        const position = new Float32Array(original.attributes.position as Float32Array);
        let count = 0;
        for (let i=1;i<position.length;i+=3) {
          if (Math.abs(position[i]-3)<1e-5) {position[i]=3.006;count++;}
        }
        if (!count) throw Error('Unexpected ring backing datum');
        const attributes = {...original.attributes,position};
        const packed = packInterleavedVertexAttributes(attributes,position.length/3).unwrap();
        const visual = assets.create({...original,attributes,vertices:packed.vertices}).unwrap();
        createdMeshes.push(visual);
        const sources=options.hallCollisionSources;
        const prior=sources.get(r.entity);
        if (!prior) sources.set(r.entity,r.mesh);
        world.set(r.entity,MeshFilter,{assetHandle:visual}).unwrap();
        undo.push(()=>{
          if (!prior) sources.delete(r.entity);
          if(world.hasComponent(r.entity,MeshFilter)) world.set(r.entity,MeshFilter,{assetHandle:r.mesh}).unwrap();
        });
        continue;
      }
      // 1. Hide broken 2-piece""")])
patch('pdr-newlayout.pack.ts',[('          step5BaccaratTable.tick(sceneElapsed);','          step5BaccaratTable.tick(sceneElapsed);\n          step6Props.updateReader(sceneElapsed,eye);')])
p=S/'assets/pdr-step6-architectural-props.ts'
s=p.read_text().replace('  let despawnedDonors = 0;',"""  const defaults = new Map<string,AssetHandle<'material'>>();
  let reader:AssetHandle<'material'>|undefined;
  let lastPulse=-1, pulse=0;
  // Use one instance of the original cyan slot to avoid pulsing the existing door optics.
  function updateReader(seconds:number, eye:ArrayLike<number>){
    if(!reader || (Math.abs(eye[0])<14 && (eye[1]<3.6||Math.abs(eye[0])<6.8||eye[2]>-18)))return;
    const frame=Math.floor(seconds*8);
    if(frame===lastPulse)return;
    lastPulse=frame;
    pulse=1.42+.36*Math.sin(frame*Math.PI/16);
    const material=assets.read(reader).unwrap();
    assets.update(reader,{values:{...material.values,emissiveIntensity:pulse}}).unwrap();
  }
  let despawnedDonors = 0;""").replace('    if (sceneAsset !== null)', '    if(reader){assets.release(reader).unwrap();reader=undefined;}\n    for (const handle of defaults.values()) assets.release(handle).unwrap();\n    defaults.clear();\n    if (sceneAsset !== null)').replace('        worldPlacedFound.push(r.name);',"""        // Install on the detached row snapshot before the first live occlusion query.
        if(r.name.startsWith('S6_V61_') && !world.hasComponent(r.entity,Visibility)){
          world.addComponent(r.entity,{component:Visibility,data:{state:VisibilityStateValue.inherited}}).unwrap();
        }
        if(r.name.startsWith('S6_V61_VIP')){
          const slots=assets.read(r.mesh).unwrap().materialSlots;
          const index=slots.findIndex(slot=>slot.slotName==='S6_Cyber_Telemetry_Cyan');
          if(index<0)throw Error('Missing reader optics');
          // Imported glTF can have zero overrides. A partial array with holes is invalid.
          const materials:AssetHandle<'material'>[]=[];
          for(const [i,slot] of slots.entries()){
            const ref=r.materials[i]||slot.defaultMaterial;
            if(!ref)throw Error('Missing finish material '+slot.slotName);
            let handle:AssetHandle<'material'>;
            if(typeof ref==='string'){
              const cached=defaults.get(ref);
              handle=cached??(await assets.load(assets.parseGuid(ref),'material')).unwrap();
              if(!cached)defaults.set(ref,handle);
            }else handle=ref as AssetHandle<'material'>;
            if(i===index){
              reader??=assets.copy(handle).unwrap();
              materials.push(reader);
            }else materials.push(handle);
          }
          world.set(r.entity,MeshRenderer,{materials}).unwrap();
        }
        worldPlacedFound.push(r.name);""").replace('      solidColliderNames: STEP6_SOLID_COLLIDER_NAMES,','      updateReader,\n      solidColliderNames: STEP6_SOLID_COLLIDER_NAMES,').replace('        worldPlacedNodes: [...worldPlacedFound],','        readerIntensity:pulse,\n        worldPlacedNodes: [...worldPlacedFound],')
p.write_text(s)
