# PDR 四个原母版的增量修订

本轮证据目录为 `Cyberpunk/evidence/D189-phase2-ring/2026-12-14-v57-原母版四处精修`。资产和母版均保留原路径。v56 系列已停用，勿再执行旧装配和减面程序。

| 部位 | 造型来源 | 保留的边界 |
|---|---|---|
| 桁架 | [原生成器](../pdr-step2-sapphire-foyer/build_sapphire_foyer.py) 和 [下弦夹座](../pdr-step2-sapphire-foyer/truss_saddles.py) | 原跨度、横撑、钢管和六个槽。替换 32 对旧板与销，新增 34 组闭合分体件。三段圆角，10 边沉头。桥栏仍为实体，桥底按 v55 不加入碰撞。 |
| 扇叶灯 | [舞台组件](../hall-redesign/stage_wings.py) 由 [主生成器](../hall-redesign/build_hall.py) 调用 | 原底板 445 mm，黑钢压座至 525 mm，灯壳至 522 mm，宽顶玻璃至 522.9 mm，45° 前唇。灯沿原发光槽。 |
| 侧卡座 | [卡座原生成器](../stage-b-cyber/build_hightech_booth.py) | 仅更新红黑真皮的几何和展开。后壳和金线不动，金线 501 mm，侧垫 504 mm。保留原始固有色、Step 6 皮纹法线和 ORM，九块座垫分别收边。 |
| 吧凳 | [吧凳原生成器](../r8-bar-stool/build.py) | 四根铬钢辐条，上下两道皮绳与坐压中心。主厅加载原材质，独立包不带贴图与采样器。 |

## 复现

先在隔离副本中确认 `V/original` 的四个 v55 母版、`V/base` 的九个输入文件与 rollback.json 一致。V 指向新的证据目录，B 指向 Blender 5.2.3 的可执行文件。从 afterlife-engine 执行。源母版中已经包含新夹座，请勿将新夹座作为旧板输入。architecture.py 只运行两个原目录中的局部生成函数，避免重建其他楼层的墙、扶梯与材质。

```sh
A=art-source
D="$A/pdr-v57"
export PDR_STAGE="$V/native" PDR_ORIGINAL="$V/original"
mkdir -p "$PDR_STAGE"
"$B" -b --python-exit-code 1 -P "$D/architecture.py"
"$B" -b --python-exit-code 1 -P "$A/r8-bar-stool/build.py"
"$B" -b --python-exit-code 1 -P "$A/stage-b-cyber/build_hightech_booth.py"
"$B" -b --python-exit-code 1 -P "$D/verify_masters.py" -- "$PDR_STAGE"
python3 "$D/geometry_only.py" "$V"
python3 "$D/verify_support.py" "$V"
```

检查母版可设置 `PDR_PREVIEW=1` 暂停 GLB 导出。指定不同输出目录保留各轮源文件。用 Blender 的 `-b 母版 --python-exit-code 1 -P art-source/pdr-v57/render_checks.py -- --detail 序号` 渲染，序号 0 至 3 按表格顺序。检查图、后台审计、独立审查和实机比对互为补充。网格自交按连通件检查，接触间距采用抽样。装配体的所有可能重叠未经穷举。

`native` 是 Blender 导出的局部件，禁止整包覆盖原主厅。geometry_only.py 取原包现有的六个网格，按材质名称一一匹配导出的顶点、索引和切线。它不能增加材质槽或写入新图。它核对所有图片摘要和未修改网格，输出至 `ready`。检查无误后将 ready 中四个 GLB 放至 assets，用 `forgeax asset import --path assets/文件名 --json` 逐个导入，回执放在 `V/import-文件名.log`。保留可写的 FORGEAX_HISTORY_DIR。

