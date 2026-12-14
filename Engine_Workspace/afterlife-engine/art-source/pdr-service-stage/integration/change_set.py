from pathlib import Path
import hashlib,json,os
e=Path(os.environ['EV'])
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
original=json.loads((e/'baseline.json').read_text())
now={str(p):sha(p) for p in Path('assets').rglob('*') if p.is_file()}
changes={k:[original.get(k),now.get(k)] for k in sorted(set(now)|set(original)) if original.get(k)!=now.get(k)}
print(len(original),len(now),*changes,sep='\n')
assert set(changes)=={'assets/'+k for k in ['PDR-Service-Stage.glb','PDR-Service-Stage.glb.meta.json','D189-Hall-Fittings.glb','pdr-service-stage.ts','pdr-service-stage-anchors.ts','pdr-newlayout.pack.ts','pdr-hall-occlusion.ts','pdr-suite-corridor-hq-lights.ts']}
base=e/'base/forge.json'
assert Path('forge.json').read_text().replace('    "assets/PDR-Service-Stage.glb.meta.json",\n','')==base.read_text()
(e/'root.json').write_text(json.dumps([sha(base),sha(Path('forge.json'))]))
(e/'changes.json').write_text(json.dumps(changes,indent=2))
