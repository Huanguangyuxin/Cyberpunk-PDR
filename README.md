# AFTERIMAGE · Cyberpunk PDR

![AFTERIMAGE 宣传封面](Deliverables/R8-AFTERIMAGE/AFTERIMAGE.png)

这是 2026 年 11 月 27 日验收的 R8 浏览器版，使用 ForgeaX 0.5.1。吧台后墙的暖色洗墙灯贯穿整段墙面，酒柜四边连成一圈。AFTERIMAGE 字牌与双轮廓整体下移 96 厘米。启动时显示上方海报，进场后可直接浏览场景。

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

[发行清单](Engine_Workspace/afterlife-engine/dist/forgeax-dist.json)包含 300 个运行文件，其中有 143 个资源束。清单 SHA-256 为 `c519f96c3673531e6d349cd29f19b7d37393a8eb88c1b70f4c42de0df21b6c15`。

Deliverables 中早期的单文件 HTML 及根目录原快照清单属于历史版本。
