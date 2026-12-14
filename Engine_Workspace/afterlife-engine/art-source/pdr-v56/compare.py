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
    if len(walkmeters[label])!=3 or min(walkmeters[label])<=1:
        failed.append(label+' 实走不足 1 m')
    return {c['name']:c for c in d['captures']}
a,b=load('before'),load('after')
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
('01-node','连桥接头','双弦杆、分体夹座和沉孔紧固件'),
('02-foot','扇叶脚灯','灯槽沿台座退让，扇叶和标志沿用原版'),
('03-front','西侧卡座','保留外壳、桌位及全息装置，查看坐垫与靠背'),
('04-stool','吧台高脚凳','六个实例使用独立皮面和金属贴图'),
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
if failed:
    page+='<p style="color:#fa8">实走检查未通过。仅供检查，不作为验收结果。</p>'
page+='<p>0.91 秒实走，单位为米　'+'　 /　'.join(label+'　'+'、'.join(f'{d:.2f}' for d in walkmeters[tag]) for tag,label in [('before','基线'),('after','候选')])+'</p>'
page+='<nav>'+''.join(f'<a href="#{name}">{title}</a>' for name,title,_ in rows[:5])+'</nav>'
for i,(name,title,note) in enumerate(rows):
    page+=f'<section id="{name}"><h2><span>{i+1:02d}</span>　{title}</h2><p>{note}</p><div>'
    for tag,label in [('before','V55　修改前'),('after','V56　候选实拍')]:
        url=f'{tag}/{name}.png'
        page+=f'<a href="{url}" target="_blank" rel="noopener">{label}<img src="{url}" alt="{title} {label}"></a>'
    page+='</div></section>'
(folder/'实机对照.html').write_text(page+'</main></html>')
if failed:raise SystemExit(' / '.join(failed))
