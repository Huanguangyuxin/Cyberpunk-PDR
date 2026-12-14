from measure import *
g,_=glb('assets/PDR-Service-Stage.glb')
meta=json.loads(Path('assets/PDR-Service-Stage.glb.meta.json').read_text())
ids={r['name']:r['guid'] for r in meta['subAssets'] if r['kind']=='mesh'}
assert len(ids)==6
s='// Local mesh anchors from the audited Blender master. Each row uses one shared mesh and its original Y-up transform.\n'
s+='export const serviceStageIds = [\n'+''.join("  '%s', // %s\n"%(ids[m['name']],m['name']) for m in g['meshes'])+'] as const;\n'
s+='export const serviceStageAnchors = [\n'
for o in g['nodes']:
 yaw=2*math.asin(o.get('rotation',[0,0,0,1])[1])
 x,y,z=o['translation'];scale=o.get('scale',[1])[0]
 s+="  ['%s', %d, %.5f, %.5f, %.5f, %.10f, %.5f],\n"%(o['name'],o['mesh'],x,y,z,yaw,scale)
s+='] as const;\n'
Path('assets/pdr-service-stage-anchors.ts').write_text(s)
p=Path('assets/pdr-newlayout.pack.ts')
s=(e/'base'/p.name).read_text()
s="import {installServiceStage} from './pdr-service-stage';\nimport {serviceStageIds} from './pdr-service-stage-anchors';\n"+s
s=s.replace('readonly headMeshes:', 'readonly serviceStageMeshes: readonly string[];\n  readonly headMeshes:').replace('      yield step10RingWalls.dispose;',"""      yield step10RingWalls.dispose;
      const serviceStage=await installServiceStage(world,assets,config.serviceStageMeshes,config.glassMaterial,config.liquidMaterials[2]);
      yield serviceStage.dispose;""").replace('        readHallOcclusion:', '        readServiceStage: serviceStage.read,\n        readHallOcclusion:').replace('        step6ArchitecturalScene: {$asset:', '        serviceStageMeshes:serviceStageIds.map(id=>({$asset:id})),\n        step6ArchitecturalScene: {$asset:')
assert s.count('serviceStageMeshes')==3
p.write_text(s)
p=Path('assets/pdr-hall-occlusion.ts');s=(e/'base'/p.name).read_text().replace("if(/^S6_V61_(VIP[12]|MEP|TRIM)__WING_(WEST|EAST|FRONT|REAR)$/.test(name)){","""if(/^S6_V61_(VIP[12]|MEP|TRIM)__WING_(WEST|EAST|FRONT|REAR)$/.test(name) ||
         /^AB_TEA_[WE]0[14]__WING_(WEST|EAST)$/.test(name)){""").replace('Step 6 did not initialize finish','Missing initialized finish')
p.write_text(s)
p=Path('assets/pdr-suite-corridor-hq-lights.ts')
s=(e/'base'/p.name).read_text().replace('    // B) Sculpting','    // In W04 the previous pool originated against the chandelier diffuser.\n    const loungeInset = code === \'W04\' ? 4.80 : 3.70;\n    // B) Sculpting').replace('far - 3.70','far - loungeInset')
p.write_text(s)
