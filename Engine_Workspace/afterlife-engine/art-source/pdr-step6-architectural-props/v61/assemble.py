"""Append only visual assemblies to the Step 6 scene. Cut real slots in the Step 9 soffit."""
from bays import *
import collections,hashlib
dst=Path(os.environ['S'])/'assets'
parts=json.loads((ev/'r3/parts.json').read_text())
batch=collections.defaultdict(lambda:collections.defaultdict(list))
placements=[];holes=[];stats={}
def begin(key):
 global f,g,b
 f=next(Path('assets').glob(key+'*.glb'));g=header(f)
 raw=f.read_bytes();b=bytearray(raw[28+struct.unpack_from('<I',raw,12)[0]:])
def acc(data,index=False):
 x=np.array(data,dtype='<u4' if index else '<f4');n=len(g['bufferViews'])
 g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=x.nbytes,target=34963 if index else 34962))
 b.extend(x.tobytes())
 a=dict(bufferView=n,componentType=5125 if index else 5126,count=len(x),type='SCALAR' if index else 'VEC'+str(x.shape[1]))
 if not index:a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
 g['accessors'].append(a);return len(g['accessors'])-1
def write():
 g['buffers'][0]['byteLength']=len(b)
 s=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode();s+=b' '*(-len(s)%4)
 (dst/f.name).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(b)+len(s)+28,len(s),b'JSON')+s+struct.pack('<I4s',len(b),b'BIN\0')+b)
def emit(k,m,t):
 batch[k][m].append(np.array(t,float))
def add(k,group,c,R):
 R=np.array(R);assert abs(np.linalg.det(R))==1
 for m,label,p,i in parts[group]:
  pts=np.einsum('ij,kj->ki',R,np.array(p)*.001)+c
  emit(k,m,pts[np.array(i)[:,::int(np.linalg.det(R))]])
def box(k,m,c,d):
 p=np.array([[x,y,z] for z in (-1,1) for x,y in [(1,1),(-1,1),(-1,-1),(1,-1)]])*d*.5+c
 faces=[[0,2,1],[0,3,2],[4,5,6],[4,6,7]]
 for i in range(4):
  j=(i+1)%4;faces.extend([[i,j,j+4],[j+4,i+4,i]])
 emit(k,m,p[faces])
def key(kind,w):return 'S6_V61_'+kind+'__WING_'+w
for code,zc in {**codes,'W1':-24.3,'E1':-24.3,'W2':-34.5,'E2':-34.5}.items():
 s=1 if code.startswith('E') else -1
 upper=len(code)==2;fl=4.05 if upper else 0
 w='EAST' if s>0 else 'WEST';k=key('VIP2' if upper else 'VIP1',w)
 z=zc-(.92 if upper else 1.393 if code=='E04' else 1.475)
 X=10.409 if upper else 17.546
 if upper:
  # Walnut jamb sleeve bridges the old 300 x 200 mm indicator without penetrating it.
  box(k,16,[s*10.426,5.49055,z],[.034,1.7189,.366])
  for sign in [-1,1]:
   box(k,0,[s*10.46345,5.49055,z+sign*.171],[.0409,1.7189,.024])
   box(k,1,[s*10.4065,5.49055,z+sign*.169],[.005,1.7189,.006])
 R=[[0,0,-s],[0,1,0],[s,0,0]]
 for group,h in [('reader',1.22),('plaque',1.58),(code,1.58)]:
  add(k,group,[s*X,fl+h,z],R)
 placements.append(dict(code=code,x=s*X,z=z,floor=fl,key=k))
