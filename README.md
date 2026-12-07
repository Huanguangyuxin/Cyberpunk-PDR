# AFTERIMAGE · Cyberpunk PDR

![AFTERIMAGE 宣传封面](Deliverables/R8-AFTERIMAGE/AFTERIMAGE.png)

## 2026-12-07 当前发行版（v53 · 包厢高模软体沙发 + 全场零门槛无缝精修 + 双页新手指引 + Windows 优化版）

[下载单文件 HTML](Deliverables/Cyberpunk-PDR.html) · [Windows 一键流式启动器](双击启动-Windows高性能流式版.bat) · [SHA-256 校验](Deliverables/Cyberpunk-PDR.html.sha256) · [验收记录](Deliverables/R8-AFTERIMAGE/2026-12-07/verify.json) · [舞台实拍](Deliverables/R8-AFTERIMAGE/2026-11-30/舞台.jpg) · [赌桌实拍](Deliverables/R8-AFTERIMAGE/2026-11-30/赌桌.jpg)

使用 Git LFS 下载完整 HTML 后，用支持 WebGPU 的桌面 Chrome 或 Edge 打开。单文件为 `947,640,443` 字节（SHA-256 `ea73d5638d8363cee97ea3c09ac49bb56a48779ec652c8ad76d1c3941530b54f`），本机断网冷启动约 48 秒。**Windows 用户推荐优先双击仓库根目录的 `双击启动-Windows高性能流式版.bat`**（无需安装 Node.js 或 Python，直接通过 Windows 内置 PowerShell 提供本地 HTTP 206 流式加载与多核并行 BC7 纹理转码，内存占用减半、启动更快）。

[浏览器发行目录](Engine_Workspace/afterlife-engine/dist)包含 376 项运行文件，清单 SHA-256 为 `4c36f690f3edc4f63b6e9e4cdabf464b2c50d401763e5846f8e0af4270d803ec`。

项目使用 ForgeaX 0.6.0。本版在保留完整舞台、双零轮盘动态结算、吧台水幕与主厅灯光的基础上，已完成：
- **包厢高模软体沙发重制、全场零门槛过渡与接缝/穿模根治（`v53`）**：重制 1F 四间 VIP 包厢全粒面苯胺牛皮充气坐垫、16 道 S 型翻顶拉槽靠背、L 型贵妃榻、捏角丝绒抱枕与 8 把旋转桶形单人扶手椅，升级 2F VIP 桶椅与 1F 主厅连续 U 形弧顶卡座并豁免 `BOOTH_` 动态减面；取消全馆门洞凸起门槛与黑色横挡条，改为深色玄武岩平滑羽化过渡；闭合回廊四角 90° 阳角缝隙并根治 15 扇植物景窗柱体切入皮椅问题；
- **全屏半透明双页欢迎与按键指南（`v51→v52`）**：进场自动呈现全屏半透明「欢迎来到『残影 AFTERIMAGE』酒吧」欢迎致辞，向右翻页可查看完整漫游与场景功能快捷键（已移除无用的 `G` 键），右上角常驻「操作指南 · ?」按钮（按 `?` 随时呼出或收起）；
- **Windows 专项性能优化（`v49`）**：新增双向保守隔墙遮挡（主厅自动隐藏 94 项实墙外高模）与植物微风视距休眠（主厅节省 80% 植物 CPU 顶点更新）、Windows 核显自动识别与平滑降档（核显自动启用 `1280×720` 均衡采样与 `mipSkip=1` 省显存档并在画质面板给出切换独显指引，独显维持 `1920×1080` 满血画质）、DirectX 12 首次着色器冷编译防超时保护及零依赖 `双击启动-Windows高性能流式版.bat`；
- 外围四翼回廊墙面方案 B 高模落地（深炭灰暖脉哑光石材大板、3D 45° 斜接双层阶梯切角拉丝香槟金框线、环绕全部 28 幅既有玄武岩浮雕的博物馆级金框与深烟青铜双槽壁柱）；
- 外围四翼回廊天花方案 3 高模落地（烟黑拉丝人字斜拼顶、立体香槟金折线镶嵌、中轴缎面烟熏玻璃光轨、多阶 2700K 暖光檐口及 28 段均匀洗顶面光）；
- 回廊跨翼网格按四角 `45°` 斜接线分翼拆分与四翼反射探针包络校准，彻底消除主厅舞池反射探针向走廊串入的深红泛光及一楼回廊局部色偏；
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
