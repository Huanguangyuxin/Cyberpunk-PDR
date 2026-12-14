import os,json
from pathlib import Path
e=Path(os.environ['EV'])
def load(n):return json.loads((e/(n+'.json')).read_text())
g=load('gates');b=load('build');w=g['worker'];h=load('glare')['pixels'];l=load('louver')
state='技术门禁通过，等待同步核对' if not g['failures'] else '暂缓同步，主 dist 保留 v58。未通过项为 '+'、'.join(g['failures'])
if (e/'sync.json').exists():
 sync=load('sync')
 assert sync['dist']['manifest']==g['manifest']
 state=f"四道门禁、独立复审通过。已逐项校验并同步主 dist。原 v58 构建保留于 {sync['backup']}。"
s=f"""# 酒水与舞台 · 集成验收

{state}

[38 组实机对照与 3 个补充视点](实机对照.html)　·　[独立复审](独立复审.md)　·　[门禁原始数据](gates.json)

唯一作者工程 afterlife-engine。独立构建 `{b['dist']}`，端口 64973。{b['artifacts']} 个发行产物、{b['bytes']:,} 字节，逐文件核对大小和 SHA-256。基线为用户已验收 v58 的 `{g['baseline']}`，本次清单为 `{g['manifest']}`。未打包单文件，未推送。

## 1　构建、资源与场景

- TypeScript、50 个文件的 155 项测试、原生导入、项目检查、资产校验和独立构建均通过。项目检查自动跳过脚本包，另通过类型检查、原生构建和真实加载验证。首次构建遗漏新包登记，补入 forge.json 后解决。详见 [改动摘要](changes.json)、[包对照](cook.json)、[服务包清单](service-pack.json)。
- 新增 6 个网格，20 个实例。14 个托盘共用一份网格及材质组。新包无纹理。抽查的 78 张既有纹理摘要相同，57 张 UASTC 携带 mip，21 张 RGBA8 运行时生成 mip。所查旧网格仅脚灯罩变更，仍为 1,392 三角面。
- 原生灯 {g['lights'][1]}，其中 {g['lights'][0]} 激活，阴影编号与 v58 一致。L24、L25 为原舞台动态通道。未改全局曝光、后处理、阴影选择、绿植、液体动画或数字滚动。38 组实拍逐项核对机位、视角、宽高比、曝光、色调映射和调色强度。首次加载、重载及采集无报错。

## 2　Worker

18 个 backingStorageSize 样本，峰值 {max(w['samples']):,} 字节（{w['peakGB']:.4f} GB，十进制上限 4.75 GB）。GC {w['gcMs']:.2f} / {w['sampledMs']:.2f} ms，原始占比 {g['rawGcPercent']:.3f}%（上限 5%）。[采样详情](profile-long/profile.json)　[原始 CPU 记录](profile-long/worker.cpuprofile)
"""
if 'cpuTrace' in g:s+='\n原始采样存在微秒级负间隔，分析副本仅在相邻非 GC 样本间归并，原件保留。独立复算的 GC 时间和总时长一致。\n'
s+="""
## 3　四个机位

同一 Chrome 版本与 1920 × 1080 输出。预热 15 秒，每个机位连续读取 10 次前台渲染 HUD。保持全分辨率、SMAA 和 Bloom 5。与 v58 各机位独立比较，容差 0.5 FPS。每个机位测试开始前检查其他 Node 任务负载，保留全部样本。

| 机位 | v58 | 下限 | A/B | 差值 | 翼侧隐藏 |
|---|---:|---:|---:|---:|---:|
"""
for k,x in g['views'].items():
 s+=f"| [{k}](diff-{k}.json) | {x['v58']:.1f} | {x['v58']-.5:.1f} | {x['ab']:.1f} | {x['delta']:+.1f} | {x['visibility']['finishHidden']}/16 |\n"
