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
base=read(Path(os.environ['VV'])/'build.json')['manifest']
cur=hashfile(build/'forgeax-dist.json')
assert cur==read(E/'build.json')['manifest']
result={'baseline':base,'manifest':cur,'views':{},'walk':{},'failures':[]}
def check(v,s):
 if not v:result['failures'].append(s)
path=Path(sys.argv[1]) if len(sys.argv)>1 else E
baseline=Path(os.environ['VV'])/'v58'
prof=E/'profile-long'
P=read(prof/'profile.json')
assert P['manifest']==cur and not P['errors'] and 'profilerIssue' not in P
# Preserve the original Chrome trace. Only make adjacent non-GC timestamps monotone
# for the skill parser, with an unchanged sum and an independent raw attribution below.
trace=prof/'worker.cpuprofile'
sample=read(trace)
deltas=sample['timeDeltas']
neg=[i for i,d in enumerate(deltas) if d<0]
if neg:
 symbols={n['id']:n['callFrame']['functionName'] for n in sample['nodes']}
 result['cpuTrace']={'patches':[],'sourceSha256':hashfile(trace)}
 for i in neg:
  names=[symbols[k] for k in sample['samples'][i-1:i+2]]
  assert -5<=deltas[i]<0 and deltas[i+1]+deltas[i]>0 and '(garbage collector)' not in names
  original=deltas[i:i+2]
  deltas[i:i+2]=[0,sum(original)]
  result['cpuTrace']['patches'].append({'index':i,'functions':names,'originalUs':original,'analysisUs':deltas[i:i+2]})
 trace=prof/'monotone.cpuprofile'
 trace.write_text(json.dumps(sample))
c=analyze('analyze_cpu_profile',prof/'skill-cpu.json',trace,'--top','100')
h=analyze('analyze_heap_profile',prof/'skill-heap.json',prof/'worker.heapprofile','--top','15')
gc=sum(r['selfMs'] for r in c['topSelf'] if r['functionName']=='(garbage collector)')
raw=read(prof/'worker.cpuprofile')
ids={n['id'] for n in raw['nodes'] if n['callFrame']['functionName']=='(garbage collector)'}
gcRaw=sum(t for t,i in zip(raw['timeDeltas'],raw['samples']) if i in ids)/1000
duration=sum(raw['timeDeltas'])/1000
check(abs(gc-gcRaw)<.001 and abs(c['sampledMs']-duration)<.001,'GC attribution')
result['rawGcPercent']=gcRaw*100/duration
check(result['rawGcPercent']<5 and (gcRaw+.002)*100/(duration-.002)<5,'raw Worker GC')
mem=[n['backingStorageSize'] for n in P['heapSamples']]
result['worker']={'samples':mem,'peakGB':max(mem)/1e9,'gcMs':gc,'sampledMs':c['sampledMs'],'gcPercent':gc*100/c['sampledMs']}
check(len(mem)==18 and max(mem)<4750000000,'Worker backingStorageSize')
check(result['worker']['gcPercent']<5,'GC')
for label,sha in [('before',base),('after',cur)]:
 r=read(E/label/(label+'.json'))
 check(r['manifest']==sha and not r['errors'],label+' startup')
 assert len(r['captures'])==38 and r['collision']['admitted']==r['collision']['expected']==256
 for frame in r['captures']:
  check(frame['grade']['stable']>=4,frame['name']+' grade')
  assert Image.open(E/label/(frame['name']+'.png')).size==(1920,1080)
 if label=='before':b=r
assert b['browser']==r['browser']
result['browser']=r['browser']
result['pairs']=len(r['captures'])
assert len(r['extra'])==3
for q in r['extra']:
 assert q['grade']['stable']>=4 and Image.open(E/'after'/(q['name']+'.png')).size==(1920,1080)
result['shadowNumbers']=r['lights']['shadowNumbers']
check(result['shadowNumbers']==b['lights']['shadowNumbers'],'shadow fixtures')
assert b['roster']==r['roster'] and len(r['roster'])==256
for a,q in zip(b['captures'],r['captures']):
 assert a['pose']==q['pose']
 for k in ['fov','aspect','exposure','tonemap','colorLutStrength']:
  assert a['settings']['camera']['lens'][k]==q['settings']['camera']['lens'][k]
result['lights']=[r['lights'][k] for k in ['activeCount','nativeCount']]
# D051 updates exactly two moving-head intensities each frame. Compare fixture identity,
# kind, range, all static intensities and the source of the two animated channels.
motion=Path('assets/pdr-fixtures-d051.ts')
original=read(E/'baseline.json')
assert hashfile(root/motion)==original[str(motion)]
result['preserved']={}
for f in ('pdr-botanical-motion.ts','pdr-liquid-motion.ts','pdr-roulette-digits.ts'):
 key='assets/'+f
 result['preserved'][f]=hashfile(root/key)
 check(result['preserved'][f]==original[key],f+' differs from v58')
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

