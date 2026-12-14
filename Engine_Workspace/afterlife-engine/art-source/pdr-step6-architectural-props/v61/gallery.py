from pathlib import Path
import os,json
E=Path(os.environ['EV'])
read=lambda p:json.loads((E/p).read_text())
style="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AFTERIMAGE · 门侧与回廊</title>
<style>*{box-sizing:border-box}body{background:#111518;color:#e5e4df;font:16px/1.65 -apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif;margin:auto;width:min(1500px,94%);padding:4vh 0 9vh}header{color:#9bd2ce;letter-spacing:.14em;font:600 12px/2 ui-monospace,monospace}h1,h2{font-weight:520;margin:.35em 0}h1{font-size:clamp(24px,3vw,44px)}h2{font-size:22px;margin-top:36px}a{color:#efc690;text-decoration:none}a:hover{text-decoration:underline}p,small{color:#adb9bd}p{max-width:76ch}nav{display:flex;gap:17px;align-items:center;flex-wrap:wrap;margin:1em 0;border-block:1px solid #3b4141;padding:.75em 0}button{font:inherit;padding:.2em .75em;border-radius:4px;border:1px solid #666;background:transparent;color:#e5e4df;cursor:pointer}button.on{color:#13191c;background:#e8c294;border-color:#e8c294}.pair{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,470px),1fr));gap:12px}img{width:100%;height:auto;display:block;background:#1d2226}figure{margin:0}figcaption{font-size:14px;margin-bottom:.45rem;color:#b7c5c9}.pre{color:#ddd}.post{color:#acdeda}.grid{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))}.grid img{object-fit:contain;height:440px}.grid figure:last-child{grid-column:1/-1}.grid figure:last-child img{height:auto;max-height:360px}table{width:100%;border-collapse:collapse;text-align:right}td,th{border-bottom:1px solid #394248;padding:.5em}td:first-child,th:first-child{text-align:left}strong{color:#acdeda}body.after .pre,body.before .post{display:none}html{scroll-behavior:smooth}section{scroll-margin-top:12px}footer{margin-top:3em;border-top:1px solid #344;padding:2em 0;word-break:break-all}</style>
<header>AFTERIMAGE　/　ARCHITECTURE　/　61 C　　　2026.12.14</header>"""
page=style+'<h1>门侧五金与双槽风口 · Blender 检查</h1><p>单位为毫米。前三轮是实际运行网格的加工过程。最后一组是单独保留的高细分母版。点选图像查看原尺寸。</p>'
for i,label in enumerate(['初版 · 观察玻璃条纹与机加工切面','精修一 · 减弱玻璃横纹，增加分度刻线与翼片根部折面','精修二 · 组装收边、触点和悬浮铜框','独立高模 · 96 段感应环与圆角母版'],1):
 page+=f'<h2>0{i}　{label}</h2><p><a href="r{i}/Suite.blend">可编辑母版</a>　·　<a href="r{i}/parts.json">局部网格</a></p><div class="grid">'
 for n,l in zip(['face','angle','section','rear','detail','wire','diffuser'],['正视','45° 高光','侧面中剖','背板','刷卡靶心','三角线框','风口横剖 · 两片 T 翼与中央隔肋']):
  url=f'r{i}/{n}.png';assert (E/url).exists()
  page+=f'<figure><figcaption>{l}</figcaption><a href="{url}"><img loading="lazy" src="{url}" alt="{l}"></a></figure>'
 page+='</div>'
(E/'Blender检查.html').write_text(page+'</html>')
if not (E/'after/after.json').exists():quit()
G=read('gates.json') if (E/'gates.json').exists() else None
page=style+'<h1>VIP 门侧与外环回廊</h1><p>ForgeaX 0.6.0　·　Chrome WebGPU　·　1920 × 1080　·　水平视场 75°　·　曝光 1.04</p><p>按用户确认采用 v57。左侧为原工程，右侧为 v61 候选。两组使用相同的固定相机，动态灯光和全息画面的相位可能不同。点击画面可查看原始截图。</p>'
page+='<nav><a href="#photos">实机画面</a><a href="Blender检查.html">Blender 六视图与剖面</a><a href="geometry.json">装配实测</a><a href="after/after.json">相机与滑门</a><a href="layout.json">安装坐标</a></nav>'
if G:
 w=G['worker']
 page+=f'<h2>同机稳态复测</h2><p>Worker 八次存储采样最高 <strong>{w["peakGB"]:.3f} GB</strong>，GC 占采样时间 <strong>{w["gcPercent"]:.2f}%</strong>，碰撞体 <strong>{G["collision"]["admitted"]}/256</strong>。<a href="gates.json">查看原始指标</a></p><table><tr><th>机位</th><th>v57 FPS</th><th>v61 FPS</th><th>变化</th><th>隐藏组数</th></tr>'
 for l,q in zip(['主厅','连桥夹座','卡座','吧凳'],G['views'].values()):
  page+=f'<tr><td>{l}</td><td>{q["v57"]:.1f}</td><td>{q["v61"]:.1f}</td><td>{q["delta"]:+.1f}</td><td>{q["visibility"]["finishHidden"]}/12</td></tr>'
 page+='</table><p>按住 W 约 1.25 秒　'+'　·　'.join(f'{l} {v["dz"]:.3f} m' for l,v in zip(['西侧','东侧','吧台','舞台'],G['walk'].values()))+'</p>'
 if G['failures']:page+='<p>未通过的检查　'+'、'.join(G['failures'])+'</p>'
if (E/'initial-gates.json').exists():
 page+='<p><a href="initial-gates.json">初测数据</a>　·　<a href="验收记录.md">负载及供电变化、复测与限制</a>　·　<a href="空间复审.md">空间复审</a>。初测的帧率、行走与回收耗时未达标。下方门侧斜视及完整风口在第十组后。</p>'
page+='<nav id="photos"><button class="on" data-mode="">并排对照</button><button data-mode="after">仅 v61</button><button data-mode="before">仅 v57</button>'
labels=['W04　西翼读卡器与房号','E01　东翼读卡器与房号','W04　感应滑门全开','VIP E1　二楼入口','西翼　双槽风口与检修框','东翼　双槽风口与检修框','西北内角　立柱与双道嵌条','东翼　绿植龛与石材侧颊','主入口　平滑过渡','主厅　全景']
for i in range(10):page+=f'<a href="#s{i}">{i+1:02}</a>'
page+='</nav>'
for i,(q,l) in enumerate(zip(read('after/after.json')['captures'],labels)):
 name=q['name']
 page+=f'<section id="s{i}"><h2>{i+1:02}　{l}</h2><div class="pair">'
 for folder,cls,tag in [('control-views','pre','v57'),('after','post','v61')]:
  url=f'{folder}/{name}.png';assert (E/url).exists()
  page+=f'<figure class="{cls}"><figcaption class="{cls}">{tag}　·　{l}</figcaption><a href="{url}"><img src="{url}" alt="{tag} {l}" loading="lazy"></a></figure>'
 page+=f'</div><small>相机位置 {q["pose"]["eye"]} m　·　<a href="#photos">切换视图 ↑</a></small></section>'
if (E/'oblique/oblique.json').exists():
 extra=read('oblique/oblique.json')
 assert extra['manifest']==read('build.json')['manifest'] and not extra['errors']
 assert len(extra['captures'])==13 and all(f['grade']['stable']>=4 for f in extra['captures'])
 page+='<h2>补拍 · 八处门侧与五处天花细节</h2><p>从不同角度检查金属字和玻璃反光，沿用上方曝光与画质。下方只显示 v61。</p><div class="pair">'
 for q in extra['captures']:
  n=q['name'];url='oblique/'+n+'.png'
  label={'west-hatch':'西翼风口及检修框','east-hatch':'东翼风口及检修框','rear-slot':'北侧风口','front-hatch':'前翼检修框','rear-hatch':'后翼检修框'}.get(n,n)
  page+=f'<figure><figcaption>{label}</figcaption><a href="{url}"><img src="{url}" alt="{label}" loading="lazy"></a></figure>'
 page+='</div>'
page+='''<footer>本机验证记录　·　<a href="build.json">构建清单</a>　·　<a href="验收记录.md">限制与优化建议</a></footer><script>document.querySelectorAll('button').forEach(b=>b.onclick=()=>{document.body.className=b.dataset.mode;document.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b))})</script></html>'''
(E/'实机对照.html').write_text(page)
