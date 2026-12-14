from scan import *
import os
ev=Path(os.environ['EV'])
def load(key):
 f=next(Path('assets').glob(key+'*.glb')).resolve()
 g=header(f)
 with f.open('rb') as b:
  b.seek(12); offset=28+struct.unpack('<I',b.read(4))[0]
 def read(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
  dt={5126:'f4',5123:'u2',5125:'u4',5121:'u1'}[a['componentType']]
  shape=(a['count'],dict(SCALAR=1,VEC3=3,VEC4=4,VEC2=2)[a['type']])
  assert not v.get('byteStride')
  return np.memmap(f,mode='r',dtype=dt,offset=offset+v.get('byteOffset',0)+a.get('byteOffset',0),shape=shape)
 return g,read
def geom(key,rx):
 g,read=load(key)
 for n in g['nodes']:
  if 'mesh' not in n or not re.search(rx,n['name']):continue
  assert not n.get('matrix')
  x,y,z,w=n.get('rotation',[0,0,0,1])
  R=np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
  for p in g['meshes'][n['mesh']]['primitives']:
   a=np.einsum('ij,kj->ki',R,read(p['attributes']['POSITION'])*n.get('scale',1))+n.get('translation',0)
   yield n['name'],p['material'],a[read(p['indices']).reshape(-1,3)]
def bounds(t):
 return np.round([t.reshape(-1,3).min(0),t.reshape(-1,3).max(0)],6).astype(float).round(6).tolist()
codes={'W04':-6,'W01':-28.2,'E01':-26.4,'E04':-41.4}
if __name__=='__main__':
 leaves={};legacy=[]
 for n,m,t in geom('D189-Phase2-Ring',r'P2R_VIP_.*(LEAF|BATCH)'):
  if re.search('_LEAF_[01]',n):leaves.setdefault(n.split('_LEAF')[0][-3:]+'_'+n.split('_LEAF_')[1][0],[]).append(t)
  else:
   x,y,z=t.mean(1).T;mask=(abs(x)>17.44)&(abs(x)<17.554)&(y>.95)&(y<1.95)
   for code,zc in codes.items():
    part=t[mask&(z<zc-1.30)&(z>zc-1.62)]
    if len(part):legacy.append([n,m,len(part),len(t),bounds(part)])
 print(*legacy,sep='\n')
 survey={'legacy':legacy,'leaves':{k:bounds(np.concatenate(v)) for k,v in leaves.items()}}
 for name,rx in [('PDR-Step6-',r'VIP_PORTALS|SUITE_(DOOR|PORTAL)'),('PDR-Step9-','S9_RING_'),('PDR-Step10-','STONE_WALL'),('Club_Upper','VIP_.._SHELL')]:
  for n,m,t in geom(name,rx):
   if 'PORTAL' in n:
    t=t[(t.mean(1)[:,1]> (5 if '2F' in n else 1))&(t.mean(1)[:,1]<(5.9 if '2F' in n else 1.8))]
   if len(t):survey.setdefault(n,[]).append([m,bounds(t)])
 print(survey['leaves'],survey['S6_2F_VIP_PORTALS_AND_DOORS'])
 (ev/'measure.json').write_text(json.dumps(survey,indent=2))
