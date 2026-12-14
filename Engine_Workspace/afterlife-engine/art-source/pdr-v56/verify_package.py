from pathlib import Path
import hashlib,struct,json,sys
import numpy as np
E=Path(sys.argv[1])
root=Path(__file__).resolve().parents[2]
def audit(path,verify):
    data=path.read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+n]);buf=data[28+n:]
    def acc(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
        channels={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
        dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
        step=np.dtype(dt).itemsize
        return np.ndarray((a['count'],channels),dt,buf,a.get('byteOffset',0)+v.get('byteOffset',0),strides=(v.get('byteStride',channels*step),step))
    results={}
    for m in doc['meshes']:
        h=hashlib.sha256();count=0
        for p in m['primitives']:
            mat=doc['materials'][p['material']]['name']
            ids=acc(p['indices']).ravel()
            count+=len(ids)//3
            h.update(mat.encode())
            a={k:acc(i)[ids] for k,i in sorted(p['attributes'].items())}
            for v in a.values():h.update(v.tobytes())
            if verify and (mat.startswith('V56_') or 'Stool' in m['name'] or m['name'].startswith('Fan blade') or mat in ('HTB_Oxblood_Leather','HTB_Charcoal_Leather')):
                assert all(np.isfinite(v).all() for v in a.values())
                n=a['NORMAL'];t=a['TANGENT'][:,:3]
                assert all(np.abs(np.linalg.norm(v,axis=1)-1).max()<1e-5 for v in (n,t))
                assert np.abs((n*t).sum(1)).max()<1e-5
                uv=a['TEXCOORD_0'].reshape(-1,3,2).astype('d')
                assert np.abs(np.linalg.det(uv[:,1:]-uv[:,:1])).min()>1e-12
                xyz=a['POSITION'].reshape(-1,3,3).astype('d')
                assert np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1).min()>1e-13
        results[m['name']]=(h.hexdigest(),count)
    return results
def guid(path):
    return {s['sourceKey']:s['guid'] for s in json.loads(Path(str(path)+'.meta.json').read_text())['subAssets'] if s['kind'] in ('mesh','scene')}
report={}
for src in (E/'base').glob('*.glb'):
    new=root/'assets'/src.name
    assert guid(src)==guid(new),src
    a,b=audit(src,False),audit(new,True)
    assert a.keys()==b.keys()
    report[src.name]={k:[v[1],b[k][1]] for k,v in a.items() if v!=b[k]}
    print(src.name,len(a),report[src.name])
assert set(k for d in report.values() for k in d)=={'SF_BRIDGE_TRUSS_mesh','Fan blade plinth shoes','Fan blade uplight housing','Fan blade footlight glass','D189 Stage Side Booth Module','R8_Tailored_Swivel_Stool'}
(E/'mesh-delta.json').write_text(json.dumps(report,indent=2))
