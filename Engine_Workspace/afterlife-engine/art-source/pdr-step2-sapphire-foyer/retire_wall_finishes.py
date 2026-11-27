"""Remove superseded hall elevations from the active static GLBs.

The rear asset shares its garnet submesh between vertical walls and the bar's
floor border. Preserve the same indexed triangles selected by the R7 renderer.
Repack only referenced mesh attributes and buffer views; unrelated attributes
and image payloads are copied bit-for-bit. Keep materials used by SDK GUID.
"""
import json
from pathlib import Path
import struct
import numpy as np

REAR = {
    'Garnet tile mortar', 'Tile head trim', 'Wall plinth kick',
    'West graphite cassette', 'Wrapped satin east wall panels', 'Service recess',
    'Entrance graphite lining', 'Entrance shadow bed',
    'Landing end wall panels','Landing folded cap','Landing basalt skirting',
    'Entrance service bezel','Stamped vent louvers',
    'West stair wall handrail','Wrought east stair handrail',
}
HALL = {
    'Sidewall acoustic cassettes','Sidewall metal reveals','Sidewall warm reveal',
    'Cassette diamond welts','Hall pressed dado returns','Hall sidewall wainscot',
    'Gallery fascia panel','Gallery quilt welt','Gallery sill access panels','Gallery sill caps',
    'Gallery sill corner studs','Gallery sill reveals',
}
INSTALLED = {'D180_Acoustic_Stage','D180_Acoustic_Hall_E','D180_Acoustic_Hall_W',
             'D180_Glazed_Backbar','D180_Glazed_Entrance'}
TARGETS={'D189-Rear-Finishes':REAR,'D189-Hall-Fittings':HALL,'PDR-D180-Installed-Finishes':INSTALLED}
APRON='Bar apron glazed inserts'

def chunks(path):
    with path.open('rb') as f:
        head=f.read(12)
        if head[:4]!=b'glTF': raise ValueError(path)
        n,t=struct.unpack('<II',f.read(8));doc=json.loads(f.read(n))
        n,t=struct.unpack('<II',f.read(8));raw=f.read(n)
    return doc,raw

def cleanup(path):
    doc,raw=chunks(path)
    if doc.get('animations') or doc.get('skins') or any('children' in n for n in doc['nodes']):
        raise ValueError('Only flat static fittings are supported')
    names={n['name'] for n in doc['nodes']}
    retire=TARGETS[path.stem]
    if not names.intersection(retire) and 'Garnet glazed running bond' not in names:return
    if path.stem=='D189-Rear-Finishes' and APRON in names:
        retire=retire.intersection(names)
    elif not retire.issubset(names):raise ValueError(('source changed',retire-names))
    oldviews=doc['bufferViews']
    blobs=[raw[x.get('byteOffset',0):x.get('byteOffset',0)+x['byteLength']] for x in oldviews]
    packcounts={}
    for n in doc['nodes']:
        if n.get('name')!='Garnet glazed running bond':continue
        mesh=doc['meshes'][n['mesh']]
        p,=mesh['primitives']
        def decode(index):
            a=doc['accessors'][index]
            if any(k in a for k in ('byteOffset','sparse')) or 'byteStride' in oldviews[a['bufferView']]:raise ValueError(a)
            return np.frombuffer(blobs[a['bufferView']],dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
        pos=decode(p['attributes']['POSITION']);idx=decode(p['indices']).reshape(-1,3)
        x,y,_=pos[idx[:,0]].T
        selected=idx[(x>7)&(y<.02)]
        if len(selected)==0 or len(selected)==len(idx):raise ValueError('bar floor selection')
        oldids,remap=np.unique(selected,return_inverse=True)
        for key,index in p['attributes'].items():
            a=doc['accessors'][index];v=decode(index)[oldids]
            blobs[a['bufferView']]=v.tobytes();a['count']=len(v)
            if 'min' in a:a['min']=v.min(axis=0).tolist();a['max']=v.max(axis=0).tolist()
        a=doc['accessors'][p['indices']]
        blobs[a['bufferView']]=remap.astype(selected.dtype).tobytes();a['count']=len(selected)*3
        mesh['name']=APRON;n['name']=APRON
        packcounts={'all':len(idx),'preservedFloor':len(selected)}
    def compact(key,ids):
        idx=sorted(set(ids));prefix={old:new for new,old in enumerate(idx)}
        doc[key]=[doc[key][i] for i in idx]
        return prefix
    nmap=compact('nodes',[i for i,n in enumerate(doc['nodes']) if n['name'] not in retire])
    for scene in doc['scenes']:scene['nodes']=[nmap[i] for i in scene['nodes'] if i in nmap]
    mm=compact('meshes',[n['mesh'] for n in doc['nodes']])
    for n in doc['nodes']:n['mesh']=mm[n['mesh']]
    ps=[p for m in doc['meshes'] for p in m['primitives']]
    # Direct engine material handles are independent of glTF node ownership.
    meta=json.loads(Path(str(path)+'.meta.json').read_text())
    sources=' '.join(p.read_text() for p in path.parent.glob('*') if p.suffix in ('.ts','.json') and not p.name.endswith('.meta.json'))
    preserve={row['name'] for row in meta['subAssets'] if row['kind']=='material' and row['guid'] in sources}
    matmap=compact('materials',[p['material'] for p in ps]+[i for i,m in enumerate(doc['materials']) if m['name'] in preserve])
    for p in ps:p['material']=matmap[p['material']]
    def texrefs(obj):
        if isinstance(obj,dict):
            for k,v in obj.items():
                if k.endswith('Texture') and isinstance(v,dict) and 'index' in v:yield v
                else:yield from texrefs(v)
        elif isinstance(obj,list):
            for v in obj:yield from texrefs(v)
    tr=list(texrefs(doc['materials']));tm=compact('textures',[x['index'] for x in tr])
    for x in tr:x['index']=tm[x['index']]
    im=compact('images',[x['source'] for x in doc['textures']])
    for x in doc['textures']:x['source']=im[x['source']]
    ac=compact('accessors',[i for p in ps for i in [p['indices'],*p['attributes'].values()]])
    for p in ps:
        p['indices']=ac[p['indices']]
        p['attributes']={k:ac[v] for k,v in p['attributes'].items()}
    refs=[*doc['accessors'],*doc['images']]
    live=sorted({r['bufferView'] for r in refs})
    bm=compact('bufferViews',live);data=bytearray()
    for r in refs:r['bufferView']=bm[r['bufferView']]
    for i,view in zip(live,doc['bufferViews']):
        data.extend(b'\0'*(-len(data)%4));view['byteOffset']=len(data);view['byteLength']=len(blobs[i]);data.extend(blobs[i])
    doc['buffers']=[{'byteLength':len(data)}]
    data.extend(b'\0'*(-len(data)%4));j=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*(-len(j)%4)
    out=bytearray(struct.pack('<4sII',b'glTF',2,28+len(data)+len(j)))
    out.extend(struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data)
    tmp=path.with_suffix('.r8-tmp');tmp.write_bytes(out);tmp.replace(path)
    print(path.name,len(retire),'removed',packcounts)

if __name__=='__main__':
    assets=Path(__file__).resolve().parents[2]/'assets'
    for name in TARGETS:cleanup(assets/(name+'.glb'))
