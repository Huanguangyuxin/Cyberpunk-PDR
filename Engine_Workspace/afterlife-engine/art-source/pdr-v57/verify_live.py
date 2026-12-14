"""Run the ForgeaX skill on separate throughput and profiling runs. Report every failure."""
import hashlib,sys,json,subprocess
from pathlib import Path
import numpy as np
from PIL import Image
v=Path(sys.argv[1])
skill=Path(__file__).resolve().parents[2]/'skills/forgeax-engine-performance/scripts'
read=lambda f:json.loads(f.read_text())
def run(fn,path,*args):
    subprocess.run(['node',str(skill/(fn+'.mjs')),*map(str,args),'--output',str(path)],check=True)
    return read(path)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(folder):
    results={'views':{},'walk':{},'framePacing':{},'errors':[]}
    def require(condition,label):
        if not condition:results['errors'].append(label)
    dist={'v55':'32e2643bf733630f99e750d208071eb7f023253554a035664cbba4366810706d','v57':read(folder/'build.json')['manifest']}
    assert dist['v57']==sha(folder/'live.json')
    for tag in dist:
        r=read(folder/tag/(tag+'.json'))
        assert not r['errors'] and r['collision']['admitted']==r['collision']['expected']==256
        assert r['manifest']==dist[tag] and len(r['captures'])==4
        for cam in r['captures']:
            s=cam['settings'];c=s['camera']
            assert s['aa']['mode']=='smaa' and c['view']['resolutionScale']==1 and c['lens']['bloomQuality']==5
            assert c['depthOfField']['effective']['quality']=='high'
            assert c['depthOfField']['outputExtent']=={'width':1920,'height':1080}
            assert all(t['active']=='visible' for t in cam['stat'])
    (folder/'comparison').mkdir(exist_ok=True)
    for view in ['00-hall','01-node','03-front','04-stool']:
        paths=[folder/t/(view+'.json') for t in dist]
        for file,tag in zip(paths,dist):
            row=read(file)
            assert row['manifest']==dist[tag] and row['samples']==[float(x['hud'].split()[-1]) for x in row['stat']]
        summary=run('compare_samples',folder/'comparison'/(view+'.json'),*paths,
          '--identity-pointer','/workload','--unit','FPS','--direction','higher')
        assert summary['comparable'] and summary['baseline']['count']==summary['candidate']['count']==10
        a,b=summary['baseline']['mean'],summary['candidate']['mean']
        require(b>=12 and abs(a-b)<=1 and summary['candidate']['min']>=10,'FPS '+view)
        results['views'][view]={'v55':a,'v57':b,'min':summary['candidate']['min'],'max':summary['candidate']['max'],
                               'gapMaxMs':max(int(s['gap'].split()[0]) for s in read(paths[1])['stat'])}
    print(results['views'],flush=True)
    for tag,route in [('v55','routes55'),('v57','routes')]:
        info=read(folder/route/(route+'.json'))
        assert not info['errors'] and info['manifest']==dist[tag] and info['collision']['admitted']==256
        assert [s['name'] for s in info['walk']]==['west','east','bar','stage']
        results['walk'][tag]={s['name']:round(s['dz'],4) for s in info['walk']}
        results['framePacing'][tag]={}
        for w in info['walk']:
            intervals=np.diff(w['frameTimes'])
            assert intervals.size>0 and intervals.min()>0 and abs(max(intervals)-w['maxGapMs'])<.01
            results['framePacing'][tag][w['name']]={'count':len(w['frameTimes']),'medianMs':float(np.median(intervals)),'maxGapMs':max(intervals)}
            if w.get('track'):
                assert len(w['track'])==len(w['frameTimes'])
                track=np.array(w['track'])
                require(w['blockedTicks']==0 and track[:,4].max()==0,route+' blocked '+w['name'])
                results['framePacing'][tag][w['name']].update(blockedTicks=w['blockedTicks'],maxLateralMm=float(abs(track[:,1]-w['start'][0]).max()*1000),reverseSteps=int((np.diff(track[:,3])>.001).sum()))
            require(w['dz']>=3.2 and abs(w['yaw'])<.1 and abs(w['finalYaw'])<.1 and abs(w['elapsed']-1250)<90,route+' '+w['name'])
    prof=folder/'profile-v57'
    p=read(prof/'profile.json')
    assert p['manifest']==dist['v57'] and p['collision']['admitted']==256 and not p['errors'] and 'profilerIssue' not in p
    c=run('analyze_cpu_profile',prof/'skill-cpu.json',prof/'worker.cpuprofile','--top',100)
    h=run('analyze_heap_profile',prof/'skill-heap.json',prof/'worker.heapprofile','--top',15)
    assert c['inputSha256']==sha(prof/'worker.cpuprofile') and h['inputSha256']==sha(prof/'worker.heapprofile')
    gc=next((r['selfMs'] for r in c['topSelf'] if r['functionName']=='(garbage collector)'),None)
    if gc is None:
        assert not any(n['callFrame']['functionName']=='(garbage collector)' and n.get('hitCount',0)>0 for n in read(prof/'worker.cpuprofile')['nodes'])
        gc=0
    peaks=[s['backingStorageSize'] for s in p['heapSamples']]
    results['worker']={'backingStorageSize':peaks,'gcSelfMs':gc,'sampledMs':c['sampledMs'],'gcPct':100*gc/c['sampledMs']}
    require(len(peaks)>=8 and max(peaks)<=4780000000,'worker data')
    require(gc/c['sampledMs']<.18,'GC')
    raw=read(prof/'worker.cpuprofile')
    gcids={n['id'] for n in raw['nodes'] if n['callFrame']['functionName']=='(garbage collector)'}
    results['worker']['gcHits']=sum(s in gcids for s in raw['samples'])
    results['worker']['sampleCount']=len(raw['samples'])
    require(results['worker']['gcHits']/len(raw['samples'])<.18,'GC samples')
    print(results['worker'],results['walk'],flush=True)
    refs=[]
    for tag,sub in [('v55','before'),('v57','after')]:
        s=read(folder/sub/(sub+'.json'))
        assert not s['errors'] and len(s['captures'])==18 and s['manifest']==dist[tag]
        assert s['collision']['admitted']==256 and not any('SF_BRIDGE_TRUSS' in k for k in s['roster'])
        refs.append(s['roster'])
    assert refs[0]==refs[1]
    results['roster']=len(refs[0])
    return results

