from pathlib import Path
import os,json,hashlib,shutil
a=Path.cwd();b=Path(os.environ['S']);E=Path(os.environ['EV'])
old=E/'v57-source'; old.mkdir(exist_ok=True)
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
files={}
for p in Path('assets').rglob('*'):
 if not p.is_file():continue
 q=b/p
 if H(p)==H(q):continue
 assert p.name.startswith(('PDR-Step6','PDR-Step9','pdr-hall-occlusion.','pdr-newlayout.pack.ts','pdr-step6-','pdr-step9-')),p
 (old/p).parent.mkdir(exist_ok=True,parents=True)
 if not (old/p).exists():shutil.copy2(p,old/p)
 files[str(p)]={'v57':H(old/p),'v61':H(q)}
print(*files)
assert len(files)>=8
(E/'source-changes.json').write_text(json.dumps(files,indent=2))
