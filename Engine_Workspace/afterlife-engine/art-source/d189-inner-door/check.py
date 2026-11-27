"""Recheck exported channels, indexed geometry, swing and clearance in engine metres."""
from pathlib import Path
import hashlib,json,mmap,struct
import numpy as np
from tangent_frame import certify

folder=Path(__file__).resolve().parent
glb=folder/'D189-Inner-Door.glb'
with glb.open('rb') as handle:
    data=mmap.mmap(handle.fileno(),0,access=mmap.ACCESS_READ)
length=struct.unpack_from('<I',data,12)[0];j=json.loads(data[20:20+length])
def load(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
    dtype=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']])
    size={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    return np.ndarray((a['count'],size),dtype,buffer=data,offset=28+length+v.get('byteOffset',0)+a.get('byteOffset',0),
                      strides=(v.get('byteStride',size*dtype.itemsize),dtype.itemsize))
quality=certify(glb,False)
r=dict(file=glb.name,bytes=glb.stat().st_size,sha256=hashlib.sha256(data).hexdigest(),
       matrix='two hinged meshes in pivot-local coordinates; frame in world',nodes={},
       totals={k:sum(x[k] for x in quality) for k in ('triangles','uvCollapsedRealTriangles','zeroAreaTriangles','badIndexedCornersBefore')},
       window=dict(leafWidthM=1.061,glazingWidthM=.835,glazingFraction=.835/1.061,leafHeightM=2.604,kickHeightM=.442,kickRatio=.442/2.604),
       geometryMeters={},clearSpaceBetweenLeaves={})
for n in j['nodes']:
    name=n['name'];mesh=j['meshes'][n['mesh']]
    row=r['nodes'][name]={'pivot':n.get('translation',[0,0,0]),'materials':[],'triangles':0}
    ps=[]
    for prim in mesh['primitives']:
        ids=load(prim['indices']).ravel();attrs=prim['attributes']
        assert {'POSITION','TEXCOORD_0','TANGENT','NORMAL'}<=set(attrs)
        for key,i in attrs.items():assert np.isfinite(load(i)[ids]).all()
        normal=load(attrs['NORMAL'])[ids];tan=load(attrs['TANGENT'])[ids]
        assert np.max(abs(np.linalg.norm(normal,axis=1)-1))<5e-4
        assert np.max(abs(abs(tan[:,3])-1))<5e-4
        coords=load(attrs['POSITION'])[ids]
        if j['materials'][prim['material']]['name']=='Inner | Engraved pale alloy':
            r['engravedWordmarkY']=[float(coords[:,1].min()),float(coords[:,1].max())]
        ps.append(coords);row['materials'].append(j['materials'][prim['material']]['name'])
        row['triangles']+=len(ids)//3
    pos=np.concatenate(ps);r['geometryMeters'][name]={'localMin':pos.min(axis=0).tolist(),'localMax':pos.max(axis=0).tolist()}
    if name=='INNER_DOOR_W':
        for angle in (0,42.5,85):
            a=np.deg2rad(-angle);x=-1.032+np.cos(a)*pos[:,0]+np.sin(a)*pos[:,2]
            r['clearSpaceBetweenLeaves'][str(angle)]=float(-2*max(x))
r['surfaceTextures']={}
for mat in j['materials']:
    b=mat['pbrMetallicRoughness'];r['surfaceTextures'][mat['name']]=dict(albedo='baseColorTexture' in b,roughMetal='metallicRoughnessTexture' in b,normal='normalTexture' in mat,alphaMode=mat.get('alphaMode','OPAQUE'))
(folder/'asset-check.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print(r['sha256'],r['bytes'],r['totals'],r['clearSpaceBetweenLeaves'])
assert not any(r['totals'][k] for k in ('uvCollapsedRealTriangles','zeroAreaTriangles','badIndexedCornersBefore'))
assert r['clearSpaceBetweenLeaves']['85']>=1.699437