# Regions fixed on the v55 shot. Sample only blade faces, excluding emitter and floor.
def appearance(root):
    def pixels(label,name):
        arr=np.array(Image.open(root/label/(name+'.png')).convert('RGB'),dtype='float64')/255
        assert arr.shape==(1080,1920,3)
        return np.where(arr<=.04045,arr/12.92,((arr+.055)/1.055)**2.4)
    def crop(arr,rect):
        x,y,X,Y=[round(a*1920/760) for a in rect]
        return arr[y:Y,x:X]
    def luminance(color):
        # Three explicit channels avoid invalid floating-point flags from Accelerate matmul.
        y=.2126*color[...,0]+.7152*color[...,1]+.0722*color[...,2]
        assert np.isfinite(y).all() and y.min()>=0 and y.max()<=1.0000001
        return y
    regions=[[96,143,221,272],[267,143,418,270],[430,143,550,268]]
    def light(label):
        pic=pixels(label,'02-foot')
        areas=[crop(pic,r).reshape(-1,3) for r in regions]
        return dict(wings=[float(luminance(a).mean()) for a in areas],mean=float(luminance(np.concatenate(areas)).mean()),
                    chromeP95=float(np.quantile(luminance(crop(pixels(label,'04-stool'),[369,205,391,277])),.95)))
    return {name:light(name) for name in ('before','after')}
if __name__=='__main__':
    results=verify(v)
    results['appearance']=appearance(v)
    if any(b<a for a,b in zip(results['appearance']['before']['wings'],results['appearance']['after']['wings'])):results['errors'].append('blade luminance')
    (v/'gates.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
    print(results['appearance'],results['errors'])
    if results['errors']:raise SystemExit(1)
