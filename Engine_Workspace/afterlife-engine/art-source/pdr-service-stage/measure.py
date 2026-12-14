import os,json,struct,glob,numpy as np
from pathlib import Path
q=Path(os.environ['E']);result={}
for fn in ['Club_Upper*glb','D189-Stage-Side-Booth.glb','D189-Rear-Finishes.glb']:
 with open(glob.glob('assets/'+fn)[0],'rb') as b:
  b.seek(12);n=struct.unpack('<I',b.read(4))[0];b.seek(20);a=json.loads(b.read(n));b.seek(28+n);buf=b.read()
 for o in a['nodes']:
  name=o.get('name')
  if name in ('BOOTH_DW1','BOOTH_DE1'):print(o)
  if name not in ('STAGE_PLATFORM_DJ','LA_E','LA_W','D189 Stage Side Booth Table','Folded pewter guest counter'):continue
  for p in a['meshes'][o['mesh']]['primitives']:
   u=a['accessors'][p['attributes']['POSITION']];v=a['bufferViews'][u['bufferView']]
   x=np.ndarray((u['count'],3),np.dtype('<f4'),buf,offset=v.get('byteOffset',0)+u.get('byteOffset',0),strides=(v.get('byteStride',12),4))
   if name=='STAGE_PLATFORM_DJ':x=x[(abs(x[:,0])<1.7)&(x[:,2]>-42.8)&(x[:,2]<-41)&(x[:,1]>.5)]
   if not len(x):continue
   mat=a['materials'][p['material']]['name']
   rec=[mat,x.min(0).round(4).tolist(),x.max(0).round(4).tolist()]
   result.setdefault(name,[]).append(rec)
   if name not in ('LA_W',): print(name,mat,*np.round(x.min(0),4),*np.round(x.max(0),4))
   if name in ('LA_E','STAGE_PLATFORM_DJ','Folded pewter guest counter','D189 Stage Side Booth Table'):
    np.save(q/(name+'-'+str(p['material'])+'.npy'),x)
json.dump(result,open(q/'supports.json','w'))
