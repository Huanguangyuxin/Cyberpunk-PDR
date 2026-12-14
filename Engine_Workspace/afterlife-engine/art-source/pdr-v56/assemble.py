"""Replace only selected surfaces inside existing GLB packages. Keep unrelated geometry byte-for-byte."""
raise SystemExit('v56 已停用。禁止重复装配贴图，请使用四份原母版和 pdr-v57 的几何校验流程。')
import json,struct,sys
from pathlib import Path
from collections import Counter
import numpy as np
folder=Path(sys.argv[1])
kit=np.load(folder/'parts.npz')
maps=Path(__file__).parent/'maps'
if (folder/'lod.json').exists():maps=maps.parent/'v4'/'maps'
if folder.name=='review5':maps=maps.parent.parent/'v5'/'maps'
def split(data):
    n=struct.unpack_from('<I',data,12)[0]
    g=json.loads(data[20:20+n])
    buf=data[28+n:]
    views=[buf[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in g['bufferViews']]
    return g,views
def array(i):
    a=g['accessors'][i];v=a['bufferView']
    n={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
    dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
    size=np.dtype(dt).itemsize
    return np.ndarray((a['count'],n),dt,views[v],a.get('byteOffset',0),strides=(g['bufferViews'][v].get('byteStride',n*size),size))
def prune(p):
    a=array(p['attributes']['POSITION'])
    tri=array(p['indices']).reshape(-1,3)
    # Weld only for component classification, retaining split normals for the export.
    ids=np.unique(a.round(5),axis=0,return_inverse=True)[1].flatten()
    parent=list(range(len(a)))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    for i,j,k in ids[tri]:
        parent[root(k)]=root(i);parent[root(j)]=root(i)
    keys=np.array([root(i) for i in ids[tri[:,0]]])
    remove=np.zeros(len(keys),bool);stats=Counter()
    for key in set(keys):
        rows=keys==key
        xyz=a[tri[rows].ravel()]
        lo=xyz.min(0);hi=xyz.max(0)
        w,h,d=hi-lo
        m=p['material']
        stats[tuple(float(round(x,3)) for x in (w,h,d))]+=1
        if ((m==0 and (abs(w-.2)<.001 or abs(w-.22)<.001 or (w<.06 and d<.06 and h>.21)))
           or (m==1 and abs(d-.19)<.001 and w<.05)
           or (m==7 and 26<w<27.1 and d<.08 and h<.60)):
            remove|=rows
    print('retire',p['material'],sum(remove),stats.most_common(6))
    return tri[~remove].ravel()
def view(blob):
    views.append(blob)
    g['bufferViews'].append({'buffer':0,'byteLength':len(blob)})
    return len(views)-1
def acc(a):
    a=np.ascontiguousarray(a)
    i=view(a.tobytes())
    entry=dict(bufferView=i,componentType=5126 if a.dtype.kind=='f' else 5125,
        type='SCALAR' if a.ndim==1 else 'VEC'+str(a.shape[1]),count=len(a))
    if entry['type']=='VEC3':
        entry.update(min=a.min(0).tolist(),max=a.max(0).tolist())
    g['accessors'].append(entry)
    return len(g['accessors'])-1
def primitive(key,mat):
    raw=kit[key]
    a,idx=np.unique(raw,axis=0,return_inverse=True)
    n=a[:,3:6];t=a[:,8:11]
    assert np.isfinite(a).all() and np.max(np.abs((n*t).sum(1)))<1e-5
    return dict(material=mat,indices=acc(idx.flatten().astype('<u4')),
                attributes={name:acc(a[:,i:j]) for name,i,j in [('POSITION',0,3),('NORMAL',3,6),('TEXCOORD_0',6,8),('TANGENT',8,12)]})
def pbr(slot,index=None):
    if slot in cache:return cache[slot]
    title=['Gunmetal','Satin','Bronze','Oxblood','Ink'][slot]
    def tex(label):
        name=title+'_'+label
        images=g.setdefault('images',[]);textures=g.setdefault('textures',[])
        images.append({'name':'V56_'+name,'mimeType':'image/png','bufferView':view((maps/(name+'.png')).read_bytes())})
        textures.append({'source':len(images)-1,'sampler':0})
        return {'index':len(textures)-1}
    if not g.get('samplers'):g['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)]
    if index is None:
        index=len(g['materials']);g['materials'].append({'name':'V56_'+title})
    ma=g['materials'][index]
    orm=tex('ORM')
    ma.update(pbrMetallicRoughness=dict(baseColorTexture=tex('BaseColor'),metallicRoughnessTexture=orm),
              normalTexture=dict(tex('Normal'),scale=.53),occlusionTexture=dict(orm,strength=.43))
    if src.name=='PDR-R8-Bar-Stool.glb' and slot==3:
        ma['pbrMetallicRoughness']['baseColorFactor']=[.60,.49,.46,1]
    cache[slot]=index
    return index
def compact(items,refs):
    used=sorted(set(o[k] for o,k in refs));mapping={v:i for i,v in enumerate(used)}
    for o,k in refs:o[k]=mapping[o[k]]
    return [items[i] for i in used]
def save(path):
    refs=[]
    for m in g['meshes']:
        for p in m['primitives']:
            refs.extend((p['attributes'],k) for k in p['attributes'])
            refs.append((p,'indices'))
    g['accessors']=compact(g['accessors'],refs)
    refs=[]
    def findtextures(node):
        if isinstance(node,dict):
            for k,v in node.items():
                if k.endswith('Texture') and 'index' in v:refs.append((v,'index'))
                else:findtextures(v)
    for mat in g['materials']:findtextures(mat)
    g['textures']=compact(g['textures'],refs)
    g['images']=compact(g['images'],[(t,'source') for t in g['textures']])
    refs=[(a,'bufferView') for a in g['accessors']+g['images']]
    keep=sorted(set(r[k] for r,k in refs))
    g['bufferViews']=compact(g['bufferViews'],refs)
    b=bytearray()
    for old,v in zip(keep,g['bufferViews']):
        v['byteOffset']=len(b);b.extend(views[old]);b.extend(bytes((-len(b))%4))
    g['buffers']=[dict(byteLength=len(b))]
    header=json.dumps(g,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(b)+len(header),len(header),b'JSON')+header+struct.pack('<I4s',len(b),b'BIN\0')+b)
for src in sorted((folder/'base').glob('*.glb')):
    g,views=split(src.read_bytes());cache={}
    for m in g['meshes']:
        key=m['name'];parts=m['primitives']
        if 'TRUSS_mesh' in key:
            for p in parts:
                index=p['material']
                if index not in (0,1,7):continue
                keep=prune(p)
                assert len(array(p['indices']))-len(keep)==3*{0:1448,7:1280,1:640}[index]
                used,remap=np.unique(keep,return_inverse=True)
                p['indices']=acc(remap.astype('<u4'))
                p['attributes']={k:acc(array(v)[used]) for k,v in p['attributes'].items()}
            for i in [0,1,2]:parts.append(primitive('01_part_'+str(i),pbr(i)))
        if key=='Fan blade plinth shoes':parts[:]=[primitive('02_Shoe_'+str(i),pbr(i)) for i in [0,1]]
        if key=='Fan blade uplight housing':parts[:]=[primitive('02_Housing_'+str(i),pbr(i)) for i in [0,2]]
        if key=='Fan blade footlight glass':parts[:]=[primitive('02_Glass_5',parts[0]['material'])]
        if key=='D189 Stage Side Booth Module':
            for i in (3,4):
                assert parts[i]['material']==i and 'Leather' in g['materials'][i]['name']
                parts[i]=primitive('03_part_'+str(i),pbr(i,i))
        if key=='R8_Tailored_Swivel_Stool':
            parts[:]=[primitive('04_part_'+str(i),pbr(i,j)) for j,i in enumerate([0,1,3])]
    assert cache
    dest=folder/'candidate'/src.name
    save(dest)
    print(dest.name,dest.stat().st_size)
