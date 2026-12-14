# PDR 主厅 v56 失败样本归档

**v56、v56c 和 v56d 全部停用，禁止再用下面的历史命令更新工程。** 现行做法见 [原母版精修](../pdr-v57/README.md)。此处只保留失败时的代码、历史记录与审查文件。

打开 [第五轮母版](v5/PDR-v56.blend) 或直接查看 [五轮构造检查](构造检查.html)。Outliner 依次为桥底、脚灯、软包、吧凳。选中目标后按小键盘句点聚焦。桥底和脚灯使用建筑局部安装坐标，卡座和吧凳采用各自模块原点。需要看完整空间时进入本地 ForgeaX 预览。母版只包含新增部件，原有吧台、桥面、舞台、卡座外壳与茶几仍在原包内。

- 参考 [v55 实拍图册](../../../../../../../Cyberpunk/evidence/D189-phase2-ring/2026-12-13-v55-低模实拍与改进提案/实拍与改进提案.html)。有效的旧软包作者文件是 `stage-b-cyber/PDR-HighTech-Booth.blend`。勿用 `stage-side-booth/build.py` 覆盖当前模块。
- `build.py` 的 joint、stage、chair 和 stools 分别生成四类部件。吧凳依赖同级源目录 r8-bar-stool 中的原始截面。脚灯读取 hall-redesign 的 BLADES 参数。单位为米，向引擎写入 (x,z,-y)。材质生成器输出 1024 方图，标称 0.5 m 一次平铺。放样面沿周长与截面方向按弧长展开，局部曲面有伸缩，允许 UV 重复。
- `v1/checks`、`v2/checks`、`v3/checks`、`v4/detail`、`v5/detail` 每目录分别有 24 张 Cycles 检查图。前缀 0～3 对应四组，后缀 0～5 为正、侧、斜、背、掠射和灰模线框。
- v1 的平头铜件没有凹槽、脚灯互相遮挡、两翼座面过窄。v2 增加压圈并让灯避开前一底座，重排九块坐垫，减轻吧凳面放射纹。检查发现灯罩前唇略高、坐垫底面下探、套筒端部像贴面，原脚踏端盖多边形无法计算切线。v3 降低前唇，约束坐垫接触面，改成内六角凹口、调整靠背和座面、脚踏端盖增加三角化修改器。
- v4 按实机图重做脚灯窄缝、下沿和外侧收口，压暗吧凳酒红色，输出独立运行网格。初版 v4 检查画面显示不全，改用 `--detail` 补拍。审查发现卡座靠背未贴后壳。v5 沿靠背控制网格增加支撑环和背衬，侧垫在原金线之上留 3 mm，并将侧垫与原侧壳、靠背接合。初次尺寸复核超出 1 mm 公差，已将两侧垫端部各缩回 2 mm。
- `verify_support.py` 从 GLB 对靠背和后壳、侧垫和靠背、侧垫和侧壳、坐垫和底板做 84 点射线取样。结果在证据目录的 `review5/support.json`，上版为 `review4/support.json`。这是选取的装配截面，无法穷尽任意两物体的接触。
- `verify_model.py` 在后台重开检查求值后单件闭合、非邻面自交、UV 面积、正交单位切线、可编辑性、目标部件组包围盒。独立装配件的接合区域另做实机复核。全场静态物体间所有交叠没有被此脚本穷举。
- `assemble.py` 只从冻结的 v55 包装配。先移除对应旧三角形，再写入新几何并回收废弃缓冲，保留其他网格及原节点。不要把 v56 包当成 v55 输入二次装配。原始文件在证据目录的 base 中。改材质需重新执行生成和导入。六把吧凳共用一个网格，`assets/pdr-step1-highpoly.ts` 绑定新材质并保留原碰撞体。

## 复核命令

在 afterlife-engine 下运行，B 指向 Blender 可执行文件，E 指向工作副本的证据目录。确认 v55 冻结输入在 E/base，按需复制本轮的 views.json。先核对版本及归档，重建请选用单独的工作副本，避免覆盖已有母版。

```sh
D=art-source/pdr-v56
R="$E/review5"
mkdir -p "$R/candidate"
test -d "$R/base" || ln -s ../base "$R/base"
"$B" -b --python-exit-code 1 -P "$D/build.py" -- 5
"$B" -b "$D/v5/PDR-v56.blend" --python-exit-code 1 -P "$D/inspect.py" -- --detail
"$B" -b "$D/v5/PDR-v56.blend" --python-exit-code 1 -P "$D/verify_model.py"
"$B" -b "$D/v5/PDR-v56.blend" --python-exit-code 1 -P "$D/export_parts.py" -- "$R"
python3 "$D/assemble.py" "$R"
python3 "$D/verify_support.py" "$R"
python3 "$D/review.py"
```

