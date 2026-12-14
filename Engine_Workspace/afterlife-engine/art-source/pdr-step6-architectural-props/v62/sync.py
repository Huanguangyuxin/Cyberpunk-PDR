"""One-shot local promotion after WebGPU gates. Run in the v61 author root."""
import json,os,sys,subprocess,shutil,hashlib
from pathlib import Path
E,S,A,D=[Path(os.environ[k]) for k in ('EV','S','A','D')]
def read(p):return json.loads(p.read_text())
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
def verify(where,tag):
 folder=E/'sync'/tag
 folder.mkdir(parents=True,exist_ok=True)
 subprocess.run(['node','art-source/pdr-v57/proof.mjs',where,folder],check=True)
 assert read(folder/'build.json')['manifest']==manifest
def clone(source,target):
 assert not target.exists()
 subprocess.run(['cp','-cR',source,target],check=True)
assert __debug__ and A.samefile('.') and not S.samefile(A) and D.name=='dist-r8-060-v62-botanical-submission-20261214'
changes=read(E/'source-changes.json')
assert len(changes)==6
for path,row in changes.items():
 p=Path(path)
 assert p.parts[0]=='assets' and '..' not in p.parts
 assert digest(p)==digest(E/'v61-source'/p)==row['v61'] and digest(S/p)==row['v62']
for name,sha in read(E/'geometry.json')['protected'].items():assert digest(A/'assets'/name)==digest(S/'assets'/name)==sha
live=A/'dist'
backup=A/'dist-pre-v62-v61-20261214'
stage=A/'dist-stage-v62-20261214'
assert digest(live/'forgeax-dist.json')==(E/'baseline.sha256').read_text().split()[0]
assert not backup.exists() and not stage.exists()
print('All six source hashes, v61 backups, protected inputs and main dist match.')
if sys.argv[1:]!=['--promote']:sys.exit()
g=read(E/'gates.json')
manifest=read(E/'build.json')['manifest']
assert not g['failures'] and manifest==g['manifest'] and len(g['views'])==len(g['walk'])==4
assert all(v['delta']>=-.5 and v['visibility']['finishHidden']==12 for v in g['views'].values())
assert len(read(E/'cook.json')['changed'])==12 and (E/'实机对照.html').exists()
assert read(E/'reviews.json')['approved']==manifest
verify(S/D,'isolated')
if not D.exists():clone(S/D,D)
verify(D,'independent')
clone(D,stage)
verify(stage,'stage')
replaced=[]
def swap(src,p):
 temp=p.with_name('.'+p.name+'.v62-copy')
 assert not temp.exists()
 shutil.copy2(src,temp)
 assert digest(src)==digest(temp)
 os.replace(temp,p)
try:
 for path,row in changes.items():
  p=Path(path)
  assert digest(p)==row['v61'] and digest(S/p)==row['v62']
  swap(S/p,p)
  replaced.append(p)
 live.rename(backup)
 stage.rename(live)
 verify(live,'main')
except BaseException:
 if backup.exists():
  if live.exists():live.rename(stage)
  backup.rename(live)
 for p in reversed(replaced):swap(E/'v61-source'/p,p)
 raise
