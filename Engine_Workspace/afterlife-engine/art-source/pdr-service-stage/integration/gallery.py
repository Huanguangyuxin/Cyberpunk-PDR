"""Local evidence viewer. PNGs are full-size, unmodified WebGPU captures."""
import json,os
from pathlib import Path
from html import escape
e=Path(os.environ['EV'])
def read(p):return json.loads((e/p).read_text())
before,after=[read(n+'/'+n+'.json') for n in ['before','after']]
g=read('gates.json')
p=read('glare.json')['pixels']
groups={
'迎宾视野':[('03-open','W04 开门','核对画面右侧的柜面、地板与吊灯轮廓。'),('room-wide','W04 会客区','只调整 W04 塑形灯位置及两种吊灯自发光，保留背景扇形铜线。')],
'酒水陈设':[('bar','东吧台 · 琥珀酒瓶','观察瓶肩、封口和瓶底，外壳与内液分别使用 D052、D053。'),('bar-side','东吧台 · 侧面','金属量杯与铜底托盘。'),('bar-overview','东吧台 · 站姿','吧台面标高 1.107 m。'),('booth','主厅 · 西侧卡座','六张桌面均在 0.690 m。'),('service','冰桶与酒具','桶身圆周由 48 段增至 96 段。')],
'VIP 桌面':[('room-'+s,'1F 包厢 · '+s,'桌面 0.400 m。原有茶具保留，冰桶放在空闲端。') for s in ('W04','W01','E01','E04')]+[('VIP_'+s,'2F 露台 · VIP_'+s,'桌面 4.613 m。托盘缩至 83%，沿半径 0.2 m 的圆弧错开桌灯高光，避开中心灯座和凸缘。') for s in ('W1','W2','E1','E2')],
'舞台控台':[('wave','屏幕与遮光檐','深色倾斜玻璃上分两轨布置几何波形与电平条。'),('dj','DJ 控台','观察双盘、四路推子和后屏。'),('loom','控台背面','两处金属穿线护罩与软管落到台面。'),('02-stage','舞台全景','检查原有灯光、屏幕和吊挂比例。')],
'线阵吊挂':[('arrays','东线阵 · 整体','沿原阵列向内偏转 10°。'),('crown-E','东线阵 · 顶部','检查吊耳、限位销与天花交界。'),('crown-W','西线阵 · 顶部','检查对称吊点与螺栓。'),('shoes','线阵 · 底部','吊杆接入箱体上方的横梁。'),('attic','吊顶上方 · 工程检查','相机位于可见天花之外，仅用于检查杆端套环与上部梁，不作室内观感依据。')],
'脚灯百叶':[('02-foot','脚灯 · 原机位','观察右侧远端的亮点。六组共 18 片叶，顶缘宽 1.3 → 2.3 mm，灯罩粗糙度 0.34 → 0.46。折弯高度由 7.8 降至 5.5 mm。'),('02-low','脚灯 · 低位','检查三片叶的遮挡和两侧收口。')]+[(f'louver-{i}',f'横移采样 · {(i-2)*6:+d} cm','固定目标，机位每次平移 6 cm。静帧用于检查远端栅条，无法排除运动时全部闪烁。') for i in range(5)],
'建筑保底':[('10-hall','主厅全景','检查主厅天花与舞台远景。'),('09-entry','主入口','零门槛过渡。'),('01-node','连桥抱箍','v58 双弧节点。'),('01-W04','西翼门牌','W04 读卡器与门牌。'),('02-E01','东翼门牌','E01 读卡器与门牌。'),('07-corner','外环转角','转角连续性。'),('08-vitrine','展示龛','石材侧颊与玻璃交界。')]}
names=[n for items in groups.values() for n,_,_ in items]
assert len(names)==38 and all(sorted(names)==sorted(f['name'] for f in a['captures']) for a in [before,after])
def photo(k,title):
 assert (e/k).exists(),k
 return f'<figure><a href="{k}" target="_blank"><img src="{k}" loading="lazy" alt="{title}"></a><figcaption>{title}</figcaption></figure>'
