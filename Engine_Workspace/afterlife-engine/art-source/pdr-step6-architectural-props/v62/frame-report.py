from pathlib import Path
import json,os,numpy as np
from metrics import percentiles
E=Path(os.environ['EV'])
for folder in [E/'control',E]:
 p=json.loads((folder/'profile-views/profile.json').read_text())
 assert not p['errors']
 intervals=[]
 for m in p['measure']:
  a=m['intervals'];d=m['draws'];n=d['submits'];intervals+=a
  def count(key,pre=''):return round(sum(v.get(key,0) for k,v in d['total'].items() if k.startswith(pre))/n)
  print(m['name'],len(a),count('setBindGroup'),count('drawIndexedIndirect'),count('drawIndexedIndirect','spot-shadow-'),count('setBindGroup','spot-shadow-'),round(np.percentile(a,95),1))
 print(percentiles(intervals))
