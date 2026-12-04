# AFTERIMAGE · Cyberpunk PDR

![AFTERIMAGE 宣传封面](Deliverables/R8-AFTERIMAGE/AFTERIMAGE.png)

## 2026-12-04 当前发行版（v35 · 全高模与室内声景精修版）

[下载单文件 HTML](Deliverables/Cyberpunk-PDR.html) · [SHA-256 校验](Deliverables/Cyberpunk-PDR.html.sha256) · [验收记录](Deliverables/R8-AFTERIMAGE/2026-12-04/verify.json) · [舞台实拍](Deliverables/R8-AFTERIMAGE/2026-11-30/舞台.jpg) · [赌桌实拍](Deliverables/R8-AFTERIMAGE/2026-11-30/赌桌.jpg)

使用 Git LFS 下载完整 HTML 后，用支持 WebGPU 的桌面 Chrome 打开。文件为 `908,768,459` 字节（SHA-256 `eded4352cfced5d7550c61f5a04ceecca162a719d706b8fdd78cd247f555b810`），本机断网冷启动约一分钟。加载界面显示期间全程保持静音，待首帧与物理碰撞体全部就绪后再平滑渐入音乐与空间声景。离线版沿用原贴图和 UASTC 压缩纹理格式，采用原生 SIMD Base64 解码、即时释放 DOM 内嵌节点并在渲染线程内联完成纹理转码。

[浏览器发行目录](Engine_Workspace/afterlife-engine/dist)包含 370 项运行文件，清单 SHA-256 为 `2e733e280c674ee3901d55640a3ae8727add9eb5fda626563d54ae721e10ac4d`。

项目使用 ForgeaX 0.6.0。本版在保留完整舞台、双零轮盘动态结算、吧台水幕与主厅灯光的基础上，已完成：
- 四间 VIP 包厢双开感应滑门及包厢全套高模家具（沙发、茶几、控制台、吧柜、玻璃展柜）重建；
- 环廊与包厢 8 类高精植物盆栽与玻璃生态缸（独立根系微风摆动相位、零玻璃穿模），并静默走廊高频干扰音；
- 东西两侧上二楼楼梯间扶手、竖向水晶壁灯、壁柱及二楼门洞收口重构，消除悬空与门框穿模；
- 室内光滑黑砖、玻璃舞池与短绒地毯 CC0 拟音脚步声校准，常规步行步幅调至自然室内慢行节奏（约 95 BPM，`Shift` 快步约 127 BPM）。

[宣传图原图](Deliverables/R8-AFTERIMAGE/AFTERIMAGE.png) · [吧台正面验收实拍](Deliverables/R8-AFTERIMAGE/bar-accepted.png) · [可运行发行包](Engine_Workspace/afterlife-engine/dist) · [可编辑场景资产](Engine_Workspace/afterlife-engine/assets) · [Blender 制作源](Engine_Workspace/afterlife-engine/art-source)

默认使用高画质与亚像素形态抗锯齿（SMAA）。需要时间抗锯齿时，可在画质面板选择「时间抗锯齿（TAA）」。可切换机位共用这套设置，右上角可以调整或恢复默认。实际渲染像素预算最高相当于 1920×1080，支持的设备上启用高档环境光遮蔽、体积雾和反射。

四间 VIP 包厢均使用双向感应滑门。第一人称从走廊或包厢内靠近时，两扇门会自动滑开。停在门洞中会保持开启，离开感应区后延时 1.2 秒关门。

## 本机预览

安装 Git LFS 并克隆仓库。在具备项目所用 ForgeaX 0.6.0 工具链的环境中，从仓库根目录运行以下命令。

```sh
git lfs pull
cd Engine_Workspace/afterlife-engine
pnpm install --frozen-lockfile
node scripts/forgeax-native.mjs project preview --dist dist --port 64888 --json
```

在支持 WebGPU 的桌面 Chrome 中打开[第一人称入口](http://127.0.0.1:64888/)。玩家出生在主厅入口，用 WASD 行走，点击画面后用鼠标环视。右上角可调整画质和灯光。

需要查看固定构图时，可以单独打开[吧台正面](http://127.0.0.1:64888/?view=bar-wall-sign)或[舞台](http://127.0.0.1:64888/?view=stage)。
