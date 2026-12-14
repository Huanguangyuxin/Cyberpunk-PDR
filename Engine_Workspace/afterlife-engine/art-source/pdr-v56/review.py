"""View the actual Blender renders. Uses relative links within art-source."""
import json
from pathlib import Path
here = Path(__file__).resolve().parent
audit = json.loads((here/'v5/audit.json').read_text())
html = """<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AFTERIMAGE · 构造检查</title>
<style>
:root{color-scheme:dark}body{font:16px/1.65 system-ui;margin:0 auto;padding:3vw;max-width:1360px;color:#e8e6e0;background:#101316}
h1{letter-spacing:.04em;font-weight:560;margin-bottom:10px}h2{font-size:23px;font-weight:540;margin:.8em 0 .2em}
p{color:#b7c1c9;margin:5px 0 16px}header,article{padding:18px 0;border-bottom:1px solid #3b4347}
a{color:#80d8d5;text-decoration:none}nav{display:flex;gap:16px;flex-wrap:wrap}
small,header span{font:14px/2 ui-monospace,monospace;color:#d5af7c;letter-spacing:.08em}header span{letter-spacing:.17em}
.tabs{display:flex;gap:9px;flex-wrap:wrap;margin:14px 0}
button{color:#b4c6c8;background:#21272c;border:1px solid #39444a;padding:8px 19px;border-radius:4px;cursor:pointer}
button[aria-pressed=true]{background:#8ed8d3;color:#0c2124;border-color:#8ed8d3}
section{display:grid;grid-template-columns:repeat(3,1fr);gap:15px}
img{display:block;width:100%;height:auto;margin-bottom:4px}figure{margin:0}figcaption{font-size:14px;color:#adbbc4}article{scroll-margin-top:14px}
@media(max-width:800px){section{grid-template-columns:1fr 1fr}}@media(max-width:520px){section{grid-template-columns:1fr}}
</style>
<header><span>AFTERIMAGE　 /　 BLENDER　 +　 05</span>
<h1>主厅细节 · 五轮构造检查</h1>
<p>逐件查看 Cycles 输出。切换轮次可核对接缝与轮廓。第四轮起保留更宽的脚灯和卡座视野，点击看原图。此处展示独立母版的新增部件，现场灯光、桌面和相邻外壳见另附的 ForgeaX 实拍。</p>
<nav><a href="v5/PDR-v56.blend">打开第五版母版 ↗</a><a href="v5/audit.json">读取几何报告 ↗</a><a href="README.md">复核步骤 ↗</a></nav>
</header>"""
groups=[
 ('连桥 · 下弦接头','看双管汇入夹座的过渡、紧固件凹口与套筒收口。'),
 ('舞台 · 扇叶脚灯','看遮光唇、正面出光缝和底座下沿。天工引擎标志和扇叶本体沿用原件。'),
 ('西侧卡座 · 连续软包','看转角处的绷紧褶、独立滚边、座垫压陷与靠背侧封。'),
 ('吧台 · 旋转高脚凳','看脚踏接头、双道滚边和座面弧冠。')]
for i,((title,caption),m) in enumerate(zip(groups,audit['groups'].values())):
    html+=f'<article id="group{i}"><small>0{i+1} / 04</small><h2>{title}</h2><p>{caption}第五版母版包含 {m["editable"]} 个对象，部件组包围盒最大偏差 {m["boundErrorM"]*1000:.3f} mm。</p><div class="tabs">'
    for n in range(1,6):
        html+=f'<button type="button" data-v="{n}" aria-pressed="{str(n==5).lower()}">第 {n} 轮</button>'
    html+='</div><section>'
    for j,v in enumerate(['正面','侧面','四分之三视角','背面','掠视特写','灰模线框']):
        url=f'v5/detail/{i}-{j}.png'
        assert all((here/f'v{n}'/('detail' if n>=4 else 'checks')/f'{i}-{j}.png').stat().st_size>1000 for n in range(1,6))
        html+=f'<figure><a href="{url}" target="_blank"><img src="{url}" alt="{title} · {v}" width="440" height="312"></a><figcaption>{v}</figcaption></figure>'
    html+='</section></article>'
html+="""<script>
for(const b of document.querySelectorAll('button')) b.onclick=()=>{
const a=b.closest('article');
a.querySelectorAll('button').forEach(d=>d.setAttribute('aria-pressed',String(b===d)));
for(const i of a.querySelectorAll('img')){
const url='v'+b.dataset.v+(+b.dataset.v>3?'/detail/':'/checks/')+i.src.split('/').pop();
i.src=url;i.parentNode.href=url;
}
};
</script></html>"""
(here/'构造检查.html').write_text(html)
