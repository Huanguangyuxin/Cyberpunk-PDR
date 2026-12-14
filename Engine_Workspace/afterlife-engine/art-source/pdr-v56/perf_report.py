"""Reproduce the v56 HUD comparisons with the engine skill. Never infer FPS from CDP."""
import json, sys, subprocess, statistics, hashlib
from pathlib import Path
V = Path(sys.argv[1]).resolve()
out = V/'comparison'
out.mkdir(exist_ok=True)
tools = Path(__file__).resolve().parents[2]/'skills/forgeax-engine-performance/scripts'
views = {'00-hall':'主厅入口', '01-node':'桥下接头', '04-stool':'吧凳近景', '03-front':'卡座正面'}
versions = ['v55','v56c','v56d']
def data(p):
    return json.loads(p.read_text())
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def analyze(name, dest, *args):
    subprocess.run(['node', str(tools/(name+'.mjs')), *map(str,args), '--output',str(dest)], check=True)
    return data(dest)
def audit(tag, view):
    folder = V/tag
    d = data(folder/(tag+'.json'))
    assert d['version']==tag and not d['errors'] and d['collision']['ready']
    assert d['collision']['admitted']==d['collision']['expected']==256
    assert len(d['captures'])==4
    f = folder/(view+'.json')
    record = data(f)
    assert record['manifest']==d['manifest']==manifests[tag.split('-')[0]]
    cap = next(c for c in d['captures'] if c['name']==view)
    assert all(record[key]==cap[key] for key in ('samples','stat','settings'))
    samples=record['samples']
    assert len(samples)==len(record['stat'])==10
    for val,t in zip(samples,record['stat']):
        assert t['active']=='visible' and val>0 and float(t['hud'].split()[-1])==val
    assert record['settings']['aa']['mode']=='smaa'
    c=record['settings']['camera']
    assert c['view']['resolutionScale']==1 and c['depthOfField']['effective']['quality']=='high'
    assert c['depthOfField']['outputExtent']=={'width':1920,'height':1080}
    assert c['lens']['bloomQuality']==5 and abs(c['lens']['exposure']-1.04)<1e-5
    for key in ('eye','target'):
        assert record['workload'][key]==cap['pose'][key]
    return f, statistics.fmean(samples), max(int(t['gap'].split()[0]) for t in record['stat'])
def compare(suffix):
    rows=[]
    for view,name in views.items():
        runs=[audit(tag+suffix,view) for tag in versions]
        for tag,(orig,avg,_) in zip(versions[:2],runs[:2]):
            c=analyze('compare_samples',out/(tag+suffix+'-'+view+'.json'),orig,runs[2][0],
                      '--identity-pointer','/workload','--unit','FPS','--direction','higher')
            assert c['comparable'] and c['baseline']['mean']==avg and c['candidate']['mean']==runs[2][1]
        a,b,c=runs
        rows.append(f'| {name} | {a[1]:.1f} | {b[1]:.1f} | {c[1]:.1f} | {c[1]/b[1]:.2f} 倍 | {b[2]} → {c[2]} |')
    return ['| 机位 | v55 | v56c 慢版 | v56d 修复 | 修复后与慢版之比 | 最大间隔变化（毫秒） |',
            '|---|---:|---:|---:|---:|---:|',*rows,'']
def diagnostic(q,tag):
    p=data(q/'profile.json')
    assert p['collision']['admitted']==256 and not p['errors'] and 'profilerIssue' not in p
    cpu=analyze('analyze_cpu_profile',q/'skill-cpu.json',q/'worker.cpuprofile','--top','25')
    heap=analyze('analyze_heap_profile',q/'skill-heap.json',q/'worker.heapprofile','--top','15')
    assert cpu['inputSha256']==digest(q/'worker.cpuprofile') and heap['inputSha256']==digest(q/'worker.heapprofile')
    gc=next((t['selfMs'] for t in cpu['topSelf'] if t['functionName']=='(garbage collector)'),None)
    pct=f"{100*gc/cpu['sampledMs']:.1f}%" if gc is not None else '未列入前 25'
    mb=' → '.join(f"{s['backingStorageSize']/1048576:.0f}" for s in p['heapSamples'])
    total=p['sample']['totals']
    draws=sum(total.get(k,0) for k in ['drawIndexed','drawIndexedIndirect','draw','drawIndirect'])
    return f"| {tag} | {cpu['sampledMs']:.0f} | {pct} | {mb} | {draws/p['sample']['frame']:.0f} |"
if __name__=='__main__':
    cook=data(V/'cook.json')
    manifests=dict(v55='32e2643bf733630f99e750d208071eb7f023253554a035664cbba4366810706d',
                   v56c=cook['before']['manifest'],v56d=cook['after']['manifest'])
    assert manifests['v56d']==data(V/'build.json')['manifest']==digest(V/'live.json')
    lines=['# PDR 主厅帧率复测','',
           '同一台 Mac 串行运行 Chrome WebGPU。每个机位读取 10 次 ForgeaX 的 Render FPS，每秒一次，表中为均值。间隔取这 10 次 HUD 报出的 max gap 最大值。没有用网页刷新率估算帧率。','',
           '1920 × 1080，SMAA，曝光 1.04，高质量景深。逐项对齐镜头、色彩查找表强度、浏览器版本、画布和碰撞就绪数。仅比较这四个固定机位的短时表现。','']
    if '--repeat' in sys.argv:
        lines+=['## 构建结束后，三版独立复测','',*compare('-repeat')]
    lines+=['## 首轮定位','','首轮 v55 与 v56c 在后台构建期间测量，v56d 在构建结束后测量。','',*compare(''),
            '## 渲染线程诊断','',
            '另开 Chrome 运行开发者工具采样，顺序为 CPU、堆采样。表中回收占比是 V8 采样的时间占比，含空闲样本。存储为 CDP backingStorageSize 的两次读数，不代表显存。绘制为观测到的直接和间接 draw 调用数除以取到的不同画布纹理数，仅供定位。','',
            '| 版本 | CPU 采样毫秒 | 垃圾回收 | 外部存储 MiB | 每张画布纹理绘制次数 |','|---|---:|---:|---:|---:|']
    for tag in versions:
        path=V.parent/'review5/profile-before' if tag=='v55' else V/('profile-'+tag)
        lines.append(diagnostic(path,tag))
    lines+=['','堆采样缺少源映射，未能将分配归因到某一个函数。性能变化以发行包对照为准。','',
            '[四处高模同机位实拍](matched/实机对照.html) · [发行包核对](cook.json) · [逐机位对照数据](comparison/)']
    result='\n'.join(lines)+'\n'
    (V/'性能实测.md').write_text(result)
    print(result)
