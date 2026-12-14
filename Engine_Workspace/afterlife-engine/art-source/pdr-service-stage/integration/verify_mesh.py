from measure import *
vsrc=Path(os.environ['V'])
f=vsrc/'PDR-Service-Stage.glb'
a,d=glb(f)
assert len(a['meshes'])==6 and len(a['nodes'])==20 and not a.get('images') and not a.get('cameras')
out={}
for m in a['meshes']:
 total=0;maxdot=0;maxerr=0;uvdet=1;low=20
 for p in m['primitives']:
  i=d(p['indices']).reshape(-1,3)
  pos,n,t,u=[d(p['attributes'][k])[i].astype(float) for k in ('POSITION','NORMAL','TANGENT','TEXCOORD_0')]
  low=min(low,pos[:,:,1].min())
  assert all(np.isfinite(x).all() for x in (pos,n,t,u)) and (abs(t[:,:,3])==1).all()
  maxdot=max(maxdot,abs((n*t[:,:,:3]).sum(2)).max())
  maxerr=max(maxerr,*[abs(np.linalg.norm(x,axis=2)-1).max() for x in (n,t[:,:,:3])])
  uvdet=min(uvdet,abs(np.linalg.det(u[:,1:]-u[:,:1])).min())
  assert maxdot<.001 and maxerr<.001 and uvdet>1e-12 and np.linalg.norm(np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]),axis=1).min()>1e-12
  if m['name']=='AB D053 Amber':
   uv=d(p['attributes']['TEXCOORD_1'])[i]
   assert uv.min()>=0 and uv.max()<=1 and uv[:,:,0].max()>.8
  total+=len(i)
 out[m['name']]=dict(tris=total,normalError=maxerr,nt=maxdot,uv=uvdet,minY=low)
print(out)
assert out['AB Ice service']['minY']==out['AB Reserve hardware']['minY']==0
cache={o['name']:o for o in a['nodes']}
for rec in json.loads((e/'placements.json').read_text())[:14]:
 o=cache[rec['name']]
 assert a['meshes'][o['mesh']]['name']=='AB Ice service'
 assert np.linalg.norm(np.array(o['translation'])-rec['pos'])<.000005
 assert abs(o.get('scale',[1])[0]-rec['scale'])<1e-6
(e/'mesh-check.json').write_text(json.dumps(out,indent=2))
