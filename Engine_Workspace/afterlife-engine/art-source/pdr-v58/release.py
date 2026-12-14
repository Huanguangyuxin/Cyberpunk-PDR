"""Publish only the audited v58 distribution. No project or SDK duplication."""
from pathlib import Path
import json, hashlib, subprocess, os
E=Path(os.environ['EV'])
candidate=Path('dist-r8-060-v58-bridge-footlights-art-20261214')
main=Path('dist')
stage=Path('dist-stage-v58-20261214')
prev=Path('dist-pre-v58-v61-20261214')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate(folder,digest):
 assert folder.is_dir() and not folder.is_symlink()
 record=folder/'forgeax-dist.json'
 assert sha(record)==digest
 entries=read(record)['artifacts']
 assert len(entries)==371
 for row in entries:
  f=folder/row['path']
  assert f.resolve().is_relative_to(folder.resolve()) and not f.is_symlink()
  assert f.stat().st_size==row['bytes'] and sha(f)==row['sha256']
 return {'manifest':digest,'artifacts':len(entries),'bytes':sum(r['bytes'] for r in entries)}
assert Path.cwd().name=='afterlife-engine' and not stage.exists() and not prev.exists()
g=read(E/'gates.json')
assert g['failures']==[] and len(g['views'])==len(g['walk'])==4
assert '两人均未发现新增阻断' in (E/'独立复审.md').read_text()
assert g['baseline']=='f69d4790849c00f0daa0d7c12089ff9f6f2c844b52834ee3b9c0a7dcdba38ca6'
assert g['manifest']=='7d0ea0175907fd8cd246051fa24b6c248aa07607f9bd56682f50f0b24035e788'
src=read(Path(os.environ['FIRST'])/'baseline.json')
for k,(before,after) in read(E/'changes.json').items():
 assert src[k]==before
 src[k]=after
assert src=={str(f):sha(f) for f in Path('assets').rglob('*') if f.is_file()}
old=validate(main,g['baseline'])
new=validate(candidate,g['manifest'])
subprocess.run(['/bin/cp','-cR',str(candidate),str(stage)],check=True)
assert validate(stage,g['manifest'])==new
main.rename(prev)
try:
 stage.rename(main)
 assert validate(main,g['manifest'])==new
 (E/'sync.json').write_text(json.dumps(dict(source=str(candidate),backup=str(prev),before=old,dist=new),indent=2))
except BaseException:
 if main.exists():main.rename(stage)
 prev.rename(main)
 raise
print(new)