obs=obstructions()
for w,x,z in [('WEST',-16.63,-42.275),('EAST',16.63,-42.275),('FRONT',12.90,1.30),('REAR',12.525,-45.30)]:
 k=key('MEP',w)
 assert not rect_hit(obs,x-.3,x+.3,z-.3,z+.3),w
 add(k,'hatch',[x,2.985,z],[[1,0,0],[0,0,-1],[0,1,0]])
 side=w in ['WEST','EAST']
 if w=='FRONT':continue
 for u in ([-4.1,-10,-16,-22,-28,-34,-39,-42.275] if side else [-12,-8,-4,0,4,8,12]):
  a,c=(np.sign(x)*17.42,u) if side else (u,-47.432)
  dx,dz=(.0475,.8) if side else (.8,.0475)
  rect=[a-dx,a+dx,c-dz,c+dz]
  assert not rect_hit(obs,*rect)
  holes.append(rect)
  add(k,'air',[a,2.985,c],np.eye(3) if side else [[0,0,1],[0,1,0],[-1,0,0]])
def runs(lo,hi,cuts):
 for a,d in sorted(cuts):
  if a>lo+.04:yield lo,a
  lo=max(lo,d)
 if lo<hi-.04:yield lo,hi
def strip(w,axis,face,sign,lo,hi,inner,base):
 # Miter both returns about the actual intersection of the two finished faces.
 k=key('TRIM',w); y=.147 if base else .902
 depth=.0215
 def world(u,v,d):
  a=face+sign*d
  return [a,y+v,u] if axis==0 else [u,y+v,a]
 def pt(u,v,d):
  if inner and (abs(abs(u)-14.409)<.0001 or abs(u-.468)<.0001 or abs(u+44.405)<.0001):
   u+=d*(1 if u>0 else -1)
  return world(u,v,d)
 prof=[(-.011,0),(-.011,depth-.002),(-.009,depth),(-.007,depth),(-.005,depth-.002),(-.003,depth),(.003,depth),(.005,depth-.002),(.007,depth),(.009,depth),(.011,depth-.002),(.011,0)]
 for i,((v,d),(v1,d1)) in enumerate(zip(prof,prof[1:])):
  P=[pt(lo,v,d),pt(hi,v,d),pt(hi,v1,d1),pt(lo,v1,d1)]
  I=[[0,1,2],[2,3,0]]
  if (axis==0)==(sign>0):I=[a[::-1] for a in I]
  emit(k,1 if i in (2,5,8) else 0,np.array(P)[I])
 # End returns only at square terminations. The diagonal edges meet the next wing.
 for u in (lo,hi):
  if inner and min(abs(abs(u)-14.409),abs(u-.468),abs(u+44.405))<1e-6:continue
  root=world(u,0,0)
  for i in range(10):
   f=[root,world(u,*prof[i]),world(u,*prof[i+1])]
   if (np.cross(np.subtract(f[1],root),np.subtract(f[2],root))[2-axis]>0)!=(u==hi):f.reverse()
   emit(k,0,[f])
for s,w in [(-1,'WEST'),(1,'EAST')]:
 plants=([(1,2.5),(23.5,25.6),(30,31.4),(35,36.4),(41,42.6)] if s<0 else [(5.5,7.2),(23.1,24.7),(28.2,29.7),(33.2,34.7),(38.2,39.7),(43.1,44.8)])
 cuts=[(-12.49,-9.91)]+[(z-1.29,z+1.29) for code,z in codes.items() if code[0]==w[0]]+[(-b-.08,-a+.08) for a,b in plants]
 for base in [True,False]:
  for a,d in runs(-47.24,3.24,cuts):strip(w,0,s*17.546,-s,a,d,False,base)
  for a,d in runs(-44.405,.468,[(-17.14,-13.26)]+[(-z-1.55,-z+1.55) for z in [1.5,6.2,10.85,19.3,24.7,30.1,35.5,41.1]]):strip(w,0,s*14.409,s,a,d,True,base)
for w,F,Z,s,cuts,relief in [('FRONT',3.468,.468,1,[(-10.18,-6.52),(-2.46,2.46),(6.52,10.18)],[-12,-7.95,-4.32,4.32,8.55,12.3]),('REAR',-47.53,-44.405,-1,[(-10.98,-7.72),(5.12,8.78)],[-11.15,-6.7,-3.58,3.65,8.15,12.45])]:
 for base in [True,False]:
  for a,d in runs(-17.24,17.24,cuts):strip(w,2,F,-s,a,d,False,base)
  for a,d in runs(-14.409,14.409,([(-2.46,2.46)] if s>0 else [])+[(x-1.55,x+1.55) for x in relief]):strip(w,2,Z,s,a,d,True,base)
