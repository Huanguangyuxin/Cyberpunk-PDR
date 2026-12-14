from pathlib import Path
import os,json
e=Path(os.environ['E']);data=json.loads((e/'validation.json').read_text())
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>方向 A 与 B · 作者稿</title><style>
body{background:#101316;color:#efece6;font:16px/1.7 system-ui,sans-serif;max-width:1520px;padding:4%;margin:auto}h1{font-size:clamp(28px,4vw,52px);line-height:1.2}a,small,summary{color:#e2bc86}section{border-top:1px solid #4f4540;margin:40px 0}p{color:#bdc3ca;max-width:65em}div{display:grid;grid-template-columns:2fr 1fr;gap:10px}figure{margin:0}div figure:first-child{grid-row:span 2}img{width:100%;display:block}summary{cursor:pointer;margin:1em 0}aside{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}@media(max-width:720px){div{grid-template-columns:1fr 1fr}div figure:first-child{grid-column:span 2}}</style>
<small>AFTERLIFE　 /　D189　 /　BLENDER　 /　2026.12.14</small>
<h1>酒水服务组与舞台设备</h1><p>按 v58 场景尺寸制作的可编辑作者稿。下图为 Blender 棚拍，含原有几何参照。两组新资产尚未进入 WebGPU 发行版。点击图片查看原图。</p>
<a href="制作依据.md">比例与参考</a>　<a href="validation.json">导出校验</a>　<a href="../2026-12-14-v58-桥夹脚灯与门饰/实机对照.html">已同步的 v58 实机对照</a>"""
def picture(f,title):
 assert (e/f).exists()
 return f'<figure><a href="{f}"><img src="{f}" loading="lazy" alt="{title}"></a></figure>'
for key,title,desc in [
 ('A-bar','A　吧台 · 琥珀色酒瓶与双量杯','原台面标高 1.107 m。铜饰条沿深色瓶套弧面嵌入，量杯保留双锥体。瓶身采用琥珀釉面，未模拟透射和液体运动。'),
 ('A-table','A　茶几 · 冰桶与夹具','托盘内圈压低，保留可握持的提手和靠边收起的冰夹。六张一楼圆桌共用一份网格。'),
 ('A-context','A　原桌对位 · DW1','灯座、酒杯和台面为原模型参照。按实机坐标调整杯座高度，新托盘底面标高 0.690 m。按原石面内接半径保守计算，盘缘到桌边、杯身与灯座三项中的最小平面净距约 104.5 mm。'),
 ('B-decks','B　控台 · 四路推子与双盘','沿用原有 20 个旋钮、双盘和屏幕中心。两排按键向观众侧调整 4 mm，保留盘缘净距。棚拍白屏为原有几何参照，显示效果待实机复核。'),
 ('B-array','B　音响 · 吊框细部','左右两侧沿用原 6.05 m 安装基准和正负 10° 朝向。修正棚拍参照物的旋转后，按四根吊杆的顶面中心复核轴线。'),
 ('B-full','B　音响 · 五箱阵列','原箱体、杆件及其夹角保留。图示仅供场景美术审查。')]:
 page+=f'<section><h2>{title}</h2><p>{desc}</p><div>'+''.join(picture(f'{key}-{n}.png',title+t) for n,t in enumerate(['斜视','低角','俯视']))+'</div>'
 if key in ('A-bar','B-array','B-decks'):
  page+='<details><summary>查看首轮与当前稿</summary><aside>'+picture('首轮/'+key+'-0.png','首轮')+picture(key+'-0.png','当前稿')+'</aside></details>'
 page+='</section>'
(e/'作者稿审查.html').write_text(page+'</html>')
