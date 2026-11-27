# AFTERIMAGE · Cyberpunk PDR

![AFTERIMAGE 宣传封面](Deliverables/R8-AFTERIMAGE/AFTERIMAGE.png)

这是 2026 年 11 月 27 日验收的 R8 浏览器版，使用 ForgeaX 0.5.1。吧台后墙的暖色洗墙灯贯穿整段墙面，酒柜四边连成一圈。AFTERIMAGE 字牌与双轮廓整体下移 96 厘米。启动时显示上方海报，进场后可直接浏览场景。

[宣传图原图](Deliverables/R8-AFTERIMAGE/AFTERIMAGE.png) · [吧台正面验收实拍](Deliverables/R8-AFTERIMAGE/bar-accepted.png) · [可运行发行包](Engine_Workspace/afterlife-engine/dist) · [可编辑场景资产](Engine_Workspace/afterlife-engine/assets) · [Blender 制作源](Engine_Workspace/afterlife-engine/art-source)

## 本机预览

安装 Git LFS 并克隆仓库。在具备项目所用 ForgeaX 0.5.1 工具链的环境中，从仓库根目录运行以下命令。

```sh
git lfs pull
cd Engine_Workspace/afterlife-engine
pnpm install --frozen-lockfile
node scripts/forgeax-native.mjs project preview --dist dist --port 64857 --json
```

在支持 WebGPU 的桌面 Chrome 中打开[吧台正面](http://127.0.0.1:64857/?view=bar-wall-sign)、[舞台](http://127.0.0.1:64857/?view=stage)或[走廊](http://127.0.0.1:64857/?view=walk-gallery)。点击场景后按 R 回到第一人称入口，使用 WASD 行走。画质与灯光设置位于右上角。

[发行清单](Engine_Workspace/afterlife-engine/dist/forgeax-dist.json)包含 300 个运行文件，其中有 143 个资源束。清单 SHA-256 为 `5247e80935b3aad198dcd0c5bd0ec8858251f95927d85f1a4ada517d3c81e908`。

Deliverables 中早期的单文件 HTML 及根目录原快照清单属于历史版本。
