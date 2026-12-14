import os,json
from pathlib import Path
E=Path(os.environ['EV'])
get=lambda p:json.loads((E/p).read_text())
d=get('gates.json');a=d['v61'];b=d['v62']
status='未放行，主目录仍为 v61' if d['failures'] else '正式包技术门禁通过，待人工终审'
rows=[]
for (key,v),name in zip(d['views'].items(),['主厅','桥夹','卡座','吧凳']):
 rows.append(f"| {name} | {v['published']:.1f} | {v['v61']:.1f} | {v['v62']:.1f} | {v['delta']:+.1f} |")
for title,key,field in [('取帧间隔 P50 ms','frames','p50'),('取帧间隔 P95 ms','frames','p95'),('取帧间隔 P99 ms','frames','p99'),('超过 100 ms 的间隔 / 分钟','frames','perMinute'),('峰值间隔 ms','frames','worst'),('资源绑定 / 帧','calls','setBindGroup'),('绘制调用 / 帧','calls','draws'),('间接索引绘制 / 帧','calls','drawIndexedIndirect'),('管线设置 / 帧','calls','setPipeline')]:
 x,y=a[key][field],b[key][field]
 rows.append(f"| {title} | — | {x:.2f} | {y:.2f} | {(y/x-1)*100:+.1f}% |")
for k,t in [('peakGB','Worker backingStorageSize 峰值 GB'),('gcPercent','GC %')]:
 rows.append(f"| {t} | — | {a[k]:.4f} | {b[k]:.4f} | — |")
routes=[]
for i,(key,t) in enumerate(d['walk'].items()):
 ctrl=get('control/routes/routes.json')['walk'][i]
 assert ctrl['name']==key
 routes.append(f"| {key} | {ctrl['dz']:.3f} | {t['dz']:.3f} | {t['elapsed']} | {t['maxGapMs']:.1f} | {t['blockedTicks']} |")
(E/'验收记录.md').write_text(f"""# v62 · {status}

候选清单 {d['manifest']}，对照 v61 {d['baseline']}。37 对 Chrome WebGPU 实机画面通过相机、景深、分辨率、曝光、色调映射、LUT 强度和碰撞名单对照。独立空间和视觉复核未发现阻断项。正式发行路径与 DevKit 分开。后者在生成项目包时仍遇到 Invalid string length。

[实机对照](实机对照.html) · [独立复审](独立复审.md) · [构造、算法与限制](实施说明.md) · [全部门禁](gates.json) · [供电记录](supply.log)

## 性能

HUD 使用相同浏览器、1920 × 1080、相同工作负载与四机位各十次采样。本轮 v61 为 {a['fps']:.3f} FPS，v62 为 {b['fps']:.3f} FPS。v61 上次验收均值 14.725 FPS。逐机位容差 −0.5 FPS。本轮基准与候选存在供电差异，不能把差异归因于单一原因。首轮保留所有采样，不按成绩筛选。

| 指标 | 上次 v61 | 同机 v61 | v62 | 对本轮变化 |
|---|---:|---:|---:|---:|
"""+'\n'.join(rows)+f"""

[基准窗口](control/metrics.json)和[候选窗口](metrics.json)分别有 {a['frames']['n']} 和 {b['frames']['n']} 个取帧间隔，其中 {a['frames']['over100']} 和 {b['frames']['over100']} 个超过 100 ms。采用 Worker 取得不同 WebGPU 画布纹理的时间差，不等于显示屏逐帧呈现时间。HUD、调用计数、CPU 和内存分别采集。Worker 取 18 次内存回读及约 30 秒 CPU 样本，首轮 CPU 采样出现一个 −1 µs 时间增量，原始数据留存。表中 GC 为原始调用帧估值，分析工具拒绝此样本，该项记为未通过。

## 行走

| 路线 | 同机 v61 m | v62 m | 按键 ms | 最大间隔 ms | 阻挡次数 |
|---|---:|---:|---:|---:|---:|
"""+'\n'.join(routes)+"""

[四路线原始记录](routes/routes.json)。首载和重载均 256/256。9 处门槛 0.0 mm，4 门开合回读与重载 W04 全开通过。灯具仍为 32 盏，活动 31 盏，动态双灯源文件与 v61 一致。四基准机位新增收口均隐藏 12/12。全套 155 项测试、类型检查、项目检查及资产验证均通过。

## 结论

"""+('本次未通过的检查为 '+', '.join(d['failures'])+'。保留候选，未替换作者工程资产或主 dist。稳定供电后先做反序成对复测。若仍出现长帧，应按最慢帧逐次核查几何上传、渲染图重建及绑定组创建。不得降低分辨率、动画频率或改写行走速度来通过。' if d['failures'] else '候选达到正式包技术指标。')+'\n')
