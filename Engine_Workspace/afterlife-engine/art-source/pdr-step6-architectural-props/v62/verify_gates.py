"""Verify the exact served manifest, GPU observations, real input traces, HUD and Worker samples."""
from pathlib import Path
import hashlib,os,sys,json,subprocess
import numpy as np
from PIL import Image
E=Path(os.environ['EV']); root=Path(os.environ['A']); build=Path(os.environ['S'])/os.environ['D']
tool=root/'skills/forgeax-engine-performance/scripts'
def read(p):return json.loads(p.read_text())
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def analyze(name,out,*args):
 subprocess.run(['node',tool/(name+'.mjs'),*args,'--output',out],check=True,stdout=subprocess.DEVNULL)
 return read(out)
base=(E/'baseline.sha256').read_text().split()[0]
cur=hashfile(build/'forgeax-dist.json')
assert cur==read(E/'build.json')['manifest']
result={'baseline':base,'manifest':cur,'views':{},'walk':{},'failures':[]}
def check(v,s):
 if not v:result['failures'].append(s)
path=Path(sys.argv[1]) if len(sys.argv)>1 else E
baseline=path/'control/v61' if (path/'control/v61').exists() else E/'control/v61'
prof=(path if (path/'profile-long/profile.json').is_file() else E)/'profile-long'
P=read(prof/'profile.json')
assert P['manifest']==cur and not P['errors'] and 'profilerIssue' not in P
negative=min(read(prof/'worker.cpuprofile')['timeDeltas'])<0
check(not negative,'CPU trace negative interval')
c={'topSelf':[],'sampledMs':sum(read(prof/'worker.cpuprofile')['timeDeltas'])/1000} if negative else analyze('analyze_cpu_profile',prof/'skill-cpu.json',prof/'worker.cpuprofile','--top','100')
h=analyze('analyze_heap_profile',prof/'skill-heap.json',prof/'worker.heapprofile','--top','15')
gc=sum(r['selfMs'] for r in c['topSelf'] if r['functionName']=='(garbage collector)')
raw=read(prof/'worker.cpuprofile')
ids={n['id'] for n in raw['nodes'] if n['callFrame']['functionName']=='(garbage collector)'}
gcRaw=sum(t for t,i in zip(raw['timeDeltas'],raw['samples']) if i in ids)/1000
if negative:gc=gcRaw
check(abs(gc-gcRaw)<.05,'GC attribution')
mem=[n['backingStorageSize'] for n in P['heapSamples']]
result['worker']={'samples':mem,'peakGB':max(mem)/1e9,'gcMs':gc,'sampledMs':c['sampledMs'],'gcPercent':gc*100/c['sampledMs']}
check(len(mem)==18 and max(mem)<4750000000,'Worker backingStorageSize')
check(result['worker']['gcPercent']<5,'GC')
for label,sha in [('control-views',base),('after',cur)]:
 r=read(E/label/'after.json')
 check(r['manifest']==sha and not r['errors'],label+' startup')
 assert len(r['captures'])==10 and r['collision']['admitted']==r['collision']['expected']==256
 for frame in r['captures']:
  check(frame['grade']['stable']>=4,frame['name']+' grade')
  assert Image.open(E/label/(frame['name']+'.png')).size==(1920,1080)
 if label=='control-views':b=r
assert b['roster']==r['roster'] and len(r['roster'])==256
for a,q in zip(b['captures'],r['captures']):
 assert a['pose']==q['pose']
 for k in ['fov','aspect','exposure','tonemap','colorLutStrength']:
  assert a['settings']['camera']['lens'][k]==q['settings']['camera']['lens'][k]
result['lights']=[r['lights'][k] for k in ['activeCount','nativeCount']]
# D051 updates exactly two moving-head intensities each frame. Compare fixture identity,
# kind, range, all static intensities and the source of the two animated channels.
motion=Path('assets/pdr-fixtures-d051.ts')
assert hashfile(root/motion)==hashfile(build.parent/motion)
result['animatedLights']={}
assert all(r['lights'][k]==b['lights'][k] for k in ['capacity','nativeCount','activeCount'])
assert len(b['lights']['fixtures'])==len(r['lights']['fixtures'])==32
for old,live in zip(b['lights']['fixtures'],r['lights']['fixtures']):
 if old['name'] in ('L24_STAGE_HEAD_3','L25_STAGE_HEAD_4'):
  result['animatedLights'][old['name']]=[old['intensity'],live['intensity']]
  old={**old,'intensity':live['intensity']}
 check(old==live,'fixture changes '+old['name'])