assert len(read(E/'changes.json'))==8
assert len(read(E/'cook.json')['changed'])==1
assert all(a['name']==q['name'] for a,q in zip(b['captures'],r['captures']))
assert not any('SF_BRIDGE_TRUSS' in str(v) for v in r['roster'])
assert hashfile(root/'forge.json')==read(E/'root.json')[1]
assert not any('AB_' in str(v) or 'AB ' in str(v) for v in r['roster'])
assert len([item for item in read(E/'service-pack.json') if item['kind']=='mesh'])==6
assert all(not a['ab'] for a in b['captures'])
frames={f['name']:f['ab'] for f in r['captures']}
hall=frames['10-hall']
overrides={o['name']:o for o in hall['overrides']}
assert len(overrides)==3
for name,field,val in [('PDR/P2R_VIP_BATCH_W04_INTERIOR_HOT_CORE','emission',1.25),('PDR/P2R_VIP_BATCH_W04_INTERIOR_WARM FLUTED OPAL','emission',1.30),('Fan blade uplight housing','roughness',.46)]:
 check(abs(overrides[name][field]-val)<1e-5,name+' '+field)
assert len(hall['instances'])==20
service=read(E/'placements.json')
trays=[p for p in service if p['name']!='AB_BAR']
assert len(trays)==14
instances={x['name']:x for x in hall['instances']}
def binding(d): return json.dumps([d['mesh'],d['materials']],sort_keys=True)
assert len(set(binding(instances[p['name']]) for p in trays))==1
result['mounted']={}
for p in service:
 n='AB Reserve hardware' if p['name']=='AB_BAR' else p['name']
 hit=bounds[n]
 err=(hit['min'][1]-p['pos'][1])*1000
 result['mounted'][n]=round(err,6)
 check(abs(err)<.001,n+' contact')
 if n.startswith('AB_TEA_'):
  check(instances[n]['hidden'],n+' in hall')
  check(not next(x for x in frames['room-'+n[7:10]]['instances'] if x['name']==n)['hidden'],n+' in VIP')
 else:check(not instances[n]['hidden'],n+' unexpectedly hidden')
result['local']=overrides
result['upperSeatY']=[bounds['AB ARRAY '+k]['max'][1] for k in ('E','W')]
assert all(abs(y-9.55)<1e-6 for y in result['upperSeatY'])
result['optics']=r['optics']
check(max(r['optics'])-min(r['optics'])>.1,'status light')
for door in r['doors'][1:]:
 for k,f in [('closed',0),('open',1),('again',0)]:
  x=next(d for d in door[k] if d['id']==door['id'])
  check(x['fraction']==f and x['settled'],door['id']+' '+k)
check(len(r['doors'])==5 and any(d['id']=='W04' and d['fraction']==1 for d in r['captures'][2]['doors']),'door capture')
check(r['reload']['collision']['admitted']==256 and any(d['id']=='W04' and d['fraction']==1 for d in r['reload']['doors']),'restart')
for tag,folder,sha in [('v58',baseline,base),('ab',path/'ab',cur)]:
 d=read(folder/(tag+'.json'))
 check(not d['errors'] and d['manifest']==sha and d['collision']['admitted']==256,tag+' HUD')
 for v in d['captures']:
  settings=v['settings'];cam=settings['camera']
  assert cam['view']['resolutionScale']==1 and settings['aa']['mode']=='smaa' and cam['lens']['bloomQuality']==5
  assert all(m['active']=='visible' for m in v['stat'])
  if tag=='ab':
   check(settings['occ']['finishCount']==settings['occ']['finishHidden']==16,v['name']+' visibility')
for n in ['00-hall','01-node','03-front','04-stool']:
 inputs=[p/(n+'.json') for p in [baseline,path/'ab']]
 a=analyze('compare_samples',path/('diff-'+n+'.json'),*inputs,'--identity-pointer','/workload','--unit','FPS','--direction','higher')
 assert a['comparable'] and a['baseline']['count']==a['candidate']['count']==10
 x,y=a['baseline']['mean'],a['candidate']['mean']
 result['views'][n]={'v58':x,'ab':y,'delta':round(y-x,3),'visibility':read(inputs[1])['settings']['occ']}
 check(y>=x-.5,n+' FPS')
r=read(path/'routes/routes.json')
assert r['manifest']==cur and not r['errors'] and r['collision']['admitted']==256 and len(r['walk'])==4
for v in r['walk']:
 assert abs(v['start'][2]-v['finish'][2]-v['dz'])<1e-6
 result['walk'][v['name']]={k:v[k] for k in ['elapsed','dz','blockedTicks','maxGapMs']}
 check(v['blockedTicks']==0 and v['dz']>=3.7 and abs(v['elapsed']-1250)<90 and abs(v['finalYaw'])<.1,v['name']+' walk')
(path/'gates.json').write_text(json.dumps(result,indent=2));print(result)
assert not result['failures']
