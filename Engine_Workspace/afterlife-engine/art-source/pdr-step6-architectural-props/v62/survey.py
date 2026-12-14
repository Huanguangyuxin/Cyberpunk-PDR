import os,json,hashlib
from pathlib import Path
e=Path(os.environ['EV']);s=Path(os.environ['S'])
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
files={str(f):H(f) for f in Path('assets').rglob('*') if f.is_file()}
assert all(H(s/f)==h for f,h in files.items())
assert H(Path('dist/forgeax-dist.json'))==json.loads((Path(os.environ['BASE'])/'build.json').read_text())['manifest']
(e/'baseline.json').write_text(json.dumps(files,indent=2))
