"""Compare against the frozen v55 receipts after a normal ForgeaX import."""
from pathlib import Path
import json,hashlib,sys
v=Path(sys.argv[1])
def load(p):return json.loads(p.read_text())
r={}
for src in (v/'base').glob('*.glb'):
    name=src.name
    assert load(v/('import-'+name+'.log'))['ok']
    assert hashlib.sha256((Path('assets')/name).read_bytes()).hexdigest()==load(v/'textures.json')[name]['sha256']
    path=Path('assets')/(name+'.meta.json')
    raw=path.read_text()
    ref=load(v/'base'/path.name)
    obj=json.loads(raw)
    assert obj['subAssets']==ref['subAssets']
    for doc in [ref,obj]:
        s=doc['importSettings']
        assert s.get('compressionMode','uastc')=='uastc' and s.get('mipmap',True)
        s.update(compressionMode='uastc',mipmap=True)
    assert ref==obj, [k for k in obj if ref.get(k)!=obj[k]]
    if '--restore-settings' in sys.argv and obj!=load(path):
        path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
    assert load(path)==ref
    r[name]={'guids':len(obj['subAssets']),'samplers':[x['guid'] for x in obj['subAssets'] if x['kind']=='sampler']}
assert (v/'base/pdr-step1-highpoly.ts').read_bytes()==Path('assets/pdr-step1-highpoly.ts').read_bytes()
print(r)
(v/'imported.json').write_text(json.dumps(r,indent=2))
