# 方向 C · 1F / 2F 门侧及环廊

在用户指定的 v57 完整作者工程副本中复现。所有脚本的工作目录为工程根。A 指向 v57，S 指向单独的可写候选副本，EV 指向证据输出目录，V 为本脚本目录，D 为 dist-r8-060-v61-corridor-architectural-finish-20261214。生产时使用新的 EV，以保存原有验收记录。对于已合入的作者目录，可在独立副本中用证据目录 v57-source 还原 8 个文件并按 source-changes.json 检查 SHA-256，再作为 A 使用。不要把 v61 GLB 重新当作 v57 输入。

1. 在 A 依次运行 python3 执行 scan.py、measure.py、bays.py，读取 GLB 顶点和入口坐标。依赖 NumPy 和 Pillow。
2. 从 A 启动 Blender 后台建模。依次运行下列命令，最后的数字分别使用 1、2、3、4。可独立编辑 r4/Suite.blend 高模。r3/parts.json 是冻结的实时版本。每套保留分材质局部网格，模型轴向为面宽、出墙深度与高度，转换引擎坐标时按翼侧镜像并反转绕序。

```sh
"$B" -b --factory-startup --python-exit-code 1 -P "$V/model.py" -- 3
python3 "$V/assemble.py"
python3 "$V/integrate.py"
```

3. 在 S 通过项目 CLI 对 Step 6 和 Step 9 执行 asset import，保留原资产和子资产标识。回到 A 运行 verify_geometry.py、verify_thresholds.py、snapshot.py。永远从原 v57 装配。仅修改 Step 9 连续底板开口，18 mm 静压腔上面的旧顶板视觉底面移至 3.006 m，碰撞继续取原网格。Step 6 在旧门饰所在的四块小范围退掉旧键盘。四翼收口追加在 Step 6，Step 10 石材无需重新导出。
4. S 运行 project check、asset verify、类型和测试，冻结后执行下列构建。使用 v57 相同的 webgpu-storage，校验出品清单和三个包的材质与网格。隔离预览端口 64961，v57 端口 64957。

```sh
node scripts/forgeax-native.mjs project build --outDir "$D" --materialProfile webgpu-storage --json
node "$A/art-source/pdr-v57/proof.mjs" "$D" "$EV"
node "$V/cook.mjs" "$A/dist-r8-060-original-materials-v57-20261214" "$D" "$EV"
node scripts/forgeax-native.mjs project preview --dist "$D" --port 64961 --json
```

5. 在 A 逐项跑真实 Chrome WebGPU。capture 读 V/views.json 十机位，HUD 读 EV/views.json 中的 v57 四基准机位，后者与 EV/control/views.json 完全相同。两轮均等着色稳定后采样。单独开启性能探针，避免干扰 FPS。原 v57 的相机表和测试工具保留在 art-source/pdr-v57 与既有 v57 证据中。

```sh
node "$V/capture.mjs" 64957 control-views "$EV"
node "$V/capture.mjs" 64961 after "$EV"
PDR_LOAD_GUARD=1 PDR_COMBINED_WALK=1 node art-source/pdr-v57/hud.mjs 64957 v57 "$EV/control" 15000
PDR_LOAD_GUARD=1 PDR_COMBINED_WALK=1 node "$V/hud.mjs" 64961 v61 "$EV" 15000
node art-source/pdr-v57/profile.mjs 64961 v61 "$EV"
python3 "$V/verify_gates.py"
python3 "$V/gallery.py"
```

6. sync.py 默认只读核对主 dist、候选、保护文件与源文件备份。仅对本轮原始目录有效，显式 --promote 才切换，保留 v55 回退目录。不要重复执行同步。独立空间与画面审查另见验收记录。

本轮追加的复测。保留首次失败记录后，paired.sh 在 AB、BA 目录按相反顺序执行两组成对测试。profile_long.mjs 保留原机位，把 CPU 观测窗延至 30 秒，输出放在 profile-long。verify_pairs.py 在两组均完成后核对，保留失败明细。稳定外部供电阶段用 BA/control 下恢复的 v57 基线，复制到 steady/control，v61 在 steady 重跑 hud.mjs 及 v57 版 profile.mjs。verify_steady.py 同时检查最初的 v57 成绩、恢复后的 v57 成绩和长短两种 GC 采样。初次 gates.json 在生成最终报告前另存 initial-gates.json。补拍使用 capture.mjs 的 oblique 参数，读取 oblique.json。gallery.py 把主对照和补拍链接汇总在同一个证据页面。
