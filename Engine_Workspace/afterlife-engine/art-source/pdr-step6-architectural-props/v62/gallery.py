from pathlib import Path
import os,json
E=Path(os.environ['EV'])
read=lambda p:json.loads((E/p).read_text())
directory=os.environ.get('PAIR','.')
data=read(directory+'/gates.json');a,b=data['v61'],data['v62'];w=read('wind.json')
html="""<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>PDR · v62 实机复核</title>
<style>
*{box-sizing:border-box}body{background:#101317;color:#e5e5e2;font:16px/1.65 system-ui;margin:0 auto;max-width:1480px;padding:3%}a{color:#e8c28b;text-underline-offset:4px}h1,h2{font-weight:520;line-height:1.3;letter-spacing:.02em}h1{font-size:clamp(26px,4.5vw,60px);margin:16px 0}h2{margin-top:2em}small,summary{color:#96d8ce}p{max-width:85ch;color:#b1bbc8}table{font-variant-numeric:tabular-nums;width:100%;border-collapse:collapse;font-size:15px}td,th{padding:10px 4px;border-bottom:1px solid #303438;text-align:right}td:first-child,th:first-child{text-align:left}td:last-child{color:#98ddd2}nav{position:sticky;top:0;background:#101317ef;z-index:1;padding:10px 0;display:flex;gap:1.2em;flex-wrap:wrap;font-size:14px}section{scroll-margin-top:115px}figure{margin:0;position:relative;min-width:0}figcaption{position:absolute;top:0;left:0;padding:3px 9px;background:#101317c9;font-size:13px;color:white}img{width:100%;display:block}.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}.sweep{overflow:hidden;position:relative}.sweep figure+figure{position:absolute;inset:0;clip-path:inset(0 0 0 var(--split,50%))}.sweep figure+figure figcaption{left:auto;right:0}.sweep:after{content:'';position:absolute;pointer-events:none;inset:0 auto 0 var(--split,50%);width:2px;background:white}input{width:100%;accent-color:#ffd696}summary{cursor:pointer}details{padding:8px 0}h3{font-weight:500;font-size:16px}article{display:grid;grid-template-columns:repeat(auto-fit,minmax(285px,1fr));gap:28px}.dcc{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}@media(max-width:680px){.pair{display:block}.pair figure{margin-bottom:5px}table{font-size:13px}}
</style><body>
<small>PDR　/　D189　/　2026.12.14　·　CHROME WEBGPU　1920 × 1080</small>
<h1>绿植、舞台阴影与门侧细节</h1>
<nav><a href="#perf">性能</a><a href="#after">门侧与外环</a><a href="#oblique">斜视与检修框</a><a href="#motion">动态与掠视</a><a href="#sweep">腰线与切镜</a><a href="#dcc">Blender</a><a href="验收记录.md">验收记录</a></nav>
<section id="perf"><h2>同机实测</h2><article>"""
def table(headers,rows):
 return '<table><thead><tr>'+''.join('<th>'+x+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table>'
rows=[]
for name,item in zip(['主厅','桥夹','卡座','吧凳'],data['views'].values()):
 rows.append([name,round(item['v61'],1),round(item['v62'],1),f"{item['delta']:+.1f}"])
if data['failures']:html+='<div><strong>未放行 · 主目录保留 v61</strong><p>以下为实测数据。未通过项目见验收记录。</p></div>'
html+=table(['Render FPS','v61','v62','变化'],rows)
html+=table(['帧间隔及提交','v61','v62'],[[label,*[round(i[key][field],2) for i in [a,b]]] for label,key,field in [('P95 · ms','frames','p95'),('P99 · ms','frames','p99'),('超过 100 ms · 次/分','frames','perMinute'),('绑定 / 帧','calls','setBindGroup'),('绘制 / 帧','calls','draws')]])
html+='''</article><p>每机位预热 15 秒后读取 10 次 HUD。另按四个 12.6 秒窗口统计 WebGPU 取帧间隔，调用计数用独立窗口，按队列提交数归一。动态灯、叶片和数字随时间变化。单击任意图片可打开原图。</p></section>'''
def pic(path,cap):
 return f'<figure><a href="{path}" target="_blank"><img loading="lazy" alt="{cap}" src="{path}"></a><figcaption>{cap}</figcaption></figure>'
for old,tag,heading,desc in [('control-views','after','门侧与外环','沿用 v61 的十个机位。拖动分隔线比较材质、字边、检修暗缝和腰线端部。'),('control-angles','oblique','斜视与检修框','八间门侧和五处仰视。降低检修框复核相机，检查站眼画面以外的两枚锁销。'),('control/motion','motion','动态与掠视','三次定点叶片采样、舞台、轮盘、吧台和七个沿西廊移动的观察点。两版相机一致，动态相位独立。'),('control/sweep','sweep','腰线与切镜','首次进入 W04、返回主厅及再次进入，随后沿展示龛和内角分步移动。')]:
 html+=f'<section id="{tag}"><h2>{heading}</h2><p>{desc}</p>'
 for n in ([x['name'] for x in read('sweep/sweep.json')['captures']] if tag=='sweep' else read('compare.json')[tag]):
  html+=f'<h3>{n}</h3>'
  pair=pic(old+'/'+n+'.png','v61 · '+n)+pic(tag+'/'+n+'.png','v62 · '+n)
  html+=('<div class="sweep">'+pair+'</div><input aria-label="左右比较" type="range" value="50" oninput="this.previousElementSibling.style.setProperty(\'--split\',this.value+\'%\')">' if tag=='after' else '<div class="pair">'+pair+'</div>')
 html+='</section>'
html+='<section id="dcc"><h2>Blender · 字边与暗框</h2><p>以下为工作室自检，材质的引擎实例参数见上方实机图。</p>'
for i in [4,3]:
 html+=f'<details {"open" if i==4 else ""}><summary>r{i}　字边 {0.68 if i==4 else 0.35} mm</summary><div class="dcc">'
 for n in ['face','angle','section','detail','rear','wire']:html+=pic(f'r{i}/{n}.png',n)
 html+='</div>'+pic(f'r{i}/diffuser.png','风口剖面')+f'<a href="r{i}/Suite.blend">可编辑源文件</a></details>'
html+='</section><p><a href="gates.json">实测值</a>　<a href="source-changes.json">源文件校验</a>　<a href="wind.json">绿植数值对照</a></p></body></html>'
(E/'实机对照.html').write_text(html.replace('href="gates.json"','href="'+directory+'/gates.json"'))
