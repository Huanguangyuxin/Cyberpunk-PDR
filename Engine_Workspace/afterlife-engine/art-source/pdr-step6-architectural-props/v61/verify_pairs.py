"""Two predeclared 10-reading samples per camera, AB and BA. Evaluate BOTH walks."""
from pathlib import Path
import os,sys,json,subprocess
E=Path(os.environ['EV'])
def read(p):return json.loads(p.read_text())
def save(p,data):p.write_text(json.dumps(data,indent=2))
def run(folder):
 p=subprocess.run([sys.executable,Path(__file__).with_name('verify_gates.py'),folder],capture_output=True,text=True)
 (folder/'checks.log').write_text(p.stdout+p.stderr)
 g=read(folder/'gates.json')
 assert p.returncode==0 or g['failures']
 return g
out=E/'paired'
out.mkdir(exist_ok=True)
g,h=[run(E/s) for s in ('AB','BA')]
assert g['manifest']==h['manifest'] and g['baseline']==h['baseline']
report={**g,'views':{},'failures':[],'walk':{},'sequence':['v57','v61','v61','v57'],'walkRuns':[g['walk'],h['walk']]}
# Repeat with a fixed 30 s steady window and include the original short
# profile in the combined result. Require both long and pooled GC < 5%.
L=E/'profile-long'
P=read(L/'profile.json')
assert P['cpuWindowMs']==30000 and not P['errors'] and 'profilerIssue' not in P
assert P['manifest']==g['manifest'] and P['collision']['admitted']==256
raw=read(L/'worker.cpuprofile')
ids={n['id'] for n in raw['nodes'] if n['callFrame']['functionName']=='(garbage collector)'}
assert len(raw['samples'])==len(raw['timeDeltas'])
gc=sum(t for t,n in zip(raw['timeDeltas'],raw['samples']) if n in ids)/1000
total=sum(raw['timeDeltas'])/1000
assert total>=29000
mem=[n['backingStorageSize'] for n in P['heapSamples']]
assert len(mem)==18
old=g['worker']
samples=old['samples']+mem
report['worker']=dict(samples=samples,peakGB=max(samples)/1e9,gcMs=gc+old['gcMs'],sampledMs=total+old['sampledMs'],gcPercent=100*(gc+old['gcMs'])/(total+old['sampledMs']),longGcPercent=100*gc/total,longGcMs=gc,longSampledMs=total,firstGcPercent=old['gcPercent'])
if report['worker']['gcPercent']>=5 or gc*100/total>=5:report['failures'].append('GC')
if max(samples)>=4750000000:report['failures'].append('Worker backingStorageSize')
for tag,s in [('AB',g),('BA',h)]:
 report['failures'] += [tag+' '+v for v in s['failures'] if v!='GC' and not v.endswith(' FPS')]
for n in g['views']:
 data={}
 for label,rel in [('v57','control/v57'),('v61','v61')]:
  first,second=[read(E/r/rel/(n+'.json')) for r in ('AB','BA')]
  assert first['workload']==second['workload']
  samples=first['samples']+second['samples']
  assert len(samples)==20
  data[label]=sum(samples)/len(samples)
  save(out/(n+'-'+label+'.json'),dict(workload=first['workload'],samples=samples))
 data.update(delta=round(data['v61']-data['v57'],3),visibility=g['views'][n]['visibility'])
 if data['delta']<-.5:report['failures'].append(n+' FPS')
 report['views'][n]=data
for n in g['walk']:
 report['walk'][n]=min([g['walk'][n],h['walk'][n]],key=lambda a:a['dz'])
save(out/'gates.json',report)
print(report['views'],report['walk'],report['failures'])
print(report['worker'])
assert not report['failures']
