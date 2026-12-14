"""Secondary comparison for host contention. Keep the original v58 threshold unchanged."""
from pathlib import Path
import json,os,subprocess
e=Path(os.environ['EV'])
def read(p):return json.loads(p.read_text())
control=e/'control'
g=read(e/'gates.json')
q=read(control/'v58/v58.json')
assert q['manifest']==g['baseline'] and not q['errors'] and q['collision']['admitted']==256
out={}
for k,result in g['views'].items():
 p=control/'v58'/(k+'.json')
 a=e/'ab'/(k+'.json')
 assert all(r['active']=='visible' for r in read(p)['stat'])
 assert read(p)['workload']==read(a)['workload']
 d=control/('diff-'+k+'.json')
 subprocess.run(['node','skills/forgeax-engine-performance/scripts/compare_samples.mjs',p,a,'--identity-pointer','/workload','--unit','FPS','--direction','higher','--output',d],stdout=subprocess.DEVNULL,check=True)
 r=read(d)
 assert r['comparable'] and r['baseline']['count']==r['candidate']['count']==10
 x,y=r['baseline']['mean'],r['candidate']['mean']
 out[k]={'archive':result['v58'],'controlV58':x,'AB':y,'deltaControl':round(y-x,2),'deltaArchive':result['delta']}
print(out)
(control/'compare.json').write_text(json.dumps(out,indent=2))
