"""Offline, source-size paired WebGPU photos and separate Blender inspections."""
import json,os
from pathlib import Path
from html import escape
e=Path(os.environ['EV'])
read=lambda p:json.loads((e/p).read_text())
pairs=[
('01-node','连桥双弧抱箍','两道弧顶之间的收腰与螺钉凹口'),
('01-grazing','抱箍掠视','上下半壳合缝、钢边与下弦相接处'),
('01-bottom','桥底仰视','连续节点和撑杆的交接'),
('01-bridge','连桥全景','沿主厅远看金属节奏'),
('02-foot','舞台防眩脚灯','灯罩开口与下沉玻璃'),
('02-low','脚灯低角度','三片斜叶与两端护边对发光面的遮挡。近处叶片清晰，远处仍会合成亮带。'),
('02-edge','舞台侧缘','观察支座轮廓和地面衔接'),
('02-stage','舞台全景','比较原灯色和六组支座的整体亮度'),
('04-E1','二楼 VIP E1','木柱竖纹及读卡器暗玻璃'),
('01-W04','一楼 W04','暖金窄条和靶环反射'),
('02-E01','一楼 E01','暗面铜字的倒角亮边'),
('03-open','W04 全开','门扇与门牌的相对位置。门洞内右侧的黄绿色光斑在两版均可见。'),
('05-west','西廊仰视','检修框黑钢压边、两枚锁销和双槽风口'),
('06-east','东廊仰视','对侧检修框与天花接缝'),
('07-corner','外环内角','铜条斜接、闭合柱及石材衔接'),
('08-vitrine','绿植玻璃龛','龛侧石材与腰线交接'),
('09-entry','主入口','地面过渡和入口视线'),
('10-hall','主厅全景','核对空间、灯光与建筑轮廓')]
a,b=[read(f'{s}/{s}.json') for s in ('before','after')]
assert {f['name'] for f in a['captures']}=={f['name'] for f in b['captures']}=={i for i,_,_ in pairs}
html="""<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>连桥与舞台 · v58 实机对照</title>
<style>
*{box-sizing:border-box}body{color:#eee9df;background:#101113;margin:auto;max-width:2050px;padding:3vw;font:16px/1.6 system-ui,sans-serif}
a{color:#f1c992;text-decoration:none}a:hover{text-decoration:underline}h1,h2{line-height:1.25;letter-spacing:.04em}h1{font-size:clamp(26px,3.4vw,52px);margin:.4em 0}h2{font-size:23px;margin:.7em 0 .2em}p,small{color:#b7babf}p{margin:.25em 0 .8em}small{font-variant-numeric:tabular-nums}nav{position:sticky;top:0;background:#101113f5;display:flex;gap:1.1em;flex-wrap:wrap;border-bottom:1px solid #544738;padding:.7em 0;z-index:1}section{scroll-margin-top:100px;margin:3em 0}article{display:grid;grid-template-columns:1fr 1fr;gap:10px}figure{margin:0}img{display:block;width:100%;height:auto;background:#191a1e}figcaption{margin:.4em 0;color:#b7babf}strong{color:#f1c992}details{padding:1em 0}summary{cursor:pointer;color:#e8c18d}aside{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:.8em}footer{border-top:1px solid #544738;padding-top:1em}@media(max-width:760px){article{grid-template-columns:1fr}aside{grid-template-columns:1fr 1fr}}
</style>
<strong>AFTERLIFE　/　D189　　14 DEC 2026</strong>
<h1>连桥、舞台脚灯与 VIP 门饰</h1>
<p>18 组同机位 · Chrome WebGPU · 1920 × 1080　点击画面查看原图。两次拍摄的动态灯、植物摆动和 HUD 时间各自独立。</p>
<nav><a href="#01-node">连桥</a><a href="#02-foot">脚灯</a><a href="#04-E1">门侧</a><a href="#05-west">回廊</a><a href="#09-entry">入口与主厅</a><a href="#studio">两轮六视图</a><a href="验收记录.md">门禁记录</a><a href="独立复审.md">独立复审</a></nav>"""
for k,(n,t,c) in enumerate(pairs,1):
 html+=f'<section id="{n}"><small>{k:02} / 18　 ·　{n}</small><h2>{t}</h2><p>{c}</p><article>'
 for path,tag,r in [('before','v61 基线',a),('after','v58 合并版',b)]:
  url=path+'/'+n+'.png'
  assert (e/url).is_file()
  html+=f'<figure><a href="{url}" target="_blank"><img width="1920" height="1080" loading="lazy" src="{url}" alt="{tag} {t}"></a><figcaption>{tag}　·　{r["manifest"][:10]}</figcaption></figure>'
 html+='</article></section>'
html+='<section id="studio"><h2>Blender 构造复核</h2><p>下列棚拍用于检查造型。第一轮至第二轮，抱箍上腰高由 40 mm 收至 29 mm，下腰由 35 mm 收至 25 mm。脚灯四片叶改三片，发光面上提 2 mm，减少低角度遮挡。</p>'
for i,tag in enumerate(['抱箍','脚灯']):
 for s,label in [('r1','初版'),('native','精修')]:
  html+=f'<details><summary>{tag} · {label}</summary><aside>'
  for j,t in enumerate(['正面','侧向','斜视','背面','细部','线框']):
   u=f'{s}/checks/{i}-{j}.png'
   assert (e/u).is_file()
   html+=f'<figure><a href="{u}"><img src="{u}" alt="{t}" loading="lazy"></a><figcaption>{t}</figcaption></figure>'
  html+='</aside></details>'
html+='</section><footer><a href="before/before.json">基线数据</a>　<a href="after/after.json">合并版数据</a>　<a href="changes.json">资产改动</a>　<a href="thresholds.json">零门槛</a>　<a href="mesh-delta.json">三角面变化</a></footer></html>'
(e/'实机对照.html').write_text(html)
