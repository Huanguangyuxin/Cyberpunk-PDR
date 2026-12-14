import os,json,numpy as np,hashlib,struct
from pathlib import Path
E=Path(os.environ['E']);R=Path(os.environ['AB']);V=Path(os.environ['VV'])
out={}
for k,count in [('A-service',7),('B-stage',3)]:
 f=R/(k+'.glb');src=f.read_bytes()
 n=struct.unpack_from('<I',src,12)[0];a=json.loads(src[20:20+n]);buf=src[28+n:]
 assert not any(a.get(j) for j in ['images','animations','cameras','lights']) and len(a['meshes'])==2 and len(a['nodes'])==count
 def acc(idx):
  u=a['accessors'][idx];v=a['bufferViews'][u['bufferView']];d=np.dtype({5123:'<u2',5125:'<u4',5126:'<f4'}[u['componentType']]);l={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[u['type']]
  return np.ndarray((u['count'],l),d,buf,offset=v.get('byteOffset',0)+u.get('byteOffset',0),strides=(v.get('byteStride',d.itemsize*l),d.itemsize))
 stats=[]
 for mesh in a['meshes']:
  tris=0;dot=0;err=0;uvMin=1;edges=[]
  for p in mesh['primitives']:
   ind=acc(p['indices']).reshape(-1,3);tris+=len(ind)
   x,n,t,uv=[acc(p['attributes'][i])[ind].astype(float) for i in ['POSITION','NORMAL','TANGENT','TEXCOORD_0']]
   for v in (x,n,t,uv):assert np.isfinite(v).all()
   assert (abs(t[:,:,3])==1).all()
   dot=max(dot,abs((n*t[:,:,:3]).sum(axis=2)).max())
   err=max(err,*[abs(np.linalg.norm(v,axis=2)-1).max() for v in (n,t[:,:,:3])])
   uvMin=min(uvMin,abs(np.linalg.det(uv[:,1:]-uv[:,:1])).min())
   edges.append(float(x[:,:,1].min()))
  stats.append(dict(tris=tris,maxDot=float(dot),lengthError=float(err),minUvDet=float(uvMin),low=min(edges)))
 print(k,stats)
 out[k]=dict(sha256=hashlib.sha256(src).hexdigest(),nodes=count,meshes=stats)
 for m in stats:assert m['maxDot']<.001 and m['lengthError']<.001 and m['minUvDet']>1e-12
 bounds=json.loads((V/'after/bounds-after.json').read_text())
 if k=='A-service':
  gap=[]
  for o in a['nodes']:
   x,h,z=o['translation']
   if o['mesh']==1:
    assert abs(h-1.107)<1e-5;continue
   assert abs(h-.69)<1e-5
   r=min([v for v in bounds if v['min'] and v['name'].startswith('SSB_TABLE_D')],key=lambda v:abs((sum([v['min'][0],v['max'][0]])/2)-x)+abs((v['min'][2]+v['max'][2])/2-z))
   cx=(r['min'][0]+r['max'][0])/2;cz=(r['min'][2]+r['max'][2])/2
   s=1 if x<0 else -1
   gap.append(.486-np.hypot(cx-x,cz-z)-.148)
   gap.append(np.hypot(cx-.20*s-x,cz+.14*s-z)-.148-.078)
   for v in bounds:
    if v['min'] and v['name'].startswith('DRINK_BOOTH_'+r['name'][-3:]) and v['name'].endswith(('COUPE','TUMBLER')):
     gap.append(np.hypot((v['min'][0]+v['max'][0])/2-x,(v['min'][2]+v['max'][2])/2-z)-.148-(v['max'][0]-v['min'][0])/2)
  assert len(gap)==24 and min(gap)>.05
  out[k]['minimumClearanceM']=min(gap)
 else:
  for o in a['nodes']:
   x,h,z=o['translation']
   if o['mesh']==0:assert abs(h-1.50)<1e-5 and abs(z+41.55)<1e-5
   else:
    assert abs(h-6.05)<1e-5 and abs(z+37.8)<1e-5 and abs(abs(x)-6.9)<1e-5
    assert abs(o['rotation'][1]+np.sign(x)*np.sin(np.pi/36))<1e-5
assert json.loads((V/'sync.json').read_text())['dist']['manifest']==hashlib.sha256(Path('dist/forgeax-dist.json').read_bytes()).hexdigest()
(E/'validation.json').write_text(json.dumps(out,indent=2))
