"""Generate a local, image-only reference sheet directly from Blender captures."""
from pathlib import Path
import sys,json
v=Path(sys.argv[1])
names=['桥底夹座','扇叶脚灯','主厅卡座','吧台高脚凳']
angles=['正面','侧面','斜视','背面','掠射近景','灰模线框']
report=json.loads((v/'native/audit.json').read_text())
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>主厅四处 · Blender 检查</title>
<style>body{background:#101416;color:#f6eede;font:16px/1.7 system-ui;margin:4vw auto;max-width:1440px;padding:0 3vw}a{color:#8fe1ec;text-decoration:none}h1{font-size:clamp(26px,3vw,46px);font-weight:500;margin:6px 0}h2{font-size:26px;font-weight:500;margin:6px 0}p{max-width:68em;color:#b2c0c5}section{padding:24px 0;border-top:1px solid #485052}article{display:grid;grid-template-columns:repeat(3,1fr);gap:1vw;margin:12px 0}img{display:block;width:100%;height:auto}span,summary{color:#dfbd82;cursor:pointer}small{font-size:14px;margin-left:1em;color:#e2bf8f}header{margin-bottom:3vw}summary{padding:8px 0}@media(max-width:820px){article{grid-template-columns:repeat(2,1fr)}}</style>
<header><span>AFTERIMAGE　 /　 V57</span><h1>主厅四处精修　Blender 检查</h1><p>每处三轮，同一组六个角度。首轮存在未通过的几何检查，保留供追溯。第三轮为近景复核，颜色只供建模时辨认。实际材质与灯光请看 Chrome 实拍。</p></header>"""
for i,(label,(stem,g)) in enumerate(zip(names,report['groups'].items())):
    page+=f'<section><h2>0{i+1}　{label}<small>{g["count"]:,} 三角面</small></h2><a href="gui/{stem}.png">查看 Blender 窗口</a>'
    for k in (3,2,1):
        if k<3:page+=f'<details><summary>第 {k} 轮</summary>'
        page+='<article>'
        for j,angle in enumerate(angles):
            path=f'v{k}/'+('detail' if k==3 else 'checks')+f'/{i}-{j}.png'
            assert (v/path).stat().st_size>1000
            page+=f'<a href="{path}" target="_blank"><img src="{path}" alt="{label}{angle}">{angle}</a>'
        page+='</article>'
        if k<3:page+='</details>'
    page+='</section>'
(v/'Blender检查.html').write_text(page+'</html>')
