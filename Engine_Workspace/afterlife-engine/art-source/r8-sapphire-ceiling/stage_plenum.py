"""Retire independent service parts wholly enclosed over the stage. Preserve shared runs."""
import numpy as np

LOW=np.array([-5.99,7.60-.65,-43.99])
HIGH=np.array([5.99,9.54-.65,-38.10])
SERVICES=('MEP_DUCTS','MEP_NET_C','MEP_NET_F','MEP_NET_M','MEP_PIPES',
          'MEP_TRANSVERSE_SERVICES','MEP_TRAYS_WIRES_JBOX')
DTYPES={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}
WIDTH={'VEC4':4,'VEC3':3,'VEC2':2,'SCALAR':1}

def channel(doc,i):
    a=doc.doc['accessors'][i];v=doc.doc['bufferViews'][a['bufferView']]
    dt=np.dtype(DTYPES[a['componentType']]);w=WIDTH[a['type']]
    return np.ndarray((a['count'],w),dt,buffer=doc.block(a['bufferView']),
                      offset=a.get('byteOffset',0),strides=(v.get('byteStride',w*dt.itemsize),dt.itemsize))

def subchannel(doc,source,values):
    a=dict(doc.doc['accessors'][source]);v=dict(doc.doc['bufferViews'][a['bufferView']])
    data=np.asarray(values,dtype=DTYPES[a['componentType']]).tobytes()
    v.pop('byteStride',None);v.update(byteOffset=0,byteLength=len(data))
    buf=doc.add('bufferViews',v);doc.extra[buf]=data
    a.pop('byteOffset',None);a.update(count=len(values),bufferView=buf)
    if 'min' in a:a['min']=values.min(0).tolist()
    if 'max' in a:a['max']=values.max(0).tolist()
    return doc.add('accessors',a)

def fully_enclosed_islands(pos,indices):
    # Join split normal/UV vertices at the same point to recover physical shells.
    _,weld=np.unique(np.round(pos,5),axis=0,return_inverse=True)
    count=int(weld.max())+1;parent=list(range(count))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    for i,j,k in weld[indices]:
        g=root(i);parent[root(j)]=g;parent[root(k)]=g
    roots=np.array([root(i) for i in range(count)])
    contained=np.all((pos>=LOW)&(pos<=HIGH),axis=1)
    crosses=set(roots[weld[~contained]])
    island_keys=roots[weld[indices[:,0]]]
    return np.array([k not in crosses for k in island_keys])

def prune_stage_only(doc):
    report={}
    for name in SERVICES:
        node=doc.names[name]
        assert not any(k in node for k in ('translation','rotation','scale','matrix'))
        mesh=doc.doc['meshes'][node['mesh']];live=[];removed=0
        for p in mesh['primitives']:
            at=p['attributes'];pos=channel(doc,at['POSITION']);idx=channel(doc,p['indices']).reshape(-1,3)
            mask=fully_enclosed_islands(pos,idx)
            if not mask.any():live.append(p);continue
            removed+=int(mask.sum())
            if mask.all():continue
            keep,idx2=np.unique(idx[~mask].reshape(-1),return_inverse=True)
            attrs={k:subchannel(doc,i,channel(doc,i)[keep]) for k,i in at.items()}
            live.append({**p,'attributes':attrs,'indices':subchannel(doc,p['indices'],idx2.reshape(-1,1))})
        mesh['primitives']=live
        assert live
        report[name]=removed
    return report