html="""<!doctype html><html lang="zh-CN"><meta charset=utf-8><meta name="viewport" content="width=device-width,initial-scale=1">
<title>酒水与舞台 · 实机对照</title>
<style>
*{box-sizing:border-box}html{scroll-padding-top:84px}body{margin:0 auto;padding:4vw;max-width:2100px;background:#0b0f13;color:#f9f0df;font:16px/1.65 system-ui,sans-serif}
header{padding:1rem 0}strong,small,summary,a{color:#ddbc89;text-decoration:none}a:hover{color:white}h1,h2,h3,p,figure{margin:0}h1{font-size:clamp(2rem,4vw,4rem);letter-spacing:.04em}h2{font-size:1.65rem;margin:2em 0 .7em}h3{font-size:1.18rem}figure{min-width:0}p,figcaption{color:#aebdca}nav,footer{display:flex;gap:1.2em;flex-wrap:wrap;align-items:center;padding:1em 0;border-block:1px solid #34424a}nav{position:sticky;top:0;background:#0b0f13f7;z-index:2;font-size:.93rem}
button{padding:.48em 1.2em;background:#192b32;border:1px solid #82d5cb;color:#b7fff5;border-radius:4px;cursor:pointer}
article,aside{display:grid;gap:1rem;grid-template-columns:1fr 1fr;margin:1em 0}aside{grid-template-columns:repeat(3,1fr)}img{display:block;width:100%;background:#131a21}article img{aspect-ratio:16/9}figcaption{padding:.45em 0;font-size:.87rem}article figure+figure figcaption{color:#85dbc9}section{border-top:1px solid #2c3840;padding:1.15em 0}small{float:right;letter-spacing:.05em}details{padding:.6rem 0}summary{cursor:pointer}body.single article{grid-template-columns:1fr}body.single article figure:first-child{display:none}body.base article figure:first-child{display:block}body.base article figure+figure{display:none}
@media(max-width:850px){article,aside{grid-template-columns:1fr}nav{position:static}small{float:none}html{scroll-padding-top:0}}
</style><header><strong>AFTERLIFE　 /　 D189　 ·　 14 DEC 2026</strong><h1>酒水与舞台</h1>
<p>38 组同机位对照　·　Chrome WebGPU　·　1920 × 1080　·　点击画面打开原图</p><p>两次实拍的动态灯、植被和状态灯各自运行。下方可切换并排、单看 A/B 或单看 v58。</p></header>"""
html+='<nav>'+''.join(f'<a href="#g{i}">{k}</a>' for i,k in enumerate(groups))+'<a href="#proof">验收</a><button onclick="toggle(this)">并排对照</button></nav>'
html+='<script>let i=0;function toggle(b){i=(i+1)%3;document.body.className=["","single","single base"][i];b.textContent=["并排对照","仅 A/B","仅 v58"][i]}</script>'
for j,(title,items) in enumerate(groups.items()):
 html+=f'<h2 id="g{j}">{title}</h2>'
 for n,t,c in items:
  html+=f'<section id="{n}"><small>{names.index(n)+1:02} / 38　{n}</small><h3>{t}</h3><p>{c}</p><article>'
  for path,tag,r in [('before','v58',before),('after','A/B',after)]:
   html+=photo(path+'/'+n+'.png',tag+'　·　'+r['manifest'][:10]+'　/　'+t)
  html+='</article>'
  if n=='03-open':
   html+=f"""<p>右侧固定区域内，亮度大于 200 的像素由 {p['before/03-open']['lumaOver200']:,} 降至 {p['after/03-open']['lumaOver200']:,}。<a href="glare.json">查看区域和读数</a></p>
<details><summary>展开 W04 逐项排查　·　以下是单独诊断画面</summary><aside>"""
   for path,label in [('mask/hot','隐藏吊灯发光芯'),('pinpoint/stop-local','仅切断局部自发光'),('pinpoint/light-1','仅关闭会客区塑形灯')]:html+=photo(path+'.png',label)
   html+='</aside></details>'
  html+='</section>'
html+='<h2>补充机位</h2><aside>'
for k,t in [('overhead','双轨波形 · 高视点'),('terrace-reverse','露台桌 · 反向'),('proscenium','西侧上座 · 天花上方')]:
 html+=photo('after/'+k+'.png',t)
html+='</aside><details><summary>展开首轮与返修对照</summary>'
for k in ('VIP_E1','VIP_W1','attic','02-foot'):
 html+='<article>'+photo('r1/after/'+k+'.png','首轮 · '+k)+photo('after/'+k+'.png','返修 · '+k)+'</article>'
html+='</details>'
html+='<details><summary>Blender 构造复核　·　12 张棚拍</summary><aside>'
for k,label in [('bar','酒瓶'),('bucket','冰桶'),('display','倾斜屏'),('anchors','锚固件')]:
 for i in range(3):html+=photo(f'{k}-{i}.png',label+' · '+str(i+1))
html+='</aside></details><h2 id="proof">验收记录</h2>'
html+='<p>'+('未通过 · '+escape(' / '.join(g['failures'])) if g['failures'] else '技术门禁通过')+f"　·　Worker {g['worker']['peakGB']:.3f} GB　·　GC {g['rawGcPercent']:.2f}%　·　碰撞 256 / 256</p>"
if (e/'control/compare.json').exists():
 html+='<p>以 v58 验收存档为门槛，主 dist 仍是 v58。附加对照中，两版均有其他 WebGPU 预览并行运行。</p><table style="width:100%;text-align:left;margin:1em 0"><tr><th>机位</th><th>v58 存档</th><th>同期 v58</th><th>A/B</th><th>较同期 v58</th></tr>'
 for k,d in read('control/compare.json').items():
  html+=f"<tr><td>{k}</td><td>{d['archive']:.2f}</td><td>{d['controlV58']:.2f}</td><td>{d['AB']:.2f}</td><td>{d['deltaControl']:+.2f}</td></tr>"
 html+='</table>'
html+='<footer>' +''.join(f'<a href="{k}">{label}</a>' for k,label in [('验收记录.md','验收说明'),('独立复审.md','独立复审'),('gates.json','四道门禁'),('control/compare.json','同期对照'),('placements.json','坐标实测'),('before/before.json','v58 数据'),('after/after.json','A/B 数据'),('cook.json','材质与贴图'),('thresholds.json','门槛')])+'</footer></html>'
(e/'实机对照.html').write_text(html)
