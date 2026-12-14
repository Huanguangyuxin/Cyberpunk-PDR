"""Cast through the actual installed seat, upholstery, and shell faces in the GLB."""
from pathlib import Path
import json,struct,sys
import numpy as np
out=Path(sys.argv[1])
data=(out/'candidate'/'D189-Stage-Side-Booth.glb').read_bytes()
n=struct.unpack_from('<I',data,12)[0]
g=json.loads(data[20:20+n])
def read(i):
    a=g['accessors'][i]
    bv=g['bufferViews'][a['bufferView']]
    typ={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
    c=1 if a['type']=='SCALAR' else 3
    w=np.dtype(typ).itemsize
    return np.ndarray((a['count'],c),typ,data,28+n+bv.get('byteOffset',0)+a.get('byteOffset',0),
                      strides=(bv.get('byteStride',w*c),w))
def surface(p):
    return read(p['attributes']['POSITION'])[read(p['indices']).reshape(-1,3)].astype('d')
module=next(m for m in g['meshes'] if m['name']=='D189 Stage Side Booth Module')
m={g['materials'][p['material']]['name']:surface(p) for p in module['primitives']}
shell=m['HTB_Obsidian_Shell']; pad=m['HTB_Charcoal_Leather']; back=m['HTB_Oxblood_Leather']
def axis_hits(faces,axis,origin):
    u,v=[i for i in range(3) if i!=axis]
    f=faces[(faces[:,:,u].min(1)<=origin[u])&(faces[:,:,u].max(1)>=origin[u])&
            (faces[:,:,v].min(1)<=origin[v])&(faces[:,:,v].max(1)>=origin[v])]
    a=f[:,0]; b=f[:,1]-a; c=f[:,2]-a; d=np.array(origin)-a
    det=b[:,u]*c[:,v]-c[:,u]*b[:,v]
    with np.errstate(divide='ignore',invalid='ignore'):
        s=(d[:,u]*c[:,v]-d[:,v]*c[:,u])/det
        t=(b[:,u]*d[:,v]-b[:,v]*d[:,u])/det
    ok=(np.abs(det)>1e-13)&(s>=-1e-8)&(t>=-1e-8)&(s+t<=1.00000001)
    assert any(ok), (axis,origin)
    return sorted((a[ok,axis]+s[ok]*b[ok,axis]+t[ok]*c[ok,axis]).tolist())
points=[]
def sample(kind,o,lo,hi):
    points.append({'joint':kind,'sample':o,'gap_mm':round((hi-lo)*1000,5)})
for z in (-.86,-1.08,-1.307,-1.63,-1.76):
    for h in (.673,.748,.81):
        o=[0,h,z]
        sample('shell-back',o,max(axis_hits(shell,0,o)),min(axis_hits(back,0,o)))
for x in (.799,1.11,1.51,1.913,2.172):
    for h in (.599,.673,.712):
        o=[x,h,0]
        a=axis_hits(shell,2,o); b=axis_hits(pad,2,o); c=axis_hits(back,2,o)
        for label,sign in [('L',1),('R',-1)]:
            def local(k):return sorted(sign*(d+1.30) for d in k if sign*(d+1.30)>0)
            sample(label+'-shell-pad',o,max(local(b)),min(local(a)))
            sample(label+'-pad-back',o,max(local(c)),min(local(b)))
for x,z in [(.52,-.876),(.52,-1.3),(.52,-1.724)]+[(x,z) for x in (.518,1.183,1.961) for z in (-.39,-2.21)]:
    o=[x,0,z]
    sample('deck-cushion',o,max(y for y in axis_hits(shell,1,o) if y<.4),min(axis_hits(pad,1,o)))
report={}
for k in sorted(set(e['joint'] for e in points)):
    gaps=[e['gap_mm'] for e in points if e['joint']==k]
    report[k]={'samples':len(gaps),'min_mm':min(gaps),'max_mm':max(gaps)}
print(report)
(out/'support.json').write_text(json.dumps(dict(summary=report,samples=points),indent=2))
assert all(abs(e['gap_mm'])<1 for e in points),report
