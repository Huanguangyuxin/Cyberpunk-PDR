import struct,json,re
from pathlib import Path
import numpy as np
def header(f):
 with open(f,'rb') as b:
  b.seek(12);n=struct.unpack('<I',b.read(4))[0];b.read(4);return json.loads(b.read(n))
if __name__=='__main__':
 for f in Path('assets').glob('*.glb'):
  g=header(f)
  if f.name.startswith('PDR-Step') and f.name[8] in '169' and not 'Step1-' in f.name:print(f,[(i,m.get('name')) for i,m in enumerate(g['materials'])])
  for n in g['nodes']:
   k=n.get('name','')
   if 'mesh' not in n or not re.search(r'VIP_[WE][12]_(SHELL|DOOR)|^S(6_.*(DOOR|PORTAL)|9_RING|10_)|^P2R_VIP_.*(READER|PLAQUE|LEAF_0$|BIOMETRIC)',k):continue
   a=[g['accessors'][p['attributes']['POSITION']] for p in g['meshes'][n['mesh']]['primitives']]
   print(f.stem[:10],k, np.round(np.min([p['min'] for p in a],0)+n.get('translation',0),5),np.round(np.max([p['max'] for p in a],0)+n.get('translation',0),5),n.get('rotation',''))
