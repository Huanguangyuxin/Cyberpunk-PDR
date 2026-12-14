"""Build a local, full-resolution paired review. No concept images or retouching."""
import sys,json,math
from pathlib import Path
folder=Path(sys.argv[1])
failed=[]
walkmeters={}
def load(label):
    d=json.loads((folder/label/(label+'.json')).read_text())
    assert not d['errors'],d['errors']
    assert d['collision']['admitted']==d['collision']['expected']==256
    print(label,'walk', [round(math.dist(w['start'],w['finish']),2) for w in d['walk']])
    walkmeters[label]=[w['start'][2]-w['finish'][2] for w in d['walk']]
    route='routes' if label=='after' else 'routes55'
    r=json.loads((folder/route/(route+'.json')).read_text())
    assert not r['errors'] and r['manifest']==d['manifest'] and r['collision']['admitted']==256
    assert [w['name'] for w in r['walk']]==['west','east','bar','stage']
    if any(w['dz']<3.20 or abs(w['yaw'])>.1 or abs(w['finalYaw'])>.1 for w in r['walk']):
        failed.append(label+' 有通道实走低于 3.2 m 或朝向异常')
    walkmeters[route]=[w['dz'] for w in r['walk']]
    return {c['name']:c for c in d['captures']}
a,b=load('before'),load('after')
reports=[json.loads((folder/l/(l+'.json')).read_text()) for l in ('before','after')]
assert reports[0]['roster']==reports[1]['roster'] and len(reports[0]['roster'])==256
assert all('SF_BRIDGE_TRUSS' not in k for k in reports[0]['roster'])
assert a.keys()==b.keys() and len(b) in (17,18)
for k,o in a.items():
    assert o['pose']==b[k]['pose']
    if len(b)==18:
        for item in [o,b[k]]:
            assert item['grade']['stable']>=4
            assert abs(item['settings']['camera']['lens']['colorLutStrength']-item['grade']['expected'])<1e-4
        for key in ['fov','aspect','exposure','exposureMode','rangeEv','tonemap','compensationEv','colorLutStrength']:
            assert o['settings']['camera']['lens'][key]==b[k]['settings']['camera']['lens'][key],(k,key)
    for i in ['camera','exposure']:
        for key,value in o['settings'][i].items():
            if 'fov' in key.lower() or key=='exposure':
                assert value==b[k]['settings'][i][key]
    for l in ['before','after']:
        assert (folder/l/(k+'.png')).stat().st_size>25000
rows=[
('01-node','连桥接头','保留双弦杆，替换 34 个下弦接点'),
('02-foot','扇叶脚灯','灯槽沿台座退让，扇叶和标志沿用原版'),
('03-front','西侧卡座','保留外壳、桌位及全息装置，查看坐垫与靠背'),
('04-stool','吧台高脚凳','四根铬钢辐条、双道滚边，沿用原主厅贴图'),
('00-hall','主厅全景','前厅向舞台观察，保留青白全息栏杆'),
('01-bridge','连桥全貌','常驻视距'),('01-bottom','桥下仰视','检查横撑与双弦杆的关系'),('01-grazing','桥底掠视','夹座转折和钢管连续性'),
('02-stage','舞台正面','标志与两翼轮廓'),('02-edge','东侧灯位','侧向观察'),('02-low','脚灯近景','检查遮光边与灯槽'),
('03-booth','通道斜视','入口与坐垫进深'),('03-seam','卡座内弯','分格和转角压陷'),('03-low','坐垫掠视','滚边与分缝'),
('04-bar','吧台全貌','吧台背景与瓶架保留原样'),('04-seat','座面特写','皮面张力与滚边'),('04-low','脚踏侧视','金属收边与坐垫侧壁')]
if '04-aisle' in a:rows.insert(14,('04-aisle','吧台通道','从行走高度复核整排吧凳'))
assert set(x[0] for x in rows)==set(a)
page="""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>PDR · 主厅实机复核</title>
<style>body{margin:0;background:#0c1013;color:#f3ece1;font:16px/1.6 system-ui}main{max-width:1680px;margin:auto;padding:2.5vw}h1{font-size:clamp(24px,3vw,50px);margin:14px 0}p{color:#a7bec6}nav{position:sticky;top:0;z-index:1;background:#0c1013ed;padding:12px 0;border-bottom:1px solid #425058}a{color:#93dce5;text-decoration:none;margin-right:18px}span{color:#d9ae77;font:15px monospace;letter-spacing:2px}section{scroll-margin-top:95px;border-bottom:1px solid #394149;padding:20px 0 30px}h2{margin:10px 0;font-weight:500}div{display:grid;grid-template-columns:1fr 1fr;gap:14px}div a{margin:0;font-size:14px}img{display:block;width:100%;margin:6px 0;aspect-ratio:16/9}div a+a{color:#e3bf91}@media(max-width:800px){div{grid-template-columns:1fr}nav{font-size:13px}}</style>
<main><span>AFTERIMAGE　 /　 PDR　 +　 WEBGPU</span><h1>主厅四处细节　实机对照</h1><p>17 组 Chrome 实拍　 ·　 1920 × 1080　 ·　 水平视角 75°　 ·　 曝光 1.04<br>两次运行的动态舞台光和全息动画相位可能不同。点击任一画面打开原尺寸截图。</p>"""
if len(b)==18:
    page=page.replace('17 组 Chrome 实拍','18 组 Chrome 实拍').replace('两次运行','每个机位均等到色彩查找表强度连续四次稳定。两次运行')
