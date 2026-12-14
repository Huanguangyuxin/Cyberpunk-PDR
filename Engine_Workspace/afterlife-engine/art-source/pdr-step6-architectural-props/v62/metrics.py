from pathlib import Path
import json,os,sys,numpy as np,subprocess
E=Path(os.environ['EV'])
def read(p):return json.loads(p.read_text())
def summarize(folder,tag,manifest):
 p=read(folder/'profile-views/profile.json')
 assert p['manifest']==manifest and not p['errors'] and len(p['measure'])==4
 views={};allframes=[];calls=[]
 for m in p['measure']:
  a=m['intervals'];d=m['draws'];n=d['submits'];allframes+=a
  assert n>0 and len(a)>90
  plants=m['settings']['plants']
  assert plants['spawnedHighPolySpecimens']==46 and plants['activeDeformingVariants']==10 and plants['lastError'] is None
  keys=['setBindGroup','setPipeline','drawIndexedIndirect','drawIndexed','drawIndirect','draw']
  def count(prefix):
   r={k:sum(v.get(k,0) for label,v in d['total'].items() if label.startswith(prefix))/n for k in keys}
   r['draws']=sum(r[k] for k in keys[2:]);return r
  tally=count('');calls.append(tally)
  views[m['name']]={'frames':percentiles(a),'calls':tally,'shadow':count('spot-shadow-'),'fps':float(np.mean(read(folder/tag/(m['name']+'.json'))['samples']))}
 c=folder/'profile-long';q=read(c/'profile.json')
 assert q['manifest']==manifest and not q['errors'] and 'profilerIssue' not in q
 cpu=read(c/'worker.cpuprofile')
 ids={n['id'] for n in cpu['nodes'] if n['callFrame']['functionName']=='(garbage collector)'}
 gc=sum(t for t,i in zip(cpu['timeDeltas'],cpu['samples']) if i in ids)/1000
 sampled=sum(cpu['timeDeltas'])/1000
 mem=[n['backingStorageSize'] for n in q['heapSamples']]
 assert len(mem)==18
 for k in ['cpu','heap']:
  if k=='cpu' and min(cpu['timeDeltas'])<0:continue
  cmd=Path(os.environ['A'])/'skills/forgeax-engine-performance/scripts'/('analyze_'+k+'_profile.mjs')
  subprocess.run(['node',cmd,c/('worker.'+k+'profile'),'--top','100','--output',c/('skill-'+k+'.json')],check=True,stdout=subprocess.DEVNULL)
 r={'negativeDeltas':sum(t<0 for t in cpu['timeDeltas']),'manifest':manifest,'views':views,'frames':percentiles(allframes),'calls':{k:float(np.mean([t[k] for t in calls])) for k in keys+['draws']},'fps':float(np.mean([v['fps'] for v in views.values()])), 'gcMs':gc,'sampledMs':sampled,'gcPercent':100*gc/sampled,'peakGB':max(mem)/1e9}
 (folder/'metrics.json').write_text(json.dumps(r,indent=2));return r
def percentiles(a):
 return dict(n=len(a),durationMs=sum(a),p50=float(np.median(a)),p95=float(np.percentile(a,95)),p99=float(np.percentile(a,99)),worst=max(a),over100=sum(t>100 for t in a),perMinute=sum(t>100 for t in a)*60000/sum(a))
if __name__=='__main__':
 tag=sys.argv[1];control=tag=='v61'
 folder=E/'control' if control else E
 sha=(E/'baseline.sha256').read_text().split()[0] if control else read(E/'build.json')['manifest']
 r=summarize(folder,tag,sha);del r['views'];print(r)
