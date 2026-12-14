from pathlib import Path
import hashlib,json,os
e=Path(os.environ['EV']); prev=Path(os.environ['FIRST']);baseline=json.loads((prev/'baseline.json').read_text())
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
actual={str(p):digest(p) for p in Path('assets').rglob('*') if p.is_file()}
delta={k:[baseline.get(k),v] for k,v in actual.items() if v!=baseline.get(k)}
print(list(delta))
assert set(delta)=={'assets/'+k for k in ['PDR-Step2-Sapphire-Foyer.glb','D189-Hall-Fittings.glb','PDR-Step6-Architectural-Props.glb','pdr-step6-architectural-props.ts']} and set(actual)==set(baseline)
assert all(actual[k]==h['v62' if 'Step6-' in k or 'step6-' in k else 'v61'] for k,h in json.loads((prev/'source-changes.json').read_text()).items())
(e/'changes.json').write_text(json.dumps(delta,indent=2))