```sh
python3 "$D/check_import.py" "$V" --restore-settings
python3 "$D/check_import.py" "$V"
node_modules/.bin/tsc --noEmit
node_modules/.bin/vitest run assets
node_modules/.bin/forgeax asset verify --json
NODE_OPTIONS=--max-old-space-size=12288 node scripts/forgeax-native.mjs project build --outDir "$F" --materialProfile webgpu-storage --json
node "$D/proof.mjs" "$F" "$V"
node "$D/verify_dist.mjs" dist-r8-060-holo-v55-20261213 "$F" "$V"
```

F 是新的独立发行目录。v55 的四个包只有两份侧文件显式指定 UASTC 与 mip。重新导入后检查全部子资产 GUID，并为四包显式启用 UASTC 与完整 mip。压缩编码可能带来细微差异，必须看 Chrome 实拍。

## 实测

保持两版预览服务在线，关闭其他负载。按 v55 和 v57 顺序单独启动 Chrome，每个测量过程均独占前台。复制 views.json 至证据目录。采集前核验线上发行清单与磁盘清单一致。下列端口为本轮本机配置。

```sh
curl -fsS http://localhost:64897/forgeax-dist.json -o "$V/live.json"
cmp "$V/live.json" "$F/forgeax-dist.json"
node "$D/hud.mjs" 64889 v55 "$V"
node "$D/hud.mjs" 64897 v57 "$V"
node "$D/aisles.mjs" 64889 routes55 "$V"
node "$D/aisles.mjs" 64897 routes "$V"
node "$D/profile.mjs" 64897 v57 "$V" profileOnly
node "$D/settled.mjs" 64889 before "$V"
node "$D/settled.mjs" 64897 after "$V"
python3 "$D/compare.py" "$V"
python3 "$D/verify_live.py" "$V"
```

性能来自 ForgeaX Render FPS，每机位每秒读一次，共十次。比较均值、最低值和相对差值。采样期间不打开性能分析器。另开 Worker 进程采集 CPU 和堆，使用工程自带 forgeax-engine-performance 工具复算。backingStorageSize 以字节计，取 CPU 采样前后及堆采样期内共八次中的最大值，无法代表整个运行期的瞬时峰值。主通行测试为 1.25 秒西、东、吧台和舞台四段。拍图结束附带的短程直行另行保留。

首轮保留全部实测，未通过的项目同样写入 gates.json。复测使用独立 repeat 子目录，复制 views.json、build.json、live.json，并将原 before 和 after 目录链接到 repeat 下，保持图像证据一致。两版 hud.mjs 的最后一个参数都传入 15000（毫秒），顺序改成先 v57 后 v55，再按同一反序采集 aisles.mjs，重新对 v57 的独立 Worker 做 profile，最后执行 compare.py 和 verify_live.py。若需冷启动，去掉 15000 参数。两次记录不可互相覆盖。

另有一组排除后台构建干扰的对照在 steady 下，输入与 repeat 相同。先 v55 后 v57，使用以下命令在每个独立进程内先测四机位，再走四条路线。测试期间不会暂停任何进程，也不会根据 FPS 筛掉数据。仅在机位或路线开始前等待连续四次 Node 最高 CPU 读数低于 40%，每两秒记录进 node-cpu.jsonl。启动后若有新的高负载，仍保留全段读数。每次实走的 track 依次记录物理步数、x、y、z 和新增受阻步数。frameTimes 来自 Worker 获取 WebGPU 交换链纹理的时刻。

```sh
PDR_LOAD_GUARD=1 PDR_COMBINED_WALK=1 node "$D/hud.mjs" 64889 v55 "$V/steady" 15000
PDR_LOAD_GUARD=1 PDR_COMBINED_WALK=1 node "$D/hud.mjs" 64897 v57 "$V/steady" 15000
node "$D/profile.mjs" 64897 v57 "$V/steady"
python3 "$D/compare.py" "$V/steady"
python3 "$D/verify_live.py" "$V/steady"
python3 "$D/verify_pages.py" "$V"
```