目检无误再将 candidate 内四包逐个安装至 assets，使用 forgeax asset import --path 导入并检查原有 GUID。先按下方说明检查或恢复纹理导入设置，运行 verify_package.py、tsc --noEmit、vitest run assets、forgeax asset verify、project build。指定独立发行目录。proof.mjs 核对产物，inspect.mjs 使用本机 Chrome 在预览端口实拍，compare.py 复核并生成对照页。

## 实机复核

[本轮证据](../../../../../../../Cyberpunk/evidence/D189-phase2-ring/2026-12-13-v56-主厅四处高模/review5/) 中的 before 链接指向 v55。母版以 1 m 为单位，内嵌 15 张贴图。导出不回写母版。运行网格依据每个原顶点到简化表面的最近距离筛选，并检查单件闭合、UV 和自交。此距离是单向抽样值。桥下盲孔夹座保留背面封闭，脚灯保留原引擎出光材质。

下列 v56c 为排查卡顿保留的中间版本。性能修复版为 v56d。在 Chromium 中等待碰撞资源入场后运行，Chrome 采集任务串行执行。对照页标出短程实走未通过的情况。不要把 worker 换取新纹理的频率当作显示器 FPS。

```sh
python3 "$D/verify_package.py" "$R"
node_modules/.bin/tsc --noEmit
node_modules/.bin/vitest run assets
```

## v56d 的纹理与性能复核

四个 GLB 的纹理不能只看源图。导入后复核对应的 `.meta.json`。v55 有两个包设置过 UASTC，其他两个包缺省，更新后 v56c 四包均缺省。v56d 为这四个包显式指定 UASTC 与完整 mip 链。保持原 PNG 和像素尺寸，UASTC 仍属于有损编码。只在需要补齐这两项时使用 `--apply`，已有冲突的设置会报错。脚本在指定证据目录中保留首次修改前的侧文件。使用新的证据目录重复实验，避免混用不同批次的文件。

```sh
V="$E/perf"
C=dist-r8-060-detail-v56c-20261214
F=dist-r8-060-detail-v56d-20261214
python3 "$D/texture_policy.py" "$V" --apply
python3 "$D/texture_policy.py" "$V"
python3 "$D/verify_package.py" "$V"
node_modules/.bin/tsc --noEmit
node_modules/.bin/vitest run assets
NODE_OPTIONS=--max-old-space-size=12288 node scripts/forgeax-native.mjs project build --outDir "$F" --materialProfile webgpu-storage --json
node "$D/proof.mjs" "$F" "$V"
node "$D/verify_cook.mjs" "$C" "$F" "$V"
node scripts/forgeax-native.mjs project preview --dist "$F" --port 64893 --json
```

实测时 64889 为 v55，64892 为慢版 v56c，64893 为 v56d。以下命令用于另一终端。需要 `V/views.json` 和 `V/matched/views.json` 为原始 17 机位列表，`settled.mjs` 另加吧台通道。复用已核实的 `V/matched/before` 或用 64889 重新拍摄。预览时仅保留一个前台 Chrome 测试窗口。

```sh
curl -fsS http://localhost:64893/forgeax-dist.json -o "$V/live.json"
cmp "$V/live.json" "$F/forgeax-dist.json"
node "$D/hud.mjs" 64892 v56c "$V"
node "$D/hud.mjs" 64889 v55 "$V"
node "$D/hud.mjs" 64893 v56d "$V"
node "$D/settled.mjs" 64893 after "$V/matched"
python3 "$D/compare.py" "$V/matched"
node "$D/verify_pages.mjs" "$V/matched" matched
node "$D/aisles.mjs" 64893 routes "$V"
node "$D/profile.mjs" 64892 v56c "$V" profileOnly
node "$D/profile.mjs" 64893 v56d "$V" profileOnly
node "$D/hud.mjs" 64892 v56c-repeat "$V"
node "$D/hud.mjs" 64889 v55-repeat "$V"
node "$D/hud.mjs" 64893 v56d-repeat "$V"
python3 "$D/perf_report.py" "$V" --repeat
```

`perf_report.py` 读取本轮归档的 v55 分析记录 `review5/profile-before`，通过工程技能 `forgeax-engine-performance` 的 compare_samples、analyze_cpu_profile 和 analyze_heap_profile 复核。按版本和机位核验发行摘要、碰撞状态、画质、浏览器与采样可见性。若需重采 v55 的 CPU 和堆，在独立证据目录运行 `node "$D/profile.mjs" 64889 before "$R" profileOnly`。保留失败版本和采样，勿在原归档上再次执行构建或采集。