if folder.name=='steady' and (folder/'gates.json').is_file():
    gate=json.loads((folder/'gates.json').read_text())
    if gate['errors']:failed+=gate['errors']
    assert gate['walk']['v57']=={w:round(d,4) for w,d in zip(('west','east','bar','stage'),walkmeters['routes'])}
    page+='<style>table{font-variant-numeric:tabular-nums;width:100%;border-collapse:collapse}th,td{padding:.55em 0;border-bottom:1px solid #394149;text-align:right}th{font-weight:400;color:#a7bec6}td:first-child,th:first-child{text-align:left}b{color:#edc88d}small{color:#a7bec6}</style>'
    page+='<h2>预热 15 秒后的复测</h2><table><tr><th>机位</th><th>v55 均值</th><th>v57 均值</th><th>v57 最低</th></tr>'
    for id,label in [('00-hall','主厅'),('01-node','桥底'),('03-front','卡座'),('04-stool','吧凳')]:
        g=gate['views'][id]
        page+='<tr><td>%s</td><td>%.1f</td><td><b>%.1f</b></td><td>%.1f</td></tr>'%(label,g['v55'],g['v57'],g['min'])
    w=gate['worker']
    page+='</table><p>每机位读取 10 次 Render FPS。Worker 存储采样最高 %.3f GB，GC 时间占 %.2f%%。碰撞名单 %d 项。</p>'%(max(w['backingStorageSize'])/1e9,w['gcPct'],gate['roster'])
    page+='<p><b>注意</b>　高负载下前两轮未通过。首轮吧台只走了 2.83 米，第二轮主厅最低 9 FPS。本轮主厅最大帧间隔 145 毫秒。下方 18 组照片单独采集，三轮共享原图。</p>'
if failed:
    page+='<p style="color:#fa8">本轮有未通过项。仅供检查，不作为放行依据。</p>'
page+='<p>1.25 秒实走，西侧、东侧、吧台、舞台（米）　'+'　 /　'.join(label+'　'+'、'.join(f'{d:.2f}' for d in walkmeters[tag]) for tag,label in [('routes55','V55'),('routes','V57')])+'</p>'
page+='<p>附加 0.91 秒直行（米），拍摄旧版时有后台构建　'+'　 /　'.join(label+'　'+'、'.join(f'{d:.2f}' for d in walkmeters[tag]) for tag,label in [('before','基线'),('after','候选')])+'</p>'
page+='<nav>'+''.join(f'<a href="#{name}">{title}</a>' for name,title,_ in rows[:5])+'</nav>'
for i,(name,title,note) in enumerate(rows):
    page+=f'<section id="{name}"><h2><span>{i+1:02d}</span>　{title}</h2><p>{note}</p><div>'
    for tag,label in [('before','V55　修改前'),('after','V57　候选实拍')]:
        url=f'{tag}/{name}.png'
        page+=f'<a href="{url}" target="_blank" rel="noopener">{label}<img src="{url}" alt="{title} {label}"></a>'
    page+='</div></section>'
(folder/'实机对照.html').write_text(page+'</main></html>')
if failed:raise SystemExit(' / '.join(failed))
