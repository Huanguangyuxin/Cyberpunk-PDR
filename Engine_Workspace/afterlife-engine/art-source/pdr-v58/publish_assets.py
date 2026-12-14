"""Only publish the two targeted Blender meshes and masters; the two Step 6 files are already applied."""
from pathlib import Path
import hashlib,json,os,shutil
e=Path(os.environ['EV']); prev=Path(os.environ['FIRST']);baseline=json.loads((prev/'baseline.json').read_text())
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for f in (e/'base').glob('*.glb'):
 p=Path('assets')/f.name
 assert digest(f)==digest(p)==baseline[str(p)]
for k,h in json.loads((prev/'source-changes.json').read_text()).items():
 assert digest(Path(k))==h['v62' if 'Step6-' in k or 'step6-' in k else 'v61']
for f in (e/'ready').glob('*.glb'):
 p=Path('assets')/f.name
 shutil.copy2(f,p)
for sub,file in [('hall-redesign','D189-hall-fittings.blend'),('pdr-step2-sapphire-foyer','PDR-Step2-Sapphire-Foyer.blend')]:
 p=Path('art-source')/sub/file
 assert digest(p)==digest(e/'masters'/file)
 shutil.copy2(e/'native'/file,p)