assert len(result['animatedLights'])==2
result['collision']=r['collision']
bounds={x['name']:x for x in read(E/'after/bounds-after.json')}
cover=bounds['PDR/P2R_RING_CEILING']
result['coverMinY']=cover['min'][1]
check(abs(cover['min'][1]-3.006)<.00001 and abs(cover['max'][1]-3.20)<.00001,'plenum cover')
check(len([name for name in bounds if 'S6_V61_' in name])==12,'runtime wing groups')
check(not any('S6_V61_' in str(v) for v in r['roster']),'visual only')
check(len(read(E/'thresholds.json'))==9 and all(v['lipMm']==0 for v in read(E/'thresholds.json').values()),'thresholds')

result['optics']=r['optics']
check(max(r['optics'])-min(r['optics'])>.1,'status light')
for door in r['doors'][1:]:
 for k,f in [('closed',0),('open',1),('again',0)]:
  x=next(d for d in door[k] if d['id']==door['id'])
  check(x['fraction']==f and x['settled'],door['id']+' '+k)
check(len(r['doors'])==5 and any(d['id']=='W04' and d['fraction']==1 for d in r['captures'][2]['doors']),'door capture')
check(r['reload']['collision']['admitted']==256 and any(d['id']=='W04' and d['fraction']==1 for d in r['reload']['doors']),'restart')
for tag,folder,sha in [('v61',baseline,base),('v62',path/'v62',cur)]:
 d=read(folder/(tag+'.json'))
 check(not d['errors'] and d['manifest']==sha and d['collision']['admitted']==256,tag+' HUD')
 for v in d['captures']:
  settings=v['settings'];cam=settings['camera']
  assert cam['view']['resolutionScale']==1 and settings['aa']['mode']=='smaa' and cam['lens']['bloomQuality']==5
  assert all(m['active']=='visible' for m in v['stat'])
  if tag=='v62':
   check(settings['occ']['finishCount']==settings['occ']['finishHidden']==12,v['name']+' visibility')
for n in ['00-hall','01-node','03-front','04-stool']:
 inputs=[p/(n+'.json') for p in [baseline,path/'v62']]
 a=analyze('compare_samples',path/('diff-'+n+'.json'),*inputs,'--identity-pointer','/workload','--unit','FPS','--direction','higher')
 assert a['comparable'] and a['baseline']['count']==a['candidate']['count']==10
 x,y=a['baseline']['mean'],a['candidate']['mean']
 result['views'][n]={'v61':x,'v62':y,'delta':round(y-x,3),'visibility':read(inputs[1])['settings']['occ']}
 check(y>=x-.5,n+' FPS')
r=read(path/'routes/routes.json')
assert r['manifest']==cur and not r['errors'] and r['collision']['admitted']==256 and len(r['walk'])==4
for v in r['walk']:
 assert abs(v['start'][2]-v['finish'][2]-v['dz'])<1e-6
 result['walk'][v['name']]={k:v[k] for k in ['elapsed','dz','blockedTicks','maxGapMs']}
 check(v['blockedTicks']==0 and v['dz']>=3.7 and abs(v['elapsed']-1250)<90 and abs(v['finalYaw'])<.1,v['name']+' walk')
v61=read(path/'control/metrics.json');v62=read(path/'metrics.json')
historic=read(Path(os.environ['BASE'])/'gates.json')
for n,v in result['views'].items():
 v['published']=historic['views'][n]['v61']
 check(v['v62']>=v['published']-.5,'published '+n)
for tag,metric in [('v61',v61),('v62',v62)]:
 result[tag]={k:metric[k] for k in ['fps','calls','frames','gcPercent','peakGB']}
check(v62['fps']>v61['fps'] and v62['fps']>np.mean([v['published'] for v in result['views'].values()]),'mean fps')
for k in ['p95','p99','perMinute']:check(v62['frames'][k]<v61['frames'][k],k)
for k in ['draws','setBindGroup']:check(v62['calls'][k]<v61['calls'][k],k)
proof=read(E/'compare.json')['shadow']
check(not proof['unsafe'] and not proof['unresolved'],'shadow volumes')
check(max(read(E/'wind.json')['peakError'].values())<1e-6,'wind vectors')
(path/'gates.json').write_text(json.dumps(result,indent=2));print(result)
assert not result['failures']
