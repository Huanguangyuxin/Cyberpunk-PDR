# AFTERIMAGE · Cyberpunk PDR

![AFTERIMAGE 宣传封面](Deliverables/R8-AFTERIMAGE/AFTERIMAGE.png)

## 2026-11-30 当前发行版

[下载单文件 HTML](Deliverables/Cyberpunk-PDR.html) · [SHA-256 校验](Deliverables/Cyberpunk-PDR.html.sha256) · [舞台实拍](Deliverables/R8-AFTERIMAGE/2026-11-30/舞台.jpg) · [赌桌实拍](Deliverables/R8-AFTERIMAGE/2026-11-30/赌桌.jpg)

使用 Git LFS 下载完整 HTML 后，用支持 WebGPU 的桌面 Chrome 打开。文件为 805,258,122 字节，本机断网冷启动约两分钟。离线版沿用原贴图和转码格式，在渲染线程中完成纹理转码。主厅默认曝光为 0.84，舞台运动模糊对静止背景的取样已修正。

[浏览器发行目录](Engine_Workspace/afterlife-engine/dist)包含 303 项运行文件，清单 SHA-256 为 `4ff13ad7e8f8c83d702dfdfff822d515b968348ee0cd6f9c78429663eefcee05`。[验收记录](Deliverables/R8-AFTERIMAGE/2026-11-30/verify.json)

项目使用 ForgeaX 0.5.1。吧台后墙的暖色洗墙灯贯穿整段墙面，酒柜四边连成一圈。AFTERIMAGE 字牌与双轮廓整体下移 96 厘米。启动时显示上方海报，进场后可直接浏览场景。

[宣传图原图](Deliverables/R8-AFTERIMAGE/AFTERIMAGE.png) · [吧台正面验收实拍](Deliverables/R8-AFTERIMAGE/bar-accepted.png) · [可运行发行包](Engine_Workspace/afterlife-engine/dist) · [可编辑场景资产](Engine_Workspace/afterlife-engine/assets) · [Blender 制作源](Engine_Workspace/afterlife-engine/art-source)

默认使用高画质与亚像素形态抗锯齿（SMAA）。需要时间抗锯齿时，可在画质面板选择「时间抗锯齿（TAA）」。20 个可切换机位共用这套设置，右上角可以调整或恢复默认。实际渲染像素预算最高相当于 1920×1080，支持的设备上启用高档环境光遮蔽、体积雾和反射。

四间 VIP 包厢均使用双向感应滑门。第一人称从走廊或包厢内靠近时，两扇门会自动滑开。停在门洞中会保持开启，离开感应区后延时 1.2 秒关门。

## 本机预览

安装 Git LFS 并克隆仓库。在具备项目所用 ForgeaX 0.5.1 工具链的环境中，从仓库根目录运行以下命令。

```sh
git lfs pull
cd Engine_Workspace/afterlife-engine
pnpm install --frozen-lockfile
node scripts/forgeax-native.mjs project preview --dist dist --port 64862 --json
```

在支持 WebGPU 的桌面 Chrome 中打开[第一人称入口](http://127.0.0.1:64862/)。玩家出生在主厅入口，用 WASD 行走，点击画面后用鼠标环视。右上角可调整画质和灯光。

需要查看固定构图时，可以单独打开[吧台正面](http://127.0.0.1:64862/?view=bar-wall-sign)或[舞台](http://127.0.0.1:64862/?view=stage)。
