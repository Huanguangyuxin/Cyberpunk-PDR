from bays import *
import hashlib
S=Path(os.environ['S']);A=Path.cwd()
readjson=lambda p:json.loads(p.read_text())
layout=readjson(ev/'layout.json');parts=readjson(ev/'r4/parts.json')
report={'mounts':{},'channels':{},'protected':{},'budget':{}}
for name in ['PDR-Step9-Obsidian-Ceiling.glb','PDR-Step8-Botanicals.glb','pdr-suite-doors.ts','pdr-physical-navigation.ts','PDR-Step10-Ring-Walls.glb','D189-Phase2-Ring.glb','pdr-step10-ring-walls.ts']:
 f=Path('assets')/name
 sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
 assert sha(f)==sha(S/f)
 report['protected'][name]=sha(f)
for n,p in parts.items():report['budget'][n]=sum(len(row[-1]) for row in p)
c=report['budget'];assert c['reader']<=1100 and c['plaque']+max(c[p['code']] for p in layout['placements'])<=900 and c['air']<=500
stone=np.concatenate([t for n,m,t in geom('PDR-Step10-','STONE_WALL')])
shell={n:t for n,m,t in geom('Club_Upper','VIP_.._SHELL') if m==45}
donor=np.concatenate([t for n,m,t in geom('PDR-Step6-','SUITE_DOOR_LEAF')])
def support(t,x,y,z):
 q=t[np.max(abs(t[:,:,0]-x),axis=1)<.00001]
 assert len(q)>0,x
 r=q[:,:,1:]-[y,z];s=np.roll(r,1,axis=1)
 det=r[:,:,0]*s[:,:,1]-r[:,:,1]*s[:,:,0]
 hits=q[(det.min(1)>=-1e-9)|(det.max(1)<=1e-9)]
 assert len(hits),(x,y,z)
 return abs(hits[0,0,0])
survey=readjson(ev/'measure.json')
def area(T):return np.sum(np.abs(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1]))/2
old=sum(area(t) for _,_,t in geom('PDR-Step9-','S9_RING_CONTINUOUS'))
for key in ('PDR-Step6-','PDR-Step9-'):
 os.chdir(A)
 f=next(Path('assets').glob(key+'*.glb'))
 g0,r0=load(key)
 os.chdir(S)
 g,r=load(key)
 meta=readjson(Path(str(f)+'.meta.json'));base=readjson(A/Path(str(f)+'.meta.json'))
 assert all(x in meta['subAssets'] for x in base['subAssets'])
 for k in ['materials','images','samplers','textures']:assert g0.get(k)==g.get(k)
 assert g['nodes'][:len(g0['nodes'])]==g0['nodes']
 for i,mesh in enumerate(g0['meshes']):
  if mesh['name'].startswith('S6_V61_'):continue
  assert g['meshes'][i]==mesh
  for p in mesh['primitives']:
   for j in [*p['attributes'].values(),p['indices']]:assert r0(j).tobytes()==r(j).tobytes(),(mesh['name'],j)
 for mesh in g['meshes']:
  if not re.search('S6_V61_|RING_CONTINUOUS_SOFFIT',mesh['name']):continue
  ntri=0;err=0
  for p in mesh['primitives']:
   idx=r(p['indices']).flatten()
   X,N,U,T=[r(p['attributes'][k])[idx].astype(float) for k in ['POSITION','NORMAL','TEXCOORD_0','TANGENT']]
   assert np.isfinite(np.c_[X,N,U,T]).all()
   err=max(err,np.max(abs(np.linalg.norm(N,axis=1)-1)),np.max(abs(np.linalg.norm(T[:,:3],axis=1)-1)),np.max(abs((T[:,:3]*N).sum(1))))
   assert err<.001 and np.all(abs(T[:,3])==1)
   D=U[1::3]-U[::3];E=U[2::3]-U[::3]
   assert (abs(D[:,0]*E[:,1]-D[:,1]*E[:,0])>1e-14).all(),mesh['name']
   ntri+=len(idx)//3
  report['channels'][mesh['name']]=[ntri,err]