begin('PDR-Step6-')
for k,M in batch.items():
 prim=[];stats[k]=0
 for m,ts in M.items():
  t=np.concatenate(ts).astype('f4').astype(float)
  stats[k]+=len(t)
  n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);L=np.linalg.norm(n,axis=1)
  assert L.min()>1e-11,(k,m,L.min())
  n/=L[:,None]
  u=np.cross(np.eye(3)[(abs(n).argmax(1)+1)%3],n);u/=np.linalg.norm(u,axis=1)[:,None]
  v=np.cross(n,u)
  uv=np.stack([np.sum(t*q[:,None],axis=2) for q in [u,v]],axis=2)*(.024 if m==7 else .34)+.32
  A=np.concatenate([t,n[:,None].repeat(3,1),np.c_[u,np.ones(len(u))][:,None].repeat(3,1),uv],axis=2)
  verts,idx=np.unique(A.astype('f4').reshape(-1,12),axis=0,return_inverse=True)
  prim.append(dict(material=m,attributes=dict(POSITION=acc(verts[:,:3]),NORMAL=acc(verts[:,3:6]),TANGENT=acc(verts[:,6:10]),TEXCOORD_0=acc(verts[:,10:])),indices=acc(idx.flatten(),True)))
 g['scenes'][0]['nodes'].append(len(g['nodes']))
 g['nodes'].append(dict(name=k,mesh=len(g['meshes'])))
 g['meshes'].append(dict(name=k+'_mesh',primitives=prim))
write()
# Clip source triangles with interpolated author UVs. No disturbance to cove, lighting or inlays.
begin('PDR-Step9-')
_,read=load('PDR-Step9-')
p=g['meshes'][next(n['mesh'] for n in g['nodes'] if n['name']=='S9_RING_CONTINUOUS_SOFFIT')]['primitives'][0]
attrs=p['attributes'];a=np.concatenate([read(i) for i in attrs.values()],axis=1)
T=a[read(p['indices']).reshape(-1,3)].astype(float)
def split(P,i,v,sgn):
 keep=[];other=[]
 for h,q in zip(P,[*P[1:],P[0]]):
  x=(h[i]-v)*sgn;y=(q[i]-v)*sgn
  if x>=0:keep.append(h)
  if x<=0:other.append(h)
  if x*y<0:
   r=h+(q-h)*x/(x-y);keep.append(r);other.append(r)
 return keep,other
assert list(attrs)[0]=='POSITION'
for a,bx,c,d in holes:
 mask=(T[:,:,0].min(1)<bx)&(T[:,:,0].max(1)>a)&(T[:,:,2].min(1)<d)&(T[:,:,2].max(1)>c)
 extra=[]
 for tri in T[mask]:
  poly=list(tri)
  for dim,v,sgn in [(0,a,1),(0,bx,-1),(2,c,1),(2,d,-1)]:
   if len(poly)<3:break
   poly,r=split(poly,dim,v,sgn)
   extra.extend([[r[0],r[i],r[i+1]] for i in range(1,len(r)-1)])
 T=np.concatenate([T[~mask],extra])
T=T.astype('f4')
T=T[np.abs(np.cross(T[:,1,:3]-T[:,0,:3],T[:,2,:3]-T[:,0,:3])[:,1])>1e-10]
verts,idx=np.unique(T.reshape(-1,T.shape[-1]),axis=0,return_inverse=True)
j=0
for k,i in list(attrs.items()):
 n=read(i).shape[1];attrs[k]=acc(verts[:,j:j+n]);j+=n
p['indices']=acc(idx.flatten(),True);write()
(ev/'layout.json').write_text(json.dumps(dict(placements=placements,holes=holes,stats=stats),indent=2))
print(stats)
