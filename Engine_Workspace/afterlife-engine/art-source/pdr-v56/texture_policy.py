"""Restore the PDR WebGPU texture contract after ForgeaX 0.6.0 GLB re-import."""
from pathlib import Path
import argparse, hashlib, json, struct
p=argparse.ArgumentParser()
p.add_argument('report',type=Path)
p.add_argument('--apply',action='store_true')
opts=p.parse_args()
if opts.apply:
    raise SystemExit('v56 已停用。此处只允许读历史数据，请参见 pdr-v57/check_import.py。')
root=Path(__file__).resolve().parents[2]/'assets'
opts.report.mkdir(exist_ok=True)
summary={}
for title in ['D189-Hall-Fittings','D189-Stage-Side-Booth','PDR-R8-Bar-Stool','PDR-Step2-Sapphire-Foyer']:
    src=root/(title+'.glb')
    path=root/(src.name+'.meta.json')
    raw=path.read_text(); doc=json.loads(raw); s=doc['importSettings']
    if opts.apply:
        backup=opts.report/'meta-before'
        backup.mkdir(exist_ok=True)
        if not (backup/path.name).exists():(backup/path.name).write_text(raw)
        insert=[k for k in ('compressionMode','mipmap') if k not in s]
        if insert:
            assert len(insert)==2 and raw.count('  "importSettings": {')==1,path
            raw=raw.replace('  "importSettings": {','  "importSettings": {\n    "compressionMode": "uastc",\n    "mipmap": true,')
            s.update(compressionMode='uastc',mipmap=True)
            assert doc==json.loads(raw)
            path.write_text(raw)
    actual=json.loads(path.read_text())
    assert actual==doc and s.get('compressionMode')=='uastc' and s.get('mipmap') is True,path
    glb=src.read_bytes()
    n=struct.unpack_from('<I',glb,12)[0]
    g=json.loads(glb[20:20+n])
    dimensions=[]
    for image in g['images']:
        v=g['bufferViews'][image['bufferView']]
        assert image['mimeType']=='image/png'
        dimensions.append(struct.unpack_from('>II',glb,28+n+v.get('byteOffset',0)+16))
    assert len(dimensions)==sum(x['kind']=='texture' for x in doc['subAssets'])
    digest=hashlib.sha256(glb).hexdigest()
    summary[title]=dict(textures=len(dimensions),dimensions=dimensions,sha256=digest,
                        compressionMode=s['compressionMode'],mipmap=s['mipmap'])
    print(title,len(dimensions),digest[:13])
(opts.report/'texture-settings.json').write_text(json.dumps(summary,indent=2))
