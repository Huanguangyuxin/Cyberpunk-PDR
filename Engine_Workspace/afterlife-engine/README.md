# AFTERIMAGE · 夜总会室内展示（ForgeaX 0.6.0 · 2026-12-06 v38）

当前最新作者验证包为 `dist-r8-060-seamless-ring-ceiling-v38-20261206`（同步发布至本目录 `dist/`，共 372 项运行产物，`forgeax-dist.json` SHA-256 `2dc85a1e8c2039eb5e67f2a21a4e6a42324b1c62a6141aaaca0160d66ee2e5d8`；保留 `dist-r8-060-continuous-ceiling-v37-20261206` 与 `dist-r8-060-silent-loading-v35-20261204` 为最近回退包，历史对照启动器 `打开夜总会主厅.command` 仍指向 `dist-original-hall-sapphire-r8-quality-perf5`）。

- **本机预览（ForgeaX 0.6.0）**：
  ```sh
  node scripts/forgeax-native.mjs project preview --dist dist --port 64888 --json
  ```
  在支持 WebGPU 的桌面 Chrome 打开 [http://localhost:64888/](http://localhost:64888/) 进入第一人称漫游（`WASD` 自然步频行走、`Shift` 快步、`Space` 跳跃、鼠标环视、`R` 返回门口，右上角可切换机位与画质）。
- **2026-12-04–12-06（v30–v38）更新要点**：
  - **全馆三区回廊、无色差一体顶板与连桥天花板全贯通（`v37–v38`）**：
    1. **主厅 34.30 m 贯通黑曜石镜面与香槟金镶嵌天池**：将前厅与主厅舞池天池跨越二楼连桥上方合并为单座 `34.30 m × 12.20 m` 连续内退微镜面天池（`8,584` 面高模 `PDR-Step9-Obsidian-Ceiling.glb`），增设连桥交界菱形章纹并消除原 `Z = -19.80 m` 横向沟槽及左亮右灭灯带，外圈 `39.60 m` 烟棕钛金暖光边框全厅一气呵成；
    2. **一二楼两侧看台与卡座回廊连续灯槽**：二楼看台回廊包厢侧 `23.59 m` 连续烟钛挡板与 2700K 洗墙灯带（消除原包厢间 `3.88 m` 与连桥前 `5.39 m` 断口）；一楼两侧卡座回廊顶面内外双路 `23.67 m` 连续暖光灯轨贯穿横梁下方直抵连桥（消除原四段切碎灯带）；
    3. **一楼外圈四面环绕回廊无色差一体顶板与 `45°` 贴墙切角连续灯槽（`v38`）**：退役原四块方向旋转 `90°`、烘焙光斑不对称导致四角出现深浅色块断层的旧天花分块（`F_SOFFIT / W_SATIN_SOFFIT / E_SATIN_SOFFIT / R_SATIN_SOFFIT`），改为单张四面共享顶点、世界平面各向同性微肌理的一体哑光顶板（`S9_RING_CONTINUOUS_SOFFIT`，纯平法线 `(0, -1, 0)`）；正门入口上方四道 `45°` 折角顺畅绕梁，内墙四个阳角以 `45°` 贴墙切角（`100 mm` 均匀退距）连贯包裹，彻底消除转角断头与天花板色块差异；
  - 加载界面（`#forgeax-loading`）显示期间主总线与全部循环音源保持静音停播，待首帧就绪且物理碰撞体全部加载完成后平滑渐入夜店音乐与空间声景；
  - 四间 VIP 包厢双开感应滑门与全套包厢高模家具（沙发、茶几、控制台、吧柜、玻璃展柜）重建；
  - 环廊与包厢 8 类高精植物盆栽/玻璃生态缸重建（独立根系摆动相位与玻璃内壁安全净距），走廊高频噪声源静音收口；
  - 室内光滑黑砖、玻璃舞池与短绒地毯 CC0 拟音脚步声校准，常规步行步幅调至自然室内慢行节奏（约 95 BPM，快步约 127 BPM）；
  - 东西两侧上二楼楼梯间扶手、竖向水晶壁灯、壁柱及二楼门洞收口重构，消除门框悬空与穿模，保持 256/256 碰撞体完整可通行。

---

# 历史说明 · 夜总会 · ForgeaX 0.5.1

当前默认发行包为 `dist-original-hall-sapphire-r8-quality-perf5`。双击[主厅启动器](../../../../../Cyberpunk/打开夜总会主厅.command)或本目录的 `play-engine.command` 进入。默认从[第一人称入口](http://127.0.0.1:64875/)直接行走。前厅两张轮盘桌可从[入口桌](http://127.0.0.1:64875/?view=roulette-settlement)或[舞台侧桌](http://127.0.0.1:64875/?view=roulette-stage-side)看全息筹码逐枚结算，也可[俯看下注区的号码](http://127.0.0.1:64875/?view=roulette-board)。单独查看可用[主厅机位](http://127.0.0.1:64875/?view=design-lounge)或[走廊](http://127.0.0.1:64875/?view=walk-gallery)。新灯带可直达[吧台后墙](http://127.0.0.1:64875/?view=bar-wall-sign)。本版可从[桥下看舞台](http://127.0.0.1:64875/?view=under-bridge)，或在[二楼看台](http://127.0.0.1:64875/?view=redesign-gallery)俯瞰。东吧台设有[旋转凳近景](http://127.0.0.1:64875/?view=bar-stool-detail)与[吊灯近景](http://127.0.0.1:64875/?view=bar-pendant-detail)。ForgeaX 从本目录的 `forge.json` 构建。 台口灯具可直接打开[舞台天花](http://127.0.0.1:64875/?view=stage-ceiling)与[灯具近景](http://127.0.0.1:64875/?view=stage-ceiling-detail)。

前厅、大厅墙面、地坪和吊顶的同机位实拍及东西楼梯上下行记录见[本次验收](../../../../../Cyberpunk/evidence/D189-phase2-ring/2026-11-27-R8前厅与主厅墙顶/after)。旧发行包、R5 原启动器文本及退役主厅方案存于[工程外归档](../../../../../PDR历史发行归档/2026-11-27-R8换版/发行索引.json)。

## D184 · 历史版本

一楼前厅卡座相向排列，主厅卡座沿两侧墙分组。一楼盆栽及对应碰撞已移除。前厅、吧台与卡座区使用玄武岩防滑砖，舞池使用黑色陶瓷砖。墙地材质默认启用，可在「灯光与画质」面板中切换。Chrome 已实测切换并走过原入口盆栽位置。

在本目录使用 PowerShell 构建与预览。

```powershell
pnpm install --frozen-lockfile
$env:FORGEAX_EXECUTION_WORKERS='{"render":false}'
pnpm exec forgeax project build --json
pnpm exec forgeax project preview --json
```

用 Chrome 打开预览命令返回的地址。可追加 `?view=seating-foyer` 查看前厅卡座，或追加 `?view=tile-detail` 看地砖近景。点击画面后用 WASD 移动，按 R 回门口。

[Blender 材质源](../../Engine_Optics_019/artwork/D182-wall-floor/source/) · [地砖同机位对照](../../Engine_Optics_019/evidence/D184-tile-comparison.png) · [前厅实拍](../../Engine_Optics_019/evidence/D184-foyer.png) · [浏览器验证记录](../../Engine_Optics_019/evidence/D184-browser-receipt.json)

`Deliverables/Cyberpunk-PDR.html` 对应历史 D122。当前 D184 通过上述工程入口构建。

# D122 当前地毯材质修正（2026-11-10，有限独立复核）

当前可玩预览 http://localhost:64096/?view=carpet-front-west 。按R回门口、WASD移动、空格跳跃；点击画面环视，Esc释放。地毯为低对比织染断菱/摄影纤维和簇状微法线、克制sheen的密实短绒近似；保D115约669㎡/四VIP、32灯/布局/人体193碰撞及D121新广告。Blender源在 ../artwork/D122-carpet-pile/source/D122-carpet-pile.blend；421284tri/原36MiB图预算，源GUID保持。实际Engine近/斜/边界/1.64m图与独审、重载后行走转向已观察；极近纤维仍偏粗扁，不是逐丝蓬松长毛。旧D115单HTML保留未重包，未推Git。证据和实际范围以项目PROGRESS D122与integration-receipt为准。下文历史。

# D115 连续一楼地毯（2026-11-09，有限独立复核）

当前Blender源artwork/D115-ground-floor-carpet、最终GLB07a7fab4，约669㎡两连续翼包含内吧；中央完整发光主路/湿核/舞台保硬面，两条局部窄带穿插。4VIP exact、421284tri/36MiB，原3GLB/布局/人体/32灯/193碰撞/控制未改。源空间/8张同源Engine图有限复核与最终HTML HTTP启动/W/兼容转向/reload重复W已观察；入口 http://127.0.0.1:53681/Cyberpunk-PDR-D115.html ，桌面/通用SHA85e161ff。原生早期7–8FPS保留，后续延长10/12，用户自然视口12–24，性能余量有限，非全馆保证。具体hash/失败/限项见项目PROGRESS最新D115与D115-receipt。直接fileD115未观察。下文历史。

# D114 大面积花纹短绒与软圆边（2026-11-09）

当前地毯源为artwork/D114-plush-carpet的edge-r2，实际导入沿用PDR_Carpets_D113.glb稳定资产名/GUID。吧台前约56㎡覆盖6凳/4站桌，共17毯；原创30cm织花与CC0摄影纤维、原生sheen、细弯绒丝，45mm内收圆角/28mm渐薄软边。6张同源Engine图与独立空间/视觉有限复核通过，非长毛逐丝/全馆终验。原三场景GLB、家具/人体/193碰撞/第一人称、干湿域与D113四VIP灯带/32灯保留。当前入口 http://127.0.0.1:53681/Cyberpunk-PDR-D114.html；实际该HTML启动/W/兼容环视/重载后重复输入已观察，桌面/通用同6b0ded08字节。D114直接file模式未观察，不套D113旧通过。完整hash/限项只看项目PROGRESS最新D114与D114-receipt。下文历史。

# D113 当前灯带与地毯已接入（2026-11-09，有限画面复核）

四VIP顶灯专用粉色6.5自发光与4个650Rect局部照明，32灯内复用原牌后两个弱Point名额；其余照明/曝光/Bloom不变。17块原创干燥短绒地毯独立GLB，吧台客区/4包厢/卡座与桌椅分区，不铺主要通道/楼梯/中央湿舞池。原三GLB与建筑家具/人体/193碰撞保留。8张真实Engine图及独立空间/视觉有限复核在evidence/D113-*；织物细纤维及VIP完整毯面未终验。桌面/通用HTML同af425c06，首次file启动/W/兼容环视已观察，重载UI超时并受file协议策略阻断，未判通过。完整状态只看项目PROGRESS最新D113和D113-receipt；无SDK改动。下文历史。

# D112 历史材质迭代（2026-11-09；工业风格仍部分改善）

当前真实DCC源 `../artwork/D112-industrial-floor-r2/source/D112-industrial-floor-r2.blend`：暗炭蓝非金属工业涂层/复合板、60×30cm普通模块与60cm舞池模块、弱缝/细短槽；4K母图，运行2K基色/法线/ORM。公开cooked Standard Surface保UV0原精度、UV1只管宏湿膜；原干湿分区/193碰撞/9机位/第一人称保留。两墙保摄影PBR/specular .35，8条前厅Rect辐亮度1500→825，其余灯光/曝光/Bloom不变。6张同源Engine及有限独审确认旧双格/云斑修复和墙受光；工业风格仍较均质且有大块镜面紫亮，不称完整还原。包房地毯仅研究，未制作。新版 `../../Deliverables/Cyberpunk-PDR-D112.html`/桌面同字节，实际file://出图、W/兼容环视/重载已观察；见项目PROGRESS及D112-receipt。下方为历史。

# D111 瓷砖与墙面精修（2026-11-09，R3）

本轮基于D110，仅精修30/60cm釉面瓷砖及2m周期暗炭蓝旧漆/抹灰墙的色/粗糙度/微法线。保原几何、灯光、干湿分区、材质类别和193碰撞/第一人称。R1规则色块和R2程序豹点均在实际图审被退回，保留证据。R3只改两墙，采用Poly Haven官方 blue_plaster_weathered (Amal Kumar/CC0)的真实PBR表面并整体暗炭蓝校色，包括四瓷砖在内的38项非墙材料保持R1。实际DCC源 `../artwork/D111-tile-wall/source/D111-tile-wall-r3.blend` 与 `exports/D111-material-library-r3.glb` 冻结；真实4视角及HTML行走/环视/重载已观察，独立有限材质复核见项目PROGRESS最新D111；不是全光学终验。当前入口 ../../Deliverables/Cyberpunk-PDR-D111.html。

# D110 材质受光交互修正（2026-11-09）

当前候选恢复干燥釉面砖、漆钢/裸钢和覆膜桌面的高光，保粗砂浆、粗墙、座垫及原深厅湿域。DCC位于 `../artwork/D110-material-response/`，源/材质库均经真实Blender导出；运行时不再把前厅强制成roughness>=.58，SSR门槛同步.62。布局/人体/灯光曝光不变，新增3个仅诊断相机书签。本轮双视角/灯带OFF/实际HTML受光验证结果在项目PROGRESS最新D110；不等于全金属/全光学通过。新版入口../../Deliverables/Cyberpunk-PDR-D110.html，桌面和通用HTML同SHA。

# D109 当前材质重建（2026-11-09）

在 D108 的场景/灯光/控制基础上，实际 Blender5.2.3 重建40种PBR材料：非金属瓷砖与粗砂浆、漆墙/漆钢、裸露不锈钢、抛光深色客用台面、覆膜桌面、皮革/乙烯基、塑料和橡胶分别设定。完整源、1K贴图、参数表和两种光色的真实Cycles样板位于 `../artwork/D109-material-rebuild/`。普通椅子实际使用D051替换模型，其3种材料也已同步。

原GLB几何BIN前缀、accessors、UV/法线和所有node字段不变，仅14共享mesh改材质引用；原独立材质槽保留，源侧 `.meta` 经正式asset import登记。没有新增mesh/改布局，也没有用调曝光、Bloom或灯强掩盖材质。重建材质不再被运行时颜色覆盖；湿地仍是等效表面模型，非完整多层水膜光路。

新版HTML `../../Deliverables/Cyberpunk-PDR-D109.html` 的最终状态、实际引擎图与启动结果，以 `../../docs/PROGRESS.md` 最新D109为准；R6四机位、独立有限图审和HTML实际启动结果已记录；不等于全部美术/光学验收。D108及首次导入失败保留。以下为历史。

# D108 灯带照明修复（2026-11-09）

最新作者源为本目录。沿用 D107 场景、家具、193 碰撞及第一人称；14 个原有灯位改为引擎原生有限长条面光源，分别贴合前厅屋盖、桥下与 VIP 顶棚的真实灯带。16 个聚光灯保留投影/阴影/雾光用途，牌后仅留 2 个 8cd、1.35m 短程弱光，总数仍为 32。面光源强度为辐亮度缩放，不与 Point/Spot 的 cd 数值混用。没有改全局曝光、Bloom 或环境光，没有改 SDK 核心。

新版交付 `../../Deliverables/Cyberpunk-PDR-D108.html`；通用入口 `../../Deliverables/Cyberpunk-PDR.html` 以项目最新 PROGRESS 的实际同步状态为准。使用本机 HTTP 预览、点击“进入场景”，点击场景接收键鼠，WASD/鼠标/Space/R 沿用。直接 file:// 打开未作本轮验收。修前、候选及最终实际画面分开存放于 `../evidence/D108-*`。当前阶段和实际通过范围只看 `../../docs/PROGRESS.md` 最新 D108，以下为历史。

本项目通过公开配置 `package.json#forgeax.startupTimeoutMs=120000` 保留有界启动等待；请让场景标签处于前台。最终 HTML SHA-256 `087fcee9cbd26656c61fc57953279f3e3f4359690f055a2da898a0c18061ddf6`。本机 Chrome 的 HTML 出图、前进输入及重载已实际观察成功；这不等于其它机器或全部光学终验。U Git 归档根目录的 `python3 serve-html.py` 可再次打开随附 HTML。

# D060工程与HTML更新（2026-11-02）

当前D059作者源已正式重新package成单HTML：`../../Deliverables/Cyberpunk-PDR.html`，143631358bytes，SHA256 **0b51d84398b697f3f6163a3b31b1e6be53813a93595338b2cce58e2e7ba82a2e**；152内嵌资源，package构建manifest **db03b29dd8b5f0ac54299d35a9c4f825c5b18177678aa6064f87d73fa50101b3**。实际Chrome以同文件loopback HTTP前台点击进入后出图，HUD33FPS；直接file://未验证。旧D057与D059构建身份保历史，不冒充同一构建。下方D059“HTML未更新”是此前交付时状态；本轮用户已明确要求更新UGit。

近期真实图片在`../../Deliverables/Progress_2026-11-02/`，含标注版本的整馆/舞台/桌椅/酒液和实际采样动图。当前仍为迭代，不称全部光学/美术终验。下面保留历史使用和问题说明。

# 当前D059实际场景（2026-11-02）

**本轮新场景：http://localhost:53664/**。直接查看[透明酒液与液深](http://localhost:53664/?view=liquid-top)、[灯光随波反射](http://localhost:53664/?view=liquid-light)、[舞台](http://localhost:53664/?view=stage)。WASD移动、鼠标环视、Space跳跃、R回门口，J扰动液面；点击画面获得输入。服务关闭后双击本目录open-built-scene.command，源码修改须先正式build。

当前正式构建manifest SHA256 3ec38e2b24a867867b7ecc48c6fd68ba5e105297d75638150681976145f91f7d。清酒液已去粉白漫散射，保真实深度吸收、透明与毫米波面/原生光照反射；WorkBuddy018参照丽姿的前厅宽灯带、底座灯槽和舞台侧板已实际导入运行。保ForgeaX0.4.18、32原生灯及现有布局/控制。液面为受约束网格运动近似，外壳为薄层近似；不承诺完整多层折射/焦散/CFD或整体美术终验。

证据及当前源SHA在../../Runtime_Integration_014/evidence/D059-current-receipt.json，实图及实采样GIF在D059-final-transparent、D059-canopy-reflection、D059-final-entrance、D059-final-stage。**桌面HTML及UGit归档仍为D057旧快照**，本轮没有重新打包/推送。下方暂停/HTML说明为历史。

# Current D057 HTML delivery (2026-11-02)

Use Desktop/Cyberpunk-PDR.html or project Deliverables/Cyberpunk-PDR.html. Click the enter-scene button, then keep the page foreground while loading. Actual normal Chrome HTTP startup succeeded; direct file:// was not tool-tested due URL policy. Current open preview: http://127.0.0.1:53861/Cyberpunk-PDR.html.

SHA256 328eaf68aefd7c3cc08e2dad4d26427690470928f2a790ecbd85ab484c10881e;143080018bytes. Same133 embedded resource payloads as D056, only startup packaging changed. Scene repairs remain paused. Previous version notes below are historical.

# 当前单HTML交付（2026-11-02，D056）

当前场景已导出为项目`Deliverables/Cyberpunk-PDR.html`（143078733字节，SHA256 d924d61c2253d7c30d4c9d75b90da94b946bbd4f964579e6899c3d98487d1af9）。可单独复制这一个HTML，用支持WebGPU的桌面Chrome打开；首次需等待内嵌资源解压。点击画面后WASD移动、鼠标环视、Space跳跃，Esc释放鼠标、R回门口；1–9保存机位。沿用当前完整场景/控制，没有继续材质修复。

精确文件已通过本机HTTP原生硬件观察出画面，资源缺失/外部请求/页面错误为0，证据`../../Runtime_Integration_014/evidence/D056-html-http/`。文件直开因浏览器工具政策未实测；未复验键鼠路线或视觉品质。临时预览为http://127.0.0.1:53861/Cyberpunk-PDR.html，静态host关闭后该URL失效，HTML本身保留全部资源。旧53664开发/构建服务不属于当前打包交付。

打包修复只在`../../Runtime_Integration_014/tooling/devkit-single-html-fix`隔离官方DevKit所有者，原SDK和Engine运行时未改、未升级；正常官方project package流程。当前场景修复按用户指令暂停，下面均为历史。

# D052 当前构建预览（2026-10-31）

当前真实ForgeaX场景入口：**http://localhost:53664/**。点击画面后WASD移动、鼠标环视、Space跳跃，R返回门口。当前服务仅监听IPv6回环，旧127.0.0.1地址不适用。关闭后双击本目录`open-built-scene.command`启动已构建版本，并保留终端窗口；修改源码后先正式build。

直接查看：[杯瓶酒液近景](http://localhost:53664/?view=drinks) · [普通桌椅](http://localhost:53664/?view=chairs) · [悬挂射灯与舞台](http://localhost:53664/?view=stage)。这些链接选择同一真实场景中预定义的相机，R回门口，不另建展示场景。

D052增加五件原尺寸玻璃杯瓶的真实细分/杯沿瓶口微倒圆；313饮具壳使用原生Standard光照的Fresnel反射薄层，去灰白漫反射；内部液体保透射和闭合网格动态。外壳尚无完整折射/多层光路/焦散，不冒称完整物理玻璃。保D051干燥近乎无雾前厅、舞池湿雾连续过渡、18桌椅、两套悬挂旋转Spot、原二楼/六吧凳/32灯与1600×900内部上限。实际图与采样边界看项目docs/PROGRESS.md最新D052；未新增独立终验或全馆性能保证。

以下为历史记录，以本节和项目最新进度为准。

# D051 当前构建预览（2026-10-31）

正式构建入口为 **http://localhost:53664/**，Vite当前仅监听IPv6回环；旧的`http://127.0.0.1:53664/`不是这个可用入口。关闭服务后可双击`open-built-scene.command`再次启动已构建版本；留着终端窗口。源码有新改动时先用`pnpm exec forgeax project build --target browser --json`更新构建。原`run-engine.command`为开发热更新方式；D051实查它在源文件未变时反复重载，原因未确定，不称SDK问题已修。

当前源已接入干燥/近乎无雾前厅，舞池到前厅连续过渡，18个桌边普通椅模型和朝向/间距修复，2套桁架悬挂旋转Spot灯具。保第一人称、二楼、六吧凳、32原生灯、SSR/雾/后处理；内部像素上限1600×900是新的画质配置。完成状态与实际画面/性能观察以项目`docs/PROGRESS.md`最新D051为准，不以本段说明签美术/性能验收。旧D050/D049说明以下保留为历史。



# Historical Cyberpunk PDR — D050 runtime (2026-10-31)

Current authority is this project's `forge.json`: R8 ground + WorkBuddy015 r4 upper floor, native Codex mist/wet floor/post effects and D050 liquid/droplet assets. Historical layouts and ports below are retained as history.

Start the current scene by double-clicking `run-engine.command` in this directory. It uses the pinned ForgeaX0.4.18 toolchain and prints the actual local URL; ports change between runs. `pnpm exec forgeax dev status --json` returns the current URL with the same toolchain on PATH. Do not use historical active-candidate files to reset the current roots.

Click the scene for WASD/mouse/Space. R returns to the entrance, N selects the staircase entry, 1-9 selects saved views. 9 is the drinks close-up; J excites a small damped liquid-surface ripple. Building/layout/human scale, the upper rooms and32-light ceiling remain.

D050 editable base assets: `../../Codex_FX_016/source/d050/liquid-droplet-templates.blend`; source script and receipt are in016/scripts/d050 and016/logs/d050. Liquid surface modes and batched3D droplets are native runtime mesh deformation, not two-phase CFD. Liquid uses native volume transmission; paired drink containers use lit alpha thin shells because the current renderer provides a single transmission backdrop. This is not complete nested-glass refraction or caustics. Project state: `../../docs/PROGRESS.md`; current source/runtime receipt: `../../Runtime_Integration_014/active-candidate.json`.

## Historical v4 runtime checkpoint

Open http://127.0.0.1:53168/ while the current native owner runs. Restart with project-root `打开地下俱乐部v3.command`; it restores the active v4 GUID and returns the actual port. Source of runtime selection: `../../Runtime_Integration_v3/active-candidate.json`.

ForgeaX0.4.18, hardware WebGPU, original Pack/GUID import. Editable Gemini source: `../../Art_Direction_v4/underground-v4.blend`; runtime texture sampling derivative: `../../Runtime_Integration_v3/export/underground-v4-runtime.glb`. Full-resolution source/export remain preserved. Codex authored integration/lighting/navigation and runtime texture profile; Gemini authored/executed isolated Blender production. This is a real full-scene checkpoint, not final high-fidelity acceptance.

Default/R/P: main entrance eye[16.7,1.64,12.4]m; click canvas then WASD,Shift,Space; mouse look,Escape to release,RMB fallback;1–9 saved views,N stairs. HUD reports actual focus and collision readiness. Original71 furniture root relationships,19 saved cameras,protected structure and32 Point/Spot ceiling preserved. Native Rapier1995 actual mesh colliders and1.75m capsule; no height sampler. Source-owned transient macro inspection does not replace saved cameras.

R8 native verify revision331435a2 rendered/errors0; actual IAB click,W,jump,look,R/Esc evidenced in `../../evidence/art-refinement-010/engine/r8-*`. R6 native wall/chair/jump/main-stair trajectories remain same physics-source evidence. Browser unlock fallback is bounded by window. Render cap1920x1080 preserves16:9/FOV.

Known open art issues: gray/milky Engine bottle/liquid optics despite actual separate closed liquid volumes and imported transmission/IOR/volume; valid r8-liquid-off/on shows light response but does not pass clear-liquid appearance. Backbar bright cores, flat floor lighting and saturated VIP remain under independent review. Static liquid geometry is not slosh/fluid simulation or caustic proof. Original SDK source has not been modified. Full-resolution startup exceeded native content budget; only normal/ORM runtime sampling reduced to1K, color/emissive remain2K. Review and feedback preserve failures.

# Cyberpunk Bar V4 (historical)

Standalone ForgeaX Engine game importing the supplied WorkBuddy Blender V4 cyberpunk bar scene.
Engine, View and SDK are pinned to stable **0.4.18**. This project runs without Studio.

## Run

The built playable entry is http://localhost:5173/ while the preview server runs. Start it again with `./play-engine.command`; open the URL printed by that command.

For development, use Node 22.22.3 and pnpm 12.10.1. The local isolated toolchain is selected by `run-engine.command`:

```sh
./run-engine.command
```

Or with a supported toolchain on PATH:

```sh
pnpm exec forgeax dev start --headless false --json
pnpm exec forgeax dev status --json
pnpm exec forgeax dev stop --json
```

The startup response supplies the local game URL; ports are assigned dynamically.
Click inside the game for pointer lock. WASD moves, Shift runs, Space jumps (from the ground only, one jump per press), mouse looks, arrow keys turn, and Escape releases the pointer. Right mouse drag also turns while unlocked.

## Content

WorkBuddy V4 source: `/Users/arkliang/WorkBuddy/2026-10-27-19-13-32/cyberpunk_bar/cyberpunk_bar_v4.blend`.

56 × 36 m venue, 12 m high, with a 22 × 10 m west-wall stage facing the full bar, four front booth islands, white L-shaped bar and upper lounge at +5.6 m. A 22 m shallow water ribbon follows the east perimeter. No human figures are imported.

`assets/Cyberpunk_Bar_V4.glb` is the runtime derivative: 31 material batches, six portable baked procedural maps, 30 imported local lights, four native volumetric zones and 196 collision bodies. Standard Engine supports at most 32 local lights; individual candle bulbs stay emissive while larger authored washes provide their illumination. Runtime export removes subdivision modifiers from small props to stay within importer limits. User originals are untouched. V3 project source and model are backed up in `.assetlib/staging/before-workbuddy-v4/`.

`forge.json` selects the Engine root Pack. `assets/afterlife.pack.ts` retains existing plugin GUIDs and composes Rapier, scene instantiation, the first-person controller, atmosphere and neon plugins. Assets use the native AssetRegistry. Blender Cycles and Engine lighting are not pixel-identical; imported procedural water is a static material, not a fluid simulation. Small stools and foliage are visual-only to preserve navigable aisles.

## Checks

```sh
pnpm exec forgeax project skill verify --json
pnpm exec forgeax project check --json
pnpm test
pnpm typecheck
pnpm exec forgeax asset verify --json
pnpm exec forgeax project build --json
```

Local browser evidence is under `artifacts/migration/`. See `docs/migration.md` for migration scope and `docs/feedback.md` for observed issues. The old Studio project and Blender files remain separate backups.

## Current limits

This is a playable visual/material test. Engine tone mapping, punctual-light approximations, native fog and refraction differ from the Blender Cycles render. Observed Chrome frame rates were roughly 18–27 FPS during traversal; no performance target has been qualified. Room partitions, railings and some small props still need collision refinement. Prioritize material-by-material tuning and measured light/fog optimization. Keep water confined to the decorative ribbon; do not turn the walking floor into an all-over wet reflective surface.

The original pre-V3 source closure is archived under `.assetlib/staging/before-lizzie-v3/`. Blender source remains in `../../Lizzie_Study_v3/Lizzie_Study_v3.blend`. Runtime startup verification and captures are under `artifacts/lizzie-v3/`; native layout checks are in the Blender source folder.

## V4 acceptance

The final build passed 11 tests, typecheck, project/asset checks and hardware-browser runtime verification (zero console/page errors). The served build at http://localhost:5173/ was separately walked in Chrome, including staircase ascent to the upper lounge and walking after reload. See `artifacts/workbuddy-v4/playable.png`, `upper-lounge.png` and `dev-verify.json`.

## V5 tuning (2026-10-28)

Furniture comes from `cyberpunk_bar_v5.blend`, generated from the unchanged V4 by `make_cyberpunk_bar_v5.py` (same WorkBuddy folder); `../../import_workbuddy_v4.py` now reads V5 and still writes `assets/Cyberpunk_Bar_V4.glb` so the sidecar GUIDs stay stable. Camera exposure/Bloom are owned by `assets/atmosphere/grade.ts`; fog extinction by `assets/atmosphere/fog-zones.json`. Backups: `.assetlib/staging/before-v5-tuning/`. Evidence: `artifacts/v5-tuning/`.

## V6 furniture and lens pass

Author source is now `/Users/arkliang/WorkBuddy/2026-10-27-19-13-32/cyberpunk_bar/cyberpunk_bar_v6.blend`, generated by adjacent `make_cyberpunk_bar_v6.py`. V4/V5 originals are unchanged. The runtime asset keeps its historical `Cyberpunk_Bar_V4.glb` name and sidecar/GUIDs.

Social seating changes from 30 repetitive high-top tables to 12 mixed tables with dining chairs, limited high stools and a banquette. Front booths become three large islands. Bar stools are grouped into 27 seats with gaps; the upper lounge has three conversation groups and two rail benches. Main crossing aisles are 1.8 m wide. The FPS lens now preserves 84 degrees horizontally instead of incorrectly using 84 degrees vertically; eye height remains about 1.6 m. V5 exposure/fog and Space jump are preserved.

35 tests, typecheck, asset verify and build passed. Native hardware-browser verification passed at revision `6e7ebe1a-7507-41ae-b043-a5a48b8ee862` with zero console/page errors; `artifacts/v6-layout/runtime-qa.png` was viewed. The delivered static build was separately walked in user Chrome from entry through social seating to the performance area. See `social-qa.png` and `manual-qa.json` in the same directory.

## V7 first-person scale calibration

Current author source: `/Users/arkliang/WorkBuddy/2026-10-27-19-13-32/cyberpunk_bar/cyberpunk_bar_v7.blend` and adjacent `make_cyberpunk_bar_v7.py`. V6 seating counts/layout are retained. A four-top is 1.70 × 0.95 m, top +0.75 m; dining chairs have a +0.47 m seat, padded 80 mm cushion and 90 mm back. Overall chair bounds are about 0.58 × 0.55 × 1.06 m. Other furniture and props receive a corresponding volume pass. Source V4/V5/V6 are preserved; the runtime GLB retains its V4 filename for stable asset identity.

The glTF camera had imported `autoAspect:false` and fixed 16:9 aspect. At non-16:9 windows this compressed objects horizontally. The player owner now explicitly enables autoAspect and starts with the actual drawing-buffer aspect; cleanup restores original settings. Native readback confirms aspect 1.362608075 vs drawing-buffer ratio 1.362608117, horizontal FOV 83.999996 degrees, eye height 1.5999996 m, and imported X/Z world scales within 0.99999994–1.00000015. Evidence: `artifacts/v7-scale/runtime-scale-final.json`.

Calibration is off by default. C toggles a 1 m ruler and 1.75 m adult reference; while enabled, 1/2 place the actual player at the 1 m / 2 m table-edge presets. They use the normal capsule, ground collision and camera. The references are hidden in the final user view. Actual Chrome screenshots: `first-person-1m-final.png`, `first-person-2m-final.png`, `first-person-clean-final.png` under `artifacts/v7-scale/`.

44 tests, typecheck, asset verify, project check and final CLI build pass. Hardware-browser dev verify passes at revision `dbcb9aa3-341b-452d-b077-403ca4658ce1`, zero console/page errors. Final dist was reloaded in user Chrome, both calibration views observed, then references hidden and walking/jumping checked. No performance benchmark or physical mouse-look requalification is claimed.
