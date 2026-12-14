import json,numpy as np,struct,os,math,hashlib
from pathlib import Path
e=Path(os.environ['EV']);v=Path(os.environ['VV']);bounds={b['name']:b for b in json.loads((v/'after/bounds-after.json').read_text())}
def glb(path):
 b=Path(path).read_bytes();l=struct.unpack_from('<I',b,12)[0];a=json.loads(b[20:20+l]);buf=b[28+l:]
 def data(i):
  t=a['accessors'][i];view=a['bufferViews'][t['bufferView']]
  m={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[t['type']];dt=np.dtype({5123:'<u2',5125:'<u4',5126:'<f4'}[t['componentType']])
  return np.ndarray((t['count'],m),dt,buf,offset=view.get('byteOffset',0)+t.get('byteOffset',0),strides=(view.get('byteStride',m*dt.itemsize),dt.itemsize))
 return a,data
def triangles(path,name,material=''):
 a,d=glb('assets/'+path+'.glb');m=next(o for o in a['nodes'] if o.get('name')==name)
 return np.vstack([d(p['attributes']['POSITION'])[d(p['indices']).reshape(-1,3)] for p in a['meshes'][m['mesh']]['primitives'] if material in a['materials'][p['material']]['name']]).astype(float)
def sample(t,x,z,h,radius):
 s=t[np.max(abs(t[:,:,1]-h),axis=1)<.0001]
 assert len(s)>0,(h,len(s))
 angles=np.linspace(0,math.tau,97)
 pts=np.array([[x+f*radius*np.cos(a),z+f*radius*np.sin(a)] for f in [0,.45,.92,1] for a in angles])
 seen=np.zeros(len(pts),bool);heights=[]
 for tri in s:
  a=tri[:,[0,2]];m=(a[1:]-a[0]).T
  if abs(np.linalg.det(m))<1e-13:continue
  uv=(pts-a[0])@np.linalg.inv(m).T
  hit=(uv.min(1)>=-1e-5)&(uv.sum(1)<=1.00001)
  if np.any(hit):heights+=list(tri[:,1])
  seen|=hit
 assert seen.all(),(x,z,h,seen.sum())
 assert max(heights)-min(heights)<.00002
 return float(np.median(heights))
if __name__=='__main__':
 assert hashlib.sha256(Path('dist/forgeax-dist.json').read_bytes()).hexdigest()==json.loads((v/'build.json').read_text())['manifest']
 baseline={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in Path('assets').rglob('*') if f.is_file()}
 if not (e/'baseline.json').exists():(e/'baseline.json').write_text(json.dumps(baseline,indent=2))
 out=[]
 def add(name,x,h,z,angle=0,scale=1):out.append(dict(name=name,pos=[x,h,z],yaw=angle,scale=scale))
 tx=triangles('PDR-Step6-Architectural-Props','S6_SUITE_INTERIOR_FURNITURE')
 for code,cx,cz in [('W04',-28.10,-4.525),('E01',25.2,-28.735),('W01',-23.43,-27.6),('E04',23.43,-42.84)]:
  z=cz+.961
  h=sample(tx,cx,z,.4,.148)
  q=tx[(tx[:,:,1].max(1)>.40001)&(tx[:,:,1].min(1)<.59)]
  lo=q.min(1)[:,[0,2]];hi=q.max(1)[:,[0,2]]
  gap=np.linalg.norm(np.maximum(0,np.maximum(lo-[cx,z],[cx,z]-hi)),axis=1).min()-.148
  print(code,'tray clearance',gap);assert gap>.02
  add('AB_TEA_'+code+'__WING_'+('WEST' if cx<0 else 'EAST'),cx,h,z,math.pi if cx<0 else 0)
 top=triangles('PDR-Step3-Props-Stairs','S3_VIP_LOUNGE_TABLE')
 for code in ['W1','W2','E1','E2']:
  b=bounds['PDR/HP3/VIP_'+code+'_LOUNGE_TABLE']
  x,y,z=(np.array(b['min'])+b['max'])*.5
  dz=.17;dx=-np.sign(x)*math.sqrt(.2**2-dz**2);sc=.83
  h=sample(top,dx,dz,.563,.148*sc)
  assert .2-.148*sc>.068 and .2+.148*sc<.333
  add('AB_TERRACE_VIP_'+code,x+dx,b['min'][1]+h,z+dz,math.pi if x<0 else 0,sc)
 for b in bounds.values():
  if b['name'].startswith('SSB_TABLE_D') and b['min']:
   cx,cy,cz=(np.array(b['min'])+b['max'])*.5;s=-np.sign(cx)
   h=sample(triangles('D189-Stage-Side-Booth','D189 Stage Side Booth Table'),1.49,-1.46,.69,.148)
   add('AB_'+b['name'],cx+s*.17,h,cz-s*.16,0 if s==1 else math.pi)
 assert len(out)==14
 add('AB_BAR',10.36,sample(triangles('D189-Rear-Finishes','Folded pewter guest counter'),10.36,-8.24,1.107,.177),-8.24)
 old='Club_Upper_WB015_bcf6514f'
 screen=np.unique(triangles(old,'STAGE_PLATFORM_DJ','M_SCREEN').reshape(-1,3),axis=0)
 print('screen',screen.min(0),screen.max(0))
 roof=triangles(old,'ARCH_ROOF_SLAB')
 for x in [-6.9,6.9]:print('roof',sample(roof,x,-37.8,6.884,.37)+.65)
 (e/'placements.json').write_text(json.dumps(out,indent=2))
 for s in (-1,1):
  yaw=-s*math.pi/18
  for dx in (-.34,.34):
   for dy in (-.18,.18):
    x=s*6.9+dx*math.cos(yaw)-dy*math.sin(yaw)
    z=-37.8-dx*math.sin(yaw)-dy*math.cos(yaw)
    y=sample(roof,x,z,8.9,.110)+.65
    print('Upper bearing',x,z,y)
    assert abs(y-9.55)<.000005