ceiling=np.concatenate([t for _,_,t in geom('PDR-Step9-','S9_RING_CONTINUOUS')])
assert old==area(ceiling) and layout['holes']==readjson(ev/'layout-v61.json')['holes']
report['ceiling']={'holes':len(layout['holes']),'areaDelta':old-area(ceiling),'soffitY':float(ceiling[0,0,1]),'stoneTop':float(stone[:,:,1].max())}
for a,b,c,d in layout['holes']:assert not rect_hit(ceiling,a+.00001,b-.00001,c+.00001,d-.00001)
for p in layout['placements']:
 code=p['code'];x=p['x'];z=p['z'];h=p['floor'];s=np.sign(x)
 M=np.concatenate([t for n,m,t in geom('PDR-Step6-',p['key'])])
 M=M[abs(M[:,:,2].mean(1)-z)<.21]
 row=report['mounts'][code]={}
 if h:
  wall=shell['VIP_'+code+'_SHELL']
  for side in [-1,1]:
   for y in [4.68,5.3,6.30]:
    w=support(wall,s*10.484,y-.85,z+side*.171)
    gap=1000*(w-abs(M[:,:,0]).max());assert 0<=gap<=.2
  row['sleeveWallMm']=gap
 else:
  a,b=[np.array(survey['leaves'][code+'_'+str(i)]) for i in (0,1)]
  travel=(a[1,2]-b[0,2])/2+.031
  row['travel']=travel
  row['sweepClearance']=min(abs(v[:,0].mean())-abs(donor[:,:,0]).max() for v in [a,b])-abs(M[:,:,0]).max()
  assert row['sweepClearance']>.63
 for kind,y,dz,dy in [('reader',1.22,.04,.078),('plaque',1.58,.08,.045)]:
  pts=M[(abs(M[:,:,2].mean(1)-z)<.1)&(abs(M[:,:,1].mean(1)-h-y)<.1)&(abs(M[:,:,0]).max(1)<abs(x)-.00004)]
  assert abs((pts[:,:,1].max()+pts[:,:,1].min())/2-h-y)<.00001,(code,kind,bounds(pts))
  gaps=[]
  for i in [-1,0,1]:
   for j in [-1,0,1]:
    w=support(M if h else stone,x,h+y+dy*i,z+dz*j)
    gaps.append((w-abs(pts[:,:,0]).max())*1000)
  assert min(gaps)>=0 and max(gaps)<=.2,(code,gaps)
  row[kind+'GapMm']=max(gaps)
os.chdir(A)
src=Path('assets/pdr-newlayout.pack.ts')
assert 'step6Props.updateReader(sceneElapsed,eye);' in (S/src).read_text()
report['trim']={}
for w in ['WEST','EAST','FRONT','REAR']:
 T=np.concatenate([t for n,m,t in geom('PDR-Step10-','BASE_SKIRTING')])
 os.chdir(S)
 bars=np.concatenate([t for n,m,t in geom('PDR-Step6-','V61_TRIM__WING_'+w)])
 os.chdir(A)
 report['trim'][w]=len(bars)
 assert np.max(abs(bars[:,:,1]))<.914
for xsign in [-1,1]:
 for zsign in [-1,1]:
  x=xsign*14.409;z=.468 if zsign>0 else -44.405
  corners=[]
  for w in [('EAST' if xsign>0 else 'WEST'),('FRONT' if zsign>0 else 'REAR')]:
   os.chdir(S)
   t=np.concatenate([t for n,m,t in geom('PDR-Step6-','V61_TRIM__WING_'+w)]).reshape(-1,3)
   pts=np.unique(t[(abs(t[:,0]-x)<.024)&(abs(t[:,2]-z)<.024)],axis=0)
   assert len(pts)==24,(w,len(pts))
   assert abs((pts[:,0]-x)*xsign-(pts[:,2]-z)*zsign).max()<.000003
   corners.append(pts)
  assert np.array_equal(*corners)
os.chdir(A)
print(report['mounts'],report['ceiling'])
(ev/'geometry.json').write_text(json.dumps(report,indent=2))
