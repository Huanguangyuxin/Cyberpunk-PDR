from pathlib import Path
from hashlib import sha256
import os,json,subprocess
A,S,E=(Path(os.environ[k]) for k in ('A','S','EV'))
def digest(p):
 h=sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
ref=json.loads((E/'baseline.json').read_text())
changes={}
for f in (S/'assets').rglob('*'):
 if not f.is_file():continue
 p=str(f.relative_to(S))
 if p not in ref:print('extra',p);continue
 d=digest(f)
 assert digest(A/p)==ref[p],p
 if d!=ref[p]:
  b=E/'v61-source'/p;b.parent.mkdir(parents=True,exist_ok=True)
  if not b.exists():subprocess.run(['cp','-c',A/p,b],check=True)
  assert digest(b)==ref[p]
  changes[p]={'v61':ref[p],'v62':d}
assert all((S/p).is_file() for p in ref)
print(list(changes))
(E/'source-changes.json').write_text(json.dumps(changes,indent=2))