s+="""
## 4　行走、碰撞与门

碰撞名册与 v58 完全一致，初载和重载均 256/256。四门关闭、全开、再关均到位，重载 W04 可打开。9 处门槛台阶高差 0.0 mm。[路线记录](routes/routes.json)　[门槛实测](thresholds.json)　[门与剔除](after/after.json)

| 实走路线 | 按键 ms | 实走 m | 阻塞帧 | 最大间隔 ms |
|---|---:|---:|---:|---:|
"""
for k,x in g['walk'].items():s+=f"| {k} | {x['elapsed']:.1f} | {x['dz']:.3f} | {x['blockedTicks']} | {x['maxGapMs']:.1f} |\n"
s+=f"""
## 美术与局部诊断

- 东吧台 D052 透明外壳和 D053 琥珀内液分离。桶身圆周 96 段。东吧台、6 张卡座桌、4 张包厢桌和 4 张露台桌标高依次为 1.107、0.690、0.400、4.613 m。每张用 388 个平面采样点复核，实机底面与支承面最大差值 {max(abs(x) for x in g['mounted'].values()):.6f} mm，来自单精度坐标。1F 四套按翼侧隐藏，回到包厢可见。2F 等比缩至 83%，沿桌心半径 200 mm 转至避开正面光晕的空位。[实测坐标](placements.json)
- DJ 控台在原 20° 斜面上安装深色盖板、双轨波形与遮光檐，背面两处护罩和软管接入台面。两侧阵列各 4 根吊杆补套环与吊耳，明装端接 7.534 m 天花，顶座补 300 mm 支承接至 9.550 m 屋面。
- [W04 逐灯排查](pinpoint/lights.json) 中，逐一关闭 6 个光源，只有 HQ_W04_LOUNGE_SCULPT_KEY 明显削弱光团。只停自发光仍余 {h['pinpoint/stop-local']['lumaOver200']:,} 个高亮像素。保留该灯强度 72，将 X 从 −26.90 移至 −25.80 m，仅 W04 的 HOT_CORE 由 9.2 降至 1.25、WARM FLUTED OPAL 由 5 降至 1.30。相同开门视野右侧 305 × 252 区域内，8 位亮度超过 200 的像素由 {h['before/03-open']['lumaOver200']:,} 降至 {h['after/03-open']['lumaOver200']:,}。[光斑读数](glare.json)
- 脚灯百叶顶缘 1.3 → 2.3 mm，灯罩粗糙度 0.34 → 0.46，折弯后高 5.5 mm。原机位左右每 6 cm 共 5 个视点。固定区域的横向相邻像素亮度差 P95 从 {l['before']['horizontalDiffP95']:.2f} 降至 {l['after']['horizontalDiffP95']:.2f}。跨视点平均亮度差由 {l['before']['meanScreenDelta']:.2f} 变为 {l['after']['meanScreenDelta']:.2f}，同时包含横移和不同步的蓝色扫光。可见点纹减轻，仍有细条采样痕迹，不能由这组静帧断言连续运动闪烁消失。[原始读数](louver.json)
"""
if (e/'control/compare.json').is_file():
 s+="""
## 同负载原版对照

存档对比未通过后，用原 v58 发行目录在独立端口 64974 顺序复核。原版清单与验收存档哈希一致。两个版本使用相同采集脚本、负载参数与预热，均保留 10 次采样。采样期间另一工程的 WebGPU 实时预览在运行，未暂停或关闭。主机并发负载无法锁定，不能将存档差额全部归因于 A/B 或后台预览。

| 机位 | v58 存档 | 本次原版 v58 | A/B | A/B 相对本次原版 |
|---|---:|---:|---:|---:|
"""
 for k,d in load('control/compare').items():
  s+=f"| [{k}](control/diff-{k}.json) | {d['archive']:.2f} | {d['controlV58']:.2f} | {d['AB']:.2f} | {d['deltaControl']:+.2f} |\n"
 s+="""
本次 A/B 相对同期 v58 的差距在 0.5 FPS 内。该对照只用于解释负载影响，不替换存档门槛。保留独立构建与全部原始结果。本轮预览进程已关闭。后续只需在无并发 WebGPU 预览的窗口复核原四机位，不必重新制作资产。

[同负载对照数据](control/compare.json)　[原版采样](control/v58/v58.json)　[候选采样](ab/ab.json)
"""
(e/'验收记录.md').write_text(s)
