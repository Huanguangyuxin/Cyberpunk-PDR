## 2026-12-14 · v63 包体瘦身、帧率优化与 1F VIP 茶几精修（已验收、打包并同步）

在唯一作者工程 `afterlife-engine`（含 `v58` 连桥脚灯与 Direction A/B 酒水/舞台R2 集成）上完成 `v63` 三项升级：清理 `D189-Phase2-Ring.glb` 内 `128` 个退役隐藏网格并更新 `RING_MESH_COUNT`（`1122 → 994`）、合并 `Club_Upper_WB015_bcf6514f.glb` `62` 张重复内嵌贴图、辅助 2K 平铺贴图降至 1K、为 8 份未压缩 `.glb.meta.json` 补齐 `uastc + mipmap`、`PDR_Carpets_D113.glb` 地毯从 `421,284` 面减至 `18,948` 面；关闭 6 项默认隐性重型后处理（保留画质面板开关及湿润地板反射 `updateIntervalFrames=3`）、修复 `/wing-` 遮挡正则并增加 `pdr-outer-shadow-cull.ts` 剔除平铺地毯与主厅实墙外静态物体的聚光灯阴影投射；升级 1F VIP 包厢茶几水晶醒酒器/威士忌杯为 `KHR_materials_transmission` 透射玻璃并调校深烟青釉瓷茶具。

`tsc --noEmit` 0 错、`vitest run assets` 50 文件 155 项通过、`forgeax asset verify` 0 未知资产。主 `dist/` 体积从 `728 MB`（`762,678,789` 字节）降至 **`476 MB`**（`497,909,627` 字节，`-34.6%`，清单 SHA-256 `d43f2ed39f92f0b33d316fc985756b2d1ad035985a6cc610c09618143ddbf158`）；同负载（电池供电 + 后台并发 Chrome 预览）四机位均值升至 `13.00 / 15.98 / 14.50 / 15.67 FPS`（`+6.8% ~ +32.5%`），每帧聚光灯阴影绘制降 `34.5%`，Worker `backingStorage` 峰值降 `0.803 GB`（`4.6457 → 3.8427 GB`），`256/256` 碰撞体与四路行走（`3.733–4.053 m`、`blocked=0`）全通。已构建单文件 `AFTERIMAGE-20261214-v63瘦身提帧与VIP精修版.html`（`633,945,021` 字节 / `605 MB`，SHA-256 `4e0ea47b65d3139554dae2686acbc472040e01d0e56bb9c3cee40fa28f95c758`，`file://` 启动复验 `256/256` 碰撞就绪、`0` 报错），同步至 GitHub `main` 与本地 UGit 工作副本。

## 2026-12-14 · A/B R2 单次隔离复核（FPS 未通过，保留 v58）

用户已验收美术、内存、GC、碰撞和行走。后台活动 WebGPU 预览临时暂停后已恢复。R2 7c216183 本轮电池供电下四机位 14.5 / 17.0 / 14.0 / 14.9 FPS，低于 v58 存档下限 15.0 / 17.5 / 14.9 / 15.4。只跑一次，未同步。主 dist 保持 7d0ea017，清理后启动快检无报错。原 v58 独立目录改名为 dist-pre-ab-v58-20261214，作为唯一回滚备份。保留 R2，清理 22 个旧目录，可用空间增加约 18.25 GB。未打包或推送。[收官记录](../evidence/D189-phase2-ring/2026-12-14-AB-R2-收官复核/收官记录.md)

## 2026-12-14 · 酒水与舞台集成（阻塞于 FPS 存档门槛）

v58 已获验收。A/B 在唯一作者工程 afterlife-engine 内完成原生导入和返修，独立包 dist-r8-060-ab-service-stage-r2-20261214 清单 7c216183。两项独立复审通过，留存 38 组实机对照与 3 个补拍机位。W04 光斑、2F 桌面、上吊座已处理，脚灯点纹减轻，动态扫光下仍有变化。155 项测试通过，0 新贴图、0 新原生灯、256/256、四门开合正常、四路 3.876–4.145 m、Worker 峰值 4.6536 GB、GC 3.378%，实机 0 报错。

四机位相对 v58 验收存档低 2.10–2.40 FPS。另一工程存在并发 WebGPU 预览，原版同负载对照也低于历史成绩，A/B 较本次原版低 0.20–0.40 FPS。保留存档门槛，暂不同步，主 dist 仍是 7d0ea017，未打包或推送。待无并发窗口复核四机位。见[实机对照](../evidence/D189-phase2-ring/2026-12-14-AB-酒水舞台集成/实机对照.html)和[验收记录](../evidence/D189-phase2-ring/2026-12-14-AB-酒水舞台集成/验收记录.md)。

## 2026-12-14 · 方向 A、B 作者稿（引擎待验证）

v58 同步后，在唯一作者工程 art-source/pdr-service-stage 先完成 A-service 酒瓶、量杯与六套茶几冰桶托盘，再完成 B-stage 四路控台、双盘细节和两侧阵列吊框。保留 Blender、GLB 和脚本。独立复核发现 A02 铜标悬空和 B01 按键挤盘，返修后均已关闭。B02 棚拍参照物转角已改正。18 张棚拍、三组首轮对照、网格校验见[作者稿审查](../evidence/D189-phase2-ring/2026-12-14-方向AB-酒水与舞台/作者稿审查.html)。两组为新作者稿，尚未接入引擎。v58 的主 dist 和四个运行时源文件未再修改，验收端口已关闭。

## 2026-12-14 · v58 连桥脚灯与门侧精修（已验收并同步主 dist）

以 v61 为基线，仅合入 v62 的 Step 6 两个美术文件，四个运行时文件与阴影配置保留 v61。唯一作者工程 afterlife-engine，临时工程已清理。34 组双弧抱箍和 6 套三叶脚灯完成。四道门禁与独立双审通过，清单 7d0ea017，主 dist 回读 371 项一致。旧主目录 dist-pre-v58-v61-20261214。18 对 WebGPU 画面、24 张 Blender 棚拍已归档。未制作单文件或推送。

[实机对照](../evidence/D189-phase2-ring/2026-12-14-v58-桥夹脚灯与门饰/实机对照.html) · [验收与清理](../evidence/D189-phase2-ring/2026-12-14-v58-桥夹脚灯与门饰/验收记录.md) · [独立复审](../evidence/D189-phase2-ring/2026-12-14-v58-桥夹脚灯与门饰/独立复审.md)

## 2026-12-14 · v62 绿植、绘制与门侧复审（性能未放行）

独立候选 afterlife-v62-release，清单 00cc205e…。37 对实机图及空间、美术独立复审未见新增阻断。首轮同机均值 12.825 → 13.100 FPS，未达到 v61 上次 14.725 FPS，P95 与 P99 变差。东廊和吧台未达 3.7 m。测试时电池持续放电，接电状态多次切换。保留主 dist 和作者资产 v61。用户后续已终止该路线，取消复测，旧候选工程已清理。

[实机对照](../evidence/D189-phase2-ring/2026-12-14-v62-绿植与渲染优化/实机对照.html) · [验收](../evidence/D189-phase2-ring/2026-12-14-v62-绿植与渲染优化/验收记录.md) · [独立复审](../evidence/D189-phase2-ring/2026-12-14-v62-绿植与渲染优化/独立复审.md)

## 2026-12-14 · v61 门侧与回廊（本机技术已验收，待人工终审）

用户确认 v57 作为施工和性能基线。已在 UGit_Upload/forgeax-cedar-forest/.local-workdata/d189-phase2-acceptance/afterlife-engine 下保存独立发行目录 dist-r8-060-v61-corridor-architectural-finish-20261214，清单 f69d4790…，原返修副本 afterlife-v61-final 已按后续指令清理。8 个作者文件与本机主 dist 已同步，旧 dist 另存为 dist-pre-v61-v55-20261214。暂不制作单文件 HTML，不推送。八套门侧、23 段风口、四翼检修框和收口完成。9 道过渡、4 扇滑门、256/256 碰撞、材质及四机位隐藏 12 组已核验。独立空间复验关闭三项阻断，独立美术检查保留四项非阻断意见。

[十组 Chrome 对照及十三张补拍](../evidence/D189-phase2-ring/2026-12-14-v61-门头导视与回廊收口/实机对照.html) · [高低模与剖面](../evidence/D189-phase2-ring/2026-12-14-v61-门头导视与回廊收口/Blender检查.html) · [验收记录](../evidence/D189-phase2-ring/2026-12-14-v61-门头导视与回廊收口/验收记录.md) · [门禁](../evidence/D189-phase2-ring/2026-12-14-v61-门头导视与回廊收口/gates.json) · [主目录校验](../evidence/D189-phase2-ring/2026-12-14-v61-门头导视与回廊收口/sync/main/build.json)。首次及供电变化时出现 GC 8.07%、降帧和短走。稳定接电后按原画质复测 13.9 / 16.6 / 14.0 / 14.4 FPS，较最近 v57 高 0.1–0.2 FPS。四路 3.840–4.036 m，GC 短窗 2.42%、长窗 3.24%，存储全部采样最高 4.604 GB。最大行走帧间隔 138 ms，低电量性能仍需优化。开发模式 Invalid string length 及 4 项 v57 已有脚本失败另见验收记录。

## 2026-12-14 主厅 v57 四处原母版精修（预热复测通过，重负载下仍有掉帧，未发布）

用户终止 v56、v56c 和 v56d。对 [四个源包、四个侧文件和吧凳材质脚本](../evidence/D189-phase2-ring/2026-12-14-v57-原母版四处精修/rollback.json) 做 v55 回滚核对后，回到四个资产各自的 Blender 母版。只导入桁架、脚灯三件、卡座模块及高脚凳的几何。原 62 张纹理摘要各不相同，200 个子资产 GUID 不变。旧装配脚本已阻止执行。工程 `dist/` 的发行清单仍与 v55 一致。旧 `play-engine.command` 跳转的入口仍单独指定 `perf5`，未改动。

- [原母版与复现方法](../../UGit_Upload/forgeax-cedar-forest/.local-workdata/d189-phase2-acceptance/afterlife-engine/art-source/pdr-v57/README.md) · [三轮 Blender 检查](../evidence/D189-phase2-ring/2026-12-14-v57-原母版四处精修/Blender检查.html) · [几何数据](../evidence/D189-phase2-ring/2026-12-14-v57-原母版四处精修/native/audit.json) · [发行包检查](../evidence/D189-phase2-ring/2026-12-14-v57-原母版四处精修/cook.json)。
- [18 组 Chrome 实拍](../evidence/D189-phase2-ring/2026-12-14-v57-原母版四处精修/steady/实机对照.html) · [实测与失败记录](../evidence/D189-phase2-ring/2026-12-14-v57-原母版四处精修/验收记录.md) · [第三轮原始数据](../evidence/D189-phase2-ring/2026-12-14-v57-原母版四处精修/steady/gates.json)。桁架 22,508 面，六组脚灯和支座 2,268 面，卡座模块 22,670 面，整凳 8,192 面。三片扇叶取样亮度均未降低。独立视觉复核已查照片，贴近仍能看到压圈分段和管口硬边。
- 最初两轮有其他构建并发。首轮 v57 吧台 1.25 秒仅 2.83 m，第二轮主厅出现 9 FPS，均未通过。未调画质或移动速度。第三轮各机位预热并在开始前等待 Node 负载回落，按主厅、桥夹、卡座、吧凳顺序测得 13.6、16、13.7、14.2 FPS，与同轮 v55 最多差 0.2 FPS。Worker 八次存储采样最高 4.608 GB，GC 时间占 2.61%。四条实走 3.77–4.11 m，碰撞 256/256。独立复核了 63 个前进采样，受阻步数为零。主厅最大帧间隔仍达 145 ms，未判定重负载下全程无掉帧。

## 2026-12-14 主厅 v56 四处 Blender 母版和 ForgeaX 复核（已终止，未放行）

用户在 v55 巡检后同意按图改造。改动限于桥下桁架接头、舞台扇叶底座与脚灯、两侧卡座软包和六把吧凳。保留青白全息栏杆、天工引擎、扇叶、桌子、碰撞和原布局。作者工程 `UGit_Upload/forgeax-cedar-forest/.local-workdata/d189-phase2-acceptance/afterlife-engine/art-source/pdr-v56/`。实际卡座源为 `stage-b-cyber/PDR-HighTech-Booth.blend`，纠正上一条巡检中的旧索引。

- [测量与参考](../evidence/D189-phase2-ring/2026-12-13-v56-主厅四处高模/基线.md) · [母版](../../UGit_Upload/forgeax-cedar-forest/.local-workdata/d189-phase2-acceptance/afterlife-engine/art-source/pdr-v56/v5/PDR-v56.blend) · [五轮六视图](../../UGit_Upload/forgeax-cedar-forest/.local-workdata/d189-phase2-acceptance/afterlife-engine/art-source/pdr-v56/构造检查.html) · [历史步骤，禁止执行](../../UGit_Upload/forgeax-cedar-forest/.local-workdata/d189-phase2-acceptance/afterlife-engine/art-source/pdr-v56/README.md)。
- 后台重开、图形界面加载、四组单件与包围盒检查通过。首次沙箱启动崩溃，改用本机图形会话。第二轮脚踏端盖切线错误已修。第四轮独立审查查出靠背未贴原壳，第五轮重做背衬和侧垫。初次侧垫超差已校正。[84 个接点实测](../evidence/D189-phase2-ring/2026-12-13-v56-主厅四处高模/review5/support.json)。独立审查另测 536 点，间距最大 0.0371 mm，不能推导为全场无穿插。
- 四个 GLB 导入后复核了原 scene / mesh GUID，71 个网格只更新 6 个。吧凳实例改为读取自身的金属与皮革贴图。第三轮实测存在明显性能回退，不用作默认发行。第四轮因卡座支承缺陷停止构建。v56c 在 Worker 上出现严重 GC，v56d 构建已中止。以上仅作失败记录，未切换启动器。

## 2026-12-13 主厅 v55 低模巡检与改进参考（选点，未改模）

核对 v55 清单后从 Chrome WebGPU 拍摄 20 张，排除两张立柱遮挡画面。图册（[网页](../evidence/D189-phase2-ring/2026-12-13-v55-低模实拍与改进提案/实拍与改进提案.html) · [PDF](../evidence/D189-phase2-ring/2026-12-13-v55-低模实拍与改进提案/PDR-v55-实拍与改进提案.pdf)）收录 18 张实拍和 4 张 AI 改进参考。[机位、包围盒及源码索引](../evidence/D189-phase2-ring/2026-12-13-v55-低模实拍与改进提案/README.md) 已归档。桥底桁架接头、扇叶脚灯有简化几何依据，卡座和吧凳列为软包与材质候选。未改作者资产与发行包，v55 独立审查状态不变。

## 2026-12-13 二楼连桥与回廊青白全息栏杆 v55（待独立审查）

基于 v54 作者工程，首批处理横桥与两侧回廊。用户更正后停用暖金编织试样，恢复 v54 的青白蜂窝、扫描与动效。按 [SVG & 3D Design](https://chatgpt.com/plugins/Plugin_13c5903473e081919917a1070fad1dd1) 的参考、建模、复查流程完成自检。试样参考图仅用于五金构造，材质以 v54 实拍为准。

- 在 `art-source/pdr-step2-sapphire-foyer/` 新增 `gallery_rail.py` 和 `verify_gallery_rail.py`，由原生成器构建弧面压顶、立柱、双面夹具、紧固件和 30 块厚 18 mm 的封闭玻璃。Blender 5.2.3 重开文件核验逐片 UV、尺寸、朝向和内存内 2 mm 顶点试改。玻璃前后表面均独立铺满 UV，运行时剔除背面，实际高度 0.872 m。GLB 只含静态预览，动态来自 ForgeaX 的 `assets/pdr-holo-barrier.wgsl`。
- 栏杆 46,004 → 58,296 三角面，8 → 6 个材质槽。原 17 个网格中只有栏杆的三角形位置发生变化，原有赌桌网格切线导出警告仍在。[几何核对](../evidence/D189-phase2-ring/2026-12-13-v55-青白全息栏杆/geometry.json)
- 49 组 150 项测试、TypeScript、资产校验通过。工程锁定 pnpm 12.10.1，低于 ForgeaX 检查要求，本次用本机 12.15.0 临时运行 project check 通过，未改版本锁。整场构建用 Node 12 GiB 堆上限。ForgeaX 0.6.0 webgpu-storage 构建 `dist-r8-060-holo-v55-20261213`，372 项产物逐项校验并同步本地 `dist/`，保留具名 v54 包。未推送、未重包桌面 HTML，旧 .command 启动器未改。[构建记录](../evidence/D189-phase2-ring/2026-12-13-v55-青白全息栏杆/build.json)
- Chrome WebGPU 六机位、横移抽帧、首次行走和重载，页面及控制台错误 0，碰撞均 256/256。在桥面 x=1.38 m 处向前行走，z 从 −21.15 m 停在 −22.194 m。四组 1920×1080 新旧截图在对照页加载正常。未做全馆逐点穿模、性能基准、dev verify 或独立视觉终验。[同机位对照](../evidence/D189-phase2-ring/2026-12-13-v55-青白全息栏杆/同机位对照.html) · [实机记录](../evidence/D189-phase2-ring/2026-12-13-v55-青白全息栏杆/v55.json)

## 2026-12-07 第一人称移动提速与跳跃重力全帧率对齐 v54（待独立审查）

按用户指令（「把移动速度增加，然后提交到github上，对了，跳跃时的重力要对齐」），完成第一人称与自由漫游移动提速、跳跃重力四层对齐、全量门禁与实机 WebGPU 验证并推送至 GitHub：

- **移动速度提升（`assets/pdr-physical-navigation.ts`、`assets/pdr-navigation.ts`、`assets/pdr-newlayout.pack.ts`、`assets/pdr-club-audio.ts`）**：
  - 第一人称常规 `WASD` 行走速度由 `1.4 m/s` 提升至 **`3.2 m/s`**（提速 **+128.6%**，与 ForgeaX 第一人称基准 `WALK_SPEED = 3.2` 对齐），`Shift` 冲刺速度由 `2.8 m/s` 提升至 **`5.6 m/s`**（提速 **2.0×**）；自由观察相机速度同步提升至 `4.5 / 11.0 m/s`。
  - 同步调整 `pdr-club-audio.ts` 步幅（`WALK_STRIDE_METRES = 1.98 m`、`SPRINT_STRIDE_METRES = 2.64 m`、`IDLE_PRELOAD_METRES = 1.25 m`），保持提速后脚步声仍处于自然人体步频（常规约 `97 BPM`、冲刺约 `127 BPM`），避免高频连发。
- **跳跃重力四层对齐（`assets/pdr-physical-navigation.ts`、`assets/pdr-navigation.ts`）**：
  - **起跳初速与重力加速度对齐**：将原先偏飘浮的低重力感参数（`gravity: 9.81 m/s², jumpSpeed: 4.2 m/s`，峰值达 `0.90 m`、滞空 `0.87~1.4 s`）对齐为标准第一人称手感 **`gravity: 18.0 m/s²`、`jumpSpeed: 5.0 m/s`**（最高下落速度限幅 `20.0 m/s`），理论峰值 $h = v_0^2/(2g) \approx 0.694\text{ m}$（既能跃上沙发/舞台台阶，又使 `1.75 m` 胶囊头顶 `2.444 m < 2.45 m` 门楣净高不撞头），总滞空约 `0.556 s`，与 `3.2 / 5.6 m/s` 移动节奏紧凑匹配；
  - **Rapier3D 原生物理世界重力同步**：`installPhysicalNavigation` 初始化时调用 `PhysicsWorld.setGravity([0, -18.0, 0])`（卸载时恢复 `-9.81`），使物理求解器重力与角色控制器重力完全一致；
  - **起跳与滞空期关闭地面吸附防拽回**：滞空阶段（`jumpTriggered || !wasGrounded || velocityY > 0`）动态将 `CharacterController` 的 `snapToGroundDist` 与 `autoStepMaxHeight` 设为 `0`，消除起跳初段与距地 `25 cm` 下落末段被地面吸附强行瞬移拍地的台阶感；触地稳态立即恢复 `snap = 0.25 m / step = 0.20 m` 并保持 `-0.8 m/s` 贴地探测，确保 `5.6 m/s` 高速下楼梯持续贴合踏步；
  - **低帧率真实时间补步对齐**：新增 `Update` 阶段 `after: [FixedUpdate]` 补步系统消费 `FixedTime.droppedSeconds`，消除 `< 15 FPS` 重负载帧因 `maxStepsPerUpdate = 4` 丢弃子步导致的跳跃慢动作飘浮与移速衰减。
- **门禁、实机与 GitHub 发布验证**：
  - `tsc --noEmit` 0 错误；`vitest run assets` **49 文件 / 150 项单测全部通过**（含新增 60 Hz 与 10 Hz 跨帧率 Rapier3D 跳跃抛物线峰值/落地时间与移速一致性单测）；`forgeax asset verify` 通过（`unknownAssetCount: 0`）。
  - 正式发行包 `dist-r8-060-movement-gravity-v54-20261207`（`376` 项产物 / `732,959,823` B，`forgeax-dist.json` SHA-256 `b9118eda26afd7bd644280772b5ab99aeb8a8d2cd25318b31dd834ff16108b22`）已同步至 `dist/` 并挂载于 `http://localhost:64888/`；离线单文件 `~/Desktop/AFTERIMAGE-20261207-新手指引与Windows优化版.html`（`947,640,723` B，SHA-256 `f71c04f66ffe36c7f506cf9d452fbb97dce1ee78dfdcfc8861beb81236f01cc3`）同步更新。
  - Chrome WebGPU 实机测量（`after_v54_01_hall_ready.png`、`v54_movement_jump_verify.json`）：页面与控制台错误 `0`，碰撞体 `256/256`，实测 `1.0 s` 常规行走位移 **`3.307 m`**、`Shift` 冲刺位移 **`5.475 m`**，实测跳跃峰值 **`0.6934 m`**（约 `269 ms` 达峰，`608 ms` 采样触地归零 `feetY = 0.0001 m`、`landings = 1`），重载后二次行走与跳跃全部通过；已同步推送至 GitHub `main`。美术状态：待独立审查。

## 2026-12-07 包厢高模软体沙发重制、全场零门槛过渡、接缝/穿模根治与移除 G 键 v52→v53（待独立审查）

按用户连续三项指令（「没有G键，把G删掉」「包厢的沙发怎么还是低模啊，需要修改」「门槛的地方需要优化，最好取消门槛；严查现在有没有穿模，接缝的情况」及两张实拍附图），完成全馆几何接缝/门槛/低模软体资产普查、Blender `5.2.3` 高模与多通道 PBR 贴图重制、实机同机位对比与单文件离线交付：

- **移除 `G` 键绑定与第 2 页键位说明（`v52` 已并入 `v53`，`assets/pdr-newlayout.pack.ts`、`assets/pdr-navigation.ui.html`、`assets/__tests__/pdr-welcome-guide.test.ts`）**：
  - 删除 `KeyG` 第三人称观察机位循环按键逻辑与新手引导第 2/2 页 `<kbd>G</kbd>` 标签，单测显式锁定防回归。
- **全场取消凸起门槛，改为零凸起玄武岩平滑羽化过渡（对应用户附图 2）**：
  - 在 `assets/pdr-display-hierarchy.ts` 定位并剥离 `ARCH_SKIRTING` 跨主厅全长的 `44 m` 单张对角长三角面（高 `15 cm`，原直接横穿 1F 东西侧门洞与正门，仅保留西北角柱内 `1 cm` 暗埋封口以维持 `256/256` 碰撞契约）；
  - 在 `assets/pdr-step10-ring-walls.ts` 隐藏白色水磨石凸起门槛 `P2R_PORTAL_W/E_THRESHOLD`、`P2R_AFTERIMAGE_THRESHOLD` 并剥离 4 间 VIP 包厢门底凸起 `EBONY` 门槛；在 `art-source/pdr-step6-architectural-props/highpoly_vip_sofas.py`（`S6_ENTRANCE_THRESHOLD`）为 1F 东西侧门洞、前厅正门、4 间 VIP 包厢感应门与 2 处楼梯间入口建立 Hermite 三次平滑羽化深色玄武岩过渡板 + 两道 `0.3 mm` 齐平镶嵌香槟金细缝（最高处 `<= 0.0322 m` 与走廊木地板完全齐平，垂向台阶 `0.0 mm`）。
- **15 扇植物景窗与回廊四角 `90°` 阴阳角穿模/漏缝根治（对应用户附图 1，`art-source/pdr-step10-ring-walls/build_ring_walls.py` → `PDR-Step10-Ring-Walls.blend` → `assets/PDR-Step10-Ring-Walls.glb`，`19,037,516` B，SHA-256 `ea1ba88f35b8fb42f8ace66f917b61573c77055af1374c77763b9463946489ea`，`8` 图元 / `24,960` 三角面，`max |n·t| = 5.96e-8`）**：
  - 隐藏全部 30 根突入走廊 `34 cm` 并向下切入拉扣皮质长椅的旧 `STONE_LEFT/RIGHT_RETURN`，剥离 `COPPER` 图元 0 裸露棕色景窗侧框/底槛及四角残桩（100% 保留图元 1 玻璃竖梃、压脚、VIP 门牌与门禁读卡器）；为前廊景窗建立严格止于靠背上方（`Y = 0.902..2.988 m`）的闭合深色石材侧腮，并为全部 15 扇景窗增配 45° 斜接烟青铜 + 细香槟金立体画框；
  - 延伸四翼内圈深色微纹石墙与踢脚交汇闭合回廊四个内圈 `90°` 阳角原有的 `53 cm` 开裂缺口，新增 4 根烟青铜双嵌金线阳角壁柱，抬升墙顶至 `Y = 2.988 m` 贴合一体连续吊顶，并裁剪外圈角柱与侧门洞门套处金色框线重叠。
- **全馆包厢与主厅高模软体沙发、贵妃榻及桶形单人椅重制（遵循 `reference-led-3d-art` 与 `SCALE_STANDARD.md`）**：
  - **1F 四间私密 VIP 包厢（`W04 / W01 / E01 / E04`）**：`art-source/pdr-step6-architectural-props/build_step6_props.py` + `highpoly_vip_sofas.py` → `assets/PDR-Step6-Architectural-Props.glb`（`458,784` 三角面 / `113` 图元，`S6_SUITE_INTERIOR_FURNITURE` 达 `328,776` 面，`max |n·t| = 1e-7`），将原倒角方盒坐垫、方砖抱枕、平板贵妃榻与对面 8 把下摆锯齿穿模旧单人椅升级为闭合细分充气弧顶坐垫、真实 3D 滚边皮绳、16 道 S 型腰托 + 180° 翻顶拉槽靠背、捏角羽绒丝绒抱枕及 8 把高模意大利旋转桶形扶手椅（配套 1K Voronoi 荔枝纹全粒面苯胺牛皮与丝绒 BaseColor/Normal/ORM）；
  - **2F 四间上层 VIP 包厢（`VIP_E1 / E2 / W1 / W2`）**：在 `assets/pdr-dynamic-lod.ts` 豁免 `BOOTH_` 远距聚类减面（保持 `81,626` 面卡座满精度），并将 12 把 `S3_VIP_LOUNGE_CHAIR`（`assets/PDR-Step3-Props-Stairs.glb`，总 `66,600` 面）升级为 `9,188` 面荔枝纹酒红牛皮翻顶拉槽桶椅；
  - **1F 主厅舞台侧 U 形卡座（`art-source/stage-b-cyber/build_hightech_booth.py` → `assets/D189-Stage-Side-Booth.glb`）**：升级为 `23,276` 面（`max |n·t| = 1e-7`）连续 U 形 Hermite 弧坡翻顶拉槽靠背与滚边充气炭黑 Nappa 坐垫。
- **门禁、实机与单文件离线验证**：
  - `tsc --noEmit` 0 错误；`vitest run assets` **49 文件 / 149 项单测全部通过**；`forgeax asset verify` 通过（`unknownAssetCount: 0`）。
  - 正式发行包 `dist-r8-060-vip-sofas-seamless-v53-20261207`（`376` 项产物 / `732,959,037` B，`forgeax-dist.json` SHA-256 `4c36f690f3edc4f63b6e9e4cdabf464b2c50d401763e5846f8e0af4270d803ec`）已同步至 `dist/` 并挂载于 `http://localhost:64888/`；Chrome WebGPU 18 张同机位对比实拍（`after_v53_00..17_*.png`、`v53_live_verify.json`、`v53_portal_walk_verify.json`）确认零报错、碰撞体 `256/256`、东侧门洞（`+15.35 → +13.68 m`）与 `W04` 感应门（`-16.85 → -18.95 m`）零门槛平顺直行通过，页面重载与二次行走正常。
  - 桌面离线单文件 `~/Desktop/AFTERIMAGE-20261207-新手指引与Windows优化版.html`（`947,640,443` B，SHA-256 `ea73d5638d8363cee97ea3c09ac49bb56a48779ec652c8ad76d1c3941530b54f`）经断网 `file://` 48 s 冷启动实测通过（加载期 5 次采样全程静音，资源命中 `2058` / 缺失 `0` / 外部请求 `0`，碰撞 `256/256`，实走 4 步，错误 `0`）；GitHub 远端 `https://github.com/Huanguangyuxin/Cyberpunk-PDR.git` 已推送并核对 `origin/main = 576115f51a0ba6307bc7e6ded7e4af92acb30c41`；UGit 本地仓库 `UGit_Upload/forgeax-cedar-forest`（`Cyberpunk-PDR-2026-11-02/`）已仅暂存并提交全部 `263` 项 `v53` 产物（本地 `main = d48e62427c46a29e9133cdb293cde45304706ec6`，保留仓库内其它子项目未暂存改动与历史 `dist-*` 目录不变；因本机未缓存 `git.woa.com` 凭据，远端 `git push origin main` 待用户在终端输入凭据完成推送）。美术状态：待独立审查。

## 2026-12-07 全屏半透明双页酒吧欢迎致辞与按键操作指南 v51（待独立审查）

按用户要求新增进场全屏半透明覆盖的双页左右翻页引导界面，并将界面文案全部统一定位为「酒吧」（零“夜总会”字样）：

- **UI 与交互实现（`assets/pdr-navigation.ui.html`、`assets/pdr-navigation.ui.css`、`assets/pdr-welcome-guide.ts`、`assets/pdr-navigation-hud.ts`）**：
  - **全屏半透明覆盖**：`#pdr-welcome-backdrop` 采用 `100vw × 100vh` 半透明黑曜渐变底与细香槟金内框线，透出背后实时渲染的前厅与舞台霓虹；未使用 `backdrop-filter` 全屏高斯模糊，保持 Windows 端零额外 GPU 后处理开销。
  - **双页左右翻页**：加载海报消退后默认开启第 `1 / 2` 页「欢迎来到『残影 AFTERIMAGE』酒吧」欢迎致辞；支持点击右侧 `›`、右下角「下一页：查看操作按键 →」、底部页码条或按 `ArrowRight / Enter / Space` 向右翻至第 `2 / 2` 页「酒吧漫游与功能按键指南」（双栏展示 `WASD + Shift`、鼠标视角、`Space` 跳跃、`Esc`、`R/P` 复位、`F` 前厅玻璃门交互、`K` 音乐静音、`1–9 / G / Q / E` 机位、`J/H/L` 辅助功能及 `?` 快捷键），第 2 页支持 `←` 翻回第 1 页或按 `Enter` 开始漫游。
  - **无感起步与常驻重开**：保持 `canvas#app` 键盘焦点，任意页直接按 `WASD` 即刻自动收起引导并同步行走；右上角新增常驻「操作指南 · ?」按钮（快捷键 `?` / `Slash`），重开时直达第 2 页按键表；`?view=` 等书签/调试 URL 自动静默不弹窗。
- **门禁、实机与发布验证**：
  - 新增 `assets/__tests__/pdr-welcome-guide.test.ts`；`tsc --noEmit` 0 错误；`vitest run assets` **49 文件 / 149 项单测全部通过**；`forgeax asset verify` 通过（`unknownAssetCount: 0`）。
  - 正式发行包 `dist-r8-060-welcome-guide-v51-20261207`（`375` 项产物 / `720,628,313` B，`forgeax-dist.json` SHA-256 `c4180df49a3302bdc76344c4f3e187f5c5b88781a4d51548753c13c4c0620231`）已同步至 `dist/` 并挂载于 `http://localhost:64888/`（清理中间包 `v49/v50`）。Chrome WebGPU 实拍验证（`live_v51_01..03_*.png`、`v51_welcome_pages_verify.json`）双页切换、快捷键与行走收起全部通过，报错 **0**。
  - 桌面离线单文件 `~/Desktop/AFTERIMAGE-20261207-新手指引与Windows优化版.html`（`931,203,841` B，SHA-256 `c7dcf551143be575bb1a6115df35467bfc97427d56acc0ea03eef813069f20ab`）经断网 `file://` 49 s 冷启动实测通过（`2040` 资源命中 / `0` 缺失 / `0` 外部请求，碰撞 `256/256`，实走 4 步，错误 `0`），全部 `87` 项变更已提交并推送至 `https://github.com/Huanguangyuxin/Cyberpunk-PDR.git`（`a982458..7f8edc4 main -> main`，远端 `origin/main` 已核对为 `7f8edc4e3521c780fdf9fee13afc6b695d603427`）。美术状态：待独立审查。

## 2026-12-07 Windows 端性能优化、核显自适应分档与一键流式启动器 v49（待独立审查）

按用户指令落地 Windows 端性能优化方案，覆盖冷启动防超时、双显卡核显自动识别与平滑降档、零画质损失双向隔墙遮挡与动态网格休眠，以及 Windows 免安装 HTTP 206 流式启动器：

- **零画质损失 CPU / GPU 减负（`assets/pdr-hall-occlusion.ts`、`assets/pdr-botanical-motion.ts`）**：
  - **双向保守隔墙遮挡（`hiddenByArchitecture`）**：在保留原主厅四面承重墙门洞投影守恒（新增 `Z = -44` 舞台实心后墙全遮挡）的基础上，新增一楼东西走廊跨实墙对侧翼遮挡与后横廊跨舞台实墙前向遮挡，并将高模包厢家具/门套（`S6_SUITE_*__WING_*`）、外环 1F/包厢高精植物（`PDR/STEP8_BOTANICAL/*`）及后翼墙顶（`S9/S10_RING_*__WING_REAR`）纳入零 `RenderGraph` 重建的 `scale: [0,0,0]` 剔除池（严格排除带 `Collider`/`RigidBody` 的碰撞实体，加入 `2 cm` 相机位移死区避免静止遍历）。实机测得主厅中央（`[0, 1.64, -22]`）实时遮挡剔除 **`94 / 211`** 个外环高模实体，东廊（`[15.95, 1.64, -19]`）实时遮挡剔除 **`31 / 211`** 个西翼隔墙实体。
  - **植物生物力学微风视距与隔墙休眠**：为 10 组 `30 Hz` CPU 逐顶点微风变形网格记录全部实例坐标，仅当相机 `16.5 m` 内存在未隔墙遮挡的可见植株时才执行 `deformBotanicalMeshInPlace` 与 `assets.writeRange` 顶点上传；实机测得主厅中央漫游时活动变形变体由 `10` 降至 **`2`**（仅保留主厅可见的二楼棕榈冠，节省 **80%** 植物 CPU 变形与 PCIe 缓冲写入），走入东廊后自动唤醒至 **`8`**。
- **Windows WebGPU 核显自动检测分档与 D3D12 冷编译防超时（`assets/pdr-windows-platform.ts`、`assets/pdr-native-resolution.ts`、`scripts/native-display-plugin.mjs`、`package.json`）**：
  - 针对 Chromium 在 Windows 忽略 `powerPreference: 'high-performance'` 易落入核显的问题，新增 `resolveWindowsStartupProfile` 精确区分 NVIDIA / AMD RX / Intel Arc 独显与 Intel UHD/Iris、AMD Radeon APU（如 `780M` / `Vega`）、Qualcomm Adreno 核显及 `isFallbackAdapter` 软件回退。
  - 在宿主启动前探测显卡：Windows 独显维持 `1920×1080` 高画质不变；检测到 Windows 核显/软件适配器时自动切换 `balanced` 像素预算（`1280×720`，省 **55.6%** 像素着色与 SSR 开销，UI 仍保持原生高分屏清晰度）、自动启用 `textureMipSkip: 1`（降约 **75%** 贴图显存与 BC7 转码耗时）与 `fogProfiles.low` / 中档 SSR & GTAO，并在右上角「灯光与画质」面板展示当前显卡型号与 Windows 图形设置切换高性能独显指引（同时支持 `?sampling=high|balanced` 与 `?mipSkip=0|1|2` 显式覆盖）。
  - 将 `package.json` 中 `startupTimeoutMs` 提升至 `240000`（4 分钟）、`frameTimeoutMs` 提升至 `60000`（60 秒），并在 Windows 浏览器加载进度框增加首次 DirectX 12 着色器编译前台保持提示。
- **Windows 免安装本地流式启动器（`play-windows.bat`、`scripts/serve-portable-windows.ps1`、仓库根 `双击启动-Windows高性能流式版.bat`）**：
  - 调用 Windows 10/11 系统自带 PowerShell `.NET HttpListener` 对 `dist/` 提供完整 HTTP `206 Partial Content` 字节范围切片服务并自动拉起 Chrome / Edge，免去近 `1 GB` 单文件 HTML 的 Base64 DOM 内存峰值并完整启用多核并行 BasisU UASTC → BC7 纹理转码。
- **门禁、实机与发布验证**：
  - `tsc --noEmit` 0 错误；`vitest run assets` **48 文件 / 145 项单测全部通过**；`forgeax asset verify` 通过（`unknownAssetCount: 0`）。
  - 正式发行包 `dist-r8-060-windows-opt-v49-20261207`（`375` 项产物 / `720,621,214` B，`forgeax-dist.json` SHA-256 `dd91754db871bc9a0085c5265e55c8c0578345ff534e54d4ab41bf6569f0703a`）已同步至 `dist/` 并挂载于 `http://localhost:64888/`；Chrome WebGPU 实机验证常规独显档与模拟 Windows 核显档（`live_v49_01..03_*.png`、`v49_windows_opt_verify.json`）报错 **0**，碰撞 `256/256`。
  - 桌面离线单文件 `~/Desktop/AFTERIMAGE-20261207-Windows性能优化版.html`（`931,198,524` B，SHA-256 `80854dc30ec6ed429e2d4947e57eb66cfc11adac0bcf8adf7cb7bb8b05c0e5c8`）经断网 `file://` 48 s 冷启动实测通过（`2040` 资源命中 / `0` 缺失 / `0` 外部请求，碰撞 `256/256`，实走 4 步，错误 `0`），全部 `156` 项变更已推送至 `https://github.com/Huanguangyuxin/Cyberpunk-PDR.git`（`bf3b347..a982458 main -> main`，远端 `origin/main` 已核对为 `a982458f41f92158f24a2d52ed7550f148dcef16`）。美术状态：待独立审查。

## 2026-12-07 外围回廊红光反射探针串色与顶面局部亮斑修复 v48（待独立审查）

用户在东侧外围回廊（约 `[15.95, 1.64, -19.0]` 朝北 `-Z`）实拍反馈天花板人字拼顶、中轴光轨、两侧深色石墙及 VIP 门头出现大面积异常深红反光，同时头顶近景存在局部发白过曝亮斑。

- **实机复现与逐探针消融定位**：
  - 在 Chrome WebGPU 同机位复现确认：页面进场后前 `~8–12 s` 反射探针处于增量 PMREM 预过滤阶段（`commitProbeFilterStep`），回退至 `Skylight` 故短时自动截图未显现红光；待 `~16 s` 全部探针过滤收敛后，复现与用户截图完全一致的深红镜面泛光（留证 `brain/9b2e7256…/before_v47_east_corridor_red_bug.png` 及 `scratch/probe_ablate_0..4_*.png`）。
  - 逐探针开关消融证实唯一红光源为主厅 `舞池反射探针`（`PDR/wet-floor-deep-hall-reflection-fallback`，`pos = [0, 3.85, -32]`，`halfExtents = [14.2, 4.45, 12.2]`，其 `-Z` 面收录舞台高强红色 `天工引擎` LED 牌与红色舞台灯）：`@forgeax/engine-render` 的 `selectReflectionProbe` 按 `MeshRenderer` 实体的世界 AABB 中心单点匹配探针，而跨四翼合并导出的 `S9_RING_*`、`S10_RING_*`、`S6_SUITE_PORTAL_ARCHITRAVES` 等环状网格 AABB 中心均落在主厅内部 `[0, ~1.2..2.98, -22.0]`，错过了四翼回廊探针并被绑定到舞池探针。
  - 同时定位头顶局部发白亮斑成因：`PDR_S9_RING_CEIL_GRAZE_W/E/F/R` 原用单条中心点、`height = 44.5 m / 31.2 m` 但 `range = 1.65 m, intensity = 3.6` 的 `RectAreaLight`，着色器按球半径 `range` 截断导致光线集中轰击走廊中段 `Z = -22 / X = 0` 附近 `3.3 m` 顶面。
- **修复实现**：
  - 新增 `assets/pdr-ring-wing-partition.ts`：沿四角 `45°` 斜接线（`(±14.3, +0.3)` 与 `(±14.3, -44.3)`，主厅内圈 `|wx| <= 14.12 && wz ∈ [-44.12, +0.12]` 独立归入 `HALL` 桶）将跨翼回廊视觉网格无损拆分为 `WEST / EAST / FRONT / REAR` 四翼紧凑子网格并挂载独立 `MeshRenderer`（原实体隐藏但完整保留 `Transform + MeshFilter` 供 `256/256` 物理碰撞与包围盒查询）；已接入 `pdr-step9-obsidian-ceiling.ts`、`pdr-step10-ring-walls.ts`、`pdr-step6-architectural-props.ts`、`pdr-step3-highpoly.ts`，并在 `pdr-dynamic-lod.ts` 保护 `S10_|HP3/` 免受远距聚类简化。
  - 在 `assets/pdr-newlayout.pack.ts` 将四翼 `PDR/ring-reflection/{front,rear,east,west}` 包络校准为前后 `[17.85, 1.65, 1.88]`、东西 `[2.12, 1.65, 22.60]`（`priority: 8`），使分翼后全部天花、石墙、金框、浮雕画框与 VIP 包厢门套（`X ≈ ±17.948`）AABB 中心 100% 落入对应走廊探针内。
  - 在 `assets/pdr-step9-obsidian-ceiling.ts` 将 4 条超长单中心洗顶面光重构为 28 段短距 `RectAreaLight`（东西各 8 段、前后各 6 段，单段 `5.1–5.5 m`，`intensity = 0.36`，`range = piece * 0.5 + 0.95`），消除中段过曝亮斑并实现全长均匀洗顶。
- **门禁与实机核验**：
  - 新增 `assets/__tests__/pdr-ring-wing-partition.test.ts` 直读正式 `Step9 / Step10 / Step6` GLB 二进制，校验三角面守恒与分翼 AABB 中心 100% 落入四翼回廊探针。`tsc --noEmit` 0 错误；`vitest run assets` **47 文件 / 140 项单测全部通过**；`forgeax asset verify` 通过（`unknownAssetCount: 0`）。
  - 正式发行包 `dist-r8-060-ring-wall-schemeB-v48-20261207`（`374` 项产物 / `720,613,397` 字节，`forgeax-dist.json` SHA-256 `1237f2ab7703d2a4c9bc851c7ca929386b6cf9f55f75da9c92e020fe65cb56d4`）已同步至 `dist/` 并挂载于 `http://localhost:64888/`（清理中间包 `v47`，保留 `v44` 为回退包，磁盘余量 `133 GiB`）。
  - Chrome WebGPU 实机等待 **22 秒** PMREM 完全收敛后抓取原故障同机位与四翼回廊、主厅共 8 张 1080p 截图（`brain/9b2e7256…/live_v48_00_exact_user_pose_after_22s.png`、`live_v48_01..07_*.png`、`v48_corridor_red_fix_verify.json`）：深红串色与头顶发白亮斑 100% 消除，页面与控制台报错 **0**，碰撞体 `256/256` 就绪，东廊跨越原故障段实走（`[15.95, 0.889, -19.0] → [15.95, 0.899, -19.84]`）与页面重载正常，主厅零回归。
  - **单文件离线 HTML 与 GitHub 发布**：已基于 `v48` 生成桌面离线单文件 `~/Desktop/AFTERIMAGE-20261207-回廊石墙方案B精修版.html`（`931,194,428` B，SHA-256 `81bd29fb1b73bf13f5e253aa10df98fb9117d2a1b7e29684130d04c05b5a11b5`），断网 `file://` 实测 49 s 冷启动进场（加载期 6 次采样全程静音，资源命中 `2037` / 缺失 `0` / 外部请求 `0`，碰撞 `256/256`，实走 3 步，错误 `0`）。全部 `161` 项源码、Blender 高模源、GLB、`dist` 及 `Deliverables/Cyberpunk-PDR.html`（共 `11` 个 LFS 大对象）已提交并推送至 `https://github.com/Huanguangyuxin/Cyberpunk-PDR.git`（`6980919..bf3b347 main -> main`，远端 `origin/main` 已核对为 `bf3b347d0c60e3ca078e441639d0e64afafb390b`）。美术状态：待独立审查。

## 2026-12-06 外围回廊墙面方案 B 落地 v46→v47（待独立审查）

用户在 4 套外围回廊墙面重设计参考图中选定方案 B（深色哑光微纹石材 + 金色装饰艺术框线），要求替换四翼外围回廊（西廊、东廊、前廊、后廊内外墙）原有的浅米灰分缝石灰石上墙、红棕竖楞胡桃木下护墙板与棕色横向腰线，并 100% 保留全部 28 幅鹭鸟荷花游鱼玄武岩高浮雕及侧洗光槽、方案 3 回廊天花、地面拼花与红黑地毯、VIP 包厢门与五金、导视标牌及植物景窗。概念图仅为设计依据，不是引擎截图。

- **Blender 5.2.3 高模与分层 PBR 材质（`art-source/pdr-step10-ring-walls/build_ring_walls.py` → `PDR-Step10-Ring-Walls.blend` SHA-256 `50f6dd65f8c374ef4109f0bea6dc7c71fd3cec948442405dc999c6330d89b507` → `assets/PDR-Step10-Ring-Walls.glb`，`18,870,304` 字节，SHA-256 `31150a8cf4d95b5515cc8d8b9a25e88ab99c9feff37b3de6ef3b2f276806b63e`，`4` 部件网格 / `8` 图元 / `23,480` 三角面，`max |n·t| = 5.96e-8`）**：
  - `S10_RING_STONE_WALL_SLABS`：四翼内外整高深炭灰暖金斜脉哑光石材大板与门窗过梁封板，配套 2K 基础色/法线/ORM 与 `InstalledCoveWash` 二通道顶檐暖洗贴图；
  - `S10_RING_ARTDECO_BRASS_FRAMES`：各实墙开间与东西走廊端景中轴（`X = ±15.92 m`，对称框住 `RING / W` 与 `RING / E`）真实 3D 45° 斜接双层阶梯切角拉丝香槟金框线（外框宽 `28 mm`、内框宽 `14 mm`、突出石面 `10 mm`）；
  - `S10_RING_RELIEF_GALLERY_FRAMES`：环绕全部 28 幅既有玄武岩浮雕的真实 3D 博物馆级斜切香槟金画框与深烟青铜内衬边，零侵入浮雕本体与侧洗光槽；
  - `S10_RING_BASE_SKIRTING_AND_PIERS`：`146 mm` 深烟青铜拉丝踢脚与香槟金顶收边条（严格避让地面洗墙灯槽），以及包覆 28 根浮雕立柱侧翼的双竖槽深烟青铜壁柱与上下金箍。
- **运行时无损集成与 `v46 → v47` 实机纠偏（`assets/pdr-step10-ring-walls.ts`、`assets/pdr-newlayout.pack.ts`、`assets/__tests__/pdr-step10-ring-walls.test.ts`）**：
  - 隐藏 19 个旧浅色石灰石/竖楞木墙批次实体（碰撞体完整保留），将 41 处植物景窗石材内侧框重映射为深色哑光石材、29 处浮雕立柱重映射为深烟青铜，并从 `P2R_VIP_BATCH_[WEFR]_(?:FRONT|REAR)_COPPER` 精确剥离腰线高度棕色横条（运行时剔除 `8,000` 三角面，VIP 门禁读卡器、门牌、花池包边与浮雕洗墙槽零误伤）。
  - `v46` 首版实拍（证据保留于 `brain/9b2e7256…/live_v46_01..09_*.png`）检出两项问题：（a）`bmesh.faces.new` 未先执行 `f.normal_update()` 导致竖墙法线读取为 `(0,0,0)`、石材 UV 纵向一维拉伸；（b）glTF 默认材质槽实体的 `MeshRenderer.materials` 为空数组 `[]`，原 `map` 覆写未生效使景窗边框仍呈浅米色。`v47` 修复法线更新后重投影石材 UV（实测 `|dV/dY| = 0.404`）、按 `Math.max(r.materials.length, slotCount, 1)` 填充材质槽并微调石材暖脉对比度，同机位复拍全部消除。
- **门禁与实机核验**：
  - 正式发行包 `dist-r8-060-ring-wall-schemeB-v47-20261206`（`374` 项产物 / `720,608,307` 字节，`forgeax-dist.json` SHA-256 `e15fee0a7ebceae58bf6ab8753c2da873676f2e2acee66c89857dbc57ebddd65`）已同步至 `dist/` 并挂载于 `http://localhost:64888/`；保留 `v44` 为回退包。
  - `tsc --noEmit` 0 错误；`vitest run assets` **46 文件 / 137 项单测全部通过**（含 28 幅浮雕完整性回归与空 `materials: []` 槽位覆写单测）；`forgeax asset verify` 通过（`unknownAssetCount: 0`）。
  - Chrome WebGPU 10 机位 1080p 实拍（`brain/9b2e7256…/live_v47_01..09_*.png`、`v47_ring_wall_schemeB_verify.json`）：页面与控制台报错 **0**，Step 10 四大部件 `4/4` 挂载，碰撞体 `256/256` 就绪，西廊第一人称实走（`[-15.95, 1.64, -3.50] → [-15.95, 0.897, -4.783]`）与页面重载正常，主厅零回归。桌面独立单文件 HTML 与 GitHub 远端仍保持 `v44` 快照，待用户确认 `v47` 墙面效果后决定是否重包推送。美术状态：待独立审查。

## 2026-12-06 回廊泛红修正、单文件 HTML 与 UGit 提交 v44（推送待用户认证）

用户反馈走廊部分地方泛红。同机位对比 v38（天花改造前）测得泛红已存在，与新天花无关。A/B 关闭环境光后远墙由粉（色相 6°）变橙（19°），确认成因是：回廊暖光和胡桃木、烟熏橡木、石灰石的烘焙反光都偏橙，再叠加全场蓝色环境光，混合成鲑粉色。v42 只改灯带自发光、v43 调射灯颜色和烘焙反光系数，均只移动不到 4°，无效。

v44 在 `assets/pdr-sapphire-hall-grade.ts` 增加仅作用于一楼回廊的白平衡 LUT（增益 R .86 / G 1.0 / B .90，0.6 m 羽化），与主厅调色区不重叠，新增单测。复测：东廊远墙色相 6°→15°，后廊护墙板 19°→29°，主厅全景不变。v45 试过较弱增益（.90/1/.95），护墙板仍偏粉，故发行回到 v44。v42/v43 的灯光与材质微调保留在源码中。

- 发行包 `dist-r8-060-ring-scheme3-ceiling-v44-20261206`，`forgeax-dist.json` SHA-256 `4b45f79e996ad032b4171c30c7299845744ab316a2fb4e40807c80f59a2cf59c`，已同步 `dist/` 并挂在 http://localhost:64888/ 。tsc 通过，assets 45 文件 / 134 项通过；Chrome WebGPU 七机位 0 错误，碰撞 256/256，行走与重载正常。
- 单文件 HTML：`~/Desktop/AFTERIMAGE-20261206-回廊天花方案3版.html`，913,174,496 B，SHA-256 `01c36e972f8e364af1fc92e2d7bae4cbcd5439ff2531d8631295e078e86a3056`。file:// 实测 65 s 进场，资源命中 2033 / 缺失 0，外部请求 0，碰撞 256/256，行走 3 步，错误 0。打包脚本原参考文件已不在桌面，改用 20261204 版作参考并让脚本跳过已应用的补丁。
- UGit：仅暂存 `Cyberpunk-PDR-2026-11-02/` 下本轮相关路径（158 文件，含 dist 与 Deliverables/Cyberpunk-PDR.html），本地提交 `395043ae`。`git push origin main` 停在 git.woa.com 用户名输入，系统钥匙串无该站凭据，未代填，**推送未完成**。本地 main 领先 origin 3 个提交（含此前未推送的 v35 与 0.6.0 升级）。


- GitHub：同一批 158 个文件已提交到 `Huanguangyuxin/Cyberpunk-PDR`（本地克隆 `UGit_Upload/Cyberpunk-PDR-GitHub`），提交 `6980919`。首次推送在大 HTML 的 LFS 校验环节报 "server gave HTTP response to HTTPS client"，重试后 12 个 LFS 对象全部上传，`ccae490..6980919 main -> main`，远端 main 已核对为 `6980919`。

美术状态仍为待独立审查。

## 2026-12-06 外环回廊天花板方案 3 落地 v39→v41（待独立审查）

用户在 4 套回廊天花概念图中选定方案 3：烟黑拉丝人字斜拼顶、立体细香槟金折线镶嵌、中轴烟熏玻璃光轨（两侧极细冰青光边）、多阶 2700K 暖光檐口。墙面、浮雕、VIP 门、植物、地面及 34 盏原三联顶灯保持不变。概念图仅为设计依据，不是引擎截图。

Blender 5.2.3 源 `art-source/pdr-step9-obsidian-ceiling/build_obsidian_ceiling.py` 新增四个回廊网格（人字拼板、内外多阶檐口、中轴玻璃面板、中轴双轨与金色折线），并配套分层底色、法线、ORM 贴图。运行时 `assets/pdr-step9-obsidian-ceiling.ts` 增加 4 条只朝上照天花的 RectAreaLight（不计入 32 原生灯花名册的独立核对仍待做）。

- v39 首版实拍发现三项问题：R39-01 转角金色折线交叉凌乱；R39-02 人字拼纹路看不清、色调偏冷；R39-03 中轴镜面映出反向 "RING / W"。
- v40 加宽加深拼缝、调暖底色、降低金属度；金色折线按 45° 斜接线分翼裁切，每个转角改为一组三线斜接。
- v41 去掉会伸进转角区的菱格和端部斜线，中轴改为缎面烟熏玻璃。同机位复拍：转角只剩一组干净的斜接线，反向字样消失，拼板纹路可见。

当前包 `dist-r8-060-ring-scheme3-ceiling-v41-20261206`（同步至 `dist/`），`forgeax-dist.json` SHA-256 `cf31bf09612af257ceb3ed3bd01524be727755b54bcf046ddceddf6c7853e806`；GLB SHA-256 `0a439ed1bb4ba84b2a24a34fd3f5e4ee819ad2ca45f9ea336a0641c22398c57d`，30,442 三角面，max |n·t| = 9e-8。v38～v40 保留为回退包。`tsc` 通过，assets 测试 45 文件 / 133 项通过。Chrome WebGPU 七机位浏览器错误 0，碰撞 256/256，行走与重载正常。截图与记录：`brain/9b2e7256…/live_v41_01…07_*.png`、`v41_ring_scheme3_ceiling_verify.json`。

进度已写入 Cursor 交接文件 `evidence/cursor/ring-ceiling-scheme3-v39-progress-handoff.md`，由用户在 Cursor 桌面手动新开会话发送；Cursor CLI 仍未认证（about 显示 Not logged in）。技术通过不等于美术通过，状态为待独立审查。

## 2026-12-06 环廊四角天花板零色差一体顶板与 45° 贴墙切角灯槽精修 v38（待独立审查）

按用户上传的环廊转角实拍图及反馈“这个链接处没做好，断点明显，而且天花板色块有差异”，定位并彻底根除两项问题：（1）原环廊四段独立顶板（`F_SOFFIT / W_SATIN_SOFFIT / E_SATIN_SOFFIT / R_SATIN_SOFFIT`）使用单侧非对称烘焙光斑贴图且相邻走廊 UV 旋转 `90°`，在四角 `Z = +0.300 m` 与 `Z = -44.300 m` 形成明显深浅色块断层；（2）内墙阳角 `90°` 尖角悬挑过长（且用户原已打开标签页未刷新仍停留在旧版断头画面）。最新验证包 `dist-r8-060-seamless-ring-ceiling-v38-20261206`（同步至 `dist/`，372 项产物 / `705,784,216` 字节，`forgeax-dist.json` SHA-256 `2dc85a1e8c2039eb5e67f2a21a4e6a42324b1c62a6141aaaca0160d66ee2e5d8`）已挂载于 `http://localhost:64888/`（保留 `v37` 与 `v35` 为回退包）：

- **一体无色差环廊顶板与切角灯槽（`PDR-Step9-Obsidian-Ceiling.glb`，`3,622,116` 字节，SHA-256 `c5935a0e318bb5834283592aaa17d9f85fd1118f0b96ea62c7a6e29a36c4e135`，`6` 网格 / `21` 图元 / `8,584` 三角面，`max |n·t| = 9e-8`）**：
  - 新增 `S9_RING_CONTINUOUS_SOFFIT`（`864` 面，全顶点纯平法线 `(0, -1, 0)`，世界平面各向同性微肌理），在 `finalizeContinuity()` 中隐藏全部 4 块带烘焙色差的旧分块顶板（保留 `P2R_RING_CEILING` 碰撞体），使 `51.2 m × 35.2 m` 四面环廊顶棚成为零接缝、零色块跳变的单张连续哑光顶面；
  - 重构 `S9_RING_CORRIDOR_CONTINUOUS_COVES` 内圈路径为贴合四个石灰岩阳角的 `45°` 建筑切角闭合环（距墙角均匀退距 `100 mm`），去除横向分隔压条与八角顶盘，完整保留走廊原有 34 组三联吸顶灯具与主厅 `34.30 m` 贯通黑曜石镜面天池。
- **实机核验**：`tsc --noEmit` 0 错，单测与 `asset verify` 通过；Chrome WebGPU 四角同机位近景（西南、东南、东北、西北）、前廊纵深与主厅全景共 6 机位 1080p 截图、第一人称实走（`z: -1.10 → -2.146 m`）及页面重载（`6/6` 顶棚高模与 `256/256` 碰撞恢复）确认零色差、零断点、零报错。

## 2026-12-06 全馆三区回廊与连桥天花板全贯通高模升级 v37（历史版本）

按用户“回廊天花板不要断掉，需要连贯起来”及确认选项“全部一并连贯接通（外圈四面回廊 + 大厅二楼连桥上方天池 + 一二楼两侧看台回廊）”，完成实机 12 机位接缝排查、Blender 5.2.3 闭合流形连续高模重建与 ForgeaX 0.6.0 运行时无损收口。最新候选包 `dist-r8-060-continuous-ceiling-v37-20261206`（同步至 `dist/`，372 项产物 / `705,298,899` 字节，`forgeax-dist.json` SHA-256 `fd9ca733508613cce58996e343a885d48b61db099f6fb190854607da9a89ff77`）已挂载于 `http://localhost:64888/`（保留 `v36` 与 `v35` 为最近回退包，既有 32 原生灯编号/4 阴影槽及前厅 4 盏水晶吊灯、6 处回风口、舞台口 10 支格栅灯 100% 原位保留）：

- **三区天花板连贯高模与精确收口（`art-source/pdr-step9-obsidian-ceiling/build_obsidian_ceiling.py` → `PDR-Step9-Obsidian-Ceiling.blend` → `assets/PDR-Step9-Obsidian-Ceiling.glb`，`2,803,796` 字节，SHA-256 `f74d5bba3e1ecb3aba47aa3711ce531854a827ee61253d6c726c586842101f37`，`5` 网格 / `20` 图元 / `8,552` 三角面，`max |n·t| = 9e-8`，镜面法线 `(0, -1, 0)`）**：
  1. **一楼外圈四面环绕回廊闭合贯通（`S9_RING_CORRIDOR_CONTINUOUS_COVES`）**：精确剥离 `P2R_VIP_BATCH_[WEFR]_*` 顶面 8 条断头/越界旧灯槽（`39,600` 面，严格保留全部竖向浮雕洗墙槽与走廊吸顶灯盒），挂载内外双圈 `45°` 斜接闭合灯槽——外圈于正门门头梁（`Near-soffit`）前以四道 `45°` 建筑折角平顺绕梁贯通，内圈跨越前厅双开玻璃门上方直线拉通，四个 `90°` 转角严密斜接闭合，并补齐四角八角古铜暖珀顶灯与顶板接缝收边条。
  2. **大厅主天花板跨越二楼连桥 34.30 m 全贯通（`S9_HALL_COFFER_AND_MIRROR` + `S9_HALL_BRASS_LATTICE`）**：将前厅与舞池双镜池合并为单座 `12.20 m × 34.30 m`（`Z ∈ [-36.65, -2.35] m`）连续深烟黑曜石微镜面天池，增设二楼连桥正上方菱形章纹与全长纵向香槟金压线；同步裁除 `ARCH_ROOF_SLAB` 在 `Z = -19.80 m` 的旧横向分界沟槽并补平两侧烟钛顶板（`66,432 → 66,684` 面），将 `L07` 居中对称平衡为连桥上方柔和暖光（消除原左亮右暗半截白青亮线），外圈 `15.84 m × 39.60 m` 跌级暖光边框自入口至舞台全厅贯通。
  3. **大厅一二楼两侧看台与卡座回廊连续灯轨（`S9_2F_GALLERY_CONTINUOUS_COVE` + `S9_1F_GALLERY_CONTINUOUS_SOFFIT`）**：二楼看台回廊以 `23.59 m` 连续拉丝烟钛挡板与 2700K 洗墙灯带替代原两段断开构件（闭合包厢间 `3.88 m` 与连桥前 `5.39 m` 缺口）；一楼两侧卡座回廊顶面消隐原四段切碎发光带，沿 `Y = 3.40 m` 横梁底面下沿 `1 mm` 贯通铺设内外双路 `23.67 m` 连续暖光灯轨及连桥底板过渡封板，同时在 `pdr-dynamic-lod.ts` 保护细长连续灯轨不被远距聚类简化截断。
- **门禁与实机核验**：扩展 `pdr-step9-obsidian-ceiling.test.ts` 贯通孔洞、横槽剥离与环廊灯槽选择性过滤单测，`tsc --noEmit` 0 错，45 套共 133 项 Vitest 单测与 `forgeax asset verify` 全部通过。`http://localhost:64888/` Chrome WebGPU 8 机位 1080p 前后同机位对比截图、第一人称实走（`z: -1.10 → -2.123 m`）及重载验证确认：`256/256` 碰撞体就绪、重载后 `5/5` 连续顶棚高模完整恢复，三区天花板与灯槽全部无缝连贯，页面与控制台报错 **0**。

## 2026-12-05 大厅天花板深烟黑曜石微镜面反射天池与细香槟金几何镶嵌高模落地 v36（历史版本）

按用户选定“用方案3（深烟黑曜石微镜面反射天池 + 细香槟金菱形放射镶嵌 + 原位保留前厅全部现有吊灯）”，完成 Blender 5.2.3 可编辑高模与分层 PBR 贴图制作、原顶板精确孔洞多边形裁切、全厅反射探针高度扩展及 ForgeaX 0.6.0 实机多机位反射校准。最新候选包 `dist-r8-060-obsidian-ceiling-v36-20261205`（同步至 `dist/`，374 项产物 / `705,243,495` 字节，`forgeax-dist.json` SHA-256 `979d0ffa609fc7b7cdbcc0aa54037f3ffc52e1c4551fb770344d20167c27ca85`）已挂载于 `http://localhost:64888/`（保留 `v35` 为最近回退包，默认 `64875` 及既有 32 原生局部灯/4 阴影槽保持未动）：

- **Blender 5.2.3 高模吊顶与光学纯平黑曜石镜面校准（`art-source/pdr-step9-obsidian-ceiling/build_obsidian_ceiling.py` → `PDR-Step9-Obsidian-Ceiling.blend` → `assets/PDR-Step9-Obsidian-Ceiling.glb`，`2,414,652` 字节，SHA-256 `88794abce2a10102f7066af15fdf8cd501410e0bc92a395abba2fb3c67b82270`，`4` 网格 / `17` 图元 / `5,158` 三角面，`max |n·t| = 9e-8`）**：
  1. **100% 保护既有吊灯与舞台灯阵**：原封不动保留前厅西翼赌桌区 2 盏（`(-9.45, -4.45)`、`(-9.45, -9.15)`）与东翼吧台区 2 盏（`(+9.45, -6.45)`、`(+9.45, -11.15)`）三层黄铜水晶吊灯及旋压圆盆，外加定制浅跌级拉丝烟钛与香槟金压线画框归拢；完整保留舞台前缘 10 支圆角香槟铜琥珀格栅灯（`Z = -37.56..-40.84 m`）与全厅 6 处真实开洞百叶回风口。
  2. **Sutherland-Hodgman 精确孔洞多边形裁切（`assets/pdr-step9-obsidian-ceiling.ts`）**：针对 `ARCH_ROOF_SLAB` 宽幅顶板与消光背板（`Y ∈ [7.52, 7.62] m`），按前厅（`X ∈ [-6.10, +6.10], Z ∈ [-17.45, -2.35]`）与舞池挑空（`X ∈ [-6.10, +6.10], Z ∈ [-36.65, -23.45]`）精确切开内退洞口（`66,432 → 66,486` 三角面，线性插值法线/切线/双 UV，面积守恒），并将 6 枚 `CEIL_L_01..06` 下照灯杯对称移入外围拉丝烟钛平顶区，消除洞口下方浮空灯杯与旧前厅中心孤立光斑。
  3. **实机 SSR 反射光学精修**：首轮实机采样发现镜面微起伏法线贴图与 `0.30` 高反射率在远距斜视下产生轻微二楼栏板波纹畸变与薄构件像素台阶；第二轮校准为光学纯平法线 `(0, -1, 0)`、深烟黑曜石线性反射色调 `(0.108, 0.100, 0.106)` 与 `roughness = 0.092`（配 `36–42 mm` 实尺 3D 七面微倒角香槟金菱形/八角放射压线及舞池内圈 `14 mm` 冰青光学细线），同时将前厅与深厅两座 `128px` 盒投影 `ReflectionProbe` 垂直包络扩展至 `Y = 8.30 m` 覆盖 `7.78 m` 镜面顶，并辅以 2 盏低强度 `RectAreaLight` 暖金洗光勾勒铜条倒角高光。
- **门禁与实机核验**：新增 `pdr-step9-obsidian-ceiling.test.ts` 孔洞面积守恒与舞台灯零误裁单测，`tsc --noEmit` 0 错，45 套共 132 项 Vitest 单测全部通过。`http://localhost:64888/` 实机 5 机位 1080p 截图（前厅西翼、前厅吧台翼、舞池至舞台、入口中轴、二楼连桥）、第一人称行走（`z: -1.10 → -2.146 m`）及重载验证确认：`256/256` 碰撞体就绪、重载后 `4/4` 顶棚高模完整挂载，黑曜石微镜面自然无畸变地实时映出太阳纹浮雕、吧台酒架、二楼青色蜂窝连桥/看台及「天工引擎」主字牌，页面与控制台报错 **0**（桌面独立单文件 HTML 仍为 `v35` 快照未重包，远端 Git 未重推）。

## 2026-12-04 加载界面静音门控、桌面单文件离线 HTML 交付与 GitHub / 内部 Git 同步 v35（历史版本）

按用户“这版上传至github和git，并且打包一版放桌面”与“正在加载界面的时候不要放音乐”指令，完成加载界面全程静音门控修复、桌面独立单文件 HTML 导出与断网冷启动验收，以及 GitHub 远端推送和内部 Git（UGit）干净提交：

- **加载界面全程静音门控（`assets/pdr-club-audio.ts` + `assets/pdr-navigation-hud.ts` + `assets/pdr-newlayout.pack.ts`）**：定位此前场景插件 `apply()` 在首帧反射探针与着色器预热（`80% · Waiting for the first frame`）前即以 `playing: true` 启动循环音源，导致海报加载界面提前播放约 30 秒音乐。现默认锁死 `master` 总线静音（`setBusMute('master', true)`）并将全部 9 路循环音源置为 `playing: false, volume: 0`，由前端 `MutationObserver` 实时监测 `#forgeax-loading[aria-hidden="true"]` 且 `collisionReady === true` 后再从 `0` 平滑渐入音乐与空间声景，同时在加载期静默同步门/赌场/胶囊体状态基准以杜绝进场瞬间音效突跳。`tsc --noEmit` 0 错，44 套共 130 项 Vitest 单测全绿；正式发行包 `dist-r8-060-silent-loading-v35-20261204`（同步发布至 `dist/`，370 项产物 / `703,776,750` 字节，`forgeax-dist.json` SHA-256 `2e733e280c674ee3901d55640a3ae8727add9eb5fda626563d54ae721e10ac4d`）已挂载于 `http://localhost:64888/`（保留 `v34` 为最近回退包，默认 `64875` 保持未动）。
- **桌面单文件离线 HTML 打包与断网 Chrome 实测（`~/Desktop/AFTERIMAGE-20261204-全高模声景精修版.html`）**：保留桌面既有历史 HTML 未改动，新导出独立单文件 `~/Desktop/AFTERIMAGE-20261204-全高模声景精修版.html`（**`908,768,459` 字节**，SHA-256 **`eded4352cfced5d7550c61f5a04ceecca162a719d706b8fdd78cd247f555b810`**，配套同名 `.sha256`），内嵌经核验的全部 370 项产物，支持 `.bin` 资源束 `206 Partial Content` 字节范围读取、原生 SIMD `Uint8Array.fromBase64` 解码后即时释放 DOM 节点，以及 ForgeaX `0.6.0` Worker 同线程纹理转码（`inline` 执行器）。在真实桌面 Chrome WebGPU（`context.setOffline(true)`，`file://` 协议）断网冷启动实测约 `61 s` 进场：加载界面显示期间全部 8 次采样均为 `loadingMuted = true, stageGain = 0`（`loadingAllSilent = true`），加载界面消失后自动切换 `sceneEntered = true`（`stageSpatialGain = 0.769, stageStereoGain = 0.293, audioContextState = "running"`），`256/256` 碰撞体就绪，常速实走 `2.6 s` 触发自然步频 `walkStepsDelta = 3`，内嵌资源命中 `2,026` 次，缺失资源、外部网络请求与页面报错均为 **`0`**。
- **GitHub 与内部 Git（UGit）同步状态**：
  1. **GitHub（`https://github.com/Huanguangyuxin/Cyberpunk-PDR.git`）**：已同步全部作者源码、高模资产、370 项 `dist/` 构建产物、离线 HTML（`Deliverables/Cyberpunk-PDR.html` 同字节 SHA-256 `eded4352...`）及 `Deliverables/R8-AFTERIMAGE/2026-12-04/` 实拍回执，推送至 `origin/main` 并经 `git ls-remote` 回读确认为 **`ccae490b5df2ee1c8f79e5c4710b2752604065cf`**（386 个 LFS 对象 100% 上传完成）。
  2. **内部 Git / UGit（`https://git.woa.com/arkliang/forgeax-cedar-forest.git`）**：已在本地 `main` 分支快进合并 `5972ac8e` 后，仅针对 `Cyberpunk-PDR-2026-11-02/` 目录完成干净提交 **`6941b928a7b49a34e72fa86f3045c8f4320ee221`**（保留仓库内 `引擎相关`、`游戏文件` 等其它项目改动与历史 `dist-*` 目录完全未动，无任何 >40 MB 非 LFS 文件）。非交互执行 `GIT_TERMINAL_PROMPT=0 git push origin main` 返回 `fatal: could not read Username for 'https://git.woa.com': terminal prompts disabled`（当前环境未缓存 `git.woa.com` 账号口令，按规范不扫描其它应用凭据、不冒称内部 Git 远端已推送完成，待用户在交互终端执行一键 `git push origin main` 完成远端上传）。

## 2026-12-04 真实人体常速漫步与快走脚步触发节律校准 v34（历史版本）

按用户“走路声响太快了，没人这么快走路”反馈，完成第一人称移动速度（常速 `1.40 m/s`、`Shift` 快走 `2.80 m/s`）与脚步触发步幅/冷却时间的生物力学节律校准。最新候选包 `dist-r8-060-natural-walk-cadence-v34-20261204`（370 文件 / 703.78 MB）已挂载于 `http://localhost:64888/`（保留 `v33` 为最近回退包，默认 `64875` 及全馆几何/灯光/碰撞/音频母带保持未动，清理更早的 `v32` 构建目录释放空间，未推送远端）：

- **根因定位与真实时间步频校准（`assets/pdr-club-audio.ts`）**：此前单步触发步幅仅设为 `0.54 m`（`Shift` 为 `0.74 m`）、最小冷却仅 `0.24 s / 0.19 s`，导致在 `1.40 m/s` 常速下步频高达 `2.60 步/秒`（`0.385 s/步 ≈ 156 BPM` 小跑节奏），按住 `Shift`（`2.80 m/s`）更飙升至 `3.78 步/秒`（`0.264 s/步 ≈ 227 BPM` 碎步连发）。现校准为真实成年人室内从容漫步节律：
  1. **常速漫步（`WASD`，`1.40 m/s`）**：步幅调为 `WALK_STRIDE_METRES = 0.88 m`、真实时间最小步距 `WALK_MIN_INTERVAL_SEC = 0.58 s`，稳定步频降至 **`~0.63 s/步`（约 `95 步/分钟`）**；静止超过 `0.25 s` 后预置 `IDLE_PRELOAD_METRES = 0.50 m`，保证起步首步约 `0.27 s` 自然落下而不拖沓，后续各步保持从容匀速。
  2. **`Shift` 快走（`2.80 m/s`）**：步幅调为 `SPRINT_STRIDE_METRES = 1.32 m`、最小步距 `SPRINT_MIN_INTERVAL_SEC = 0.45 s`，稳定步频降至 **`~0.47 s/步`（约 `127 步/分钟`）**；同时将冷却计时改为基于 `input.elapsed` 真实时钟差并限制累计步幅上限 `stride * 1.15`，杜绝低帧率或高速自由相机下出现积压连发。
- **门禁与实机核验**：新增 `pdr-step7-club-audio.test.ts` 步频周期单测断言，`tsc --noEmit` 0 错，44 套共 129 项 Vitest 单测全部通过。`http://localhost:64888/` 实机连续行走验证确认：`256/256` 碰撞体就绪，`AudioContext = "running"`，常速连续实走 `3.0 s` 触发 **`4` 步**（原为 `7–8` 步），`Shift` 快走连续 `2.0 s` 触发 **`4` 步**（原为 `8` 步），页面重载后实走 `2.5 s` 触发 **`3` 步**，页面与控制台报错 **0**。

## 2026-12-04 东西双侧上二楼楼梯扶手、水晶壁灯、顶冠与壁柱零穿模修复 v33（历史版本）

按用户“这个上2楼的穿模的扶手怎么还没有修复啊”指正，完成东西两侧封闭二楼楼梯（`STEP3_STAIRWELL_ARCH`）的全机位实拍排查与 Blender 5.2.3 毫米级防穿模重构。最新候选包 `dist-r8-060-stair-handrail-fix-v33-20261204`（370 文件 / 703.77 MB）已挂载于 `http://localhost:64888/`（保留 `v32` 为最近回退包，默认 `64875` 及全馆碰撞/音频/绿植保持未动，清理更早的 `v31` 构建目录与临时排查截图释放空间，未推送远端）：

- **四类穿模根因定位与 Blender 5.2.3 几何重构（`art-source/pdr-step3-highpoly/build_step3_highpoly.py` → `assets/PDR-Step3-Props-Stairs.glb`，`STEP3_STAIRWELL_ARCH` `43,020` 三角面，`max |n·t| = 9.96e-8`，保留全部 6 组原 GUID）**：
  1. **消除内侧扶手横穿二楼敞开门洞与门套穿模**：原内墙扶手（`in_pts`）由 `Z = -16.52 m` 一直延伸至 `-21.86 m`，直接横穿二楼连廊敞开门洞（`UPPER_D: Z ∈ [-22.40, -20.00], Y ∈ [4.05, 6.40]`）刺入右侧门框并悬空挡在通道正中。重构后内侧扶手自一楼门套北侧实体墙（`Z = -12.64 m, Y = 0.92 m`）起完整伴随全部 24 级踏步上升，在顶步 `Z = -19.78 m` 平顺圆弧收平后于 **`Z = -19.910 m`** 以 `90°` 弯头收口锚入二楼门洞前的实体内墙（距 `-20.000 m` 门洞边缘留 `52 mm` 实墙余量，门洞内顶点 **`0` 个**）；同步将内墙顶部压顶线（`cornice`）精确截止于 `Z = -19.99 m`，消除二楼门洞上方悬空横梁。
  2. **消除外侧扶手贯穿中段与二楼平台水晶壁灯**：原中段壁灯（`Z = -16.25, Y ∈ [2.87, 4.03]`）与二楼平台壁灯（`Z = -20.85, Y ∈ [4.89, 6.05]`）底端均与外侧扶手（`Y = 2.92 m` 及 `4.97 m`）直接发生三维穿插。统一校准三盏 32 棱暖晶壁灯（高 `0.96 m`，分布于 `Z = -11.58 / -16.30 / -20.90 m`，中心标高 `Y = 1.98 / 3.98 / 5.63 m`），水晶灯体距下方扶手最小净空达 **`286 mm`**（背板净空 `155–555 mm`），距顶冠净空 `≥ 150 mm`。
  3. **消除壁柱跨踏步悬空与支架刺穿灯槽**：将斜段竖向壁柱精确居中落于第 8 级（`Z = -14.995 m, Y = 1.350 m`）与第 17 级（`Z = -17.605 m, Y = 2.869 m`）`290 mm` 水磨石踏步平面中央，零跨踢面；全部扶手支架置于壁柱间净墙面，改用绕过底部灯槽内侧的 L 形侧托抱箍（`add_side_cradle_bracket`）与 6 段圆弧弯头过渡，彻底消除支架竖杆刺穿底部暖光灯带。
- **门禁与实机核验**：新增 `pdr-step3-highpoly.test.ts` 二进制网格零穿模单测断言（校验 `in2fDoor = 0`、`in1fDoor = 0`、`pastOuterWall = 0`、`minCrystalClearanceAboveRail > 0.25 m`），`tsc --noEmit` 0 错，44 套共 128 项 Vitest 单测与 `forgeax asset verify`（`70` 源 / `2,309` 资产，`0` 未知资产）全部通过。`http://localhost:64888/` 实机东西双梯 6 机位 1080p 截图、第一人称实走登梯（`z: -12.2 → -22.105, y_body = 4.94 m`）并穿过二楼通道步上连桥（`x: -19.2 → -10.8 m`）及重载验证全部通过，`256/256` 碰撞体就绪、`reloadAudioContextState = "running"`，页面与控制台报错 **0**。

## 2026-12-04 室内黑砖与抛光舞池脚步拟音重制 v32（历史版本）

按用户“在黑砖上的走路声音还是不太对”指正，完成现有石砖脚步母带解码耳听排障与专业拟音棚 CC0 1.0 室内平滑地砖音源替换。最新候选包 `dist-r8-060-black-tile-foley-v32-20261204`（369 文件 / 703.80 MB）已挂载于 `http://localhost:64888/`（保留 `v31` 为最近回退包，默认 `64875` 及全馆几何/灯光/碰撞/绿植保持未动，清理更早的 `v30` 构建目录及全部临时候选音频释放空间，未推送远端）：

- **根因定位与户外砂砾摩擦异响清除（`art-source/pdr-step7-club-audio/build_club_audio.py` + `CC0_PROVENANCE.json`）**：解码试听定位旧 `footstep_stone_01..04.flac`（及同源派生的 `footstep_glass_01..04.flac`、`footstep_leather_01..02.flac`、`jump_takeoff_01.flac`）使用的 `#655367` 实为户外含砂砾水泥路面录音（`2.4–2.8 kHz` 存在明显“嚓—嚓”砂纸摩擦声，且峰值归一化导致第 2、3 步 RMS 响度高达第 1 步的 `2.0×` / `+6 dB`）。彻底退役 `#655367`，改用拟音棚高信噪比 CC0 1.0 室内平滑地砖音源：
  - **室内黑砖行走（`footstep_stone_01..04.flac`）**：采用 SpliceSound CC0 `#170500`（`Footsteps, Tile, Male Tennis Shoes, Medium Pace`，`SNR > 1,490`）`t = 0.155 / 1.088 / 3.093 / 8.242 s` 四处完整脚跟至前掌自然过渡单步，经 `95–2,800 Hz` 带通（保留 `100–220 Hz` 致密玄武岩厚砖底重，消除户外砂砾高频与塑料脆拍感）、`10 ms` 余弦柔化起音与精确 RMS 均衡（`0.0277–0.0285`，4 步间响度差仅 **`0.25 dB`**）。
  - **抛光下沉舞池与玻璃台面行走（`footstep_glass_01..04.flac`）**：采用 SpliceSound CC0 `#170501` 室内平滑瓷砖清脆单步（`135–3,300 Hz`，步间差 `1.06 dB`），消除原先由 `#655367` 变速派生的砂砾声；同步以 CC0 `#170504`（`Footsteps, Tile, Male Sneakers, Jumping`）重制室内黑砖双脚落地音 `land_stone_01.flac` 并净化 `footstep_leather` 与 `jump_takeoff` 鞋底叠层（全部保留原 `.meta.json` GUID）。
- **门禁与实机核验**：`tsc --noEmit` 0 错，44 套共 127 项 Vitest 单测与 `forgeax asset verify`（`70` 源 / `2,309` 资产，`0` 未知资产，Host 音频缓存 `41` 源 / 编码 `5.73 MiB` / 峰值解码 `40.60 MiB`）全部通过。`http://localhost:64888/` 实机第一人称实走与跳跃验证确认：`256/256` 碰撞体就绪，主厅黑砖实走触发 `stoneStepsDelta = 5`、原地起跳双脚落地触发 `jumpDelta = 1, stoneLandingDelta = 1`、下沉抛光舞池实走触发 `dancefloorGlassStepsDelta = 5`，重载后 `reloadCollision.ready = true`、`reloadAudioContextState = "running"`、`reloadLastAudioError = null`、`reloadStoneStepsDelta = 4`，页面与控制台报错 **0**。

## 2026-12-04 全馆高模绿植重建、零穿模净空校准、根部锁定逐叶微风与走廊“嘀嘀嘀”异响消除 v31（历史版本）

按用户“这个摆动完全是程序上摆动，然后植物还穿模，能不能上心一点”“植物模型也要改”“还有走廊的嘀嘀嘀声音是什么？环境音吗？好吵”三项指正，完成走廊环境音听感排障与重制、Blender 5.2.3 五类高模绿植母本与分层叶脉贴图制作、全馆 31 处花槽/石盆/窗台毫米级防穿模布点，以及根部锁定的逐枝异相悬臂弯曲微风形变接入。最新候选包 `dist-r8-060-botanicals-and-ambience-v31-20261204`（369 文件 / 703.82 MB）已挂载于 `http://localhost:64888/`（保留 `v30` 为最近回退包，默认 `64875` 及主厅/吧台/赌场/舞台保持未动，清理更早的 `v29` 构建目录释放空间，未推送远端）：

- **走廊“嘀嘀嘀”环境异响根除（`art-source/pdr-step7-club-audio/build_club_audio.py` + `assets/pdr-club-audio.ts`）**：试听定位旧 `club_cyber_ambience_loop.flac` 混入了 `38%` 的 `hologram_game_420352-hq.mp3`（含 `1–4 kHz` 科幻游戏周期性“嘀-嘀-嘀”脉冲音，在主厅音乐被隔墙低通衰减的外环走廊中尤为刺耳）。彻底移除 `#420352`，改用纯低频（`38–235 Hz`）稳态建筑新风气流叠合 `<160 Hz` 柔和空间低频底色（`-13.5 dBFS`），并将外环走廊 `ambienceGain` 由 `0.34` 下调至 `0.08`（包厢 `0.05`、门廊 `0.08`），经转码耳听复核“嘀嘀嘀”声 100% 消失。
- **Blender 5.2.3 五类参考级高模绿植重建与全馆零穿模净空布点（`PDR-Step8-Botanicals.glb`，`5` 母本 / `33,868` 三角面 / `10` 图元，`max |n·t| = 1e-7`）**：退役全部 `51` 个旧版折纸叶片、悬浮树皮块、枯枝气根（`WEATHERED CAMBIUM AND AERIAL ROOT` / `ORCHID BARK CHIPS` 等）与占位棕榈实体，构建 `1024×1024` 四象限叶脉法线/蜡质粗糙度/叶绿素分层贴图与火山腐殖土鹅卵石基座，按实测安全净空布置 `46` 组高模植株（`8` 盆走廊独立三秆肯氏棕 `S8_PALM_FLOOR_SLIM`、`7` 处落地高窗鹤望兰+开背龟背竹 `S8_TERRARIUM_TALL_SPECIMEN`、`8` 处抬高长椅花房共 `13` 组非对称袖珍椰子+龟背竹+竹芋 `S8_TERRARIUM_BENCH_SPECIMEN`、`4` 间包厢窗台共 `14` 组莲座金边虎皮兰+蔓绿绒 `S8_SUITE_SILL_SANSEVIERIA`、`4` 处二楼 VIP 花盆冠丛 `S8_2F_VIP_PALM_CROWN`）；同时将后廊 `R_FLOOR_PALM_1_PLANTER` 石盆平移 `-0.22 m` 脱开 `R_GALLERY_4_PIER` 壁柱，并补齐 `E04` 门牌全部 `7` 组背板/边框/发光字/键盘（`13,319` 顶点）统一平移 `+0.082 m` 完整居中。
- **根部 100% 锁定、非周期呼吸阵风与逐枝异相悬臂微颤（`assets/pdr-botanical-motion.ts`）**：废弃 `v30` 的 `Transform.quat` 整块刚体摇摆，利用烘焙在 `TEXCOORD_1`（`uv1`）中的真实茎干弧长 `s ∈ [0,1]`、独立枝叶号 `frondId` 与叶缘颤动权重，通过 `assets.writeRange` 在 `10` 个异相运行时网格变体上驱动 `30 Hz` 原地生物力学形变：土壤鹅卵石与植物根颈（`s = 0`）位移恒为 `0.000 mm`；三频无公度慢速气流包络避免机械等幅往复；同一植株各枝叶按黄金角异相呈现 `s^1.85` 悬臂弯曲、`-1.55 * s` 行波相位滞后与羽叶边缘柔和微颤，实时正交化法线切线且零 `RenderGraph` 重建。
- **门禁与实机核验**：`tsc --noEmit` 0 错，44 套共 127 项 Vitest 单测（含全 `42` 组一楼与包厢植株峰值风摆世界包围盒零穿模断言）与 `forgeax asset verify`（`70` 源 / `2,309` 资产，`0` 未知资产）全部通过。`http://localhost:64888/` 实机 6 机位 1080p 截图、双帧像素差分（花房枝叶变化 `18,176 px`、静态浮雕墙 `0 px`）及重载验证确认：`256/256` 碰撞体就绪、`E04` 三字完整居中、全馆玻璃花房/浮雕石墙/包厢铜拱/沙发/全息猫展柜/二楼转角墙 **0 穿模**，重载后 `AudioContext = "running"`、`lastError = null`，页面与控制台报错 **0**。[v31 高模绿植重建、零穿模逐叶微风与走廊静谧化报告](../../../../.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/v31_botanicals_and_quiet_corridor_walkthrough.md)

## 2026-12-04 地毯脚步异响根治、高模感应门与四私密包厢家具重建、`E04` 穿模修复及全馆绿植微风动态 v30（历史版本）

按用户“走地毯上还是有异常声音，话说感应门和包厢中的这些低模需要重建一下”“E04和旁边的植物穿模了”“然后植物应该有个小动态效果”四项指令，完成专业拟音棚 CC0 地毯脚步重制、Blender 5.2.3 高模感应门与四间私密包厢（`W04 / W01 / E01 / E04`）全套家具陈设重建、`E04` 门牌与全馆玻璃花房防穿模修正，以及全馆绿植微风轻摆动态接入。最新候选包 `dist-r8-060-suite-doors-plants-v30-20261204`（367 文件 / 699.78 MB）已挂载于 `http://localhost:64888/`（默认 `64875`、`v29` 最近回退包及全馆既有主厅/吧台/赌场/舞台保持未动，清理更早的 `v28` 构建目录与临时试听/诊断文件释放空间，未推送远端）：

- **地毯行走与落地异响根除（`art-source/pdr-step7-club-audio/build_club_audio.py`）**：试听排障定位原 `#371018` 在 `300–550 Hz` 存在木底板空腔共振（“咚/噗”音）。改用专业拟音棚高信噪比 CC0 1.0 音源 Freesound `#463644`（`SNR = 432.7`，跳过前 `4.0 s` 打板人声），精选 `t = 8.087 / 11.284 / 20.538 / 21.167 s` 四处高波峰因数垂直落步瞬态（剔除拖擦声），经 `165–6,200 Hz` 带通、`18 ms` 余弦柔化起音与 RMS 均衡（`0.023–0.031`，步间差 `< 1.2 dB`）更新 `assets/audio/footstep_carpet_01..04.flac` 及 `land_carpet_01.flac`（保留原 GUID），同时修正 `OUTER_VIP_SUITES` 四门洞精确 Z 坐标与 `W04` 茶几 `stone` 映射。
- **高模感应移门、顶置传感器门套与四私密包厢全套家具陈设重建（`PDR-Step6-Architectural-Props.glb`，`23` 对象 / `214,780` 三角面 / `113` 图元，`max |n·t| = 1e-7`）**：更新 `art-source/pdr-step6-architectural-props/build_step6_props.py` 与 `assets/pdr-step6-architectural-props.ts`、`pdr-suite-doors.ts`：① 升级 `S6_SUITE_DOOR_LEAF`（单扇 `9,604` 面 × 8 扇，含双面 29 根真实 3D 圆柱长虹玻璃肋条、阶梯香槟铜日光放射八角菱形花格、23 肋胡桃木护墙嵌板与青/琥珀双色光学拉手，并在 `applyPose` 锁定 `LEAF_1` `180°` 对称旋转）；② 新增 `S6_SUITE_PORTAL_ARCHITRAVES`（`21,120` 面，替换原 8 三角棕色盒式门框，增设走廊与包厢双侧共 8 组顶置毫米波/双红外感应器头与百叶竖向暖光槽）；③ 新增 `S6_SUITE_INTERIOR_FURNITURE`（`84,664` 面并挂载原生 Rapier3D 静态碰撞，替换全部 4 间包厢内的低模灰方块沙发、茶几橙壶、书桌、灰色音箱盒与吊灯顶针，重建为拉扣深棕公牛皮直排/L 型转角沙发配天鹅绒抱枕、双层斜切黑曜石香槟铜茶几配 16 切面水晶威士忌醒酒器/冰球酒杯/紫铜冰桶/青瓷茶具、胡桃木圆鼓黑曜石瀑布边行政桌配银行家铜台灯与全息终端板、8 只旋压铜盆二分频书架监听音箱及 4 盏水晶棱柱吊灯，同时按旋转世界坐标精准剥离合批旧件，保留原有丝绒单椅、地毯缝线与 `W04/E01` 顶灯）。
- **`E04` 门牌/周边绿植防穿模与全馆绿植微风轻摆动态（`assets/pdr-botanical-motion.ts`）**：① 按真实世界坐标与逆四元数将 `E04` 走廊门牌总成（含背板、带旋转四元数的 3D 发光字与密码盘）整体向 `+Z` 平移 `+0.082 m`（居中落于石柱 `Z ∈ [-42.904, -42.682]`，距左侧 `PLANTER_5` 石材翼 `-42.919` 留 `15 mm`、距右侧新门套 `-42.666` 留 `18 mm` 净空）；② 将东西回廊玻璃花房绿植/树皮平滑收束至 `|X| ≥ 17.668`（玻璃 `17.616` 后方 `>5 cm`）、南北花房收束至玻璃后方 `>4.5 cm`、8 盆独立棕榈避让浮雕石墙 `≥ 10 cm`、`W01/E04` 窗台蕨类收束至 `|X| ≥ 25.712`（全息猫展柜玻璃 `25.662` 后方 `5 cm`）；③ 将回廊独立棕榈、玻璃花房、包厢窗台绿植与二楼 6 处盆栽拆分为根部枢轴锁相的 `PDR/BOTANICAL_SWAY_*` 实体，驱动双谐波空间异相微风轻摆（开放区 `±1.85°`、玻璃柜内 `±1.05°`，零 `RenderGraph` 重建）。
- **门禁与实机核验**：`tsc --noEmit` 0 错，43 套共 125 项 Vitest 单测与 `forgeax asset verify`（`69` 源 / `2,294` 资产，`0` 未知资产）全部通过。`http://localhost:64888/` 实机巡检确认：`256/256` 碰撞体全部就绪，回廊与包厢地毯行走/跳跃落地清晰自然（`carpetStepDelta = 3, carpetLandings = 1`），`E04` 感应门走近顺滑触发（`suite-E04-open`），同机位静止相隔 `1.25 s` 测得绿植微风摆动像素 **`52,438` 个**（`p99 = 0.0824, max = 0.8431`），5 张 1080p 实拍确认 `"E04"` 门牌完整居中、花房/猫柜零穿模、高模感应门与包厢家具细节齐备，重载后 `reloadCollisionReady = true`、`reloadAudioContextState = "running"`、`reloadLastError = null`，页面与控制台报错 **0**。[v30 高模感应门与包厢重建、绿植动态及地毯拟音报告](../../../../.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/v30_suite_highpoly_plants_and_carpet_walkthrough.md)

## 2026-12-04 移门音量清晰度提升、无爆破音/无砸击轻柔脚步与全馆跳跃高台六材质落地声 v29（历史版本）

按用户“门的声音现在太小了，然后走路声音还是大了，而且走在毯子上还是有爆破音；然后走在玄武岩上的声音还是有开头的类似砸一下的声音，有点问题，然后就是跳跃下来的声音没有，还有跳跃上吧台等物体也要有对应声音”反馈，完成音频波形频谱排障、全馆 41 组 CC0 `.flac` 母带重制及全场景高台物体跳跃落地接入。最新候选包 `dist-r8-060-multizone-audio-v29-20261204`（367 文件 / 698.15 MB）已挂载于 `http://localhost:64888/`（默认 `64875`、`v28` 最近回退包及全馆高模与碰撞保持未动，清理更早的 `v27` 构建目录释放空间，未推送远端）：

- **感应移门与玻璃门清晰度提升**：修正原双声道归一化后混单声道造成的反相抵消（峰值由 `0.294` 提至 `0.871`，幅度提升 **3.0×**，频宽扩至 `95–5,200 Hz`），并将 `doorPool` 调整为 `spatialBlend = 0.42`、近场增益 `1.35 * smoothFalloff(dist, 4.5, 14.0)`，走近包厢移门或开关正门时滑轨滚动清晰顺滑。
- **消除地毯爆破音、消除玄武岩首帧砸击声并整体柔化行走响度**：频谱实测定位原 `#761118` 贴地录音 `96.9%` 能量为 `<180 Hz` 气流噗声（头身比 `10.84×`）、原 `#118985` 硬皮跟前 `15 ms` 头身比达 `4.11×`。在 `art-source/pdr-step7-club-audio/build_club_audio.py` 将地毯换为 CC0 `#371018` 干爽织物脚步并施加 `>300 Hz` 陡峭高通（`E < 180 Hz = 0.0%`，零爆破音）与 `24 ms` 升余弦柔化起音；将玄武岩/石材换为 CC0 `#655367` 软胶底鞋石砖自然实走素材配 `18 ms` 缓冲起音（头身比降至 `0.16–0.23`，消除首帧硬砸感）；全六类材质行走母带统一收敛至 `-8.8 ～ -10.0 dBFS` 并将 `surfaceWalkVol` 降至 `0.25–0.28`。
- **起跳音效、六材质双脚落地声与全馆可跳跃吧台/家具材质对齐**：新增第 6 类软包皮革材质 `leather`（`footstep_leather_01..02.flac`，CC0 `#593145 + #655367`）、起跳蹬地音 `jump_takeoff_01.flac` 及 6 组材质专属双脚落地音 `land_stone/carpet/wood/metal/glass/leather_01.flac`（CC0 `#880998` 等，登记 `forge.json`）。在 `assets/pdr-physical-navigation.ts` 同步 `FixedUpdate` 单调 `jumps / landings / lastLandingSpeed` 计数器（同时覆盖平地起跳落地、跃上高台及从高台边缘走落地面），并在 `assets/pdr-club-audio.ts` 按实测世界包围盒映射全馆高台物体：跳上吧台皮凳/1F&2F 卡座/赌椅/包厢沙发播 `leather`，跳上东吧台锡钢台面（`y = 1.11 m`）/不锈钢备餐岛/DJ 台播 `metal`，跳上赌桌光学玻璃面/二楼玻璃护栏播 `glass`，跳上黑曜石茶几/卡座桌播 `stone`，跳上北舞台/巡演音箱/包厢影音长柜播 `wood`，跳落或走落地面按地面材质与下落冲击速度动态播放对应落地声。
- **门禁与实机核验**：`tsc --noEmit` 0 错，43 套共 124 项 Vitest 单测与 `forgeax asset verify`（`69` 源 / `2,286` 资产，`0` 未知资产，音频编码 `6.10 MiB` / 解码峰值 `42.91 MiB`）全部通过。`http://localhost:64888/` 实机连续跳跃验证确认：玄武岩原地起跳落地（`jumpDelta = 1, landDelta = 1, stone`）、跃上吧台皮凳（`leather`）、跃上东吧台锡钢台面（`y = 1.107 m, metal`）并沿台面行走（`metal`）、从吧台边缘走落回地面（`feetY: 1.107 → 0.000 m, landDelta = 1, stone`）、玻璃舞池跳跃（`glass`）、跃上实木舞台（`wood`）及 `W04` 移门滑开均精准触发，重载后 `reloadCollisionReady = true`、`reloadAudioContextState = "running"`、`reloadLastError = null`，页面与控制台报错 **0**。[v29 拟音平衡与高台跳跃落地报告](../../../../.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/v29_foley_balance_and_jump_landings_walkthrough.md)

## 2026-12-04 感应移门滑轨拟音重制、赌场穿墙刺耳高频消除与回廊橡木/全馆地毯声学精准对齐 v28（历史版本）

按用户“感应门声音很奇怪，然后走路为什么隔一段会有一个非常刺耳的声音，然后踩在回廊的木板上的声音也不对，地毯上的声音也不对”四项反馈，逐条完成原始音频听感排障与全馆真实渲染 GLB 地面材质网格核对。最新候选包 `dist-r8-060-multizone-audio-v28-20261204`（356 文件 / 698.06 MB）已挂载于 `http://localhost:64888/`（默认 `64875`、`v27` 最近回退包及全馆高模与碰撞保持未动，清理更早的 `v26` 构建目录与临时试听文件释放空间，未推送远端）：

- **感应门真实滑轨滚轮拟音替换**：替换原含复古科幻高频啸叫与倒放失真的 `#499597`，采用 Freesound CC0 1.0 `#874651`（重型金属框玻璃移门直线导轨顺滑滚轮声），裁去首尾金属锁舌磕碰并控制频段 `<2.45 kHz`、近场增益 `0.72`（`2.2–10.5 m` 平滑衰减）。
- **彻底消除行走时隔段刺耳声音与隔墙穿透**：从 4 组赌场音效中移除 `4–8 kHz` 高频警报音 `#859155`，并在 `assets/pdr-club-audio.ts` 为 `emitCasinoCue` 增加严格混凝土隔墙遮挡门控（仅 `x ∈ [-13.95, -2.0], z ∈ [-15.5, 0.05], y ≤ 3.4` 西侧前厅赌区近场 `1.8–7.5 m` 可闻，彻底阻断每约 `3.5 s` 穿透西墙打入外环回廊的电子音）；同时移除玻璃舞池脚步全部人工正弦泛音，并将水磨石封闭楼梯与过门石由混响铁皮声回归 `stone`（仅正门 18 根拉丝钢刮砂格栅保留短促厚钢格栅声）。
- **外环回廊烟熏橡木地板与全馆真实可见地毯精准映射**：核对 `D189-Phase2-Ring.glb`、`D189-Rear-Finishes.glb` 与 `assets/pdr-installed-finishes.ts` 实机显隐后重构 `classifyFootstepSurface(x, feetY, z)`：外环回廊两侧烟熏锯纹橡木地板（`VIP sawn smoked oak`）映射为干爽室内硬木脚步 `wood`（CC0 `#761121 + #119914`），回廊中央炭灰斜纹走道（`VIP charcoal twill`）映射为 `carpet`；主厅被 `installedFinishes` 隐藏的 `D115_CARPET_WEST/EAST_01` 恢复为玄武岩 `stone`，全部可见地毯（西侧赌场 `SF_CASINO_PLINTH`、回廊中央地毯走道、1F 私密包厢 `W04/W01/E01/E04_RUG` 及 2F `0.48` 缩放 `D113_CARPET_VIP_*`）统一更换为自然全频段干爽织物地毯实录脚步（CC0 `#761118`，裁除前 `1.2 s` 触麦杂音，消除旧 `<560 Hz` 水下闷轰感）。
- **门禁与实机核验**：`tsc --noEmit` 0 错，43 套共 124 项 Vitest 单测与 `forgeax asset verify`（`60` 源 / `2,277` 资产，`0` 未知资产，Host 音频编码 `6.03 MiB` / 解码峰值 `42.43 MiB`）全部通过。`http://localhost:64888/` 实机跨区实走复验确认：外环回廊橡木地板触发 `wood` `4` 次且停留超 `5.4 s` 期间 `casinoEventsDelta = 0`（零穿墙泄露），回廊中央地毯走道触发 `carpet` `3` 次，`W04` 感应移门顺滑触发开闭导轨音且包厢内石灰岩 `stone` / 羊毛地毯 `carpet` 精准区分，东侧吧台玄武岩恢复 `stone`、西侧赌场地毯 `carpet` 近场正常触发发牌音效（`casinoEventsDelta = 3`），正门钢格栅 `metal`、舞池 `glass`、北舞台 `wood` 全部对应，重载后 `reloadCollisionReady = true`、`reloadAudioContextState = "running"`、`reloadLastError = null`，页面与控制台报错 **0**。[v28 拟音母带重制与地面材质对齐报告](../../../../.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/v28_acoustic_foley_refinement_walkthrough.md)

## 2026-12-04 五材质高区分度脚步声、前厅吧台对称双水晶铜吊灯改造与主厅单曲精简 v27（历史版本）

按用户“主厅第一首就行了，第二首不要了”“希望人踩在不同材质上会有不同的声音，而不是只有一种声音”及“前厅赌博区域有两盏灯，那么吧台那边可以也对称放两盏，而不是中间放一盏”三项指令完成精修闭环。最新候选包 `dist-r8-060-multizone-audio-v27-20261204`（356 文件 / 698.18 MB）已挂载于 `http://localhost:64888/`（默认 `64875`、`v26` 最近回退包及全馆碰撞保持未动，清理更早的 `v25` 构建目录释放空间，未推送远端）：

- **主厅单曲精简**：直接删除备选曲目 `assets/audio/stage_night_city_groove.flac`（含 `.meta.json`、`forge.json` 条目、原始下载件与 `]` 键切换逻辑），仅保留第一首宝石青风格 CC0 曲目 `stage_black_sapphire_main.flac`；Host WebAudio 缓存峰值降至 `42.82 MiB`（编码总体积 `6.14 MiB`）。
- **五类物理地面材质专属脚步声（20 组无衣料摩擦 CC0 无损 `.flac`）**：替换原衣料摩擦偏重的旧素材，在 `art-source/pdr-step7-club-audio/build_club_audio.py`、`CC0_PROVENANCE.json` 与 `assets/pdr-club-audio.ts` 按全馆 GLB 真实米制边界精细划分 5 类地面材质（每类 4 组 `<4 ms` 零延迟变体）：`metal`（正门青铜刮砂过门格栅、舞池不锈钢过门板、东西封闭楼梯踏步，CC0 `#148462`）、`stone`（前厅中央湿黑大理石步道、外环廊、二楼石材步道，CC0 `#118985` 干脆硬底皮鞋敲击）、`carpet`（西侧赌台、东西侧翼 `D115` 连续厚绒地毯 `|X| ≥ 3.35`、1F 私密包厢与 2F VIP 地毯，CC0 `#234855` `<650 Hz` 低频柔和闷响）、`glass`（1F 发光钢化玻璃舞池与 2F 全息连桥桥面，清亮玻璃敲击配 `36 ms` 钢化板模态泛音）及 `wood`（北侧抬升中空实木主舞台，CC0 `#119914` 木台空腔声），同时支持第一人称胶囊体与贴地自由相机移动触发。
- **前厅吧台与赌区对称 2×2 四层水晶铜吊灯（移除中间单灯与吧台旧细白小吊灯）**：通过 Blender 5.2.3 更新 `art-source/pdr-step2-sapphire-foyer/build_sapphire_foyer.py` → `assets/PDR-Step2-Sapphire-Foyer.glb`（`120,220` 三角面）与 `assets/pdr-step2-sapphire-foyer.ts`，移除原前厅正中 `(0, -9.50)` 遮挡视线的单盏大吊灯及其 `ARCH_ROOF_BEAMS` 吸顶圆盘，在东侧吧台 `x = +9.45`（与西侧赌区 `x = -9.45` 镜像对称）布置两盏同规格四层水晶铜吊灯 `(+9.45, -6.45 / -11.15)`、平移复用同款香槟金雕花吸顶圆盘并增设对称暖金面光源，同时退役吧台上方遗留的 6 组细白吊线灯（`Opal pendant envelopes / Pendant cable / Pendant ferrule`）。
- **门禁与实机核验**：`tsc --noEmit` 0 错，43 套共 124 项 Vitest 单测与 `forgeax asset verify`（`60` 源 / `2,277` 资产，`0` 未知资产）全部通过。`http://localhost:64888/` 实机五段跨材质连续实走（`{ stone: 4, carpet: 3, glass: 4, metal: 4, wood: 3 }` 共 18 步全部精准触发）、三机位 1080p 前后对比实拍与重载核验确认：`reloadCollisionReady = true`、`contextState = "running"`、`lastError = null`、实时帧率 **15–21 FPS**，页面与控制台报错 **0**。[v27 五材质脚步声与对称双灯精修报告](../../../../.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/v27_multimaterial_footsteps_and_symmetric_bar_walkthrough.md)

## 2026-12-04 全馆八分区渐进隔墙衰减、私密包厢独立胆机音乐联动与 Google Lyria 3.5 双轨管线 v26（历史版本）

按用户“私密包厢要不要换音乐？出主厅主厅的音乐减弱这种设计”及“两种方案都推进”指令，同时完成 **方案 A（全馆 8 分区 CC0 3D 空间声学与私密包厢换曲实机落地）** 与 **方案 B（Google Gemini `lyria-3.5` / `lyria-3-clip-preview` 官方 Interactions API 生成与原 GUID 热替换脚本）**。最新候选包 `dist-r8-060-multizone-audio-v26-20261204`（339 文件 / 700.29 MB）已挂载于 `http://localhost:64888/`（默认 `64875`、`v25` 最近回退包及全馆高模与碰撞保持未动，清理更早的 `v24` 构建目录释放空间，未推送远端）：

- **方案 A：出主厅连续多门洞距离衰减 + 私密包厢独立胆机音乐与自动移门耦合（`assets/pdr-club-audio.ts` + 21 组 CC0 `.flac` 母带）**：扩充 `art-source/pdr-step7-club-audio/build_club_audio.py` 与 `CC0_PROVENANCE.json`，新增一楼私密包厢电子管爵士 Lounge 循环曲 `suite_vip_lounge_loop.flac`、二楼半私密包房丝绒氛围垫音 `vip_2f_velvet_pad_loop.flac`、街道玄关室外夜雨 `street_night_rain_loop.flac` 及长虹玻璃感应移门气动滑开/闭合音效 `door_suite_slide_open/close.flac`（总计 21 组无损 `.flac`，总编码 `8.20 MiB`，Host 缓存峰值 `53.14 MiB` < `64 MiB` 上限）。主厅电音按听者到全馆 5 处门洞（正门及 1F/2F 东西门洞）的三维路径距离与正门玻璃门实时开角连续单调衰减（舞池 `0.648 @ 18.48 kHz` → 前厅 `0.297 @ 7.44 kHz` → 敞开正门口 `0.291 @ 4.14 kHz` / 关门 `0.132 @ 280 Hz` → 环廊中段 `0.157 @ 1.10 kHz` → 街道玄关 `0.045 @ 300 Hz` 配 `1.544` 室外夜雨 → 闭合私密包厢 `0.012 @ 180 Hz`）；走近一楼外圈 4 间私密包厢（`W04/W01/E01/E04`）触发移门滑开音效并透出迎宾音乐，步入包厢移门自动闭合后隔绝主厅电音达 `-98.1%`，切换为绑定在四电子管胆机功放上的 3D 私享音乐（`suiteVipConsole3D = 1.45, suiteVipLoungeStereo = 0.54`）；步入二楼 4 间半私密 VIP 包房自动压低主厅直达声并叠入丝绒垫音。
- **方案 B：Google `lyria-3.5` / `lyria-3-clip-preview` 直连生成与无损热替换管线**：遵循 `docs/LITELLM_PROXY.md` 凭据边界（本机环境当前未设 `GEMINI_API_KEY`，不扫描其它应用凭据、不伪造云端调用），按最新 Gemini Interactions API（`POST /v1beta/interactions`, `Api-Revision: 2026-05-20`）新建零外部依赖脚本 `art-source/pdr-step7-club-audio/generate_lyria_tracks.py`，内置主舞台双曲目、1F 私密包厢与 2F VIP 四套纯器乐提示词及场景截图多模态输入支持，生成后自动经 `afconvert` 等功率无缝循环母带化覆写 `assets/audio/*.flac`（保留原 `.meta.json` GUID）并记录请求回执。
- **门禁与实机核验**：`tsc --noEmit` 0 错，43 套共 124 项 Vitest 单测（含 8 分区单调衰减、包厢移门开闭换曲与 `generate_lyria_tracks.py --dry-run` 校验）及 `forgeax asset verify`（`49` 源 / `2,266` 资产，`0` 未知资产）全部通过。`http://localhost:64888/` 实机多分区巡检、三机位 1080p 实拍与重载核验确认：`contextState = "running"`、`reloadCollisionReady = true`、`lastError = null`、实时帧率 **15–18 FPS**，页面与控制台报错 **0**。[v26 八分区空间声学与 Lyria 双轨管线报告](../../../../.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/v26_multizone_club_audio_walkthrough.md)

## 2026-12-04 全场景五层 CC0 3D 空间声景、宝石青风格舞台电音与表面感知脚步/发牌音效实装 v25（历史版本）

按用户“为赛博朋克场景加上环境音，玩家走路的声音，吧台流水的声音，赌场发牌电子音，舞台的蹦迪声音（类似赛博朋克2077宝石青音乐）”指令，在逐项核验 CC0 1.0 Universal 公有领域许可证后完成 16 组无损 `.flac` 音频母带制作与 ForgeaX 0.6.0 原生 `@forgeax/engine/audio` 空间声学系统接入。最新候选包 `dist-r8-060-club-audio-v25-20261204`（331 文件 / 698.56 MB）已挂载于 `http://localhost:64888/`（默认 `64875`、`v24` 单版本回退包及全馆高模与碰撞保持未动，清理更早的 `v23` 构建目录释放空间，未推送远端）：

- **16 组 CC0 无损 `.flac` 音频母带与溯源清单**：新建 `art-source/pdr-step7-club-audio/build_club_audio.py` 与 `CC0_PROVENANCE.json`，将 `.assetlib/downloads/` 归档的 CC0 原始素材经等功率交叉淡化零接缝循环与 `<4 ms` 起音瞬态对齐烘焙为 `assets/audio/*.flac`（总编码体积仅 `6.89 MB`），通过 `forgeax asset import` 生成正式 GUID 并登记至 `forge.json#assetRoots`：含宝石青风格主舞台电音 `stage_black_sapphire_main.flac`（源自 OpenGameArt CC0 *Cyberpunk Beauty*，`31.66 s` 深潜次低频配空灵合成器琶音）与备选曲目 `stage_night_city_groove.flac`（Freesound CC0 `#611305`，`119 BPM` 模拟鼓组合成器贝斯，按 `]` 键切换，`K` 键静音）、赛博室内暖通与全息底噪 `club_cyber_ambience_loop.flac`、吧台玻璃水帘墙流水 `bar_waterfall_loop.flac`（Nox_Sound CC0 `#676173 + #511078`）、石材/地毯各 4 组单步音效 `footstep_stone/carpet_01..04.flac` 及赌场激光发牌靴/全息翻牌/筹码脉冲音效 `casino_*.flac`。
- **五层 3D 空间声景、隔墙低通滤波与视觉锁相触发（`assets/pdr-club-audio.ts`）**：建立单活动相机跟随 `AudioListener` 与八母线拓扑，舞台电音通过 `setBusLowPass('stage-club', 'club-walls', ...)` 实现舞池 `18.5 kHz` 全频段 → 前厅 `6.8–8.8 kHz` → 外环走廊 `330 Hz`（正门关闭时 `230 Hz`）真实混凝土隔墙闷响过渡；东侧吧台布置南北双错相 3D 流水声源；西侧赌场 4 通道 3D 声源池严格锁相绑定 `VIP Punto Banco` `14.0 s` 智能牌靴发牌/全息翻牌周期与双轮盘飞筹落定；第一人称脚步声由 `1.75 m` 胶囊体真实水平步幅与跳跃落地驱动（同时在 `pdr-physical-navigation.ts` 新增零分配 `motionSnapshot` 消除每帧轨迹克隆开销），自动区分石材走廊/舞池与西侧赌场/侧翼/VIP 地毯。
- **门禁与实机 WebAudio 核验**：`tsc --noEmit` 0 错，43 套共 123 项 Vitest 单测（含新增 `pdr-step7-club-audio.test.ts`）与 `forgeax asset verify`（`44` 源 / `2,261` 资产，`0` 未知资产）全部通过。`http://localhost:64888/` 真实画布点击解锁与全分区实走复核确认：`contextState = "running"`、`cachedClips = 16`、`lastAudioError = null`，石材与地毯行走均准确触发对应材质脚步声（`footstepEvents: 1 → 6 → 10`），赌场区自动触发电子发牌与全息翻牌音（`casinoEvents = 18`），吧台近场流水增益 `1.74`（跨厅归零），外环廊低通滤波自动收敛至 `350 Hz`，重载后 `reloadCollisionReady = true` 且音频正常恢复，实时帧率提升至 **15–18 FPS**，页面与控制台报错 **0**。[v25 五层 3D 空间声景实装报告](../../../../.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/v25_club_spatial_audio_walkthrough.md)

## 2026-12-03 四周墙壁连接处高模壁柱收口与正门敞开玻璃门连续碰撞修复 v24（历史版本）

按用户“四周墙壁连接处还有很大的缝隙，然后正门的打开的玻璃门可以直接穿透出去，没做碰撞，这些地方需要修改”指令，先在实机 WebGPU 中采集全馆 `178` 项墙体/门框世界包围盒与 `18` 张转角接缝检视实拍定位根因，随后通过 Blender 5.2.3 增建全周转角收口高模并补齐敞开玻璃门多向连续碰撞。最新候选包 `dist-r8-060-wall-door-fix-v24-20261203`（303 文件 / 691.64 MB）已挂载于 `http://localhost:64888/`（默认 `64875`、`v23` 单版本回退包、吧台 `v19` 水帘墙、`v22` 赌场错落弧形布局、`v23` 高模替换与舞台「天工引擎」保留未动，未推送远端，同时清理更早的 `v22` 构建包释放空间）：

- **四周墙壁连接处高模收口（`S6_PERIMETER_WALL_CLOSURES`，`10,144` 三角面）**：更新 `art-source/pdr-step6-architectural-props/build_step6_props.py` → `PDR-Step6-Architectural-Props.blend` → `assets/PDR-Step6-Architectural-Props.glb`（共 `21` 对象 / `102,292` 三角面 / `85` 图元，`max |n·t| = 0.0000001`，UASTC+Mipmap 保留原 Scene/Sampler GUID）并在 `assets/pdr-step6-architectural-props.ts` 挂载视觉与静态碰撞：包含外环走廊四角（`±17.60 m, +3.60 / -47.60 m`）全高 L 形三竖槽黑钢香槟铜转角壁柱与阶梯铜踢脚/顶帽（消除 `40–110 mm` 转角黑缝与胡桃木护墙板错台）、主厅四角（`±14.00 m, 0.00 / -44.00 m`）`9.25 m` 通高转角壁柱与 16 组车削黄铜消防立管抱箍、南侧前厅墙 `Y = 4.38 m` 全长 `27.9 m` 横向腰线压条、西侧赌场黄金日芒墙顶冠与南北侧翼收口壁柱、东西主墙 `Z = -19.79 m` 装饰伸缩缝壁柱及全周连续暗铜踢脚线，并在 `S6_STREET_VESTIBULE_SHELL` 增补 `Z = 7.115 m` 装甲街道门防穿透背衬。
- **正门敞开玻璃门任意开角连续扫掠碰撞与门套静态碰撞闭环**：在 `assets/pdr-physical-navigation.ts` 新增 `constrainHingedEntranceDoors(pos, delta, doorAngle)` 并在 `assets/pdr-newlayout.pack.ts` 接入 `phase2.readEntranceDoor().angle`，对 `PDR/INNER_DOOR_W` 与 `PDR/INNER_DOOR_E` 在 `0°..85°` 任意角度执行连续 2D 胶囊体—圆角矩形（OBB）扫掠碰撞与切向滑动约束；同时将 `SF_ENTRANCE_PORTAL`、`PDR/P2R_STREET_DOOR_FRAME` 与 `S6_PERIMETER_WALL_CLOSURES` 加入原生 Rapier3D 静态碰撞白名单（静态碰撞体 `263 → 266`，`266/266` 全部就绪）。
- **门禁与实机视觉/实走碰撞核验**：`tsc --noEmit` 0 错，42 套共 120 项 Vitest 单测与 `forgeax asset verify`（`0` 未知资产）全部通过。`http://localhost:64888/` 11 机位 1920×1080 实拍（含 `1.45` 提亮暗角同机位 AB 检视）与 8 组原生胶囊体实走测试确认：正面及内外侧横向撞击 `85°` 敞开玻璃门扇均严密阻挡（西门正面由穿透至 `Z = +1.4754` 变为稳停于 `Z = -0.3502`，门洞内侧横向西行稳停于 `X = -0.6718`，走廊外侧横向西行稳停于 `X = +1.3045`），正门中央净宽通道畅通（`Z = -0.35 → +1.8609`），两侧门套与街道装甲门均可靠阻挡，`reloadCollisionReady = true`，帧率 **8–17 FPS**，页面与控制台报错 **0**。[v24 四周墙壁收口与正门碰撞修复报告](../../../../.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/v24_wall_corners_and_door_collision_walkthrough.md)

## 2026-12-03 全场景程序化低模清理、冗余构建释放与 Blender 5.2.3 高模全量替换 v23（历史版本）

按用户“被替换的都直接删掉，不然占空间，然后将其他项全部替换为高模”指令，遵循 `skills/reference-led-3d-art/SKILL.md` 与 `docs/SCALE_STANDARD.md` 完成全馆剩余全部 10 大类程序编码几何与遗留方块低模的 Blender 5.2.3 高模重建、旧源码/旧资产直接删除及历史中间构建空间清理。最新候选包 `dist-r8-060-highpoly-complete-v23-20261203`（303 文件 / 691.53 MB）已挂载于 `http://localhost:64888/`（默认 `64875`、`v22` 最近回退包、吧台 `v19` 水帘墙、`v22` 赌场错落弧形布局与舞台「天工引擎」保留未动，未推送远端）：

- **Blender 5.2.3 全套 20 对象高模资产包（`93,256` 三角面 / 83 图元 `max |n·t| = 0.0000001`）**：新建 `art-source/pdr-step6-architectural-props/make_step6_textures.py` 与 `build_step6_props.py` → `PDR-Step6-Architectural-Props.blend` → `assets/PDR-Step6-Architectural-Props.glb`（配 `2048×2048` 米制等比拉丝金属与竖纹长虹玻璃法线贴图，UASTC+Mipmap 16× 各向异性过滤），并由 `assets/pdr-step6-architectural-props.ts`、`pdr-suite-doors.ts`、`pdr-mirror-balls.ts` 与 `pdr-roulette-digits.ts` 接入：包含街道入口门廊与 8 幅斜射铜钢扇面浮雕墙板（`S6_STREET_VESTIBULE_SHELL`）、1F/2F 四座走廊折边黑钢与百叶暖光门套（`S6_SIDE_PORTAL_FRAMES`）、防滑铜槽沉头螺栓过门石（`S6_ENTRANCE_THRESHOLD`）、舞台桁架 CNC 双抱箍与安全绳（`S6_STAGE_TRUSS_CLAMPS`）、1:1 真实尺度舞台鳍片旋转电机座与 4 处 2F VIP 阶梯铜吸顶盘吊座（`S6_MIRROR_MOUNT_STAGE/VIP`，消除原 `0.04` 压扁变形）、8 扇外包厢双面竖纹长虹玻璃配香槟铜花格自动感应移门（`S6_SUITE_DOOR_LEAF`，保留胶囊防夹碰撞）、4 座外包厢 `4.26 m` 六跨竖棱胡桃木黑曜石影音长柜配四电子管功放与水晶醒酒器（`S6_SUITE_MEDIA_CONSOLES`）、二楼 4 间 VIP 百叶门头与 90° 敞开暗红皮软包吸音门（`S6_2F_VIP_PORTALS_AND_DOORS`）、吧台六门冷柜四层发光烟熏镜面背酒架（严格保持 `Y = 0.980, 1.340, 1.740, 2.120 m` 酒瓶承托高）+ 304 不锈钢储冰配料岛台 + 旋压紫铜雪克壶/双头量酒器/切面水晶苦精瓶（`S6_BAR_BACKBAR_AND_PREP`），以及 10 个双层立体雕琢轮盘光学数字（`S6_HOLO_DIGIT_0..9`）。
- **彻底删除被替换文件与释放 `22.1 GB` 磁盘空间**：直接删除 `assets/D189-VIP-Portals.glb`（及 `.meta.json`）、`pdr-arrival-trim.ts`、`pdr-portal-metal-frame.ts`、`pdr-floor-accents.ts`、`pdr-legacy-fixture-fit.ts/.json`、`pdr-booth-grid.ts`、`pdr-cobalt-flow.ts`、`pdr-cobalt-collector.ts`、`pdr-cobalt-stream-geometry.ts` 及 3 个对应旧单测，清除 `pdr-phase2-ring.ts`、`pdr-elevation-and-soffit-lights.ts`、`pdr-hall-fitout-clearance.ts`、`pdr-stairwell-finish.ts`、`pdr-roulette-digits.ts` 内全部 `createBoxGeometry` 与程序挤压网格（仅保留舞台体积光束着色器壳体），启动期 `world.despawn()` 销毁 16 个包厢门冗余子件与 11 个共享 GLB 旧调酒器/影音柜实体并卸除 6 项旧后吧/门扇渲染与碰撞组件；同时清理 27 个已被取代的中间 `dist-r8-*` 构建目录，释放约 **22.1 GB** 空间。
- **门禁与九机位实机核验**：`tsc --noEmit` 0 错，42 套共 119 项 Vitest 单测（含新增 `pdr-step6-architectural-props.test.ts`）与 `forgeax asset verify`（`0` 未知资产）全部通过。`http://localhost:64888/` 九机位 1920×1080 实拍、W04 自动移门走近感应全开（`fraction = 1`）与重载复核确认：`collisionReady = true`（`263/263`）、`reloadCollisionReady = true`、`stillRenderableRetired = 0`，帧率 **9–13 FPS**，页面与控制台报错 **0**。[Step 6 v23 全场景高模替换与程序低模清理报告](../../../../.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/step6_highpoly_replacement_walkthrough.md)

## 2026-12-03 西侧赌场错落弧形布局重排、右侧赌椅与双弧形 VIP 观局卡座重建 v22（历史版本）

按用户“稍微重新排列一下赌博场地的布置，包括右侧的那排座椅，目前场景的排列比较奇怪，需要重新布置一下”指令，遵循 `skills/reference-led-3d-art/SKILL.md` 与 `docs/SCALE_STANDARD.md` 完成西侧赌场平台（`X ∈ [-13.92, -6.96], Z ∈ [-12.14, -1.46], y_carpet = 0.250 m`）的整体空间重排与高模家具重建。最新候选包 `dist-r8-060-casino-layout-v22-20261203`（304 文件 / 689.74 MB）已挂载于 `http://localhost:64888/`（默认 `64875`、吧台 `v19` 水帘墙与舞台「天工引擎」保留未动，未推送远端）：

- **三桌错落弧形（V-Chevron）剧场式重排与刚体全息同步**：`assets/pdr-step5-baccarat-table.ts` 在启动期（`fitoutReady` 之前）剔除 `SF_CASINO_TABLES` 内全部 `3,360` 个拥挤碰撞旧椅三角面与 `1,108` 个中桌占位面，将中央高额百家乐主桌（`VIP Punto Banco`）沿黄金日芒墙中轴向西内退 `1.33 m` 至 `(-10.58, -6.80, yaw = 0)`，南北两张轮盘桌前移至 `(-9.18, -3.48, yaw = +0.20 rad)` 与 `(-9.18, -10.12, yaw = -0.20 rad)` 呈迎宾内弧夹角，三桌之间形成 `1.45–2.38 m` 净宽斜向通道，并同步更新 `hallCollisionSources` 静态碰撞网格；`assets/pdr-roulette-settlement.ts` 与 `assets/pdr-roulette-digits.ts` 按相同刚体 `SE(3)` 变换同步两桌光学船坞、飞筹轨迹与桌裙 `1500` 数码读数。
- **9 把扇形高模桶椅 + 双弧形 VIP 鸡尾酒卡座 + 中央日芒香槟边柜（`BC_CASINO_LOUNGE_SEATING`）**：退役原 `SF_CASINO_BANQUETTE`（`9.40 m` 直条长凳与 5 块竖直方形铜隔板），在 `art-source/pdr-step5-baccarat-table/build_baccarat_table.py` → `PDR-Step5-Baccarat-Table.blend` → `assets/PDR-Step5-Baccarat-Table.glb`（16 个网格共 `173,034` 三角面、75 图元 `max |n·t| = 0.0000009`，UASTC+Mipmap 保留原 Scene/Sampler GUID）新建 `BC_CASINO_LOUNGE_SEATING` 并接入原生 Rapier 静态碰撞：包含围绕三张赌桌东侧与外弧扇形排布的 9 把 9 竖槽暗红皮桶椅（座高 `0.456 m` / 世界 `0.706 m`，总高 `0.834 m`，最小椅心距 `0.642 m` 零穿插，椅背带香槟铜弧形腰带与竖脊扣）、南北两组 C 形环抱 16 竖槽皮卡座配黑曜石铜边椭圆茶几（含 20 棱纹暖晶无绳台灯、冰球威士忌杯、VIP 方牌）及斜向会客单椅，以及黄金日芒正下方低矮竖棱铜饰黑曜石香槟边柜（顶高 `0.880 m`，含香槟冰桶与 4 只水晶碟杯，完整露出日芒浮雕）。
- **门禁与八机位实机核验**：`tsc --noEmit` 0 错，44 套共 125 项 Vitest 单测与 `forgeax asset verify`（`0` 未知资产）全部通过。`http://localhost:64888/` 四向同机位前后对照 + 四组近景/全息实拍及重载验证确认：`collisionReady = true`（`273` 项碰撞体）、`reloadCollisionReady = true`、`animatedHoloNodes = 12`，帧率 **9–13 FPS**，页面与控制台报错 **0**。[Step 5 v22 赌场场地与座椅重排对比报告](../../../../.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/step5_baccarat_table_walkthrough.md)

## 2026-12-03 西侧赌场中间高额百家乐赌桌（VIP Punto Banco）高模重建与多层真 3D 动态全息 v21（历史版本）

按用户“赌桌那边有一个其他种类的赌桌全息效果目前还是贴图，物品细节也不到位，需要重新设计和在 Blender 重建”指令，参照项目技能 `skills/reference-led-3d-art/SKILL.md` 与 `docs/SCALE_STANDARD.md` 完成赌场中间赌桌（`tx = -9.25, tz = -6.80, y_felt = 1.005 m`）的全套重设计与 Blender 5.2.3 毫米级高模重建。最新候选包 `dist-r8-060-baccarat-holo-v21-20261203`（303 文件 / 688.75 MB）已挂载于 `http://localhost:64888/`（默认 `64875`、两侧轮盘桌、吧台 `v19` 水帘墙与舞台「天工引擎」保留未动，未推送远端）：

- **无损裁剪旧贴图圆筒与低模占位件**：`assets/pdr-step5-baccarat-table.ts` 在启动期直接基于 `SF_CASINO_TABLES` 局部米制顶点精确裁剪中间赌桌顶面的 `1,108` 个旧占位三角面（2 根静态网格贴图青色圆筒、3 根发白圆柱筹码、黑方块牌靴、平板铜条及 20 个绿色轮盘格台面顶面），完整保留黑曜石鎏金桌座、菱格暗红皮扶手、4 把赌椅及原静态碰撞体（启动期 `GlobalTransform` 未传播与 `world.query` 游标视图复用注意事项已同步记入 `afterlife-engine/docs/feedback.md`）。
- **Blender 5.2.3 高模台面与全套精密赌具（`97,436` 三角面）**：新建 `art-source/pdr-step5-baccarat-table/make_baccarat_textures.py` 与 `build_baccarat_table.py` → `PDR-Step5-Baccarat-Table.blend` → `assets/PDR-Step5-Baccarat-Table.glb`（15 个网格对象、59 个图元全部经二进制核验 `|n|=1, |t|=1, max |n·t|=0.0000002`，UASTC+Mipmap 全链烘焙）：包含与两侧轮盘色调统一的 `#191e25` 暗岩蓝防眩光 Punto Banco 玻璃台面与实体香槟铜镶边、3 座内嵌香槟铜烟色光学发射井、8 槽拉丝铜荷官筹码与 VIP 陶瓷方牌托架（含百余枚 6 边斑 `43 mm` 车削筹码与 `90×55 mm` 镶金方牌）、CNC 智能光学发牌靴（烟色亚克力盖内含倾斜 6 副黑金扑克牌叠、黄铜滚轮压块与青色激光出牌口）、烟色亚克力弃牌架、铸铜投币口与推铲、5 组车削下沉铜杯托、切面水晶冰球威士忌杯、玩家押注筹码堆/庄闲铭牌圆饼及桌裙正面高分 OLED 珠盘路计分屏。
- **12 部件真 3D 多层动态全息与自定义 WGSL 着色器**：新建 `assets/pdr-baccarat-holo-field.wgsl`（`baccarat_holo_field_v2`，`ior = 1.0` 零吊灯镜面泛白，`fwidth` 抗锯齿微扫描线与点云矩阵）与 `assets/pdr-baccarat-holo-beam.wgsl`（`baccarat_holo_beam_v2`，纯叠加同轴 12 瓣光学投影束），驱动 4 张双面三层 3D 立体全息扑克牌（`A♠ + 8♠ = 天牌 9` 对阵 `K♦ + 7♦ = 7`）、中央三层反向旋转断弧陀螺环与八面体蓝宝石晶核及立体悬浮比分（支持 14 秒周期 6-DOF 悬浮与 `360°` 空中立体翻牌展示，零 `RenderGraph` 重建）。
- **门禁与实机核验**：`tsc --noEmit` 0 错，44 套共 123 项 Vitest 场景单测与 `forgeax asset verify`（`0` 未知资产）全部通过。`http://localhost:64888/` 七机位及 1.2 秒连帧实拍确认：`clippedMiddleTableTris = 1108`，`animatedHoloNodes = 12`，`HOLO_MOTION_DIFF P95 = 57.0`，`collisionReady = true`，帧率 **11–15 FPS**，页面与控制台报错 **0**。[Step 5 v21 高额百家乐赌桌与真 3D 全息实装对比报告](../../../../.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/step5_baccarat_table_walkthrough.md)

## 2026-12-03 吧台前立面真物理折射水帘墙 + 密封保护玻璃罩四项精修 v19（待独立审查）

在 `v17` 基础上针对严苛微距与大斜角自检发现的 4 项细节问题完成精修闭环，最新候选包 `dist-r8-060-bar-waterfall-v19-20261203`（297 文件 / 686.06 MB）已挂载于 `http://localhost:64888/`（默认 `64875`、舞台「天工引擎」、扇片与 DJ 台保留未动，未推送远端）：

- **消除密排阶梯横波、回归纵向顺槽折射（P1-1）**：将 `assets/pdr-step4-bar-waterfall.ts` 内水帘与水池物理透射厚度由 `0.155 / 0.085 m` 校准至 `0.042 / 0.036 m`，重构 `assets/pdr-mimetic-water-curtain.wgsl`（`v10`）为 85% 顺 26 mm 玄武岩石槽流淌的纵向水绳折射 + 15% 稀疏柔和浅弧波（全高仅 2–3 道），各向异性抑制法线贴图横向纹理分量，彻底消除阶梯瓦楞玻璃感。
- **水线物理截断、去网格聚簇纯透水珠与防 `NaN` 保护（P1-2）**：重构 `assets/pdr-bar-outer-glazing.wgsl`（`v6`），严格对齐集水池晃动水线（`y ≈ 0.304 m`）截断水下空气水珠，采用域扭曲与双噪声喷溅团簇分布消除网格感，去除水珠发白圆心（仅保留全反射暗边环与微曲率高光抗锯齿），并将全套 Step 4 WGSL 的偶次/分数幂统一替换为 `sq(x)` 与 `safe_pow(x, p)`（详见 `afterlife-engine/docs/feedback.md`）。
- **斜切转角立柱齐平收口与柔化地面焦散（P2-3）**：更新 `art-source/pdr-step4-bar-waterfall/build_bar_waterfall.py` → `assets/PDR-Step4-Bar-Waterfall.glb`（7 网格共 `98,946` 三角面，UASTC+Mipmap 保留原 GUID），限制斜切角投影外探使立柱与压块（`68.6 mm`）同铜踢脚（`68 mm`）严丝合缝齐平并补齐顶底封盖、加厚底胶条；更新 `assets/pdr-bar-caustics.wgsl`（`v4`）为距踢脚 10 cm 平滑羽化的柔和青金水波漫洗。
- **大斜角立柱边缘防折射拉伸（P2-4）与全 9 机位验证**：在 `mimetic_water_curtain_v10` 与 `mimetic_plunge_pool_v6` 增加距立柱 `1.6–5.6 cm` 的 `mullion_edge_damp(u_m)` 折射阻尼。`tsc --noEmit` 0 错，43 套共 121 项 Vitest 单测全绿；9 个标准与严苛斜视/微距机位（`?view=bar-collector-detail` / `bar-water-cavity` / `bar-cascade-short` 等）实拍无散景白斑（常规机位过曝像素 `0.000%–0.084%`），`collisionReady = true`，`10–14 FPS`，页面与控制台报错 **0**。[Step 4 v19 精修前后实拍对比报告](../../../../.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/step4_bar_waterfall_walkthrough.md)

## 2026-12-03 吧台前立面真物理折射水帘墙 + 高模密封保护玻璃罩与飞溅挂水水珠 v17（历史版本）

按用户对 `v14` 的视觉审查反馈（指出缺少密封保护玻璃罩、缺少水花飞溅至玻璃罩内壁的细节，且半透明白条水感不够真实），完成四层物理光学与高模重构。最新生产候选包 `dist-r8-060-bar-waterfall-v17-20261203`（297 文件 / 686.04 MB）已挂载于 `http://localhost:64888/`（默认 `64875`、舞台「天工引擎」与既有发行包保留未动，未推送远端）。

- **Blender 5.2.3 加建 9 跨密封保护玻璃罩与压紧五金高模**：更新 `art-source/pdr-step4-bar-waterfall/build_bar_waterfall.py` → `PDR-Step4-Bar-Waterfall.blend` → `assets/PDR-Step4-Bar-Waterfall.glb`（7 个网格对象共 `98,746` 三角面，8 张纹理 UASTC+Mipmap 保留原 GUID，13 个图元全部经二进制核验 `|n|=1, |t|=1, max |n·t|=0.0`）：新增 `BW_PROTECTIVE_GLASS_ENCLOSURE`（9 跨 `8.5 mm` 厚、四边 `45°` 磨边倒角超白钢化玻璃罩，退役旧 60 顶点薄片 `Y-layer clear glazing`），并在 `BW_BRONZE_MULLIONS` 补齐四边连续 EPDM 黑色防水胶条与 36 组四角拉丝香槟铜/枪黑六角螺栓压紧扣件，同时加密 `BW_PLUNGE_POOL` 落水翻涌波峰几何。
- **硬件真折射清澈水体 + 玻璃内壁分高度区飞溅水珠与蜿蜒挂水**：`assets/pdr-mimetic-water-curtain.wgsl`（`v8`）与 `assets/pdr-mimetic-plunge-pool.wgsl`（`v4`）去除半透明发白竖条，启用引擎原生 `Standard` 硬件透射折射（`transmission = 1, IOR = 1.333, thickness = 0.155 / 0.085 m`，显式设置 `colorSpace: 'linear'` 与 `optional: false` 物理参数），靠动态滚波与水束法线真实弯曲、放大后方 26 mm 湿黑曜石竖棱；外层 `BW_PROTECTIVE_GLASS_ENCLOSURE` 绑定 `assets/pdr-bar-outer-glazing.wgsl`（`v4`，Forward-OIT 合成避免单层 `transmissionBackdropTexture` 覆盖内部折射水体），上 2/3 保持高透干净并呈现吧台椅与灯带菲涅尔反射，下 1/3 撞击区呈现双尺度立体飞溅水珠（含全反射暗边环与凸透镜聚光点）、底缘 `3.5 cm` 水汽微雾及间歇聚集成滴后加速蜿蜒滑落并擦净水雾的挂水水珠。相关引擎 `standardCustom` 参数过滤、WGSL 保留字 `active` 与 `#define_import_path` DDC 缓存键行为已同步记录至 `afterlife-engine/docs/feedback.md`。
- **验证与门禁**：`tsc --noEmit` 0 错，43 套共 121 项 Vitest 单测全绿。`http://localhost:64888/` 六机位（含玻璃水珠微距）1920×1080 实拍：上 2/3 纯折射区 350 ms 连帧平均像素差 `40.40`（活跃像素 **98.9%**，零假白条），下 1/3 飞沫与水珠区平均像素差 `35.68`（活跃像素 **99.1%**），过曝像素（`>245`）仅 **0.01%**，`collisionReady = true`，帧率 **12–17 FPS**，页面与控制台报错 **0**。[Step 4 v17 真折射水帘与密封飞沫玻璃罩实装对比报告](../../../../.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/step4_bar_waterfall_walkthrough.md)

## 2026-12-03 吧台前立面水装饰更新三套锁建筑候选示意图（已选定方案 A）

按用户“酒吧吧台前面的那个水装饰尝试更新一版吧，先出一下示意图”指令，先在 `v9`（`http://localhost:64888/`）采集吧台全景斜视与中近景实机基线（定位现版吧台前立面 `y ∈ [0.27..0.91 m]` 呈无分格平涂皇家蓝条带、细小曝气在中远景不可见的问题），严格锁定吧台几何、6 把吧台椅、台沿、铜踢脚、后酒架、穿孔铜罩与二楼全息桥不变，生成三套全景+近景候选示意图供用户选型（尚未改入引擎场景）：
- **方案 A（黑宝石竖棱石材跌水幕墙）**：香槟铜竖向分格立柱 + 深黑曜石竖棱导流板 + 顶青冷光/底琥珀暖光双色顺槽水帘与底槽微泡焦散。
- **方案 B（赛博高压涡流与发光气泡舱）**：暗钛与黄铜法兰封装模块化水景舱 + 底部黄铜曝气环 + 螺旋上升水龙卷发光气泡柱、顶部液面波浪与玻璃激光刻度。
- **方案 C（深海琉璃交织丝带水幕）**：无框超白斜拼玻璃 + 深海立体窑变钴青琉璃背板 + 分合交织垂落银青水束丝带与地面水波焦散。
- 选型对照图集：[bar_water_concepts_comparison.md](../../../../.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/bar_water_concepts_comparison.md)

## 2026-12-03 二楼走廊与主厅曝光及照明提亮 v9 + 动态全息屏障与全场景高模 v8（待独立审查）

按用户反馈完成二楼走廊与整个大厅的曝光、环境探针、LUT 暗部曲线及建筑补光调优（`v9`），建立在同日完成的二楼动态全息能量屏障、封闭楼梯间全套高模与 32 处低模道具替换（`v8`）之上。最新候选包 `dist-r8-060-holo-highpoly-v9-20261203`（291 文件 / 674.32 MB）已挂载于 `http://localhost:64888/`（默认 `64875` 及既有包保留未动，未推送远端）。

- **二楼走廊与主厅曝光/照明提亮（v9）**：`assets/pdr-newlayout.pack.ts` 主相机 `exposure` 由 `0.84` 上调至 `1.04`，`Skylight`（`0.18 → 0.30`）、`roomProbe`（`0.65 → 0.90`）与 `pdr-forgeax-brand-lighting.ts` 的 `brandAmbient` 漫反射同步提亮；`pdr-sapphire-hall-grade.ts` 将主厅 3D LUT 暗部压黑幂次由 `1.24` 放宽至 `1.07`；`pdr-step3-highpoly.ts` 为原本无顶灯的二楼东西长廊、连桥步道及四角 VIP 会客区新增 13 盏无阴影宽角顶面洗光灯（`vipStripRadiance` 同步由 `8` 提至 `26`），`pdr-hall-ceiling-lighting.ts` 将主厅 6 组 `CEIL_L_01..06` 顶灯提至 `240` 并扩角至 `58°`，前厅主吊灯提至 `68`。同机位 1080p 实拍：二楼西/东走廊平均亮度 `33.4 / 33.1 → 82.3 / 82.1`（**+146%～+148%**，P25 暗部 `2.1 → 35.2`）、连桥步道 `+92.7%`、前厅与主厅全览 **`+86.3% / +65.7%`**，高光过曝像素仅 `0.00%–0.02%`，实时帧率保持 `17–20 FPS`，0 报错。
- **二楼动态全息能量屏障（v8）**：`art-source/pdr-step2-sapphire-foyer/build_sapphire_foyer.py` 为横桥与东西两侧看台护栏增设暗钛散热脊、CNC 微准直光学发射器底座与宝石青发光二极管节点（共 116,524 面，33 张纹理 UASTC+Mipmap 索引一致）；新建 `assets/pdr-holo-barrier.wgsl`（`cyberpunk_pdr::holo_barrier_v2`），以 `fwidth()` 频带抑制绘制世界米制等边正六边形纤细能量网格、斜向流动能量波、纵向激光扫描光幕与底部遥测刻度，中心保持约 90% 高透光，不遮挡舞台及「天工引擎」标识，大掠射角无摩尔纹。
- **二楼封闭楼梯间与导视牌高模（v8）**：新建 `art-source/pdr-step3-highpoly/build_step3_highpoly.py` → `assets/PDR-Step3-Props-Stairs.glb`（共 54,190 面），退役 `pdr-stairwell-finish.ts` 原 12 面方块几何与纸片导视牌，装入东西双梯共 6 盏 32 棱纹暖晶壁灯、4 条连续拉丝香槟铜发光圆管扶手、8 组深藏抛物面铜格栅藻井吸顶灯、12 根三槽壁柱及 2 块 CNC 立体背光 `▲ | 2F` 导视牌，并柔化梯段擦墙聚光锥角消除踏面圆斑。
- **全场景剩余低模替换（32 处实例，保留 273/273 原碰撞体）**：原位替换舞台两侧 `SPK_W/E` 为双 18 寸带铜相位塞双辐射号角巡演音箱（7,406 面）、12 把 `VIP_*_LOUNGE_CHAIR_*` 酒红竖槽桶椅（3,794 面）、4 张 `VIP_*_LOUNGE_TABLE` 黑曜石铜边圆几配 24 棱纹无绳台灯（2,634 面）、4 盆 `DECOR_PLANT_10..13` 棱槽内圈暖光花器配立体折叶绿植（3,024 面）、6 组 `CEIL_L_01..06` 四格抛物面反光杯顶灯（1,328 面），并将 `STAGE_MOVING_HEAD_1,2,5,6` 升级为 D051 三段式高模摇头灯。
- **工程门禁**：`tsc --noEmit` 0 错、`asset shader-check` 通过、32 套共 73 项 Vitest 单测全部通过。1920×1080 SMAA `ordinary` 四机位基线实测：主厅 **21.95 FPS**、后轮盘 **19.85 FPS**、前轮盘 **19.90 FPS**（均 19/19s ≥10 FPS，`graphs=1`）、环廊实走 **18.31 FPS**，页面与控制台报错 0。[v8/v9 实装与前后实拍对照](../../../../.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/step3_holo_highpoly_walkthrough.md)

## 2026-12-02 一楼 H 方案柱侧棱纹壁灯、座侧全息点单、二楼统一金网护栏与 05 地板实装（待独立审查）

用户选定 Codex H 方案后，在 Blender 5.2.3 中用 bpy 脚本完成高模并接入 ForgeaX 0.6.0。候选包 `dist-r8-060-codexH-sconces-v5-20261202` 运行在 `http://localhost:64888/`；默认入口 64875 及既有发行包未改，未推送远端。

- **舞台**：四座全息塔和桥下细青色斜管已全部移除，舞台完全空出；背墙「天工引擎」字标、扇片和 DJ 台未改动。
- **一楼卡座**：6 组卡座对齐柱跨中心（z = -24.65 / -29.70 / -35.30）。柱侧共 12 盏 36 棱纹暖琥珀玻璃壁灯，每盏含青铜背板、双夹环和阶梯端帽。桌面抬至 0.690 m，与 28 只酒杯齐平。点单改为每组卡座近舞台一侧的悬挑扶手，扶手上方是旋转青色选单环和 4 枚洋红酒水微环，无落地支架。卡座顶暗槽光源原先在 3.655 m，被挑台层板挡住，已改为 3.32 m 处的纵向暖光条。
- **二楼**：黑宝石编织金网玻璃护栏从连桥转角延伸到东西侧廊全长，旧 RAIL_GAL_W/E 已退役（视觉和碰撞）。VIP 门头与上檐加暗铜遮光灯槽，粉红/冷蓝灯带统一改为暖金色。
- **地面**：灰白、红砖饰面统一为深色湿石材。按 05 基准重做镶嵌：前厅双青线、空心金菱形、桥下三重菱形、舞池青色四边框和双圈金色外框。
- **验证**：`tsc` 0 错；Vitest 31 个文件 / 72 个用例通过；`asset verify` 无未知资产。ordinary 四机位实测：主厅 16.36、后轮盘 15.49、前轮盘 15.28 FPS（均为 19/19 秒 ≥10 FPS，graphs=1）；环廊实走 13.79 FPS。5 个人工机位 0 报错。
- **已知遗留**：卡座背墙在景深与雾中仍有暖色光斑；壁灯点光源已降到 1.85，是否继续压暗待审查。尚未做独立视觉批评和移动锯齿四检查点复测。

[实装与对照报告](../../../../.gemini/antigravity/brain/9b2e7256-cb20-4d45-8b31-739923095ac5/codex_h_highpoly_implementation_walkthrough.md) · Blender 源：`afterlife-engine/art-source/stage-b-cyber/build_stage_b.py`、`build_hightech_booth.py`、`art-source/pdr-step2-sapphire-foyer/build_sapphire_foyer.py`

## 2026-12-02 一楼卡座可见灯具原型（待选型）

用户反馈上一轮藏光方案缺少可辨认的灯具。沿用西侧三组卡座视角完成两张候选：每跨一盏短吊杆横向棱镜灯，或每跨两侧各一支竖向玻璃壁灯。前者给桌面配光，后者侧照皮革与背墙。两图为设计预览，尚未在引擎内验证。[G 横向吊灯](../evidence/D189-phase2-ring/2026-12-02-Codex主厅原型图输出/G-一楼卡座-横向棱镜吊灯.png) · [H 柱侧壁灯](../evidence/D189-phase2-ring/2026-12-02-Codex主厅原型图输出/H-一楼卡座-柱侧玻璃壁灯.png)

灯具形态为本项目设计。线性光源与材质高光的关系参考 [CDPR 技术分享](https://doi.org/10.1145/3450623.3464630)，控制直视眩光参考 [ERCO Compar linear](https://www.erco.com/en_us/products/indoor/recessed-luminaires/compar-linear-6353/)。

## 2026-12-02 一楼卡座照明二次选型

弧形反光板与悬挑灯翼已被用户否决。以西侧三组卡座同机位重做两张原型，E 从挑台前沿向座位配光，F 从靠背后方向上擦墙。候选供选型，尚未进入场景制作。[E 原型](../evidence/D189-phase2-ring/2026-12-02-Codex主厅原型图输出/E-一楼卡座-挑台藏光.png) · [F 原型](../evidence/D189-phase2-ring/2026-12-02-Codex主厅原型图输出/F-一楼卡座-靠背洗墙.png)

## 2026-12-02 主厅建筑照明与全息装置原型（待选型）

依照 0.6.0 v4 输入截图和米制坐标完成两套、各三个视角。A 为桥柱迎宾与纵向双槽，B 为座侧点单与横向三槽。两套 05 同机位总览在原图上仅置换左右卡座立面，前厅地坪、舞池中央与舞台字标区域逐像素抽区对照一致。字标正式名称为「天工引擎」。本次交付为设计图，尚待用户选型。[六张原型图](../evidence/D189-phase2-ring/2026-12-02-Codex主厅原型图输出/)

# R8 0.6.0 `stageB-highpoly-v2` 候选包同机位复验（2026-12-02，阻塞 / 待修复）

已按 `docs/2026-12-01-反重力交接-移动锯齿与帧率.md` 对当前最新在运行候选包 `dist-r8-060-stageB-highpoly-v2-20261202`（端口 `64888`，281 文件 / 115 束 / 642.70 MB，清单 SHA-256 `f60c97e6...`，与作者工程当前 `dist/` 一致）完成静态校验、四检查点移动锯齿复测、镜球/筹码连帧检查、无侵入 `ordinary` 四机位帧率复验及 WebGPU `timings` 分项采样。默认入口 `打开夜总会主厅.command`（仍指向 `64875` `dist-original-hall-sapphire-r8-quality-perf5`，SHA-256 `4b9c4124...`）及既有改动均保留未动，未推送远端。

- **工程与资产校验**：`pnpm typecheck`（0 错）、21/21 宿主适配测试、31 文件 / 72 用例 Vitest 场景测试、`forgeax asset verify --json`（2,251 项资产、450 材质、0 未知资产）全部通过。
- **移动锯齿四检查点（1920×1080，SMAA 默认，曝光 0.84）**：桥面水平灯带由 12/01 退化态恢复并优于 `0.5.1` 基线（微转角 `4.65% -> 3.46%`，实走 `5.61% -> 4.49%`），右栏夹丝玻璃实走降 **92.8%**（`0.635% -> 0.045%`），轮盘数字圈降 **16.1%**，静止对照全为 `0.0%`；舞台镜球 17 帧（`0/17` 暗块）与后轮盘全息筹码 12 帧均完整无缺块。但因 `cyberA/stageB` 在桥底斜桁架下方及舞台顶棚新增 1–2 px 极细高亮度青白灯管，叠加 StageB 四根全息柱在舞池的强反光，**桥下左/右斜桁架跳变较基线恶化 +96.1% / +194.3%（实走 +63.1% / +144.2%）**，舞台天花灯带（`+34.8%`）、舞台前沿灯带（`+63.2%`）与左栏夹丝玻璃（微转角 `+99.4%`、实走 `+268.3%`）同步退化。
- **帧率复验与 GPU 耗时（`FrameReceipt.completed`，持续 10 FPS 未稳定达标）**：相较 `stageB-highpoly`（15.62–19.24 FPS），`stageB-highpoly-v2` 裕量收窄，本轮无侵入复验实测主厅 **11.17 FPS**（19/19s ≥10）、后轮盘 **10.55 FPS**（19/19s）、**前轮盘 9.51 FPS**（P50 104.74 ms，仅 10/19s ≥10）、**环廊实走 9.78 FPS**（P50 101.59 ms，7/9s ≥10），四机位 `uniqueGraphGenerations=1` 且 0 报错。WebGPU `timings` 采样显示全帧 GPU 区间并集从主厅 `31.13 ms` 增至后轮盘 `49.21 ms`、前轮盘 `66.23 ms`（`geometry+lighting+hzb` 并集达 `56.31 ms`），且提交到完成外仍有约 `47–64 ms` 帧间等待/Worker 开销。[复验报告](../evidence/D189-phase2-ring/2026-12-01-R8移动锯齿与十帧优化/2026-12-02-stageB-highpoly-v2复验/实机复验报告.md) · [三方像素放大对照](../evidence/D189-phase2-ring/2026-12-01-R8移动锯齿与十帧优化/2026-12-02-stageB-highpoly-v2复验/四检查点像素放大对照.png) · [ordinary 复验原始数据](../evidence/D189-phase2-ring/2026-12-01-R8移动锯齿与十帧优化/帧率实测/candidate-r8-060-stageB-highpoly-v2-recheck-ordinary.json) · [GPU 分项摘要](../evidence/D189-phase2-ring/2026-12-01-R8移动锯齿与十帧优化/2026-12-02-stageB-highpoly-v2复验/gpu-timings-semantic-summary.json)

# R8 移动锯齿修复与升级 ForgeaX 0.6.0 实机复验（2026-12-01，待独立审查）

已按交接规范在作者工程建立独立 `0.5.1` 对照包 `dist-r8-baseline-20261201`（`http://localhost:64882/`，SHA-256 `ba0f0fce...`），并依用户最新指令升级 `@forgeax/engine` 至 `0.6.0`、在项目层完成 SMAA 感知亮度边缘/192 像素长边搜索/多步对角折线抗锯齿、遗漏采样器与镜面粗糙度稳态保护、平面反射舞池视锥与静止节拍门控、矩形灯 LTC 提前退出及轮盘/舞台/遮挡零 `RenderGraph` 重建改造。`tsc --noEmit`（0 错）、70 项 Vitest 场景单测、21 项宿主适配单测与 `forgeax asset verify`（2,039 项资产）全部通过；候选包 `dist-r8-060-candidate-20261201`（309 文件，SHA-256 `dd38ecb7...`）已在 `http://localhost:64883/` 启动并打开 Chrome 供实测（保留 64875 等既有发行包，未推送远端）。

- **移动锯齿四检查点同机位复验（1920×1080，SMAA 默认）**：左/右栏夹丝玻璃实走跳变降幅 **25.8% / 78.6%**（微转角降 **14.4% / 31.4%**），桥下左/右斜桁架实走降 **11.9% / 17.1%**，舞台天花灯带微转角降 **32.2%**，轮盘数字圈降 **8.6%**，近景清晰无糊边；桥面水平灯带因 0.6.0 SMAA 前移至 pre-Tonemap HDR 阶段，跳变由 4.65% 升至 5.62%（已如实记录）。
- **预热后帧率实测（`FrameReceipt.completed`，持续 10 FPS 目标未达标）**：主厅 **3.58 FPS**（P50 317.31 / P95 340.00 ms，`graphs=1`），后轮盘 **3.76 FPS**（P50 239.24 / P95 332.20 ms，`graphs=1`），前轮盘 **3.88 FPS**（P50 258.99 / P95 336.00 ms，`graphs=1`），环廊实走 **3.32 FPS**（基线 2.98 FPS，+11.4%，P95 408.7→375.76 ms），浏览器错误 0。GPU 提交到完成仅 86.9–87.1 ms，稳态主要瓶颈仍在 0.6.0 Worker 主线程 JS 与 GC（152–230 ms/帧）。[实机验收报告](../evidence/D189-phase2-ring/2026-12-01-R8移动锯齿与十帧优化/实机验收报告.md) · [四检查点像素放大对照](../evidence/D189-phase2-ring/2026-12-01-R8移动锯齿与十帧优化/四检查点像素放大对照.png) · [0.6.0 帧率原始数据](../evidence/D189-phase2-ring/2026-12-01-R8移动锯齿与十帧优化/帧率实测/candidate-r8-060-ordinary.json)

# R8 移动锯齿与帧率交接反重力（2026-12-01）

Antigravity 的 AFTERIMAGE PDR 项目已关联 afterlife-engine 作者工程与 Cyberpunk 文档证据目录。[本机会话](http://127.0.0.1:62358/c/9b2e7256-cb20-4d45-8b31-739923095ac5) 已收到任务，发送后显示 Agent working。本轮优先复现桥栏、玻璃、灯带和轮盘的移动锯齿，再按相同画质测主厅与后轮盘的真实帧率，目标持续 10 FPS。候选改动和验收数据待回传。[制作交接与验收标准](2026-12-01-反重力交接-移动锯齿与帧率.md)

# R8 桌面验收版同步发布（2026-11-30）

GitHub 与 UGit 的 `main` 已分别回读确认为 `a4df4574` 和 `f5182e22`。两个仓库的发行目录一致，303 项运行文件已按清单核对。离线 HTML 为 805,258,122 字节，与桌面验收文件的 SHA-256 一致。发行目录同时保留了宣传封面和舞台、赌桌实拍。[GitHub 提交](https://github.com/Huanguangyuxin/Cyberpunk-PDR/commit/a4df4574e5eaae45f738bc74e5b0a9717f7c8adf) · [UGit 仓库](https://git.woa.com/arkliang/forgeax-cedar-forest)

# R8 动态特效修复版桌面 HTML（2026-11-30）

已将 64881 实机预览导出为桌面可独立打开的 HTML，文件为 805,258,122 字节。Chrome 从桌面文件断网冷启动后，已进入舞台和赌桌两个机位，缺失资源、外部请求及页面错误均为 0。单文件采用引擎内置的同线程纹理转码，以避免任务等待导致启动画面停留。[桌面文件校验及运行回执](../evidence/D189-phase2-ring/2026-11-30-动态特效黑块/桌面HTML验收/verify.json)

# R8 舞台与筹码动态黑块排查（2026-11-30）

暂停新包构建和默认启动器切换。项目适配层已修正运动模糊对静止背景的采样，舞台镜球暗块同机位由 53/214 帧降至 0/181 帧。两处赌桌已复查，玩家反馈的筹码缺块仍待复现。[连帧实拍及开关对照](../evidence/D189-phase2-ring/2026-11-30-动态特效黑块/复查.md)

# R8 阴影批次双队列实测（2026-11-30）

64875 上的独立窗口测试发现，后轮盘阴影选择每帧约 515 次加入、515 次移除。按反射捕获开关分开复用队列后，每帧变化由约 1,030 次降至约 1 次。正反机位合并结果为主厅 7.00→7.25 FPS，后轮盘 6.72→7.20 FPS。当前默认版为 64875，此结果属于候选方案的实机对照。[测量、源码差异与验证边界](../evidence/D189-phase2-ring/2026-11-30-R8批次更新实测/实测结论.md)

# R8 同画质逐帧分配修复（2026-11-30）

默认启动器已切至 [64875](http://127.0.0.1:64875/)，64874 已归档并保留对照入口。本版复用 SMAA 查找表和阴影变体，并延迟复制水面泡沫匹配使用的绘制清单。后轮盘三处合计的估计分配速率从 12.76 降至 1.41 MB/s。充分预热后引擎实际完成帧为主厅 7.17→7.41 FPS，后轮盘 6.58→6.68 FPS。持续十帧尚未达标。两机位静态画面独立复核通过。[同机位验收及分配数据](../evidence/D189-phase2-ring/2026-11-30-R8逐帧分配修复/实机验收.md)

# R8 同画质十帧复验（2026-11-30）

默认启动器已切换到 [64874](http://127.0.0.1:64874/)。新版复用等值的长标识和主视图绘制阶段，画质、资源及碰撞核对通过。引擎完成回执独立短测中，主厅 6.75→8.69 FPS，后轮盘 5.56→6.63 FPS。两轮普通模式四机位为 6.41–7.31 FPS，沿环廊实走为 9.88 FPS。持续十帧尚未达标。后轮盘的渲染线程短命分配与透明折射、反射开销是本轮测得的后续方向。[验收及原始测量](../evidence/D189-phase2-ring/2026-11-30-R8十帧复验/十帧验收.md)

# R8 默认版当前性能归因（2026-11-29）

主厅及后轮盘的渲染图在观测的 75 / 60 帧全部重建。两处 CPU 采样中内存回收约占 37%–39%。场景资格清单的长标识进入渲染图的两处字段，导致标识超过 440 万字符。已用同画质独立窗口区分诊断摘要和长标识的代价，默认发行仍为 64872。[诊断与两组单因素实测](../evidence/D189-phase2-ring/2026-11-28-R8等画质性能/当前版本瓶颈实测.md)

# R8 等画质帧率优化（2026-11-28）

默认启动器已切换到 64872。303 个发行文件校验通过。与之前的轮盘动态版相比，144 个二进制资源束和 24 份场景包描述的 SHA-256 逐项相同。工程类型检查、70 项场景测试、25 项宿主测试通过。[默认场景](http://127.0.0.1:64872/) · [正式包校验](../evidence/D189-phase2-ring/2026-11-28-R8等画质性能/诊断优化发行校验.json)

第一轮在项目的 ForgeaX 0.5.1 适配层复用同一代渲染列表的材质筛选结果和单成员索引集合；碰撞世界不含感应形状时跳过无结果的相交查询，继续发布步号和退出记录。第二轮对渲染图重建原因的诊断复用相邻帧已解析的描述，直接比较标量，对长字符串仅序列化显示所需的前缀。第一轮后桌采样中，四个诊断函数的自有样本合计约 22.6%，垃圾回收约 37.5%。这些比例属于第一候选。新旧诊断的原因计数、顺序与值预览经差分测试核对。

实机输出均为 1920×1080、SMAA、168 盏启用灯。各机位两轮合计，前轮盘 4.48→5.27 FPS，后轮盘 3.88→4.86，主厅 3.99→4.86，环廊 4.16→4.82。环廊沿同一路线实走 8.21 米为 5.08→6.51 FPS，进入 E01 感应门为 5.22→6.33。进门段 P95 单帧耗时约 218→227 毫秒，该短段的慢帧仍有波动。碰撞 283/283 就绪，侧墙阻挡和感应开门正常。两个版本的轮盘及舞台动画按各自时钟运行。原版在额外两次 CPU 诊断冷启动时超过握手期限；正式四机位采样及终版实走成功。[四机位实拍](../evidence/D189-phase2-ring/2026-11-28-R8等画质性能/终版四机位同条件画面对照.jpg) · [同条件帧时与画质](../evidence/D189-phase2-ring/2026-11-28-R8等画质性能/终版同条件结果.json) · [实走原始记录](../evidence/D189-phase2-ring/2026-11-28-R8等画质性能/终版行走/实机记录.json)

# R8 西前厅轮盘动态投影（2026-11-28）

[前桌动态结算](http://127.0.0.1:64870/?view=roulette-settlement) · [后桌动态结算](http://127.0.0.1:64870/?view=roulette-stage-side) · [新旧版同机位录像](../evidence/D189-phase2-ring/2026-11-28-R8轮盘动态投影/筹码动态同机位对照.mp4)

两桌沿用双零数字轮盘和累计面额。照宝石青的过渡币、独立到达与离开动作，以及材质点云和光束分色，分别制作了桌沿侧立成形、途中倾转、落格压平、从堆顶原位升起消隐。为适应当前实测帧率，每枚送出延长到 1.55 秒，收回为 0.78 秒。两桌共享两张动态发光纹理，币面随时间扫过青色点阵，投影扇上的细丝有冷暖色变化。金额牌离堆位更高并略微侧移。亮边比官方画册更偏蓝紫。[原作参数依据](../evidence/D189-phase2-ring/2026-11-28-R8宝石青数字轮盘/设计依据.md)

Chrome WebGPU 六机位复验，两桌完整录到第 5 枚落定后入账、堆顶清空。前桌加 125，后桌加 250。前后桌近景 HUD 分别为 3 和 4 FPS，与当前同机对照版相同。页面异常和失败资源请求均为 0。工程类型检查、70 项工程测试和 21 项宿主测试通过；正式包 303 个清单文件、144 个资源束。64869 静态投影版本已归档，启动器首选 64870。[实机记录](../evidence/D189-phase2-ring/2026-11-28-R8轮盘动态投影/交付版/实机记录.json) · [发行校验](../evidence/D189-phase2-ring/2026-11-28-R8轮盘动态投影/发行校验.json)

# R8 西前厅双零轮盘与全息筹码（2026-11-28）

[前桌俯视](http://127.0.0.1:64869/?view=roulette-board) · [后桌俯视](http://127.0.0.1:64869/?view=roulette-board-back) · [桌边看结算](http://127.0.0.1:64869/?view=roulette-settlement)

依据 CDPR 画册第 54 页和本地宝石青 99F 的筹码网格、桌面及投影资源，两张桌分别重做双零格、1–36 数字、外围下注标识和 38 格轮盘。蓝白透光币按原网格约 81 × 80 × 8.7 毫米制作。桌沿暖色投影扇、格面短叠和局部金额分开布置。每轮 5 枚飞抵外围下注位后，桌沿才入账。中间百家乐桌与原座椅核对一致。[设计依据](../evidence/D189-phase2-ring/2026-11-28-R8宝石青数字轮盘/设计依据.md) · [同机位前后对照](../evidence/D189-phase2-ring/2026-11-28-R8宝石青数字轮盘/轮盘同位改造对照.jpg)

修复了旧筹码废弃材质槽导致的冷启动失败，保留当前分面的材质索引，并对真实使用的空槽报错。默认入口实测碰撞 283/283 就绪，Chrome WebGPU 14 机位、页面及资源错误 0。两桌完整录到最后一枚落定和随后入账，前桌 1500→1625，后桌 4100→4350。极近东侧斜视时，前桌悬浮的 125 会与桌面白字及光晕重叠。机位读数 3.8–7 FPS。30 个测试套件 69 项通过，宿主测试 21 项通过。正式包 303 个文件、144 个资源束。旧包和首次试包已归档。[实机记录](../evidence/D189-phase2-ring/2026-11-28-R8宝石青数字轮盘/交付版/实机记录.json) · [发行清单校验](../evidence/D189-phase2-ring/2026-11-28-R8宝石青数字轮盘/发行校验.json)

# R8 西前厅轮盘筹码结算（2026-11-28）

本机启动器已切换至[第一人称入口](http://127.0.0.1:64867/)。[入口侧轮盘](http://127.0.0.1:64867/?view=roulette-settlement)与[舞台侧轮盘](http://127.0.0.1:64867/?view=roulette-stage-side)交替展示非交互结算。39 mm × 3.3 mm 的五枚筹码依次出槽、升起、叠落在烟玻璃上。最后一枚落定 0.44 秒后，桌沿四位金额屏更新。前桌每轮加 125，后桌加 250。已从两桌原模型中移除金柱、青光筒和旧底座，中间百家乐桌保留原状。[前桌实机录像](../evidence/D189-phase2-ring/2026-11-28-R8轮盘筹码结算/前轮盘连续实拍.mp4) · [落盘与金额对照](../evidence/D189-phase2-ring/2026-11-28-R8轮盘筹码结算/前轮盘桌沿与筹码.jpg)

首轮实机里筹码与旧铜镜片混在一起。第二轮单独关闭接盘点灯后，沙发上方的青色光斑消失。交付版采用原有 PBR 玻璃、按落盘枚数调节的局部预烘返光和独立青弧，额外场景灯为 0。排除筹码和发光弧后，玻璃本体从空盘至落定的净青色增量为前桌 6.8、后桌 6.2（255 级）。两桌实拍都在第五枚落定后才变更金额。从入口看前厅仍以暖金为主。Chrome WebGPU 六机位 HUD 5–6 FPS，283/283 碰撞体就绪，页面及资源响应错误 0。正式包 303 个清单文件、144 个资源束，SHA-256 为 `8fad4691a53804c9aa5cb639b5e1aaf99cfa22808e541e70ebc293d270b2c0b9`。旧版及两次中间样包已移入工程外归档。[引擎记录](../evidence/D189-phase2-ring/2026-11-28-R8轮盘筹码结算/交付版/实机记录.json) · [发行校验](../evidence/D189-phase2-ring/2026-11-28-R8轮盘筹码结算/发行校验.json)

# R8 主厅桥梁与二楼净空（2026-11-28）

本机启动器默认打开[第一人称首页](http://127.0.0.1:64864/)，也可从[桥下看舞台](http://127.0.0.1:64864/?view=under-bridge)或[二楼看台](http://127.0.0.1:64864/?view=redesign-gallery)验收。原 64863 东吧台版已归档。正式包 SHA-256 为 e966ed33cc3bc28ce8c0f305d7c7f8021efb8dbd412079b3c2c1f9f428f95bb6，清单 301 项、143 个资源束逐文件校验通过。引擎项目检查、类型检查、64 项场景测试以及 21 项宿主脚本测试通过。

两翼看台与桥面由 3.65 米升至 4.05 米；桥前中央下弦净高 2.93 → 3.33 米。相同的 1080p 机位下桥饰边上移 48 像素，舞台字标坐标稳定。两边楼梯各 24 级，每级高 16.875 厘米、深 29 厘米；楼梯顶平台处结构净高 2.35 米，局部灯槽下方净高 2.265 米。新版已在 ForgeaX 内用键盘走过桥面、两侧楼梯、栏杆边和一楼桥下。一次东侧至桥心的限时采样结束时仍在行走；另一次冷启动从东平台单次按键连续走过 38.45 米，到达西平台，脚底标高 4.0501 米。[独立验收记录](../evidence/D189-phase2-ring/2026-11-28-R8主厅桥梁抬高/独立验收.md) · [五组实机对照](../evidence/D189-phase2-ring/2026-11-28-R8主厅桥梁抬高/五组实机对照.jpg) · [双梯安装与测量](../evidence/D189-phase2-ring/2026-11-28-R8主厅桥梁抬高/双梯安装与测量.json)

# R8 东吧台近景模型与实物对焦（2026-11-28）

本机启动器现打开[第一人称首页](http://127.0.0.1:64863/)。东吧台六把旋转凳共用一只 11,364 三角形的游戏网格，Blender 母模有 13 个可编辑部件。座面、滚边、脚环与底盘按实物结构重建，沿用原坐高与碰撞。六盏乳白玻璃吊灯重做玻璃剖面、金属灯头及出线口。旧版已移至工程外的发行归档。新发行包已校验 301 个文件与 143 个资源束，较上一版增加约 215 KiB。类型检查、62 项场景测试与 21 项启动和渲染脚本测试通过。[吧凳制作](../evidence/D189-phase2-ring/2026-11-28-R8近景模型与画质/吧凳参考与制作.md) · [吊灯制作](../evidence/D189-phase2-ring/2026-11-28-R8近景模型与画质/吊灯参考与制作.md)

默认行走对焦 3 米，指定目标的展示机位按实际距离对焦。在 Chrome WebGPU、1920×1080、SMAA 条件下，仅改变灯罩对焦距离，灯缘过渡中位数从 2.49 像素收窄到 2.27 像素。五机位 HUD 帧率中位数有三处持平，人眼斜视和整排从 5 降至 4 FPS。近看金属立柱仍有局部亮斑。首页冷启动按 W 前进 0.65 米，正面遇凳停止，两凳间可通过。复测页面报错与资源请求失败均为零。首次采集窗口提前关闭，完整复测已归档。[同机位实拍](../evidence/D189-phase2-ring/2026-11-28-R8近景模型与画质/吧台同机位实拍对比.jpg) · [五机位测量](../evidence/D189-phase2-ring/2026-11-28-R8近景模型与画质/实机对照.json) · [景深测量](../evidence/D189-phase2-ring/2026-11-28-R8近景模型与画质/景深单变量.json)

# R8 前厅桥栏移动抗锯齿与画质菜单

前厅天桥的重复斜撑已清理，夹丝玻璃的蚀刻网格已调疏。默认第一人称、SMAA。正式包在 1920×1080 下，同机位微转时左右桁架强亮度跳变像素占比分别从 5.06% 降至 3.00%、从 4.68% 降至 2.82%。实际横移时分别从 8.20% 降至 5.39%、从 6.47% 降至 4.93%。玻璃细纹仍有轻微闪动，实测 5～6 FPS。[同机位独立验收](../evidence/D189-phase2-ring/2026-11-27-R8细线抗锯齿/正式包独立验收.md)

画质菜单明确显示「时间抗锯齿（TAA）」并保护缩写免受自动翻译。实机切换确认 TAA 和 SMAA 均进入对应渲染通道。类型检查和 62 项单元测试通过，发行清单 300 个文件校验通过。[菜单实测](../evidence/D189-phase2-ring/2026-11-27-R8细线抗锯齿/抗锯齿菜单实测.json) · [GitHub 提交](https://github.com/Huanguangyuxin/Cyberpunk-PDR/commit/a6e11c91a531d65a15b44265afdef4c76a31d321) · [本机入口](http://127.0.0.1:64862/)

# R8 默认以第一人称行走（2026-11-27）

本机启动器和仓库文档默认打开游戏首页。玩家出生在主厅入口，场景就绪后画布接收键盘输入。Chrome WebGPU 从首页冷启动，未点击、未切换机位，按 W 实测前进 0.75 米。相机为 FP_AISLE，SMAA 生效。实机记录：[首页键盘实走](../evidence/D189-phase2-ring/2026-11-27-R8默认第一人称/首页键盘实走.json)。[GitHub 提交](https://github.com/Huanguangyuxin/Cyberpunk-PDR/commit/decc2786dc14c56a75c722a62eac4ded39b382ed)。[本机可移动入口](http://127.0.0.1:64860/)。

# R8 仓库发行版默认画质、SMAA 与 VIP 包厢感应门（2026-11-27）

GitHub 主分支已核对为 [a5af23d](https://github.com/Huanguangyuxin/Cyberpunk-PDR/commit/a5af23defd45dac0688263608dd2de5c59e1c58b)。本机启动器与仓库发行包使用相同清单。300 个运行文件、143 个资源束逐项 SHA-256 通过，无缺失或额外文件。从 GitHub 独立下载新版启动页，与本机逐字节一致。[发行文件校验](../evidence/D189-phase2-ring/2026-11-27-R8全画质与VIP自动门/发行文件校验.json)

20 个可切换机位统一使用 SMAA，恢复默认也选中同一套画质。Chrome WebGPU 在苹果 M5 Pro 上输出 1920×1080，验收采到了 SMAA 的边缘、权重和混合三个 GPU 通道，以及屏幕空间反射和平面反射。右上面板显示全部 168 盏灯启用。现有矩形面光源与引擎实时 GI、世界空间光追反射互斥。动态分辨率需要 TAA 或 TSR。并排立体视图与平面反射互斥。前厅固定机位 18 次引擎 HUD 读数为 4～6 FPS，中位数 5 FPS。[正式验收](../evidence/D189-phase2-ring/2026-11-27-R8全画质与VIP自动门/正式验收/实机复核.json)

W01、W04、E01、E04 包厢门由第一人称玩家双向触发，离开感应区后延时 1.2 秒关门。实走中每扇门的两侧门叶各滑行 1.255 米并回位，W04 实测从室内折返、门线停留，以及关门中重新进入。正门继续使用 F 键。类型检查、62 项工程测试和 6 项渲染脚本测试通过。[四门实走记录](../evidence/D189-phase2-ring/2026-11-27-R8全画质与VIP自动门/正式验收/实机复核.json)

# D189 R8 后吧字牌、墙面灯带、AFTERIMAGE 启动图与移动锯齿（2026-11-27）

GitHub 的 `main` 已发布此验收版，可运行发行目录为 `Engine_Workspace/afterlife-engine/dist`。远端提交已回读核对，274 个 Git LFS 对象上传完成。使用空缓存从 GitHub 重新下载了原始海报和启动入口，两者 SHA-256 与本机一致。[发布提交](https://github.com/Huanguangyuxin/Cyberpunk-PDR/commit/8c4bee9dae37246645abbe1770e0aa2a17c2aa3f) · [AFTERIMAGE 宣传图原件](https://github.com/Huanguangyuxin/Cyberpunk-PDR/blob/8c4bee9dae37246645abbe1770e0aa2a17c2aa3f/Deliverables/R8-AFTERIMAGE/AFTERIMAGE.png)

用户已对照[吧台正面实机截图](../evidence/D189-phase2-ring/2026-11-27-R8移动闪烁/用户验收_吧台正面.png)确认这版通过，作为吧台灯光与字牌位置的验收基线。默认启动器切到 `dist-original-hall-sapphire-r8-afterimage-sign`，本机正式预览端口 64857。清单含 300 个文件、143 个资源束，逐项校验通过。上一正式版及本轮中间验收版已移至工程外的发行归档。

吧台后墙的 AFTERIMAGE 文字与双轮廓整体下移 0.96 米。专用正面验收机位 `bar-wall-sign` 同框展示上方灯槽、字牌和铜檐。原灯光预算把吧台东墙的一段洗墙灯与正门灯合并，实际光轴朝向不同。新版恢复整段东墙的真实照明。后吧四格酒柜新增一体琥珀灯罩，客区可见的 26 毫米灯面绕过四角，16 格内的反光强度从 0.67 提至 0.76。原有几何与贴图保留。启动画面采用用户提供的 AFTERIMAGE 海报，完整呈现片名和天工标志，进度显示在右下。首帧就绪后加载画面退出，游戏内左上操作说明已移除。实机验证了画质面板、碰撞就绪和第一人称移动。[启动及操作验收](../evidence/D189-phase2-ring/2026-11-27-R8移动闪烁/启动及操作验收.json) · [灯圈四角与遮挡](../evidence/D189-phase2-ring/2026-11-27-R8移动闪烁/后吧墙面闭合灯带核验.json)

原生 TAA 在抽查的 66 个渲染帧中均有执行。前厅地砖接缝与桥底细构件已做源头修复，默认沿用 720p TAA。相同侧移路线的地面亮度跳变面积从 2.17% 降至 1.71%，桥底从 12.88% 降至 10.00%，远距离斜边仍有轻微台阶。[采样和实拍对照](../evidence/D189-phase2-ring/2026-11-27-R8移动闪烁/移动锯齿排查与复验.md)

# D189 R8 舞台天花灯带、闪烁与运行帧率（2026-11-27）

舞台顶板原位新增两组各五条暖色灯带。依据宝石青 99F 原场景与 Lizzy 演出灯光作者实拍，采用分组、长短错落的亮线，保留中轴镜球及天工标。左右各五条为 PDR 的设计。两盏台翼蓝灯复用原有光源，挂在台口桁架上，光轴落在舞池两侧。舞台前方（含前厅和桥）82,708 个三角的全部顶点通道及材质与本轮防闪基线一致。[设计依据及参考图](../evidence/D189-phase2-ring/2026-11-27-R8稳定性与帧率/宝石青舞台顶光核对.md)

同一轮修复了顶板漏缝、16 处门槛铜嵌条交叠、重叠栏板玻璃及远景的地坪细线采样。60 项场景测试、6 项引擎适配回归及类型检查通过。原 R8 的引擎 Worker 在固定机位采样中约 75% 的时间用于垃圾回收。单独复用相同的材质绑定声明后，该函数的临时分配从 24.36 降到 0.04 MiB/s，整体帧率仍低。[采样记录](../evidence/D189-phase2-ring/2026-11-27-R8稳定性与帧率/基线实测与内存归因.md)

上一版在引擎画面中仍呈平灯片。按用户纠正的方向，十盏灯具的中心实际从进深 40.60 移到 39.20 米，向舞池前移 1.40 米。旧灯面已由五组可编辑实物构件取代，最长灯伸出台沿 0.53 米，最终出货网格回读合计 66,876 个灯具三角，采用五套灯具材质。前移高模正式包已封装，298 项文件与 143 个资源束均已逐项验证。Chrome Metal 正式舞台机位可辨两排灯的立体外壳、斜格栅和透光分仓，场景三角回读与安装尺寸吻合。灯组采用每组中间最长的原有排列，实景较生成稿紧凑、灯色较淡。[最终方向与灯具设计](../evidence/D189-phase2-ring/2026-11-27-R8稳定性与帧率/舞台台口前移高模灯具方案.png)

默认主厅启动器现指向 `dist-original-hall-sapphire-r8-apron`，端口 64849。原 R8 与中途平灯验证包已移入工程外归档。正式包同机位记录原版中位 3 FPS、新版 13 FPS（11–13）；1440×810 窗口，实际绘制尺寸从 1600×900 调至 1280×720。固定取景 12 帧中，原天花缝高对比跳变面积从 4.05% 到 0%。桁架细斜杆亮边尚有局部跳点。九个美术机位及键盘慢摇无浏览器错误。[正式实拍对照](../evidence/D189-phase2-ring/2026-11-27-R8稳定性与帧率/after-apron/台口灯具前后实拍.jpg) · [引擎实测与边界](../evidence/D189-phase2-ring/2026-11-27-R8稳定性与帧率/正式实机复核.md)

# D189 R8 前厅与主厅墙面、地坪、吊顶装修（2026-11-27）

前厅按 R7 原位改造。赌场暖铜扇墙包含 15 根放射铜肋和半圆铜盘。门框采用烟黑折边拉丝金属和内沿香槟铜线。主顶由 54 块烟棕钛板、两道外围浅跌级和六处齐平风口构成，三个旋压黄铜覆盆对准原吊灯。前厅沿现有石板、门槛和双道金属嵌条原位调整粗糙度与法线，主厅保留舞池照明和局部反光。

当前前厅作者模型里的赌桌及座椅、卡座、吊灯、地台、桥架及栏杆已与 R7 正式包逐部件比对，顶点、纹理坐标、法线和按材质分组的三角面一致。封闭楼梯的后加扶手已经拆除。正式版 16 个浏览器机位无错误，场景碰撞就绪 283/283，退役物件仍在绘制的数量为零。首次西梯自动行走偏离路线；保留原回执后从第一人称入口重新按世界坐标校正方向，两侧分别从地面到达 3.65 米平台，再返回至 0.012 米。前厅部分地面的暖反光比概念图明显，部分顶板细缝较亮。多窗口验收时正式版 HUD 约 2–3 FPS，本次只验装修与通行。

默认启动器已切到 64841 的 R8。298 个发行文件含 143 个资源束，逐项大小与 SHA-256 校验一致，正式目录无清单外文件。78 个历史发行目录已移到运行工程外并核对归档索引。类型检查及 56 项场景测试通过。[正式实机与行走回执](../evidence/D189-phase2-ring/2026-11-27-R8前厅与主厅墙顶/after/receipt.json) · [发行核验](../evidence/D189-phase2-ring/2026-11-27-R8前厅与主厅墙顶/dist-verified.json) · [定稿依据与实机预检](../evidence/D189-phase2-ring/2026-11-27-R8前厅与主厅墙顶/独立空间与美术复核.md)

# D189 R7 黑宝石（宝石青）前厅改造：无立柱钢筋桁架横桥 + 西侧赌博区重构 + 正门南墙升级 · 2026-11-27

- **基线与约束**：严格基于 R6-bugfix（恢复后的 11:00 原主厅 + R4 宝石青调色 + R5 28块走廊浮雕 + R6 Step 1 高模与走廊灯光 + 前厅地板红砖/青色缝线修复）进行前厅改造，未修改既有封版目录与 `play-engine.command`；全程严格遵循黑宝石（宝石青）官方设计板，不引用旧酒红概念图。
- **核心 3D 资产与运行时集成**：
  - 可编辑 Blender 5.2 源文件：`art-source/pdr-step2-sapphire-foyer/build_sapphire_foyer.py` → `PDR-Step2-Sapphire-Foyer.blend` → 正式导入 `assets/PDR-Step2-Sapphire-Foyer.glb`（9 组模块化高模、62,194 tris、18 套材质、25 张落盘重载 PBR 分层贴图，全数验证非空白、法线单位且切线正交）。
  - **无立柱钢筋桁架横桥（`SF_BRIDGE_TRUSS` + `SF_BRIDGE_BALUSTRADE`）**：彻底撤除桥下 4 根立柱（隐藏并退役 `ARCH_PYLONS`、`Bridge portal pier`、`Portal lintel`、旧桥底托架/灯槽、旧护栏，并在 `ARCH_COLUMNS` 中精确裁剪 `z > -22.62` 仅移除桥边 2 根立柱、同步更新 `hallCollisionSources` 消除隐形墙，同时裁剪 `WB018_BASE_LED_LINES` 桥下白圈），保留 `ARCH_UPPER_DECK`（`y = 3.65 m`）二层完整可行走面；改为跨距 27 m 的锻钢/钢筋 Warren 桁架 + 底部交叉拉杆 + 两侧墙体悬臂斜撑支座 + 黑宝石古铜包边与发光金网蚀刻玻璃栏杆。
  - **西侧黑宝石高额赌博区重构（`SF_CASINO_PLINTH` + `SF_CASINO_FEATURE_WALL` + `SF_CASINO_BANQUETTE` + `SF_CASINO_TABLES` + `SF_CASINO_CHANDELIERS`）**：退役旧 `PDR/P2R_CLUB_*`、旧 `Portrait lounge plinth` / 粉色灯箱及西侧旧球灯；新建两级 0.12 m 发光黑曜石金纹大理石台阶 + Art-Deco 几何地毯地台、翡翠金纹大理石 13 肋 3D 古铜放射太阳拱主墙 + 黑曜石浮雕壁柱 + 竖棱水晶壁灯、6 跨酒红菱格软包靠墙长椅、3 张绿绒黑曜石豪华赌桌（2 张 3D 旋铜轮盘 + 1 张百家乐筹码台 + 12 把弧背软包餐椅 + 3D 半透明青蓝全息数据柱与发光金筹码堆）以及 3 盏 4 层六角水晶杆大吊灯，完全避让西侧平层门洞。
  - **黑宝石 `AFTERIMAGE` 正门门廊与南墙升级（`SF_ENTRANCE_PORTAL` + `SF_SOUTH_FOYER_WALL`）**：退役旧 `PDR/INNER_DOOR_FRAME`、平贴灰百叶及南/西侧红砖护墙，完整保留可开合双扇玻璃门（`PDR/INNER_DOOR_W/E`）与 2.20 m 净宽，换装黑曜石/翡翠大理石门廊、背光 `AFTERIMAGE` 门楣牌匾、真景深百叶回风口与平齐深钢格栅地垫。
  - 灯光对齐：`assets/pdr-club-lighting.ts` 对齐西侧两盏大吊灯（`PDR_CASINO_FIRST/SECOND`），并在 256 灯簇状配置后挂载 5 组定向建筑补光（`PDR_SF_BRIDGE_TRUSS_GLOW_W/E`、`PDR_SF_CASINO_WALL_GRAZE`、`PDR_SF_FOYER_CHANDELIER`、`PDR_SF_PORTAL_WASH`）。
- **验证与封版**：
  - `pnpm run typecheck` 0 错误；`pnpm exec vitest run assets/__tests__` 23/23 文件（53/53 用例）通过（含新增 `pdr-step2-sapphire-foyer.test.ts`）。
  - 正式 WebGPU 封版：`dist-original-hall-sapphire-r7-foyer`（251 项产物、0 缺失，`forgeax-dist.json` SHA-256 `aa1cfa8a583869f1b58e306057c43796ba1a2d9a48a5d150fd1d8e37d4d88c0e`）。
  - 实时 Chrome WebGPU 验证：`http://localhost:64833/?view=walk-gallery`，`consoleErrors=0`、`pageErrors=0`、碰撞 `283/283` 就绪（4 组新实体碰撞全部注册，13 组旧立柱/旧赌场碰撞全部退役）。同机位前后实拍与校验报告归档在 `evidence/D189-phase2-ring/2026-11-27-R7-黑宝石前厅桥与赌场改造/`。状态：待独立审查 / 用户视觉确认。

# D189 二楼局部洗墙、四面下沉舞池 · 2026-11-18

实际使用内置 ChatGPT Image，输入为旧版二楼实拍与七层地狱二楼看台参考；概念图和原始提示词归档在 evidence/D189-sunken-gallery。四个原 VIP 灯位重新分配为上层看台灯槽，3.2 米射程配合公共侧新设菱形墙板。曝光、天光和其余灯位沿用上版。

原大厅地板和补片切开 11.16 × 12.20 米洞口，中央成品面降至 −0.30 米，四面共用转角收边的两级台阶和金属窄口，小砖铺至四周。6.08 米洗墙光源对应上沿灯槽；两组桌岛移到池前角平地。使用实际三角网格与项目 Rapier 胶囊参数离线验证四向下降、上升，均经过中间踏面并回到外围地面，记录见 four-way-collision.json。56 项测试和 TypeScript 检查通过，ForgeaX 浏览器构建 dist-gallery-basin 清单 SHA-256 为 0923d650d5b9106d637db84f9333e0ca4279d6b46fd5ca7fd69ed841fd91663d。

原二楼机位、侧墙近景和池口实拍均为 184/184 碰撞就绪。独立读图确认墙面分格、软包纹理和窗框可读，顶棚、廊道仍暗；四边转角与池底倒影可见。台阶立面比设计图亮。附加斜俯视机位首次启动超时，已另用独立 Chrome 会话核验并保留二楼侧墙机位 http://localhost:64693/?view=gallery-wall-wash 。实拍与当前打开窗口截图在 evidence/D189-sunken-gallery。本地修改。

# D189 主厅整体重设计 · 七层舞池（2026-11-18）

按设计文档的空间轴线调整六组圆桌与随桌杯具、十八把餐椅及前厅/主厅卡座。新增桥下门框、两翼背光钢架、一二楼分格软包墙和实际错缝玄武岩、防滑钢踏板构件。Blender 作者源和生成脚本位于 UGit D189 引擎子工程 art-source/hall-redesign。地面的七种着色贡献分别为板芯、嵌缝、蛋壳光涂层、磨破露底、踩踏抛光、污膜、水膜。七层为着色器实现口径，未作逐层单独截图。

首轮实拍发现板边白框与踏板偏白。已收窄边缘磨损，调整板缝底色、钢板与凸筋亮度；侧墙增加菱形压线，新增桥框和舞台钢架碰撞。最终构件的索引顶点法线、切线点积绝对值最大约 0.0002。导入器重导时发生新增子资源 GUID 冲突，已为本轮新包重建清单并恢复场景引用。正式构建 dist-hall-seven-layer，146 项，清单 SHA-256 5c379117de447c1fc3bdd1509be587ec3acd67f35ad9c6e004017cec32c97b98。场景类型检查及 56 项测试通过。

Chrome 实机 http://localhost:64692/?view=redesign-hall ，当前保留总览窗口。五个设计机位均观察到 181/181 碰撞就绪，另记录回入口与前移画面。最终截图在 evidence/D189-redesign/final。独立图审确认双翼桌岛与中央轴线、舞台钢斜撑、侧砖错缝、踏板凸纹与紧固件、软包墙、板面倒影分区可辨。二层较暗，远看墙板逐组对应仍难辨，左束蓝光遮淡局部踏步。本地工作副本。

# D189 地面分层与分区混铺 · 2026-11-18

七层地狱主厅 Blender 大块黑板有七个材质层。D189 上一工作版舞池着色为基础陶瓷与区域湿膜，颜色、法线、ORM 是前者的贴图通道。新版本增加脚步抛光与污膜遮罩响应；舞池左右各插入一条 1.2 × 8.4 米细模数玄武岩，入口两处各加 1.8 × 0.3 米防滑钢踏板。入口前景原有错缝砖与舞池外缘细边。改动仅本地。

正式浏览器构建 dist-floor-layers 共 143 项，清单 SHA-256 763399e68f879b96c3110b4c50c0ef4c208a89240b124574f2367ad33ad46569。类型检查、56 项测试通过。旧 Chrome 标签页握手超时，独立 Chrome 前台窗口完成同机位采集，新旧各两图位于 evidence/D189-floor-layers。当前预览 http://localhost:64690/?view=material-trial-floor 。独立视觉复核确认侧带和横插板能辨别，倒影在插板上中断；细分缝与踏板金属质感仍偏弱，动态闪烁未验证。

# D189 本地更新 · 七层地狱主厅配光（2026-11-18）

只读加载七层地狱主厅重建 Blender 文件并对照其 Cycles 舞台图。D189 调整前厅矩形灯、舞池聚光、吧台与桌灯、装饰灯材质和舞台动态色。两只摇头灯分别照向台口两翼，侧喷雾散射降低。ForgeaX 0.5.0 浏览器构建 dist-seven-halls 共 143 项，清单 SHA-256 为 4770ec66c8c06dc685ff15851d595be3e0e8d5d9b33572a8960b662fbe62718d。类型检查与 56 项场景测试通过。

Chrome 本地预览 http://localhost:64689/?view=stage-mirror-ball 。实机记录见 evidence/D189-seven-hells（旧舞台与楼梯对照见 evidence/D189-glass-light）。独立视觉复核确认三个机位的冷暖分区和舞台招牌可读；左侧蓝雾仍冲淡最近两级踏步，近侧卡座踢脚偏白，楼梯中段玻璃仍偏浅紫灰。仅本轮配光有限复核，动态灯截图相位不同，玻璃厚边待验。本地工作副本。

### 2026-11-18 · 七层地狱主厅局部还原巡检

目标工程为工作区的 `七层地狱-原版主厅重建/forgeax-hall`。与原厅范围筛选清单核对，6,774 个保留实例按源节点名与数量匹配。原 Blender 实拍确认西侧白花板应为菱形隔网。29 处网格改用实体网孔；舞台吊架增加两组与原钢梁相交的吊索锚固，三组酒柜及其他区域共 31 件道具归位。源文件回读、Blender 原图、ForgeaX 修前机位与当前构建记录在同工程的 `移植/hall-light-touch/full-audit/`；ForgeaX 浏览器版构建成功，原地址实际复拍舞池、二楼、楼梯、卡座、吧台与吊架。独立读图确认白色团纹消失，左右吊索可追到顶梁。与 Blender 原版相比网丝仍略粗、偏灰紫。酒瓶落板以逐件几何回读为据，远景不能逐件判定。 本版硬件实机巡检 11 步通过，包括步行登台、下台、灯光开关和重新加载，控制台与页面异常为零。

# D189 本地更新 · 分区配光与玻璃（2026-11-18）

ForgeaX 0.5.0 更新预览 http://localhost:64688/?view=stairs 。UGit 作者工程内修改建筑栏板、门玻璃和近景杯壁材质，以及环境补光、前厅长灯、吧台、舞池和雾的权重。正式浏览器构建 143 项，清单 SHA-256 为 67e0a6001e240e8d2a12419edccfdcfe31fc3a394f88e3742500a04b3ae51bc0，输出 dist-glass-light。TypeScript 和 56 项场景测试通过。直接运行无过滤 Vitest 还收集了 SDK skills 中的示例、依赖仓库源码的测试；其中 34 个套件失败，已单独按 assets 范围验证项目测试。

Chrome 原版 / 新版楼梯与舞台对照见 evidence/D189-glass-light 的四张截图。两处新版 HUD 均为 176/176。楼梯墙砖、横梁的紫偏收敛，仍有几块栏板迎光偏乳灰。舞台背景明显变暗，扫光交叠仍会照白局部招牌；舞台两张截图的灯光相位不同。杯壁和门玻璃尚无单独近景验收。改动为本地工作副本。

# 2026-11-18 · D189 本机浏览器预览

UGit 工作副本的 D189 使用锁定的 ForgeaX 0.5.0 完成本机浏览器构建，共 143 个文件。Chrome 已在 http://localhost:64687/?view=stage-mirror-ball 显示舞台镜面球、Engine 0.5.0 与 176/176 碰撞就绪。dist/forgeax-dist.json 的 SHA-256 为 54c7edfa930f6a888890bec0be1bda61f5317d6c039473c5b45eaf7c34d08f9f。用户指定使用浏览器，废弃 Studio 已移入废纸篓。已核对并将两个本地 Deliverables 目录内的四份 D122 HTML 与四份配套校验文件移入废纸篓。

# 2026-11-17 · UGit 最新工程已拉取

- 通过已登录的 UGit 更新现有 `UGit_Upload/forgeax-cedar-forest` 工作副本。远端抓取结果、`origin/main` 与本地 `main` 均为 `647a800501aea815578f38f63e0a4a90d01f3562`，从 `0fc1abd4` 快进 5 个提交；1,245 个变更路径均在 `Cyberpunk-PDR-2026-11-02/`。
- PDR 目录干净；1,370 个 Git LFS 文件全部落盘且大小一致，327 个本轮变动的 LFS 文件 SHA-256 均匹配。仓库其余 131 项既有状态不变。本次仅拉取，未推送、未覆盖 `Cyberpunk/` 作者工作树、未运行场景。
- PDR 作者源更新至 D189（`3c5f1a20`）；通用单 HTML 仍是历史 D122。另有独立的 `Lizzie-Bar-ForgeAX/` 漫游归档，远端最新提交调整其默认启动到 1,549 采样点版。

# 本机旧版本清理（2026-11-17）

- D123 的 `history/D123-archive-generated-copies` 下 7 套误拷贝构建（41,153 文件）重新逐字节核对原 `game/dist-*` 后移入废纸篓；原构建仍在。旧 `Engine_Workspace/afterlife-engine/.forgeax/ddc` 属可重建派生缓存，也移入废纸篓；活动 `Engine_Optics_019/game` 的缓存保留。桌面重复的 D115 HTML 已移走，工程 D115 回滚包保留。
- 清理后 D122 HTML、实时构建清单、场景和地毯 GLB 的哈希匹配已交付基线。没有修改 UGit。这次只移入废纸篓，未清空；路径与验证见 `Engine_Optics_019/evidence/cleanup-2026-11-17-review.json`。D124 Blender 材质研究没有被清理，仍未渲染。

# D123 当前D122版本已上传UGit（2026-11-10，真实远端已核验）

最终远端main、本地HEAD/origin/main及最新FETCH_HEAD均为 **0fc1abd4a8cd7b1b300caabc181fcd11d37129dc**（发布回执小提交），包含场景载荷 **a4951d19afde649bd135d45023de5a7c42ef9d22**。已核该远端提交中HTML/广告GLB/地毯GLB的LFS OID与实际交付SHA一致，Cyberpunk目录干净、其它131项状态不变；最终证据D123-final-remote-verified.json。上传任务完成，不再继续推送。

- 发布载荷提交 a4951d19afde649bd135d45023de5a7c42ef9d22 已通过已登录UGit正常push main:main成功；随后重新检查更新/FETCH_HEAD真实返回同一main SHA，本地HEAD/origin/main一致。目标 https://git.woa.com/arkliang/forgeax-cedar-forest，目录Cyberpunk-PDR-2026-11-02。235文件新提交，连同此前未上传D115基线47c55487，相对旧远端1674个差异路径全部在Cyberpunk目录；另外131项状态逐字节未变，载荷提交后本目录干净。
- LFS新增指针445个/4346852348字节，实际UGit推送耗时879.951s；最后观察440/445后Git完成，正常LFS hook完成才进入成功Git push。没有强推/改远端/读取导出客户端凭据；CLI仍缺认证，UGit实际现有账号快捷登录完成传输。实际回执Engine_Optics_019/evidence/D123-ugit-upload-receipt.json和D123-remote-payload-verified.json；后续发布记录小提交只更新文档回执，不改变已验证源/HTML。
- 当前含D121广告主GLB de9722ae、D122地毯bb889be0与可编辑Blender/PBR及实际有限图审。单HTML200618565B/SHA ef7a15388d735944b8841d97057a03e76cbb935d9cf83fbf6e8db0553fc00be0，157内置资产；新专名D122与通用HTML/归档同字节，旧D115专名保留，未改桌面旧副本。原CLI Worker打包冲突已用原有0.4.18隔离修补CLI解决，未换引擎或场景。Chrome实际HTTP打开归档同文件、193/193、W行走/键盘转向、重载后再次进入/输入均观察，末次取回error日志空；file协议被浏览器策略拒绝，未绕过，离线双击/零网络未验证。HTTP验证图和结构回执随包。
- 同步误带的7个dist-*目录/41153副本已逐哈希核对原源一致且未跟踪，移到本机history/D123-archive-generated-copies，不进提交。原有失败/历史源在本机保留；不上传node_modules/临时缓存/Key。打包后现有64096预览两个实际manifest已与磁盘exact，不因发布升级地毯C122-05/P2或全馆光学的验收状态。

# D122 地毯绒面修正已接入（2026-11-10，实际有限独立图审完成）

- 旧Engine近景的强亮双描边与颗粒印花被用户重新否定，本轮重做为低对比断菱染纱、摄影对应纤维+独立毛束微normal/高粗糙/克制sheen；保干燥与原软边、669㎡覆盖/4VIP/布局/灯光雾湿域/人体193碰撞/D121广告。它是密实短绒近似，极近仍偏扁卷纤维，不能称逐丝蓬松长毛或全部毛绒问题已关闭。
- 实际Blender5.2.3源 artwork/D122-carpet-pile/source/D122-carpet-pile.blend SHA8a50d11693f52a9bc31404607d0cbb4ae61f0f0b8427baf1a223a02b68bda34c；Cycles近/斜与R5实际Engine detail/bar/edge/soft-boundary/eye164图均已查看。实际GLB bb889be009ec5a39618591f4f67893f0105cc181b203c1c1225be4e529a5c1ed；421284tri/引用mesh18335730字节与旧exact，三图2K/2K/1K共36MiB不增。只改地毯GLB，原19sourceKey GUID/12节点变换保持，六body上表面毫米nap起伏；下表面不变/水平包络差<1mm，所有引用NTUV有限/单位/正交；主D121de9722ae及其它asset/运行TS exact。
- 正式import-r5/verify-r5、project check与build-r5成功。运行预览 http://localhost:64096/?view=carpet-front-west ，原source眼高1.64m；当前forgeax-dist SHA44eccedf7702f068e1c868ae086eda8cafb94116e157b7aadcedc58339a43414、pack-index afdc08fb0ac377226ce5a48525d5f518543b5af6e8c866beb8dcd0365c01ba18。193/193就绪、键盘选机位/R回门口/W/D行走/键盘转向观察成功；F仅用于非物理观察相机退到真实软硬边界，不冒称人体路测。所看HUD12–23FPS为瞬时观察，未观察低于10，不签全馆性能基准。已恢复自然视口并同页reload成功，R/W行走/键盘转向再次实际观察，图D122-R5-reload-input.png、final-reload-input-ui.txt；无新dev verify/RHI tape，静态host不提供recorder。
- 独立批评已实际看Engine近/低斜/吧台/真实软硬交界，有限确认旧亮线收敛、整片近白和新增黑丝问题关闭、成簇短绒可辨。1.64m图已完成独立有限复核，报告review/r5-engine-review.md及r5-engine-evidence.json已保存；中景织花可辨，单根微丝不可分辨。只拍了一段近直软边，不签所有圆角/逐丝轮廓；既有吧台/舞台过曝和D121浅白块归属未由本轮修复。previews/D122-R5-Engine-standing.png只是入口硬地，不能当作织物站立证据；eye164才是标准源眼高。
- 首版UV退化、packed图reload仍旧图、过宽sheen泛白均保留并修正；R4追加197144细丝tri在实际Engine触发asset-budget-exceeded，R5移除该低收益新增几何，非提高SDK预算。旧静态host曾mesh体1075607B/新R4应1562951B不匹配，保证据后同端口重启；R5新HTTP与dist1075607B/SHA exact。早期未就绪连接错误页data URL被策略阻止，未绕过；新正常localhost标签继续。失败与历史均在artwork/D122-carpet-pile/history、inputs、previews。旧D115 HTML仍保留，未新打包/未提交推送Git。

# D121 高清未来广告已接入真实 ForgeaX（2026-11-10，实际运行与有限独立图审完成）

- 实调 gpt-6-astra 文本调用 HTTP200，返回同模型名、2572token；图片由 image_gen 另行实际生成，不能称 Astra 直接生图。首批复古稿被用户否决，完整留在 history/rejected-retro，未进入场景。当前按原作商业广告研究改为鲜亮全彩人物/商品/义体/神经娱乐/鞋类等8款，并补现代拼贴。用户最新要求少量做旧：局部浅折痕/纸边磨哑与极少墨色磨损，保鲜亮画面，不泛黄、不重脏。
- 三组图集/四个目标材质已实际 Blender5.2.3 建源、Cycles样板与GLB导出，再正式导入原主资产。源 artwork/D121-raster-materials/source/D121-photographic-ad-materials.blend；最终主GLB de9722ae1bd819fbebb0c6abec0170d04e8dec80d9363bf8c77672349ff7b98d。原生单图887×1774、拼贴1254²；母图3520²/2352×1764为技术拼合，运行基色原2K级，不冒称AI原生4K。数据图作者高分辨率保留，运行6张512²共6MiB，微法线与粗糙度存在不等于近景磨损已充分可见。
- 实际 Engine 四视角已出图：previews/D121-Engine-walk-near.png、D121-Engine-C05-full.png、D121-Engine-C03-bar.png、D121-Engine-wall-front.png；均在 artwork/D121-raster-materials 下。raw manifest 3b537e42e3cf35ca90cdd09787fa4fbb6e01ade89b738b4162512a868b5c7461。用户预览 http://localhost:64096/?view=wall-front。启动后193/193碰撞就绪；已实际按键换机位、回门口、行走和键盘转向；HUD约18–23FPS仅瞬时观察。鼠标锁定有浏览器拒绝警告，不能签锁定环视通过。同页重载后实际恢复出图、193/193，并重新R回门口/W行走/左右及抬头键盘转向；新增D121-Engine-reload-input.png与final-near.png。重载后HUD14–23FPS为瞬时观察，不是性能基准。
- 保持性回执 final-preservation.json：仅主GLB及其meta改变，原几何/UV/NT/节点变换/原405 sourceKey GUID稳定，新增6数据图身份；全部其他资产/运行TS exact，布局/灯光/地毯/地面/雾/控制未改。旧D115单HTML85e161ff仍保留，未打新HTML、未同步或推送Ugit。独立源/图集审查已修一处小字；review/d121-engine-art-review.md有限确认现代广告与近景主标题实际可辨、没有复古回退。浅折痕/纤维与远景小字未充分证明，多处浅白矩形E03归属待核，不能签实际Engine全部alpha无白底。历史D115-front-west图已能见部分浅白块，但不据此关闭所有E03。既有背柜过曝与全馆光学未在本轮修复/验收。
- 已完成 asset verify、project check、正式import与project build。旧Corepack错找pnpm.cjs，实际同版12.10.1官方native经局部PATH使用，未改全局配置。Sandbox Blender崩溃、预览脚本World缺失、失败dev启动、首次60MiB数据引发asset-budget-exceeded全部保留。60→6MiB修复后重build，旧静态host仍发旧16MiB数据造成asset-dependency-failed；实际HTTP长度/SHA对照确认，重启同一64096官方preview后新1MiB数据与dist exact，场景成功出图。失败/修复证据在inputs及previews，未修改SDK或预算，未获取新RHI tape。

# D120 Key只读查询：模型目录200；额度与详细资料403（历史只读阶段）

用户本轮提供Key后实际查询指定HTTPS代理；未保存/回显Key，仅当前进程使用。2026-11-10T02:53:18Z，/v1/models为HTTP200，返回auto、claude-opus-5-5、deepseek-v4-1-flash、gpt-6-astra。/key/info和/model/info均HTTP403，未取得额度/价格/上下文，未返回request-id。不推断403原因、不重试、不发起收费生成/素材上传；模型生成权限与质量仍待实际任务验证。脱敏回执Engine_Optics_019/evidence/D120-proxy-readonly-check.json。当前Key不持久化供后续自动使用；D115及本地提交47c55487均不改，未推送。

# D118/D119 指南整理与本地提交（此前离线阶段记录）

用户已粘贴LiteLLM Proxy指南正文，完成基于该文本的学习与项目适配：docs/LITELLM_PROXY.md保留端点、模型发现、资料/余额、文本、COS临时URL、Seedance显式登记、Claude Code示例和协议缺项；AGENTS与Cursor规则指向该文档。此前未完整读到原网页的事实不变。tools/llm_proxy.py已建立无密钥调用入口，语法/help及9类离线检查通过：缺Key零请求、根目录/v1路径、目录后文本、未知模型阻止、提示词Key拦截、显式multipart、HTTP错误脱敏/不重试、拒绝重定向与未知端点；回执Engine_Optics_019/evidence/D118-proxy-offline-check.json。仅使用模拟传输与假Key；未提供Key，本轮没有联网鉴权/目录/价格/余额/生成验证，不宣称接通多媒介或更新场景。D115 HTML/材质/灯光保持。

用户选择“暂时只保留本地提交”，D115提交47c55487722907425c034918a6a74901f4edc96e保留，不再推送/重试认证。历史失败记录保留，远端未更新不再列作本轮必须解决的阻塞。新指南与工具仅保存在主项目，未自行另作提交。

# D117 D115已恢复并本地提交（历史推送失败；现按D119暂停远端）

用户否决D116，制作与验收停止；活动版本为上一版D115。D116前25项作者输入已全部逐项恢复/确认exact，主GLB f3cd4f39、原材质/诊断文案/405身份恢复。通用/桌面与D115版本HTML同SHA85e161ff291036b2baaf3df20496add0493520f2aad419484506ed575756170c；实际HTTP页面已重新打开D115，193/193/HUD17，旧科技板撤下。正式source build成功，本地raw runtime已按D115重建；新raw指纹4b01bdbb1cde2193e020081a3a306c32be6e9c7761a8319fc6d973f9fc21b26d不冒称旧041b或HTMLplayer。D116源/图/HTML在本机留历史，不是待继续制作；独立有限图审不覆盖用户美术否决。

历史上传范围仅现有Ugit的Cyberpunk-PDR-2026-11-02子目录。现有归档为D115，限定子目录本地提交47c55487722907425c034918a6a74901f4edc96e已完成（1454文件），未带其它项目131项改动。此前HTTPS认证无可用凭据，fetch与push失败（push exit128/could not read Username）；未上传，见D117-rollback与D117-ugit-upload-receipt。最新D119选择本地保留，已停止远端任务，不继续要求登录。指南已由用户粘贴补全，实际学习/接入状态见顶部D118。

# D116 历史科技铺板（用户否决；已按D117中止）

D115基线HTML85e161ff/raw041b97ce已冻结history/D116-before-tech-floor。父级负责实际反射ON/OFF/金属玻璃酒液检查与串行引擎集成；DCC制作者仅artwork/D116-tech-floor，制作M_FLOOR_TILE/M_DANCE_TILE原生UV科技铺板PBR，不改地毯/上层/光源/布局。源反射能力及独立最终视觉各自审查，暂无D116模型/新引擎通过，不把D115图当新材质图。

D116当前真实反射基线已完成4图（evidence/D116-before-floor-on/off、glass-metal、liquid），同D115 raw041b/ok/fatalnull/console-page0。floor-reflection-a同机位SSR OFF使柱/霓虹的可识别倒影消失，而直接灯光宽高光仍在，未拿舞台相位不同的全图差定量。楼梯玻璃后景/灯形与金属亮边可见；酒液强角宽高光、径向扇纹/前杯过白仍见，不签全部光学。独立baseline报告D116-review-baseline-reflection与只读source-audit区分actual像素/配置：SSR24m/.62上限，三probe ONCE；5hero有限双stage折射源码，旧singleLayer/read标签不能据此说全无外折射；当前caustic install已停用，纹理存在不等启用。本轮无新RHI tape，不套旧probe readiness。

科技板安全范围已按真实引用确认：M_FLOOR_TILE→ARCH_FLOOR_SLAB prim0；M_DANCE_TILE→ARCH_DANCE_FLOOR/ARCH_FLOOR_PATCHES prim0，上层WB015两种材质不改。原floor UV周期2.4m（地毯1.2m不能混用）。R1通道板过像普通暗矩形砖，仅微小机械点不足辨识，已反馈R2局部非居中检修轮廓/切角/夹片/短槽，至少65%连续光滑主体，非全板电路或发光贴花。6张2K图预算不增。当前无D116导入/新版运行通过，暂留D115用户页在进入菜单以单owner采集。

D116 R2 材料源已冻结并正式导入：source/D116-tech-floor-r2.blend SHAf1ee20a9990caf1bdd94941e7e95c10cd8d3e3e62a410b644a421817ff7d1ba6；两材料库45c4ef5cff677d5147afcefa7a0ae1eea622fea60bc210a4bfe7e3d7834e051c；候选主GLB70d42845b8669a81acbc25166f50078ed4723096c76dc2b624a810c8726ffd68。6个原image entry原位换payload，不增168图表，405 source-key/GUID全部稳定，nativeFloorInputs不改即可接入原Surface。6张2K共96MiB增量0、几何/UV/NT/TRS/全部材质JSON保持；候选独立保持性复核进行中。主体连续反射工作目标有切角检修板/固定点/短槽/原创装配码，源R1保留。仅更正wetFloor/liquidMotion过时检查文案与注释，非液体光学修复；19项其它保护文件hash exact。typecheck/project check/import通过，正在package；暂无新科技板实际Engine图，不签新通过。

# D115 一楼连续铺毯已接入（2026-11-09，有限独立复核）

- 按最新用户范围取代旧“吧内/侧区不铺”：一楼前厅、桥下、深厅两翼连片铺毯，包含内吧地坪/工作台下方。保完整中央发光主道、桥下中轴、湿舞池反射核心、舞台与楼梯；两条局部30cm硬带留软硬节奏，不横断整翼。实际三角底面净669.014019792㎡/2连续翼/40设备扣岛，内吧20.5875㎡与北接入1.875㎡全部覆盖，属于该净面积子集而非叠层。轮廓由实际低位三角union/扣岛生成，不以台面整AABB排除工桌下地面；家具/建筑未移动。
- 可编辑源 `Engine_Optics_019/artwork/D115-ground-floor-carpet/source/D115-ground-floor-carpet.blend` SHA798108186934cfea859453161a036157ac219503ed945ce7c120a3ee373adb4c；正式最终 `exports/D115-ground-floor-carpet-final.glb` SHA07a7fab4420dc89930f2c3d61ea747e4119ab425ea02bba347957dccba93f588。复用D114原创30cm织花/CC0摄影纤维/1.2mUV、短绒起伏及内收圆角渐薄软边；2材质3图36MiB exact不新增，12mesh（新地面4+原VIP8）/421284tri，少于原429500。有限纤维不是长毛逐丝模拟。数据平面previews/D115-soft-hard-floor-plan.png是源分区，不冒称渲染。
- `D115-spatial-review`独立实际三角复核有限通过：2翼/40洞/面积与内吧、UV/N/T/索引有效、无退化；二楼8节点几何/属性/UV/N/T/索引/材质/世界变换与D114逐值exact。结构安装净距最小约25.248mm；BAR_COUNTER_L真实808–811为12mm柜金属框脚，局部0.000296997㎡正常压毯，与6工桌脚同类例外，未声称绝对零交。保护区边界约1µm导出噪声，去10µm边带后0，不改建筑追浮点噪声。
- 首导出d625543e仅2个上层TANGENT scalar重算差.0001000166，首package主动取消exit130并保记录；最终仅回填原2float/5bytes，其余新地面/JSON exact，脚本/首GLB/诊断保留。沿用作者资产PDR_Carpets_D113/Scene GUID，15共同source-key/GUID原样，现19有效key。正式import已知retired-overrides问题按基线逐值确认后仅删26条退役自动materialSlots再reimport，不改SDK、不换工程。首operation-history路径EPERM按明确hint设置本地operations后成功。typecheck/project check/import/package通过；13项原场景/灯光/湿/控制/配置保护hash exact，32灯/193碰撞/人体/原9机位保留。
- 6新机位实际Engine图+东前延长2图在evidence/D115-engine-*，均同raw manifest041b97ce93e7f21062210be6c5aadfc7598f2e4fbb7e9c0f46fa1b46d9ed9977，ok/fatalnull/console-page0。`D115-visual-review.md`独立有限通过连续覆盖含内吧、中心硬湿分区、干花纹短绒；桥图被前景霓虹柱遮半幅，只作局部证据；低斜旧pose现位于新毯内，主要证明纤维而非完整鼻边。不能拿这些签全馆/全部光学或逐毛发。
- 原生1600×1000早期HUD16/13后出现7–8FPS，真实低帧保留且已披露；关闭旧临时IAB预览、用户确认关旧Chrome场景后，同源同机位延长至frame400/571、间15秒见10/12FPS。性能余量有限，未宣称全场性能通过或根因彻底证明，不靠关材质/灯光/后处理换分。总几何实际略减、图预算不增；若用户后续持续低于10，需针对同负载定位，不再盲加几何。
- 最终HTML `Deliverables/Cyberpunk-PDR-D115.html` 162310701B/SHA85e161ff291036b2baaf3df20496add0493520f2aad419484506ed575756170c，157资源，player manifest ae7ba90cd3977ce48874da74ab3153dd4510fab3d5ba1714e05aab573c2390a0与raw分开。通用和桌面同字节，旧D114与首失败保留。实际HTTP IAB4首启/W900+700/兼容鼠标转向、reload再进入/W700已观察，193/193；自然551×940视口HUD12–24，最后17，非性能基准。已保留可操作用户页 http://127.0.0.1:53681/Cyberpunk-PDR-D115.html 。D115直接file模式未测，不绕先前策略；初次native采集中未按进入按钮的菜单超时提示保记录，reload立即进入后成功，不伪称Engine崩溃或修复SDK。见D115-html-ui/receipt。
- 最终本地Ugit同步以D115-local-copy为准，未add/commit/push远端。RHI沿用已记录桥接阻塞，本轮无新tape。旧舞台/背柜过曝、完整液体折射/焦散和全馆工业方向问题不因铺毯关闭；接续按实际用户反馈。

# D114 大面积花纹短绒与柔边已接入（2026-11-09，有限独立复核）

- 用户否定D113窄毯/平板材质，并追加“边缘不能是方块”。已将吧台客区由约9.92㎡窄毯改为约56.047㎡连续L形大毯，涵盖实际6吧凳及HTABLE_E1..4四站桌。其它16处保位置和占用包络，允许小内切软圆角；4VIP、前厅卡座/深厅桌组共17毯。中轴硬面、楼梯/门/员工操作面和中央湿舞池留空，家具/建筑未移动。
- 唯一当前真实Blender源 `Engine_Optics_019/artwork/D114-plush-carpet/source/D114-plush-carpet-edge-r2.blend` SHA573d3251e529af54cdd86c2c1cf6c3312f5b20219218ad853edd76e3ff2ccf5e；导出 `exports/D114-plush-carpet-edge-r2.glb` SHA4223cc08e99bfe64abc16e6d51ad3cd30ba62e303033f2901d729ce3c79cdd91；manifest59da822c。原创30cm梅紫/灰粉几何织花融合Poly Haven Dirty Carpet（Rohit Seervi/CC0）的摄影纤维、GL法线/ARM/16bit高度，官方MD5/SHA核验；.6m照片两次→1.2m物理UV周期，不直接套棕绿、不把染色区域涂平。3图36MiB（基色/法线2K、ORM1K），非金属/无自发光/无湿膜，原生Standard sheen。
- 约13mm主体/有限细弯绒丝与照片高度微起伏，45mm内收圆角、28mm渐薄弧面到约.9mm鼻边、窄圆织物收边，去掉厚直盒侧壁。34节点/429500tri/351764索引顶点。`D114-edge-r2-spatial-review.md`独立实际三角复核：L形底面56.046805㎡；角半径约45mm、鼻厚约.90mm、U口净距约25mm，东VIP实际基层+.006且底净距~1.5mm、全部局部完成层<25mm；UV/N/T有效，PBRJSON及3图相对摄影R1 exact。盆/家具脚原压毯接触不误报建筑柱穿毯。不是全场连续碰撞回归。
- 更新同一作者资产 `game/assets/PDR_Carpets_D113.glb`，没有另换工程/引擎。Scene/2材质/3图/采样共7GUID沿用D113，旧18平面模板网格改为34新绒面网格；R1→柔边R2全部41个source-key/GUID完全稳定。正式asset import无unsupportedExtension；sourceOverrides原重导入残留18已退役网格声明造成首package失败，已保存坏meta/日志、仅删除与基线相同的失效materialSlots后正式reimport；不改SDK/不改构建输出。D113四VIP灯带/32灯、原三GLB/meta、曝光/后处理、干湿域、人体/193碰撞/控制原样保留，见D114-preservation。
- 六张同源真实Engine图 `evidence/D114-engine-*`（wide/detail/edge/VIP-W1/chairs/bands-off），raw manifest e1f074e306c355a5a09d9e35cfe9529b389447b82a7fc599f83a499ecac4a06c，均ok/fatalnull/console-page0。`D114-visual-review.md`独立有限通过：大范围覆盖/中景花纹、近景密实短绒、圆角渐薄软边、干燥非镜面身份；同机位主灯带OFF显著变暗，确认真实照明响应。detail/edge的.22/.18m是材质检查相机，非站眼；原1.64m人眼和9机位保留。VIP新图仅W1可见侧毯，其余3房不借该图作逐房视觉通过。不签长毛逐丝/全馆美术/全部动态光学。
- HTML `Deliverables/Cyberpunk-PDR-D114.html` 163388541B、SHA6b0ded08049f635969395618bfa3779d85bb5b34231a22a7a66d457a5a106b51，157内嵌资源；player manifest a6aa50e8a6b3bb8e965abc8ba490826126900887305f6af3288589e6569b2f73与raw分开。通用/桌面已同字节，旧D113保留。实际新HTML通过本机HTTP在可见IAB出图、W900ms行走/兼容鼠标转向、reload后再进入/W650ms/再转向均观察成功，193/193；IAB4已保留给用户。D114直接file://未作通过声明，D113先前file控制超时/策略阻断仍是历史事实，没有绕过。D114-html-ui与receipt记录范围。
- HUD原生检查机位约15–19FPS，551×940 IAB约18–21FPS，均为瞬时观察非性能基准；未观察到本轮所看机位低于10FPS。project check/typecheck/import/package通过，保既有锁文件不同步警告不盲装依赖。RHI沿用前轮已记录的桥接阻塞，本轮无新tape，不将图像复核冒称GPU绑定验收。
- 平板/黑刺等失败DCC候选、R1厚边及导入冲突均保留于artwork/D114-plush-carpet/history和history/D114-*，过程恢复点在D114-progress-inflight。最终本地Ugit同步见D114-local-copy，未提交/推送远端。舞台强白束、背柜过曝、地面整体工业风格、完整酒液/玻璃折射与焦散等旧问题不因本轮关闭；接续以用户实际反馈为准，不扩大为全馆终验。

# D113 包厢灯带与分区地毯已接入（2026-11-09，有限画面复核；重载待验证）

- 四VIP壳体顶灯实际slot13被误映为.22软灯泡donor，W1/E1缺配套原生照明；原位置高度本身正确。仅四顶条改专用粉色6.5自发光，四房同位置Rect辐亮度650，L15/28保room2、原两个8cd牌后Point名额L31/32转给room1。实际源合计16Rect+16Spot=32；其它28灯、全局曝光/环境/Bloom、舞台LED本体不变，无新增悬空点光。原生颜色/强度、cd与Rect辐亮度分开记账。
- Blender5.2.3 CLI真实源 `Engine_Optics_019/artwork/D113-carpet/source/D113-carpet-r2.blend` SHA b4d8f484135bbbe92daa4502b4a0b9bff3d541b0de939adb869261bad8db5e67；GLB ba6b3ad634b27bbd09aedc86106fe202a1e5c3963fa8705d23aebed573bc0336。17毯：吧台客用1、4VIP、前厅卡座桌区6、深厅普通桌椅6；34节点/2188tri，2材质3图36MiB（基色/法线2K、ORM1K）。自有暗炭蓝短绒方案、非原作专有图案；独立干燥高粗糙材质、薄包边，不挂湿膜，不铺楼梯/主要通道/中央湿舞池。独立新scene GUID 01a1bf45-9bff-7c0d-8252-4118f704fe14已正式import并追加原assetRoots，未替换旧三GLB身份。
- R1独立空间审查发现4柱相交与东VIP6mm嵌板高差，失败保留；R2四处U形裁口约25mm柱净距、东两毯局部+6mm且底距实际基层1.5mm，其余11块世界三角exact。`D113-carpet-spatial-review.md`三角有限复核关闭C01/C02，不等于全场连续碰撞回归。原3GLB/meta、家具建筑/人体/上层抬升、湿地、后处理、193碰撞/控制源码不变；薄面沿用原地坪支撑。
- 八张同源真实Engine图 `evidence/D113-v2-*`：四房、吧台、桌椅及W1直射OFF/自发光OFF；raw manifest d8a44534dc1858cce56fd1a40c4420d6908b22e43705c35f45166c5c187b2034，均ok/fatalnull/console-page0。独立 `D113-visual-review.md`有限通过四顶条亮芯/Bloom及局部照射、吧台/桌椅毯实际落位/干燥/包边。OFF作用分离成立。织物细纤维/短绒中景仍弱，VIP大部分毯面被沙发挡住，未签全部织物或原作精确还原。
- 最终HTML `Deliverables/Cyberpunk-PDR-D113.html`，150642125B，SHA af425c066a95ce6f0a6154743c85179c534df1f0abebdf36ce763ca579315fac；player manifest 1b67250264229188defb525d515c90522e12932151531724d0c4c7b2c438cfd0与raw分开，157内嵌资源。通用/桌面已同字节。实际Chrome file://首次出图、W900ms行走、Escape后的兼容鼠标环视均观察成功，193/193，HUD23–25FPS为瞬时观察非基准。**同文件重载的UI观察两次30s超时；库存恢复后页面连接器拒绝file://协议，未绕过，重载/重载后输入保持待验证。** 见D113-html-ui/receipt，不写全部交付验收通过。
- project check/typecheck/正式import/package通过（保既有node_modules-lockfile不同步警告，未盲装依赖）。首包漏assetRoot造成pack-output-reference-missing；补正式meta入口。首室内书签漏HUD列表导致画面仍入口，已退回保留；将书签改为单一共享源后重包，当前8图才是正确新源。RHI旧owner失联/一次干净启动超时，无tape，错误保留并停止，未改SDK核心。过程恢复点和失败在D113-progress-inflight、history/D113-*及feedback。
- 本地Ugit副本同步结果见D113-local-copy；本轮不提交/推送远端。既存地面工业风格/大镜面、背柜过曝、舞台白束/雾遮挡、低面数道具、完整玻璃酒液折射/焦散等不因本轮关闭。下一步优先用户对当前画面的反馈、织物近景细节与重载阻塞的合规恢复，不能借旧通过冒充本轮缺项。

# D112 迭代版已运行；工业地面风格仍待改进（2026-11-09）

- 真实Blender工业R2源 `Engine_Optics_019/artwork/D112-industrial-floor-r2/source/D112-industrial-floor-r2.blend`，SHA `20cc56a36d95c4d614e540737533676a08fb31b291f696a277e3f3e9a8849d47`；库 `ec8f92ea899185babd0c128926bed0843729190765164187bc86c176cf2ddcc7`，运行派生库 `e33f627c5d1ea624db957835e2bf9faa027d99f299d78685eef4210d24770497`。四块非金属暗炭蓝防滑涂层/复合板，普通60×30cm、舞池60cm、2.2mm弱缝，主体r≈.41/稀疏磨亮≈.31/粗缝≈.85；R2非目标36 exact（含两墙specular .35）。原几何/UV/法线/node/405+37+21源键GUID身份不变。
- 4K母图保留，运行2K基色/法线/ORM、法线重归一；正式公开Standard Surface保原生UV0细节与UV1宏湿度分离，修掉粗世界图重采样造成的细节损失。原湿域/雾域、布局、原9机位、193碰撞/第一人称保留；不是完整两层水膜光路。8条前厅实际Rect辐亮度1500→825，其余24灯、位置/颜色、曝光/Bloom/环境保持。
- 6张同源真实Engine图 `Engine_Optics_019/evidence/D112-r2-*`，raw manifest `2afe4bf4948155a859a805b6b6b2b5e9382fa2c2d721319c80f782a0b3e99a91`，均ok、fatal null、console/page错误0。墙面灯带OFF、首候选墙镜面OFF/旧灯量对照支持实际漫反射和灯具照射；SSR OFF时可辨倒影减少，不把动态射灯相位差当反射亮度量化。
- 独立 `D112-material-review.md` 有限关闭旧宽双格/云斑/刻意斜线，确认墙面受光；**工业风格只部分改善**，入口/深厅仍有大块连续镜面与紫亮面、区域差异不足。少量短黑痕根因未明；不能签“丽姿地面还原/全部光学通过”。下一步优先区域材料区分、克制反光与包房地毯，不继续用提高分辨率代替设计。
- 包房地毯仅研究，尚未铺入。`References/D112-carpet/` 保存两张开发者原作图、哈希与观察边界：卡座通道六角硬面/关门走廊中央暗条带可确认，包房内地毯近景未核实。另记录Poly Haven Dirty Carpet和ambientCG Carpet002作为独立CC0纤维/磨耗制作参考，不能称原作素材。用户要求的包房地毯作为独立干燥织物分区继续设计。
- 新HTML `Deliverables/Cyberpunk-PDR-D112.html`，139,644,667B，SHA `4a5d288659af42abec03293d33506604ea6f17f727c36a997706e7f756ade5c6`，player manifest `0600189578221d6684cdbc63abccd507b4e7722f8a4ef7b87bf7d08c88a3718d`；与raw分开。桌面/通用已同SHA。实际Chrome **file://桌面新版** 出图、W行走、退出锁定后的兼容鼠标环视和同文件重载再输入均观察成功，193/193，HUD23–25FPS为瞬时观察非性能基准；锁定相对鼠标运动未单独证明。`D112-html-ui.json`/`D112-receipt.json` 记录实际范围；HTTP页只停在进入按钮，未冒称同样进入验证。
- 保留旧版、首候选、1GiB内容超限启动失败与两次明确构建错误。RHI recorder本轮未成功bridge/tape，错误保留、未改SDK。低模道具、舞台白束/雾遮挡、背柜过曝、完整玻璃酒液折射/焦散和全场运动SSR仍未由本轮解决。Ugit本地同步以 `D112-local-copy.json` 为准，本轮不提交推送远端。

### D112 过程记录（以下“进行中/待验证”为当时恢复点，当前状态以上方为准）

最新恢复点：2K运行profile已成功出真实Engine近景，193/193就绪、console/page错误0。宽双格/云斑消失，但首候选仍泛用粉紫釉砖，未判工业风格完成；图/HTML/源均保留。wall-front及同机位镜面OFF/主灯带OFF/旧1500辐亮度图已实际查看，支持墙主要由漫反射与真实灯带照射表达，不是新增一张纹理就称开启漫反射。工业R2真实Blender源20cc56a3/库ec8f92ea、非目标36 exact（含两墙.35）、导入身份/几何不变，类型检查通过，正在打包。包房地毯已补查开发者原作图，References/D112-carpet记录来源和边界；尚未制作地毯。

用户指出D111仍显贴图感且墙漫反射不足，重开实际质量问题。D111资产/运行源/HTML冻结于 `Engine_Optics_019/history/D112-before-material-repaint`。DCC独立只写 `artwork/D112-tile-repaint/`，重绘四砖；父级处理公开材质/采样和墙面诊断，另只读Agent核正确API。不让多Agent写同一源。发现现有湿地脚本把2.4m周期fine normal/ORM逐点采样至29x45m的1024x2048世界图，单texel约22–28mm，毫米砖缝/细节存在混叠风险；目前是源码事实/待GPU证实，不声称已修或已定位全部原因。通用/桌面仍D111，尚无D112图。

D112制作/集成恢复点：DCC source `b618aff30896acf3a9ad1d33ee0d916281161eca8a9d3abce20a4d942b3ef92b` /库 `b8f512b7a8dc3f70069c8abfacdba188565089e6f3e98c9a52fd6adff6ef2e11` 冻结在 `artwork/D112-tile-repaint/`。四砖4K基色/法线+2K ORM重绘，3mm缝、无云斑斜擦线；两墙仅specularFactor .35，其余摄影贴图/参数保留。正式导入3GLB，405/37/21源键GUID与几何/UV/法线/node不变。

公开Standard Surface候选已接原Pack正常cook/GUID通路，Shader六sample：UV0四原生纹理+UV1宏湿度/水膜，GPU按UV0粗糙度保护砂浆，未用会使Forward-only并丢SSR的clearcoat方案。原湿域/Probe/SSR配置/几何/193碰撞保留；前厅8条Rect源辐亮度候选1500→825，其它24灯/位置/颜色/曝光/Bloom/环境不动；墙specular0仅诊断，不是成品。类型检查与生产factory六资产/三pass返回通过，未等于GPU通过。正式包初次upper sourceKey非法、第二次WGSL保留字macro错误，均已按明确错误修作者代码并保日志；当前新包编译中、无D112实际图。RHI诊断live始终starting/reloading/无bridge且无作者源变化，保证据后停止，本轮无tape/无RHI绑定验收，不冒称成功。

D112追加：用户新近景指出宽边框/细网格叠加与云斑、整体不像原作地板，作为当前仍需实际对照的问题，不因4K重绘宣布关闭。父级重新查看原开发者R11/R12：地面暗、材质区分/细图案与边界有层次，不能把“赛博朋克”简化成粉白大方砖。首次正式包9ba0ca78真实native启动报asset-budget-exceeded，无实际场景图；证据D112-tile-detail/run.json及失败HTML已保留。只读核查主scene纹理body即1046.184MiB超默认1GiB，非GPU/mip预算；运行派生四砖base/normal2K、ORM2K省384MiB，4KDCC/库不动，native2.4mUV约1.17mm/texel。新runtime库118d25cc、正式导入identity405/37/21及几何/UV不变，正在重包；不改SDK预算、不把该失败当成材质通过。

# D111 瓷砖与墙面精修已接入（2026-11-09，R3有限复核）

- 真实Blender5.2.3源 `Engine_Optics_019/artwork/D111-tile-wall/source/D111-tile-wall-r3.blend`，SHA `2e90b5b5591e04375524f836b29a06448288626f3ce28351703685ce789b39c1`；材质库 `D111-material-library-r3.glb` SHA `91fec5a22f8452e150710468107bcc8a974a93abdb19055a629ad40b15fe8069`。没有新DCC效果图冒充Engine；通道板仅为贴图检查。40材质/116图名字顺序稳定。
- 瓷砖保原UV及约30cm普通砖/60cm舞池砖，基色/法线局部2K、ORM1K；补釉粒、稀疏发丝擦痕和少量边缘磨耗，主体r≈.321，原粗砂浆/AO/metal保留。D110釉面光泽、前厅干地/原深厅湿膜保留。
- R1六张实际图中墙面仍素且明处出现重复矩形涂刷块，独立W01退回；源/库/HTML/实图及 `D111-tile-wall-review.md` 均保留。R2均匀豹点亦被退回，原5图和报告保留。R3只改两墙，采用Poly Haven官方Blue Plaster Weathered PBR（Amal Kumar/CC0，2m实际范围），保真实剥落/裂纹与对应GL法线/ARM；仅整体暗炭蓝校色，normalScale=.65，移除R2缩放/程序斑点。原始文件官方MD5及SHA已验证，参考与许可在references/polyhaven。非墙38相对R1像素/参数exact（含四砖），最初非目标34相对D110保持。
- 正式导入3GLB，405/37/21 sourceKey→GUID保持；几何BIN/accessor/UV/法线/node不变。32灯、曝光/Bloom/环境、湿地/层级脚本byte-identical；193碰撞/原9机位/人体/第一人称保留，只增4个表面观察书签。project check/typecheck与实际导入检查通过，无SDK修改。
- R3实际4张Engine图在 `evidence/D111-r3-*`，共同raw manifest `a432f040c108f1ac268fe351a255c9ef059c797537e27a5bacfc3f269b0593b1`，均ok/fatalnull/console-page0；侧墙/包间/瓷砖近景/入口均实际查看；R2的wall-close被家具遮挡，保留但不用于墙纹理通过。独立有限结论见 `D111-r3-tile-wall-review.md`；不能把暗图或新参数单独当改善通过，也不扩大为照片级/全馆光学通过。
- 最终HTML `152,871,093B`，SHA `1cb9a7764fc171fb371a003c6e0ec5a97b78b8e079301cb1cf0cd5bbadb93052`，player manifest `03a99cf1149c03d3c6dac61d93b36a422e3482e09dfe6f449e7517c6325d7780` 与raw分开。`Deliverables/Cyberpunk-PDR-D111.html` 为同字节入口，R3专名及D110/失败R1/R2保留；通用/桌面与本地Ugit同步按 `D111-delivery-copies.json` / `D111-local-copy.json`。
- 实际Chrome打开最终HTML并观察W行走/鼠标转向、193/193，重载后再次进入/输入有效，见 `D111-html-ui.json`。预览 `http://127.0.0.1:53681/Cyberpunk-PDR-D111.html`；file://与跨机未验。FPS只作HUD观察，不是性能基准。本轮未提交/推送远端。
- 完整回执 `D111-receipt.json`。暗角仍会压低细节可读性；背柜/灯面过曝、舞台白束、低面数道具及完整多层折射/焦散未由本轮解决。

# D110 材质受光交互已纠正（2026-11-09，本轮有限验收）

- 用户已授权纠正D109过哑/反射淡出。真实Blender源 `Engine_Optics_019/artwork/D110-material-response/source/D110-material-response.blend`，SHA `552a8a6bbceabee5fead0aec10fece5e6a3e20cff1e46294635c415b2b25b8a7`；库SHA `16169d411f85e1a446b6c0fb56fdec99bc849d70b198d5545ad14465cf522e5a`。40材质中17项有限修正，其他23项保留；所有基色/AO/金属通道/extensions均不变，图名/顺序稳定。未用概念图或DCC效果图替代引擎。
- 地砖为有釉面光泽的非金属陶瓷砖，主体r≈.32；粗砂浆/崩边.8–.95逐像素保留，恢复有用微法线。漆钢r≈.22，裸钢r≈.26/m≈.92，覆膜桌面r≈.30；粗墙、软垫、橡胶和客用暗台面.18未跟着镜面化。
- 移除前厅.58–.65强制哑光下限，尊重DCC粗糙度（最低.24）；SSR maxRoughness=.62，从.496开始淡出，粗砖缝/粗墙仍排除。原湿域与水膜r.09–.115保持，前厅仍无湿膜/雾；没有把全馆湿化。灯光/曝光/Bloom/环境光、布局/尺度/193碰撞/第一人称保留，32灯不变，无SDK改动。
- 正式导入3GLB，原全部sourceKey→GUID保持（405/37/21），原几何BIN/accessor/UV/法线/node数据不变。原D109源/HTML与此次导出失败证据保留于history；不重置用户文件。
- 8个真实Engine观察：地砖双视角、桌椅双视角、入口、二层、酒水及同地面机位灯带OFF；全部capture ok/fatalnull/console-page error0，共同raw manifest `aded8af750ac3bc12a2feef74c901fbe0769e12c0620748734d9d164a754f1e3`。实际图在 `Engine_Optics_019/evidence/D110-*`；OFF保发光体/环境，只停主灯带真实照射，不能当成品图或全黑无反射通过。
- 独立审查 `D110-light-response-review.md` 有限通过：干砖反射/角度变化、粗缝与局部湿区分离、桌面受光变化、暗吧台/墙面无云斑保留；小金属件仅部分边线高光，不扩大为全金属、连续移动SSR或全光学通过。
- 最终HTML `Deliverables/Cyberpunk-PDR-D110.html`，113,069,153B，SHA `903db0c70230fa5e167e39e2b9216c59a1a8e569d3a86b2f8a05d223a2548f8f`。player manifest `ec7f4c4707e0ec500c8c63859e472d04027b5232b4962de114d392c82dc095ba` 与raw分开。桌面/通用HTML同SHA，D109旧文件保留。
- 实际Chrome HTML已出图，W行走、鼠标转向有可见结果，193/193就绪；同文件重载后再进入/键盘结果在 `D110-html-ui.json`。当前入口 `http://127.0.0.1:53681/Cyberpunk-PDR-D110.html`；直接file://与跨机仍未验。HUD帧率只是观察，不是性能基准。
- 本地U Git同步范围以当前SNAPSHOT_MANIFEST与 `D110-local-copy.json` 为准；未提交/推送远端，不动其他既有未物化文件。完整技术回执 `D110-receipt.json`。背柜过曝、舞台白束、低模杯瓶/椅子、完整多层折射/焦散继续保留为后续问题。

# D109 材质重建与 HTML 修复（2026-11-09）

当前作者源仍为 `Engine_Optics_019/game`。Blender 材质源已真正重建并接回引擎，最终候选 **R6**；HTML已实际运行。不是全馆美术/光学终验。

- 对比依据：D108作者源/HTML完整备份在 `Engine_Optics_019/history/D109-before-material-rebuild/`；D096优化前完整GLB已核对Git LFS身份。当前旧ORM实际是[255,38,10]（roughness≈.149/metallic≈.039），更正旧报告的m≈.94描述。粗砂浆阈值像素曾归零，使湿地遮罩错误。
- 真实Blender5.2.3 CLI制作40个Principled PBR，保留可编辑节点、贴图及完整原GLB上下文；MCP不通，未伪称MCP/其他模型执行。最终源 `Engine_Optics_019/artwork/D109-material-rebuild/source/D109-material-reconstruction-r6.blend`，SHA `ae405f14e79b1ae0a4f50c06c7a6f0c9f2587c3a5311c6c1d605e2ddfd2b82e9`；库SHA `c0545f0848c169eef4aced1e0192efa32e3445d1fb1deea5a50f6a0eb4e3ac72`。R3中性/粉紫Cycles样板只验证其既有39材质，不冒称有R6新台面渲染。
- 材质分区：非金属瓷砖/粗砂浆，前厅干地、深厅局部湿膜；粗漆墙、漆钢、裸不锈钢、覆膜桌面、乙烯基/皮革、塑料/橡胶分开。客用吧台改为抛光深色实体面（m0/r≈.18/IOR1.46）；后调酒面保裸钢。实际D051替换椅的漆层/软垫也已同步。规范在ART_DIRECTION当前D109。
- 撤销重建材质的运行时baseColor覆盖和湿地重复补亮；生成楼梯借用真实DCC黑漆钢。主GLB14个原mesh只改材质refs，0新增mesh；三GLB的原BIN前缀、accessors/UV/法线及全部node字段均核对不变。所有旧GUID及原材质槽分组保留，正式asset import配套.meta，不手改dist。
- 实际诊断与纠偏：R2白云墙斑/粗织纹被独审退回，R3修正；R4/R5吧台仍宽粉白。保持同光、同曝光、同机位，实际镜面OFF恢复暗底，正常镜面+抛光收束亮区，据此制作R6。镜面OFF只作诊断，正式源已移除诊断助手，不发布无镜面台面。失败源/日志/候选HTML全部保留。
- 最终4张真实Engine图：`Engine_Optics_019/evidence/D109-r6-{drinks,chairs,entrance,gallery}/`，同raw manifest `dd543677823065fbeffae532bf78d34426df64f5117550df24f7b3d81f454f98`，均ok/fatalnull，console/page error 0。独立有限图审 `D109-independent-review.md`；M01–M04只按其实际通过范围，不冒称3A或全馆验收。
- 灯光/曝光/Bloom/环境光、雾域、主要布局、人体尺度和第一人称均未改；D108灯光配置前缀字节相等，32原生灯不变。193/193碰撞就绪。玻璃/酒液保持原路径，完整多层折射/焦散、低面数模型质量及背柜过曝仍待后续处理。
- 最终HTML：`Deliverables/Cyberpunk-PDR-D109.html`，**110,012,368字节**，SHA `fd433516f8018850e67a6da625e1b43dc45a7d3d68845361dfd18bf017aa5d02`；player manifest `1ce9f34e60125f1aa32f45fe49848f2ad17ffd39b3a6263b039ee632f30ad220`，与raw manifest分别记账。通用/桌面文件同步以同SHA核对，D108旧版保留。
- 本机Chrome已实际观察HTML出图、点击输入就绪、W前进及R回入口、193/193；重载/再进入结果见 `D109-html-ui.json`。预览 `http://127.0.0.1:53681/Cyberpunk-PDR-D109.html`，保持页面前台；直接file://与其他机器未验证。首开HUD21FPS，重载预热看到8–9FPS，**不是稳定性能验收通过**，需后续独立性能排查。
- 本地U Git副本映射仍为019/game→`Engine_Workspace/afterlife-engine`，具体同步文件/HTML身份以归档 `SNAPSHOT_MANIFEST.json` 当前D109与 `D109-local-copy.json` 为准。本轮未提交或推送远端，不动其余131项既有未物化状态。
- 完整回执：`Engine_Optics_019/evidence/D109-receipt.json`。保留首次同名mesh克隆造成D051 table missing、R5 import sourceIndex回退GUID冲突、诊断游标/未烹制克隆等真实失败；最终用exact sourceKey保旧GUID、仅4个新增身份生成UUID，并经正式import复验；不把这些归咎于用户或擅改SDK。

# D108 灯带照明修复、本地 UGit 与 HTML 已同步（2026-11-09）

- 当前作者源：`Engine_Optics_019/game`。本轮只改灯光组件/配置及诊断读取；保留 D107 模型/193 碰撞/第一人称，不恢复旧版场景。
- 已实际完成：14 个悬空/局部 Point 改为贴合真实灯带的原生有限 RectAreaLight，保 16 Spot + 2 牌后弱 Point；总数 32。灯带本体增强，深厅辅光抬到灯带并改为下照，取消向二层墙面的强烈掠射。
- 实际 dist 图：`Engine_Optics_019/evidence/D108-final-entrance/entrance-0.png`、`D108-final-gallery/gallery-0.png`、`D108-final-bands-off/entrance-0.png`，raw dist manifest `6d38afa426c4ac719df691084f379c95dde628017a04880c0af39ddd4d7c0cab`，native capture 均 ok、无 console/page error。独立审查 `D108-review.md` 有限通过：入口及二层墙 4 处原白圆斑消除、地面保持可读、灯带有真实表面照射；不是全馆光学终验。OFF 图含诊断 HUD，覆盖区域禁止用于亮度统计。
- HTML 首包实际 Chrome 初次和一次重载均因 `handshake/30000ms` 失败，已保存在 `history/D108-30s-startup-failure`。采用官方项目 `startupTimeoutMs=120000`，并通过原生 Chrome 窗口把本场景标签切到前台后，新包**实际出图、W 前进产生可见位移、鼠标锁定/键盘就绪、193/193 碰撞就绪**；同文件重载、再次进入和输入就绪也实际观察成功。前台启动与延长预算同时改变，未作单变量归因，不能说根因或所有机器启动问题彻底解决。实测 UI 瞬时 HUD 12–16FPS，非性能基准。
- 最终 HTML：`Deliverables/Cyberpunk-PDR-D108.html`、通用 `Deliverables/Cyberpunk-PDR.html`、桌面及 UGit 本地归档为相同 `67,706,094` 字节，SHA-256 **`087fcee9cbd26656c61fc57953279f3e3f4359690f055a2da898a0c18061ddf6`**，144 项嵌入资源。最终 player manifest `2c721c91890bc391ca1fb47eeb1f0e6eea543f1c765064f37be0a930f5f03496`；最终 dist raw manifest `a89b21badbce85d9ff308c6aca17ee9fe0da33d3bc68c1c26358d1a5fe54d977`。前述图审 dist `6d38…` 是**相同灯光/场景作者源、30秒启动预算**的构建；新包只增加启动预算，不借旧图冒充新 HTML 截图。新 HTML 已另经真实 UI 观察。
- 打开的实际文件入口：`http://127.0.0.1:53681/Cyberpunk-PDR-D108.html`（本机服务运行期间有效）。可从 UGit 归档根运行 `python3 serve-html.py` 重开通用 HTML；等待时让场景标签保持前台。**本轮直接 file:// 未验证**。
- UGit 本地归档 `UGit_Upload/forgeax-cedar-forest/Cyberpunk-PDR-2026-11-02` 已更新作者源、HTML、版本说明和本轮证据；旧 README/SNAPSHOT 的 D094 标识纠正。**本轮未提交/推送远端**。旧版和失败证据保留，不重置仓库其余既有未物化文件。完整回执 `Engine_Optics_019/evidence/D108-receipt.json`，归档同步回执 `D108-local-copy.json`。

# D107 修复右侧二楼楼梯异常与地面不规则黑砖（2026-11-07）

- **用户反馈**：通向二楼的右侧楼梯出现问题；地板出现不规则黑砖。
- **根因**：
  1. D097/D106 将全局 `M_WALL_NAVY` / `WB015_M_WALL_NAVY` 与 `STAIR_E/W` prim0 直接改成 `metallic ≈ 0.94` 的全金属黑钢，且 `ARCH_FLOOR_PATCHES` 地坪补丁第 1/2 槽（`M_COUNTER_STEEL` / `M_WALL_NAVY`，抬升在 `y=0.0035m`）和地砖贴图 `M_FLOOR_TILE_color` 的深色棋盘格共同在地面形成不规则黑砖；
  2. `STAIR_E/W` 的 19 级台阶立板盒（prim0）侧面与斜梁（prim3）共面重叠，在抬高二楼后出现斜向破面与镂空感；同时 `pdr-forgeax-brand-lighting.ts` 之前覆盖了 `ARCH_FLOOR_SLAB` / `ARCH_DANCE_FLOOR` 的湿地材质。
- **修复**：
  - 将 `ARCH_FLOOR_PATCHES` 下沉至地坪内部（`y=-0.05m`）并统一绑定湿地砖材质，保留全部碰撞同时彻底消除地面上浮的不规则黑砖补丁；均衡 `M_FLOOR_TILE_color` / `M_FLOOR_TILE_orm` 棋盘格深浅差；在 `pdr-forgeax-brand-lighting.ts` 中跳过覆盖 `ARCH_FLOOR_SLAB` / `ARCH_DANCE_FLOOR` / `ARCH_FLOOR_PATCHES` 的湿地 SSR 材质；
  - 恢复 `STAIR_E/W` prim0 的原槽位，剔除立板盒重叠侧壁，并在 `pdr-elevation-and-soffit-lights.ts` 中为东/西双梯生成对齐抬升斜率的实体黑钢踏步与梯下承重结构；
  - 将 `M_WALL_NAVY`、`M_STEEL_BLACK`、`WB015_M_STEEL_BLACK`、`M_PERF_STEEL`、`WB015_M_PERF_STEEL`、`M_COUNTER_STEEL` 统一改为无白噪点的光滑偏黑高反射材质（`roughness ≈ 0.15`）。
- **桌面单文件 HTML**：`/Users/arkliang/Desktop/Cyberpunk-PDR.html`（已同步）
- **交付副本**：`Deliverables/Cyberpunk-PDR-D107.html` 与 `Deliverables/Cyberpunk-PDR.html`
- **文件大小与校验和**：`73,774,474` 字节，SHA-256 `9d3738a3641fe7a6bc43e68b9b5b85b7db71c90501e229c27b25f94e7347caee`
- **实拍证据**：`Engine_Optics_019/evidence/D107f-stairs/`、`D107f-chairs/`。
- **UGit 远端同步**：已推送至 `https://git.woa.com/arkliang/forgeax-cedar-forest.git`（分支 `main`，提交 `0a32a0c5842fefc14cfb0957ece7c72593a3e7d7`，`main -> origin/main` 一致，4 个新增/更新 LFS 对象共 `103 MB` 已上传，仓库其余 131 项未物化状态原样保留；回执见 `Engine_Optics_019/evidence/D107-ugit-upload-receipt.json`）。

# D106 在 Git 基线上恢复 D097 黑钢/楼梯承重墙材质修复（2026-11-07）

- **用户指令**：在还原 Git 仓库无水改动的基线上，重新修复楼梯承重砖墙与高级沙发旁带白点黑色区域，恢复为完全黑色、偏光滑、带反射的材质。
- **修复内容（仅材质，零地面/水改动）**：
  - 恢复 D097 的 `Club_Upper_WB015_bcf6514f.glb`（`37,383,224` 字节）：`M_STEEL_BLACK` / `WB015_M_STEEL_BLACK` / `M_STEEL_NAVY` 恢复光滑黑钢贴图与低粗糙度高金属度 ORM（`roughness ≈ 0.20, metallic ≈ 0.94`）；卡座旁 `M_PERF_STEEL` / `WB015_M_PERF_STEEL`（原冲孔白点）与楼梯承重墙 `M_WALL_NAVY` / `WB015_M_WALL_NAVY`、`STAIR_E/W` prim0 全部绑定同一套光滑反射黑钢材质；
  - 地面、碰撞、水与全馆其他代码保持 Git 仓库原状（无 `pdr-glass-dance-floor.ts`）；
  - 桌面 `/Users/arkliang/Desktop/Cyberpunk-PDR.html` 与 `Deliverables/Cyberpunk-PDR.html` 已同步为 `Cyberpunk-PDR-D097.html`（`76,414,458` 字节，SHA-256 `ac5393cae2790e6f90f10609c27e65bca16c00c1302d84bdb8d6543a70a6e2ba`）。
- **实拍证据**：`Engine_Optics_019/evidence/D097d-stairs/stairs-0.png`、`Engine_Optics_019/evidence/D097d-chairs/chairs-0.png`。

# D105 已还原为 Git 仓库最新提交版本（`a78cb6b3` / D096，2026-11-07）

- **用户指令**：还原为之前 git 仓库那套版本。
- **还原内容**：
  - `Engine_Optics_019/game/assets/` 已与 Git 仓库 `UGit_Upload/forgeax-cedar-forest` 最新提交 `a78cb6b3def790671c7e69546458e377d1fe41fe`（`Cyberpunk-PDR-2026-11-02/Engine_Workspace/afterlife-engine/assets`）逐字节对齐：移除 `pdr-glass-dance-floor.ts`，恢复 `pdr-newlayout.pack.ts`、`pdr-wet-floor.ts`、`Club_Upper_WB015_bcf6514f.glb`、`WB018_lizzie_badb10cd.glb`；
  - `Deliverables/Cyberpunk-PDR.html` 与桌面 `/Users/arkliang/Desktop/Cyberpunk-PDR.html` 已直接恢复为 Git 仓库内归档的 `Cyberpunk-PDR.html`（`73,998,358` 字节，SHA-256 `c709dee5849c1f011ba2e3d62107c06a403542f2b0aa2b07f8d0b572b48423e9`）；
  - 若需 GitHub 仓库 `afaf677`（D094，`a27a9dbc...`）或 D095（`fa47737b`，`b4396e52...`），对应 HTML 均保留在 `Deliverables/Cyberpunk-PDR-D094.html` / `D095.html`；D104 实验文件已备份至 `Engine_Optics_019/history/D104-before-git-restore/`。

# D104 按参考图修正舞池局部 1–2cm 可视水缝、深浅蓝水流与不均匀潮湿反射（2026-11-07）

- **用户指令**：在 D103 回退无缺失基线上，保留半透明玻璃 + 黑色纹理大理石混铺；普通砖缝保持紧凑，局部开 1–2cm 可视水缝（齐平清透玻璃覆盖，平整可行走）；水流改深蓝/浅蓝自然层次与动态波纹；补做大理石/玻璃/砖缝的不均匀干湿积水与粉紫霓虹扭曲反射。
- **改动**：
  - `pdr-glass-dance-floor.ts`：玻璃砖与黑底灰白脉纹大理石混铺；普通拼缝约 4mm，局部水缝留宽并通过 `PDR/DANCE_WATER_SEAM_X/Z` 齐平清透玻璃条覆盖；下层水体拆为深海蓝底衬 + 深蓝/浅青焦散波纹层（约束多正弦波面，非 CFD）；玻璃与大理石各自生成干区/湿膜水滴/砖缝积水三态粗糙度与波纹法线图，脉纹大理石在潮湿区做孔隙加深。
  - `pdr-wet-floor.ts`：周边地坪改为干区（`~0.52+`）、潮湿水渍（`~0.24`）、薄积水（`~0.045`）三档并加强砖缝积水与微波纹法线，避免整片均匀镜面。
- **桌面单文件 HTML**：`/Users/arkliang/Desktop/Cyberpunk-PDR.html`（已同步）
- **交付副本**：`Deliverables/Cyberpunk-PDR-D104.html` 与 `Deliverables/Cyberpunk-PDR.html`
- **文件大小与校验和**：`76,431,820` 字节，SHA-256 `7d7ba1b4ac3fbd178dc4c58a3b584f52f0034210c096ad29c775af6ad8e78a3c`
- **实拍**：`Engine_Optics_019/evidence/D104b-stage/`、`D104b-gallery/`。状态：本机引擎实拍已生成，待用户在第一人称下走近舞池复核水缝宽度与干湿对比。

# D103 回退 D098–D102 地板凿洞改动，改为非破坏性舞池玻璃/水色叠层（2026-11-07）

- **用户反馈**：回退到改水前的基线重新做，当前存在严重缺失（镂空掉底、水要漫上来、舞台前全白）。
- **回退**：完全恢复 `pdr-wet-floor.ts` 与 `pdr-newlayout.pack.ts` 到 D097（不凿 `ARCH_FLOOR_SLAB`、不隐藏 `ARCH_DANCE_FLOOR`、不改 `ARCH_FLOOR_PATCHES`、不碰原生 193 碰撞）。
- **重做（非破坏性）**：在原完整地板上方铺浅层叠层（`LINER_Y=0.010` 暗底衬、`WATER_Y=0.015` 约束波面+焦散、金属格栅与 `GAP=0.26m` 露水沟槽、`GLASS_Y=0.025` 清透玻璃砖）。水仍为多正弦约束波面近似，**非 CFD/SPH 流体**。
- **桌面单文件 HTML**：`/Users/arkliang/Desktop/Cyberpunk-PDR.html`（已同步）
- **交付副本**：`Deliverables/Cyberpunk-PDR-D103.html` 与 `Deliverables/Cyberpunk-PDR.html`
- **文件大小与校验和**：`76,424,932` 字节，SHA-256 `fafbd2a9b3a05fe7032c399599239ce59d7272fecc04ff188e8013e9c4d6ecf0`
- **实拍**：`Engine_Optics_019/evidence/D103-stage/`、`D103-gallery/`。状态：地面缺失/白窟窿已随凿洞回退消除，待用户审阅。

# D102 修复舞台前全白条带（2026-11-07）

- **用户反馈**：舞台前面有一块区域变成全白。
- **根因**：舞池开洞 + 近白高透射玻璃 + 水面自发光，叠加湿地坪提亮与摇头灯 Bloom，把舞台唇到舞池之间的约 1m 地坪冲成白条。
- **修复**：压暗玻璃（transmission≈0.62）、降低水面/焦散自发光、暗色槽底衬、压暗剩余湿板；湿地坪 albedo 不再 ×1.35；在 z≈-38.95..-37.55 加暗色 `PDR/STAGE_APRON_BRIDGE` 衔接板。
- **桌面单文件 HTML**：`/Users/arkliang/Desktop/Cyberpunk-PDR.html`（已同步）
- **交付副本**：`Deliverables/Cyberpunk-PDR-D102.html` 与 `Deliverables/Cyberpunk-PDR.html`
- **文件大小与校验和**：`76,429,724` 字节，SHA-256 `21b2bc4bacbd11c96c06117e2c4529aa48561e4bec15c9ba24b949670d724a20`
- **实拍**：`Engine_Optics_019/evidence/D102d-stage/`；舞台前景 rgb 近白占比约 `21.5% → 2.0%`。待用户审阅。

# D101 修复镂空掉落 + 水面压回格栅下方（2026-11-07）

- **用户反馈**：部分区域镂空后直接掉下去；水感觉要漫上来。
- **根因**：视觉凿开 `ARCH_FLOOR_SLAB` 后，碰撞挂接用了镂空 `MeshFilter`；水面 `WATER_Y≈-0.006` 且波幅过大，峰值接近地面。
- **修复**：凿洞仅影响渲染；碰撞提前绑定**未凿开**实心地坪 trimesh，并加厚行走立方体；凿洞改世界坐标质心；水面降至 `y=-0.095`、波幅 `0.005`，压低自发光。
- **桌面单文件 HTML**：`/Users/arkliang/Desktop/Cyberpunk-PDR.html`（已同步）
- **交付副本**：`Deliverables/Cyberpunk-PDR-D101.html` 与 `Deliverables/Cyberpunk-PDR.html`
- **文件大小与校验和**：`76,428,196` 字节，SHA-256 `c4c9fe6895c2f9c37c1b04437492a8d42dc4260c9e36f1d8b88769888bc7b9f3`
- **状态**：构建/打包成功；请重新打开后走上舞池验证不再掉落，并查看水面是否仍过浅。

# D100 舞池改为金属格栅镂空 + 分块清透玻璃 + 可动水面近似（2026-11-07）

- **用户反馈**：D098/D099 整面玻璃盖住，看不清水色；没有镂空装饰；水不是真正流体。
- **改动**：隐藏连续 `ARCH_DANCE_FLOOR`；暗色金属格栅 + 分块清透玻璃（砖缝 `GAP=0.36m` 直接露水）；水面用多正弦约束波面 + 青绿焦散（**不是 CFD/SPH**）；保留行走碰撞。D100b 加宽缝、压暗边框、抬高水面可读性。
- **桌面单文件 HTML**：`/Users/arkliang/Desktop/Cyberpunk-PDR.html`（已同步）
- **交付副本**：`Deliverables/Cyberpunk-PDR-D100.html` 与 `Deliverables/Cyberpunk-PDR.html`
- **文件大小与校验和**：`76,427,512` 字节，SHA-256 `b9161ae088a1a66770ac9972c76f1cfedf15995ec4e9866139c5980592afba5a`
- **实拍**：`Engine_Optics_019/evidence/D100b-gallery/`。状态：待用户审阅；完整流体模拟仍未实现，当前为约束波面近似。

# D099 修复舞池开孔导致人物掉出场景（2026-11-07）

- **根因**：D098 为露出玻璃下水色，把 `ARCH_FLOOR_SLAB` 视觉网格凿穿；碰撞挂接使用当前 `MeshFilter`，镂空后碰撞也跟着开洞，第一人称会掉下去。
- **修复**：在 `pdr-glass-dance-floor.ts` 增加不可见 `PDR/DANCE_WALK_COLLIDER` 静态立方体碰撞，覆盖舞池足迹（x±7m，z -37.6..-24.6），视觉开孔保留。
- **桌面单文件 HTML**：`/Users/arkliang/Desktop/Cyberpunk-PDR.html`（已同步）
- **交付副本**：`Deliverables/Cyberpunk-PDR-D099.html` 与 `Deliverables/Cyberpunk-PDR.html`
- **文件大小与校验和**：`76,424,608` 字节，SHA-256 `d73f01dca2b125bcecd9972ed97a026a7441f6b754df7b1157f8e5d164bb83cf`
- **状态**：构建/打包成功；请重新打开桌面 HTML，按 R 回门口后走上舞池验证不再掉落。

# D098 舞台前舞池改为半透明玻璃砖 + 下方流动水色焦散（2026-11-07）

- **改动**：新增 `pdr-glass-dance-floor.ts`；`ARCH_DANCE_FLOOR` 的 `M_DANCE_TILE` 改为原生 transmission 玻璃；在舞池范围凿开 `ARCH_FLOOR_SLAB`；水槽水面/槽底使用青绿焦散自发光贴图并按帧滚动；角点金属扣件对齐参考图。
- **安装顺序**：在湿地面、品牌光照与显示层级之后应用，避免不透明舞池抬升覆盖玻璃。
- **桌面单文件 HTML**：`/Users/arkliang/Desktop/Cyberpunk-PDR.html`（已同步）
- **交付副本**：`Deliverables/Cyberpunk-PDR-D098.html` 与 `Deliverables/Cyberpunk-PDR.html`
- **文件大小与校验和**：`76,424,076` 字节，SHA-256 `6f58c368c8fb026fded33a4ac9d980df789be2f6ef838f91bcacffe5412bf4bf`
- **实拍**：`Engine_Optics_019/evidence/D098e-gallery/`（二楼俯视可见蓝青玻璃砖网格）、`D098e-stage-shadow/`。舞台正机位仍易被摇头灯+Bloom 冲白。状态：本机引擎实拍已出图，待用户对照参考审阅。

# D097 修复 D096 显存优化导致的黑钢/砖墙材质回归（2026-11-07）

- **根因**：D096 Plan A 将 `WB015_M_STEEL_BLACK` 重定向到带白噪点的 `M_STEEL_BLACK`；卡座 `M_PERF_STEEL` 冲孔看起来像白点；楼梯承重侧 `WALL_NAVY` 砖墙不符合“全黑偏光滑带反射”预期。
- **修复**：恢复光滑黑钢 albedo，写入 roughness≈0.20 / metallic≈0.94 ORM；`M_PERF_STEEL` 与 `M_WALL_NAVY`（含 WB015 变体）改绑同一套光滑黑钢贴图；`STAIR_E/W` prim0 改用 `WB015_M_STEEL_BLACK`。
- **桌面单文件 HTML**：`/Users/arkliang/Desktop/Cyberpunk-PDR.html`（已同步）
- **交付副本**：`Deliverables/Cyberpunk-PDR-D097.html` 与 `Deliverables/Cyberpunk-PDR.html`
- **文件大小与校验和**：`76,414,458` 字节，SHA-256 `ac5393cae2790e6f90f10609c27e65bca16c00c1302d84bdb8d6543a70a6e2ba`
- **回滚**：`Engine_Optics_019/history/D096-before-vram-opt/`、`Engine_Optics_019/history/D097-before-steel-mat-fix/`
- **实拍证据**：`Engine_Optics_019/evidence/D097d-stairs/`、`D097d-chairs/`；楼梯墙面均值由紫砖 `[108,42,142]` 收敛为近黑 `[14,5,13]`。状态：本机引擎实拍已验证，待用户审阅。

# D085 削弱非天花板灯带的次级光源与自发光、182 个贴花盒逐盒空间去重及卡座贴图闪烁修复、桌面 HTML 更新（2026-11-03）

- **桌面单文件 HTML**：`/Users/arkliang/Desktop/Cyberpunk-PDR.html`（已同步更新）
- **项目交付目录副本**：`Deliverables/Cyberpunk-PDR-D085.html` 与 `Deliverables/Cyberpunk-PDR.html`（及对应 `.sha256`）
- **文件大小与校验和**：`145,365,922` 字节（157 项嵌入资源），SHA-256 `d6bd22967a8beb327580603b01a71e98f16f7ead713555d48978f810fcff37c9`，包内构建 manifest `e5c8a6198c2e755ed794286593f6c5217f09cbfc11130b06abf1667bf1020a54`。
- **回滚备份**：`Engine_Optics_019/history/D085-before-weaken-non-ceiling-lights/`。
- **核心修复与实拍验证（`Engine_Optics_019/evidence/D085-*/`）**：
  1. **保留天花板灯带主力照明，全面削弱其余光源与自发光**：
     - 9 组天花板灯带（`L12–L14、L18–L21、L23、L26`）保持 `1120–1520 cd` 与 `M18_BAND_COOL = 9.5` 的主力照明；
     - 其余 23 盏原生点/聚光灯大幅削弱：吧台灯 `L01–L05` 降至 `5–15 cd`，一楼卡座台灯 `L06–L11` 降至 `6 cd / 3.5m`，二楼 VIP 包房灯 `L15–L17、L28` 降至 `80 cd / 8.5m`，舞台射灯 `L22/24/25/27` 降至 `150–180 cd`，桥底吊灯 `L29–L30` 降至 `10 cd / 4.0m`，灯牌背光 `L31–L32` 降至 `8 cd`；
     - 非顶棚自发光材质全面压降：立柱竖向灯带 `M_OPAL_PINK` 从 `32.0` 降至 **`5.6`**，墙面壁灯面板 `sconce-opal` 降至 **`2.2`**，柱座灯圈 `M18_BASE_LED_PINK` 从 `24.0` 降至 **`3.8`**，舞台侧翼灯条 `M18_TALL_PANEL_PINK` 从 `26.0` 降至 **`3.6`**，楼梯/栏杆灯条 `M_STEP_LED` 从 `14.0` 降至 **`2.6`**，包房门框/踢脚灯条降至 **`2.5 / 2.0`**，灯泡/暗光灯槽降至 **`0.25`**；`CAMERA_BLOOM` 设为 `intensity: 0.20, threshold: 1.65, radius: 0.34`。
     - 实测四机位高亮过曝像素（`>90%` luma）占比全面下降：`entrance` `2.41% → 1.35%`，`stage` `6.67% → 4.25%`，`gallery` `3.22% → 2.48%`，`chairs` `1.06% → 0.78%`。
  2. **182 个贴花盒逐盒空间去重与卡座贴图闪烁根除（`pdr-display-hierarchy.ts`、`taa-resolve.wgsl`）**：
     - 针对 `ARCH_PYLONS` 与 6 组 `DECOR_*` 共 182 个贴花薄盒，逐盒剥离背面与 4 个窄侧边，并在同一墙面/柱面法线方向上按 2D 包围盒重叠检测自动递增 `4.50mm` 间距，彻底消除 `DECOR_COMPOSED_WALLS` 内部 26 处叠压海报以及跨对象贴花之间的穿插闪烁；
     - 在保持一楼卡座 `M_PERF_STEEL` 72 索引原封不动以兼容 `createBoothGrid` 的前提下，修复全部 24 个一、二楼卡座的桌面杯垫（剔除 `y=0.550m` 共面底面、抬升顶面 `+2.5mm`）、侧面贴纸/胶带/皮面补丁（剔除背面并外移 `+3..4mm`）及二楼缝线（翻转反向法线并外移 `+3.5mm`）；
     - 剥离 `WB018_STAGE_FLANK_PANELS`、`SIGN_TICKER`、`SIGN_NOSIGNAL`、`SPK_E/W`、`LA_E/W` 及顶棚 `MEP_*` 格栅/网孔板的背面并做确定性法线分层；同时将 `taa-resolve.wgsl` 的子像素预滤波严格限制在真实几何深度边缘（`depthEdge`），消除静止高对比贴图纹理的帧间抖动。

# D084 消除连续闪烁（重叠面清理+微层级+体积雾奇点隔离）、立柱灯带加亮与 Bloom 光晕、TAA 抗锯齿强化及桌面 HTML 更新（2026-11-03）

- **桌面单文件 HTML**：`/Users/arkliang/Desktop/Cyberpunk-PDR.html`（已同步更新）
- **项目交付目录副本**：`Deliverables/Cyberpunk-PDR-D084.html` 与 `Deliverables/Cyberpunk-PDR.html`（及对应 `.sha256`）
- **文件大小与校验和**：`145,360,466` 字节（157 项嵌入资源），SHA-256 `1bb96073c1398b83d655c4d50a893ce2618bc4a60ab39b77697dc4e9fd39093a`，包内构建 manifest `75f792ee7b9d0bfb877461f28a525818f64dba172a615f801e7033d1a4727853`。
- **回滚备份**：`Engine_Optics_019/history/D084-before-flicker-pillar-bloom-taa/`。
- **核心修复与实拍验证（`Engine_Optics_019/evidence/D084-*-v3/`）**：
  1. **连续闪烁根除（重叠面删除 + 层级偏移 + 体积雾光源奇点隔离）**：
     - 清理全馆网格中的零面积退化三角面、完全重复面、`<1.2mm` 薄盒反向背面、`<0.6mm` 同向重复面及跨子网格共面底层面（如 `ARCH_COLUMNS_WB015` 重复柱壳、`VIP_*_SHELL` 底部重叠地砖、`ARCH_FLOOR_INLAY` 底衬、`ARCH_SKIRTING` 与 `ARCH_DECK_BEAMS_FASCIA` 背面）；
     - 建立四层地面高度层级（`0.0mm / +3.5mm / +6.0mm / +8.0mm`）与六层墙面贴花法线微偏移（`+4mm..+19mm` + `Layer=5` + `depthBias=-2`），立柱灯带外移 `+4.0mm`、顶棚灯带漫射板下移 `-3.5mm`；
     - 将公共区与舞台体积雾上界从 `y = 9.7m` 收束至 `y = 4.25m..4.45m` 并增加 `1 - eased(2.8, 4.35, Y)` 高度平滑衰减，彻底隔离 `y = 7.376m` 顶棚灯带射灯与 `y = 4.82m` 舞台摇头灯原点的 `1/r^2` 体积雾频闪。实测 `entrance` 机位上层顶棚帧间差异均值降至 `0.0020`，`stage` 机位顶棚 `>15%` 突变像素占比从 `36.57%` 降至 **`0.26%`**。
  2. **立柱灯带提亮与显著 Bloom 光晕**：
     - 提亮立柱竖向灯带 `M_OPAL_PINK`（`8.2 → 32.0`）、柱座灯圈 `M18_BASE_LED_PINK`（`6.8 → 24.0`）、舞台侧翼立柱灯带 `M18_TALL_PANEL_PINK`（`3.4 → 26.0`）、台阶/栏杆灯条 `M_STEP_LED`（`5.2 → 14.0`）；
     - 调优 `CAMERA_BLOOM`（`bloomIntensity: 0.34, bloomThreshold: 1.45, bloomSmoothWidth: 0.50, bloomRadius: 0.48`）。实测 `entrance` 左立柱灯带及光晕区平均 RGB 从 `[0.407, 0.253, 0.532]` 跃升至 **`[0.869, 0.651, 0.850]`**，立柱周边形成柔和宽广的粉紫霓虹 Bloom 光晕。
  3. **TAA 抗锯齿强化（`taa-resolve.wgsl`）**：
     - 在 `taa-resolve.wgsl` 中加入 9-tap 梯度切向子像素边缘滤波 `filterSubpixelEdgeCurrent`，解除静止边缘的 Karis 高亮压制偏差以实现 8 相位 Halton 子像素线性超采样，并将 YCoCg 裁剪容差扩至 `0.24 * span`，显著平滑二楼栏杆、顶棚管道、舞台桁架及地面斜向灯线的锯齿。

# D083 已打包单文件 HTML 并更新桌面版本（2026-11-03）

- **桌面单文件 HTML**：`/Users/arkliang/Desktop/Cyberpunk-PDR.html`（已同步更新）
- **项目交付目录副本**：`Deliverables/Cyberpunk-PDR-D083.html` 与 `Deliverables/Cyberpunk-PDR.html`（及对应 `.sha256`）
- **文件大小与校验和**：`145,346,410` 字节（157 项嵌入资源），SHA-256 `d451819cc9476bfcea86fc1473ab3a8d407715b0c7b01d94fc7d957d1871e8fb`，包内构建 manifest `bdb278b08554fe284989fd5a12f843fa883aa586f24be31b24c2f13989a5b6be`，着色器 manifest `632f519b`。
- **回滚备份**：桌面旧版 `Cyberpunk-PDR.html`（SHA-256 `328eaf68...c10881e`）已完整备份在 `Engine_Optics_019/history/D083-before-desktop-package/Desktop-Cyberpunk-PDR-before.html`。打包验证回执见 `Engine_Optics_019/evidence/D083-package.json` 与 `D083-package-verification.json`。

# D083 本机预览：天花板灯带为主力照明，消除点光源与灯珠过曝（2026-11-03）

活动构建 `272c1738a893bf13c91e5a1e9bfefacaf17dca1f0e0d9dcec63fbd41e2ff296b`，着色器 manifest `632f519b`，本机预览 `http://localhost:53665/?view=stage`（可切 `?view=entrance`、`?view=upper-vip`、`?view=gallery`）。保留 D082 的 21 处盆栽穿模修复、32 原生灯位及曝光 `0.60`。回滚包保存在 `Engine_Optics_019/history/D083-before-band-dominance/`。

- **点光源与灯珠降曝**：一楼卡座台灯（`L06–L11`）`105 → 18 cd`（射程 `5.0m`），桥底吊灯（`L29–L30`）`310 → 26 cd`（射程 `5.5m`），吧台灯（`L01–L05`）`110–135 → 12–36 cd`，二楼 VIP 包间灯（`L15–L17、L28`）`480 → 220 cd`，舞台桁架聚光灯（`L22、L24、L25、L27`）`880–1120 → 540–620 cd`；并将桌面小灯泡/灯罩材质改绑为低发光 `M_OPAL_PINK_DIM`（上限 `0.55`），消除桌面灯珠与邻近沙发的过曝。
- **天花板灯带主力化**：9 组顶棚灯带（`L12–L14、L18–L21、L23、L26`）以 `1060–1480 cd`、`44°–48° / 72°–76°` 宽角与 `20–28m` 射程成为全场主光源，同时提亮顶棚灯条与灯槽自发光（`M18_BAND_COOL` `4.85`、`WB015_M_UPLIGHT` `3.40`、`WB015_M_COVE_BLUE` `3.20`），并将公共雾/舞台雾消光下调至 `.0018 / .032`。
- **同机位实拍过曝像素（`>92%` sRGB luma）收敛与防死黑验证**：
  - `entrance`（`Engine_Optics_019/evidence/D083-verified-entrance/entrance-0.png`，帧 277）：高亮过曝占比从 D082 的 `0.43%` 降至 **`0.16%`**（下降 63%），平均亮度 `0.2681`。
  - `upper-vip`（`Engine_Optics_019/evidence/D083-verified-vip/upper-vip-0.png`，帧 264）：高亮过曝占比从 `0.24%` 降至 **`0.11%`**，前景沙发过曝消失，平均亮度 `0.1318`（D080 基线为 `0.0422`），近黑占比仅 `8.9%`（D080 基线为 `70.0%`）。
  - `gallery`（`Engine_Optics_019/evidence/D083-verified-gallery/gallery-0.png`，帧 202）：高亮过曝占比从 `2.61%` 降至 **`0.80%`**（下降 69%），近黑占比仅 `2.5%`，平均亮度 `0.3118`。
  - `stage`（`Engine_Optics_019/evidence/D083-verified-stage/stage-0.png`，帧 283）：高亮过曝占比从 `3.61%` 降至 **`2.41%`**（主要为官网灯牌本身的高亮笔画），近黑占比 `6.0%`，平均亮度 `0.3331`。
  - 四机位 fatal/console/page 错误均为 0。对比图见 `Engine_Optics_019/evidence/D083-band-dominance-before-after.png`，数据回执见 `D083-activation.json`。

# D082 本机预览：全场光照全面补强与 21 处盆栽穿模修复（2026-11-03）

活动构建 `f8cf52e7151889024f4465cd6046f7fa081f3539c93f011881727ee4b5c67bcd`，着色器 manifest 仍为 `632f519b`，本机实时预览入口 `http://localhost:53665/?view=stage`（可切换 `?view=entrance`、`?view=upper-vip`、`?view=gallery`）。原生灯总数保持 32（新增 0），曝光 0.60 与 Bloom 参数保持不变。回滚包保存在 `Engine_Optics_019/history/D082-before-comprehensive-lighting-and-plants/`。

- **全面光照与死黑消除**：提升 Skylight 漫反射环境辐照度与天光强度，扩大 9 组顶棚灯带、4 间二楼包房下照灯（L15–L17、L28）、深厅桥底吊灯（L29/L30）、一楼卡座灯（L06–L11）及吧台灯（L01–L05）的覆盖角度与射程，将宽顶灯阴影强度调为 `0.72` 以保留阴影层次同时避免遮挡区死黑，并校准过暗建筑/地面/叶片材质的线性反射率（保留 `M_LEATHER_WINE` 原静态开关句柄避免运行时未烘焙变体报错）。
- **同机位实拍亮度与近黑像素（`<5%` sRGB luma）对比**：
  - `entrance`（`Engine_Optics_019/evidence/D082-entrance/entrance-0.png`，帧 228）：平均亮度 `0.1508 → 0.3278`，近黑占比 `42.7% → 11.0%`。
  - `upper-vip`（`Engine_Optics_019/evidence/D082-upper-vip/upper-vip-0.png`，帧 276）：平均亮度 `0.0422 → 0.3220`，近黑占比 `70.0% → 0.2%`。
  - `gallery`（`Engine_Optics_019/evidence/D082-gallery/gallery-0.png`，帧 202）：平均亮度 `0.1687 → 0.4308`，近黑占比 `28.5% → 1.1%`。
  - `stage`（`Engine_Optics_019/evidence/D082-stage/stage-0.png`，帧 261）：平均亮度 `0.1772 → 0.4187`，近黑占比 `25.8% → 0.0%`。
  - 四机位 fatal/console/page 错误均为 0。前厅、吧台、二楼、舞池维持粉紫主调，珊瑚橙聚焦主舞台，官网灯牌光晕清晰。
- **盆栽穿模与叶片反法线修复（`pdr-plant-repair.ts`）**：保留全部 21 个 `DECOR_PLANT_*` 节点的冻结 Transform（位移/旋转/缩放不变）及 193 项碰撞名册。将 15 个独立落地花盆的叶片水平半径从 `1.052m` 收束至 `≤0.238m`（完全在 `0.25m` 盆口内，原高 `1.269m` 保持），消除与南墙、立柱、卡座靠背、二楼包房隔墙、消防立管及相邻花盆的穿模；将 6 个前厅屏风花槽（`DECOR_PLANT_SCREEN_1_1..3_2`）底座收束至 `y=0.4204m` 钢制隔板上方、世界水平半径 `≤0.0825m`，消除盆体穿透台面与叶片穿透 `x=-4.90m..-4.87m` 玻璃隔断的问题；同时修复原叶片 `ny ≈ -0.839` 的反向法线并生成双面受光网格。全馆 21 处盆栽在 0.5mm 容差下的跨物体三角面重叠数降为 `0`。详见 `Engine_Optics_019/evidence/D082-activation.json`、`D082-plant-clearance.json` 及四机位对比图 `D082-lighting-and-plants-before-after.png`。当前阶段状态：本机引擎实拍已验证，待用户审阅/独立审查（单文件 HTML 与 Git 归档保持 D081 快照，待用户指示后再打包上传）。

# D081 已打包并推送 UGit（2026-11-03）

远端 `forgeax-cedar-forest/main` 已同步到 `46e8cee601f4baeda1f547d6743460c05a726a92`，更新既有 `Cyberpunk-PDR-2026-11-02/`。33 个变更文件全在该目录，8 个 LFS 对象在提交前核对指纹。其他 131 项工作区状态逐字节保持。归档 SHA256SUMS 的 1784 项均通过。

本地单文件为 `Deliverables/Cyberpunk-PDR-D081.html`，归档内沿用 `Deliverables/Cyberpunk-PDR.html`。145335656 字节、156 项嵌入资源，SHA-256 `66a6656d23a93163b6272cfda7f5a47d25fd60f1b9012d2f5baf2b024f133f29`。包内构建 0d520208，核对活动舞台资源逻辑内容和相同着色器 632f519b。打包命令同时重建本机静态预览为 58efdf59（相对基址）；下方 032e5e66 是上一轮实拍时的构建。

精确 HTML 通过本机 HTTP 在桌面 Chrome 出图，实看灯牌光晕、返回入口与鼠标锁定，193/193 碰撞就绪。首次工作线程握手超时 30 秒，刷新后成功出图，再刷新也成功，原因未确认。文件直接双击和其他设备未验。详见 `Engine_Optics_019/evidence/D081-package-browser.json`、`D081-package-verification.json` 与 `D081-upload-receipt.json`。

# D081 本机预览：官网灯牌可见光晕及局部背光（2026-11-03）

活动构建 032e5e66，着色器仍为 632f519b，入口 `http://localhost:53665/?view=stage`。D080 标志 GLB、图形和安装未变。上一版导入的发光贡献按线性亮度约 0.755，原生 Bloom 门槛为 2.2。D081 只在该牌面的材质实例校准 HDR 发光。复用两个停用灯位于牌壳后，以短程珊瑚橙光照亮近侧墙砖。原生灯总数 32，保原曝光及全局 Bloom 参数。D080 可回退构建在 `Engine_Optics_019/history/D081-before-plaque-glow/dist`。

同构建实际正视、关 Bloom 与斜视为 `Engine_Optics_019/evidence/D081-coral-stage/stage-0.png`（238）、`D081-coral-bloom-off/stage-0.png`（242）、`D081-coral-stage-angle/stage-led-0.png`（208），三组致命、控制台和页面错误均零。原 Chrome 本机预览已切入舞台并实际出图，HUD 碰撞 193/193 就绪。独立审图确认正斜视晕边可见、四字可读，关闭 Bloom 后柔晕退去、贴墙仍有窄幅暖光。最终亮核比首轮浅黄更偏桃橙，仍比 D080 牌面浅。舞台扫灯与雾相位未锁定。本轮证据限于牌面、边缘和近墙。激活与测量见 `D081-activation.json`，实拍裁图对照见 `D081-plaque-before-after.png`。

# D080 本机预览：提亮灯带、舞台灯牌与二楼定向灯（2026-11-03）

活动构建 b22b9ace，着色器 632f519b，与 D079 相同。预览 `http://localhost:53665/?view=lighting-transition`，可直达 `?view=stage`、`?view=gallery` 和新增包间视角 `?view=upper-vip`。D079 可运行包保存在 `Engine_Optics_019/history/D080-before-luminous-bands/dist`。灯牌新 GLB 7643d787，网格、镂空与节点变换和前版相同，见 `Engine_Optics_019/evidence/D080-logo-geometry-equivalence.json`。

4 盏二楼包间灯复用原实体，换为下照射灯，155–165 cd、6.2 m，位于现有灯罩出光面下约 0.028 m。独立局部审图确认舞台灯牌和顶棚灯带提亮、字形可读，二楼窗面旧亮斑收敛，包间卡座可见局部受光。走廊上方原有紫色雾光仍可见，包间机位的靠背遮住大部分桌面，不能以此确认桌面照度。

ForgeaX 实拍为 `Engine_Optics_019/evidence/D080-verified-stage/stage-0.png`（帧240）、`D080-verified-gallery/gallery-0.png`（帧191）与 `D080-verified-vip/upper-vip-0.png`（帧218）。三张同构建，fatal/console/page error 均为零。切换本机预览后实测 Chrome 刷新，场景重新进入，HUD 碰撞 193/193 就绪。舞台同机位曝光的画面抽样中，灯牌亮度 +21.0%，顶棚灯带 +13.6%，抽样内近白像素为 0。动态灯及雾相位未锁定，详见 `D080-verified-pixel-comparison.json` 和 `D080-activation.json`。

# D079 本机预览：恢复粉紫馆内与局部珊瑚橙舞台（2026-11-03）

最终构建 8e11bb14，原着色器 632f519b。主预览 `http://localhost:53665/?view=lighting-transition`。原生灯登记 32，L31/L32 的强度为 0，未增加原生灯；公共雾用 L19/L20，保留舞台局部雾与旋转束。灯带配对位置见 `Engine_Optics_019/evidence/D079-band-placement.json`。版1雾过亮，版2桁架补光出现两颗白核。末版减雾并将珊瑚洗光移至舞台后段实际灯带，两颗白核在相同机位消失，湿地正常反射舞台。

同构建实拍在 `Engine_Optics_019/evidence/D079-strip-{entrance,transition,stage,bands-off}/`。入口帧251、过渡帧198、舞台帧231、灯带关闭对照帧207，fatal/console/page error 均零。独立局部审图确认过渡与旧亮核收敛。关闭灯带照明保留可见发光条，过渡机位舞池两侧实测线性图像亮度显著下降。数值是图像亮度对照，雾和转头灯相位未冻结，见 `D079-band-light-contribution.json`。D078 可运行包保存在 `Engine_Optics_019/history/D079-before-pink-coral/dist`。

# D078 本机预览：灯位校正和暖黄色主调（2026-11-03）

L13 从距前厅灯带出光面 1.392 m 的位置移至距出光面 0.026 m，吧台、楼座、吊灯、卡座等共 26 个调整源与对应出光面间距不超过 0.03 m。L18 对应桥底真实灯槽，资产复用现有灯带外壳和金色灯罩材质。旧入口两个亮团在关雾诊断仍存在，关泛光后扩散显著变小。正常模式的同机位同曝光两块区域近白像素总数 689→98，保留泛光。详见 `Engine_Optics_019/evidence/D078-fixture-placement.json` 和 `D078-entrance-highlight-pixels.json`。

正式切换构建 86f60d13，着色器仍为 632f519b，原生 32 灯。本机 `http://localhost:53665/?view=stage`。同源原生实拍：`Engine_Optics_019/evidence/D078-verified-entrance/entrance-0.png` 帧231、`D078-verified-stage/stage-0.png` 帧252、`D078-verified-gallery/gallery-0.png` 帧202。三组 fatal/console/page error 均为零。独立局部审图确认暖黄主调、舞台光束从实体灯具发出、入口旧亮团显著收敛。二楼左侧仍有近白小亮核，单帧未定位其精确归属。回滚见 `Engine_Optics_019/history/D078-before-golden-fixtures/`。

# D077 本机预览：官网标志和琥珀环境光（2026-11-03）

官网 SVG 源 929a23b0、Blender 源及正式导出 ad0f56ac 在 `Engine_Optics_019/artwork/D077-forgeax-brand/`。实测标志面 2.76 × 2.679 m、厚 32 mm，封闭实体，GLB 共 2416 三角。校验材质线性值对应 #E8692C，索引 UV/法线/切线通过。通过正式导入切换舞台标志，旧 D076 可恢复。

本机正式构建 7eb4c8f8，着色器仍是 632f519b。 `http://localhost:53665/?view=stage`。ForgeaX GPU 实拍 `Engine_Optics_019/evidence/D077-final-stage/stage-0.png`（帧 229）和 `D077-final-entrance/entrance-0.png`（帧 250），fatal/console/page 错误为零。独立局部审图确认舞台 Logo 的官网负形与冷暖关系，指出 DJ 台珊瑚橙和反光仍偏亮，入口二楼连桥会遮住 Logo 上半。本轮为标志及环境灯光局部交付。

# D076 本机预览：海报版「天工引擎」已替换舞台灯牌（2026-11-03）

Codex 从用户指定海报描取四字实际墨形，保留镂空与尖端，制作粉紫 LED 字面、60 mm 金属侧壁、偏移青光边和背面安装件。可编辑 SVG、Blender 源、GLB 在 `Engine_Optics_019/artwork/D076-poster-led/`。GLB a33200fd，2544 三角面，新增原生灯 0，网格、索引、法线、切线和 UV 核查见 `evidence/D076-stage-sign-export-check.json`。

ForgeaX 0.4.18 本机预览 `http://localhost:53665/?view=stage` 实际运行 a2170f18，旧灯牌 GUID 不在当前资源索引。着色器与 D072 活动版逐字节相同（632f519b）。实际舞池正面和斜侧分别见 `Engine_Optics_019/evidence/D076-stage-poster-front/stage-0.png`（帧307）及 `D076-stage-poster-angle/stage-led-0.png`（帧302），均已打开审图，fatal/console/page error 均为零。本次为本机灯牌替换及两机位检查。

# D075 供审阅：原版标题方向的断切字标（2026-11-03）

根据最新反馈重画「天工引擎」。压缩至约 5.1:1 的字标轮廓，组合前冲斜轴和横向断切。检查了四个字的独立墨形和 2000×580 预览。可编辑字形、切口、青边分别保存在 `Engine_Optics_019/artwork/D075-title-cut/tiangong-stencil.svg`，同目录有预览 PNG。阶段为字标设计审阅。

# D074 供审阅：机加工字标（2026-11-03）

D073 黄底刀锋方向被用户否定。已重画「天工引擎」的厚板轮廓、装配缝、螺钉和青蓝灯槽，深色底预览由最终 SVG 实际渲染。文件在 `Engine_Optics_019/artwork/D074-mechanical-title/`。字标供设计审阅。

# D073 供审阅：中文标题风格字标（2026-11-03）

Codex 按用户附图手绘「天工引擎」四组共 26 条可编辑路径，结合约 33° 竖笔前倾、横画切角和长刀锋。黄底黑字青边的 2100×680 预览由同一矢量轮廓渲染，实际检查了四字和导出尺寸。候选为 `Engine_Optics_019/artwork/D073-title-study/tiangong-blade.svg`，配 `tiangong-blade-preview.png`。阶段为字标设计审阅。

# D072 本机预览：恢复前倾版，仅微调「擎」（2026-11-03）

用户否定整组直立校正版 5739bd85，附中文《赛博朋克2077》标题并明确只修「擎」。Codex 恢复 D070 配置与原 9.6 m 字牌，直接对原「擎」字网格及其支撑件做 0.08 剪切回收（主竖约 4.3°），保原字高、整组包络、材质、右刀锋端点、节点变换及前三字几何。3380 三角，闭合/法线/UV/切线检查及修改面与固定面穿插检查均通过。尝试重建的布尔开边已保留失败日志。

正式接入并构建 f42fdcce，正面与斜视同源 GPU 实拍分别为 `Engine_Optics_019/evidence/D072-qing-stage/stage-0.png` 和 `D072-qing-angle/stage-led-0.png`，fatal/console/page 错误均为零。可编辑源在 `Engine_Optics_019/artwork/D072-qing/`，实际验证见 `evidence/D072-qing-receipt.json`。本机入口 `http://localhost:53665/?view=stage`，待用户看图。本轮为本机字牌迭代。

# D070 本机可看：WorkBuddy 重做舞台「天工引擎」（2026-11-03）

原 Claude-Opus-5.5 任务实际完成 16m39s。参考《赛博朋克2077》官方标题的前冲笔势，重绘四字为 9.60 × 2.403 m、60 mm 厚的立体字牌，4 网格、3380 三角。020 的可编辑 SVG/Blend/GLB 分别为 17ed6b59/134abb5f/0984b090，文件与交接 SHA 已核。Blender 同机位字身宽度正视 29.1%→53.0%，远景 17.7%→32.0%，上下沿保安装净空。详细见 `Production_WorkBuddy_020/design/integration-map-headline.json` 与 `renders/WB020_A_vs_headline_same_cams.png`。

Codex 通过正式 asset import 接入 019，补齐 `forge.json#assetRoots` 后构建 a1df5372 成功，保 shader 632f519b。新旧同机位 ForgeaX 实拍在 `Engine_Optics_019/evidence/D070-before-stage/` 和 `D070-after-stage/`，近斜视在 `D070-after-stage-angle/`。三张采样的 fatal/console/page error 均为 0。粉紫字芯沿用 3.5→10 的原生材质校准，32 灯与全馆曝光保持。前台 Chrome 一次刷新成功显示新版，193/193 碰撞 ready。独立审图确认标题份量和四字辨识改善；背景同色竖灯在部分负形里会抢笔画，旧近斜视机位裁切最左长刀锋。未做新全场、逐帧或性能验收。

本机预览 `http://localhost:53665/?view=stage`。旧 A 及接入前配置保留于 `Engine_Optics_019/history/D070-before-headline`。当前变更只交本机场景候选，已推送的 21fbeee 及旧单 HTML 仍对应上一版。接入回执 `Engine_Optics_019/evidence/D070-headline-received.json`。

# D069完成：新版工程与HTML已实际上传UGit（2026-11-02）

提交 **21fbeee390bdff3306f739e4ebbbe9e48afdcf3a**，main和origin/main一致，原生UGit历史实际origin&main同指该提交。1098项变化全部在既有Cyberpunk-PDR-2026-11-02；1080新增/18修改，无仓库其他工程混入；131项Cedar既有未物化LFS状态原样保留。1767归档文件全被跟踪，暂存字节/原LFS指针与实际文件逐项相符；checksum1766项无误。变更引用233个唯一LFS对象/238431837字节（不是新上传去重字节统计）。

新HTML **145356710字节，SHA7377cf9c131b7d108d2ce79dd912718c747dcf4ef709aee673bfbd1c20fa3138**，155资源。正确包在桌面Chrome HTTP实际启动、刷新重新进入、193碰撞ready、W前移、当前鼠标锁定成功；瞬时23–27FPS，不是完整性能或file直开验收。打包依赖旧shader的首轮失败保留，最终包内72669fba/64862793新TAA已核，不漏本轮修复。

上传内容含019/game最新作者源（归档映射Engine_Workspace/afterlife-engine）、020 A机械楔形SVG/Blend/GLB、30项原生Render/Shader覆盖、可核SHA的恢复说明和真实运行证据。不是官方SDK升级；没有新机器完整安装验收。旧版2cb2e09仍可Git恢复；原SDK/原53664未改。完整玻璃/酒液黑影、掠射高光、任意多层折射和动态焦散仍开放，不借上传签全场通过。最终回执019/evidence/D069-upload-receipt.json保生产项目；远端是提交前快照，避免自引用提交。

以下为历史过程，以上优先。

# D069打包完成，Git提交准备（2026-11-02）

精确7377cf9c新HTML刷新后再点进入也实际出整馆；新画布原生点击后HUD“键盘已就绪/鼠标已锁定”，193/193，瞬时24–27FPS。先前输入/刷新周边曾记录pointer-lock WrongDocumentError两条warning，已留在回执；当前画布点击成功，不把历史错误抹成全程0错误。新包及019 source/30核心覆盖文件完整性通过；1766归档文件checksum先核无误。准备只暂存既有Cyberpunk目录并以企业身份提交，远端完成另记实际SHA。

以下为历史过程，以上优先。

# D069最新：正确新版HTML已实际启动，整理Git提交（2026-11-02）

修正同一打包CLI的依赖所有者后，正式导出单HTML145356710字节/SHA7377cf9c…0fa3138，155资源/152去重payload均实际解码校验，包内TAA72669fba/sourceDigest64862793与已复验版本一致，Render保后TAA体积合成和外层透射背景。package manifest410fbf76，重新构建身份不同于D068图片的abd442dc，图片不冒称新包截图。

精确新HTML已在普通Chrome前台点进入后显示整馆，HUD23/24FPS为实际瞬时观察，193/193碰撞就绪；点击画面后W前移画面确有变化，Space输入已发送，不签新跳落路径全验。控制台warning/error为空，实际UI图在聊天，未虚构本地图。file直开/新机器完整安装/全程性能未验。D069-html-open与D069-package-verification记真实范围。正在只更新UGit既有Cyberpunk目录，远端提交尚未改变。第一次旧shader包保history，不发布。

以下为历史过程，以上优先。

# D069当前：上传与新版打包进行中（2026-11-02）

用户已授权上传Git并打包新版，沿用既有UGit目录。D068最后补查已完成：abd442dc实际静止投影3帧、shadow-OFF同机位及普通粉紫场景3帧，独立moving_light_review确认左音箱黑楔投影开关成立、扫光旧多弧残影消除、静态字牌/细线无明显退化；仅有限机位/采样结论，不称连续每帧/全场光学通过。原32灯、4Spot阴影容量、第一人称保留。

D069首轮单HTML145355862字节虽已在Chrome启动，但实际shader检查发现打包CLI沿用旧SDK着色器（不含新TAA），此包不发布，保019/history/D069-package-old-shader。正在以同一修复CLI的019依赖副本重导，证据D069-package-local；源/核心编译中不改。新HTML需实际打开，当前远端仍2cb2e09。归档准备包含019核心源+预编译覆盖、当前完整场景、020机械楔形字牌以及必要证据；不提交无关Cedar变更。玻璃/酒液黑影、掠射宽高光、完整多层折射与动态焦散继续未完成。

以下为历史过程，以上优先。

# 最新D066：A机械楔形已实际接入并出图（2026-11-02）

## D068当前：用户要求验证旋转射灯实体交互（2026-11-02，进行中）

当前已编译并实际运行局部修复，build **abd442dc4735eccf1ae8038d6af414699f219571aba1467f480932965f652e61**，shader manifest632f519b。发布TAA72669fba实际含新函数（D068-published-taa-check.json），未沿用旧12c95230预编译；原安装TAA仍与history原字节相同。D068-sweep-reactive12图已出，Codex及独立moving_light_review实看0/3/6/9：原多道弧形硬阶梯不再可见，光斑换侧和音箱黑楔投影仍在。本闭集残影修复有限通过，不能扩大为每帧无闪烁/24Hz无顿挫、金属镜面/玻璃/湿地完整响应。正在补同源静止3图、最终阴影OFF及普通场景细灯线；先前“候选仍在构建”是历史。

最新补记：88d42314对照build实际TAA OFF八图（D068-sweep-taa-off）已无多道硬弧形阶梯，独立Agent确认TAA路径参与；不是关闭TAA交付。019原生WGSL候选加入跨5点、深度/运动/当前邻域支持约束的局部受光reactivity，保TAA/静态线积累；整份Naga parse/validate通过。真正source shader build D068-shading-reactivity-build进行中，尚无该候选GPU效果，不称已修。原WGSL留history/D068-before-shading-reactivity；用户普通入口照明/原旋转公式不改。

已保5b807c72源/完整dist于019/history/D068-before-interaction-check，原SDK/53664/WB020不改。019增加闭集验证模式，仅保L24/L25真实950cd直射，关雾/Bloom/Skylight/其他灯，保几何/原PBR/曝光；left/right两个固定灯姿态各做阴影ON/OFF，再扫过真实音箱。普通入口的原旋转公式、全场照明和效果默认不改。固定灯位转头主要改变光斑裁切与阴影显隐，不要求投影凭空大幅转向。真实GLB音箱高.42m、底面y.45，因此投影贴近脚边；尺寸记录D068-target-geometry.json。

首版实际build ca0f4e53，4组固定对照、12张扫动图均原生Apple Metal3、无fatal/console/page错误。独立Agent moving_light_review实际审原图确认：left ON音箱左下黑楔形/OFF该处恢复蓝色受光，实体遮挡有限通过；两姿态斜面光斑和地面光池换侧，实体受光通过有限验证。right姿态音箱投影被本体/台沿挡，证据弱；不能像left单独签该姿态。**动态质量失败**：D068-head-sweep 0/6有多道硬弧形亮度阶梯，3/9边缘颗粒/分层，不能称连续扫光通过。

当前只增加head-sweep-no-taa反事实模式，其他条件保留，evidence/D068-taa-counterfactual-build.json正式构建进行中。还未修改原生TAA。源码假设：静止接收面几何motion/depth稳定时TAA可保.99历史，未对直射光变化提供reactivity；释放颜色clamp并等8次有向miss可能累积旧光斑轮廓。24Hz灯更新仍是候选，必须先看TAA OFF实际图；不把源码推断当根因已证，不将关闭TAA作为最终修复。后续若确认TAA参与，针对真正受光变化做局部历史失效，避免全屏重置/全局降history/仅标灯头模型。静态预览无RHI recorder，未伪称新tape。该阶段不等全场光影/金属玻璃反射验收。

## 旋转射灯交互补查（用户追问，2026-11-02）

当前5b807c72源未改。Codex实际补拍019/evidence/D067-moving-head-interaction/stage-shadow-0..9.png，正常旋转而非冻结，frames156..580，fatal null、console/page0；已查看0/1/3/4/6/7/8/9。源码确认L24/L25原生Spot方向与真实灯头同步，舞台区域两灯castShadow=true。图中可见光束、局部亮度与雾的变化；但当前普通扫动过程中音箱的移动投影不够清楚，不能判为连续旋转实体光影已通过。此前D063固定方向阴影开关仅证明该姿态实体遮挡，不替代动态验收。金属/玻璃/湿地反射跟随及透明阴影仍开放；不以灯头旋转、CPU更新或截图非零差值签完整交互。详细自检附在该次原生capture receipt，未新增美术通过结论。

## D066最终实际交付补记

用户普通Chrome已由CUA实际打开当前53665舞台页，前台一次reload后完整场景/A字牌可见，HUD23FPS、193/193碰撞绑定就绪，标签已保留。实际DOM和截图留本聊天工具证据；不称后台首次启动已修，也未重跑键鼠/碰撞路线。

当前019最终build manifest **5b807c72181aadb969756986bba8eb8470c9e48784b16e48201a2da4c4f26376**，正式构建/类型检查通过。实际Engine正面D066-A-HDR-front、斜面D066-A-HDR-oblique、完整舞台D066-A-HDR-stage均已出图并查看，四字机械楔形/50mm金属厚度和粉紫光晕可见；Bloom关闭对照D066-A-HDR-bloom-off光晕消失，GLB/曝光/相机相同、旋转灯与雾时相未冻结，不当严格像素AB。4组同一manifest，fatal null、console/page0，实际帧294/336、248、235/275、291。HUD约16–20FPS（本轮native观察），不是全场最低/GPU完成基准。完整收件/模型/材料与图像SHA在019/evidence/D066-current-receipt.json。

只将A粉紫LED原生材料实例的emissiveIntensity3.5校准到10，使线性亮度越过原Bloom2.2..2.8阈值；原020 GLB/Blender字形不改，全局曝光/Bloom/32灯/一二楼布局/控制保留。原SDK入口SHA906e402e未变；当前53665为授权019候选，53664及D060上传档未替换。A真实3D已交付待用户看图，不宣称独立美术验收或完整光学完成。透明黑影/掠射高光/任意介质栈与完整动态焦散仍开放。

用户已选A，原WorkBuddy任务实际Claude-Opus-5.5已完成15m10s；没有重复派任务。源020/source/WB020_stage_led_wedge_A.blend SHA5868b5f1，GLB9e8c27dd（303124字节、4网格、3158三角），SVG27171007保持冻结；旧r1/r3/B保留。已查看真实灰底/暗场正面：新金属厚字与内嵌粉紫LED、细青蓝边，旧亮矩形门头框已撤。制作记录及舞台DCC在020/logs/delivery-receipt-wb020-wedgeA.json、renders/wedgeA/；DCC不是Engine验收。

Codex正式asset import新Scene01a19bd9-8fb2-7515-9726-2d5c445b7815，019唯一活动字牌切到A，旧字牌不同时实例化。原字节收件与回退在019/history/D066-wordmark-received；Codex直接读取导入GLB逐索引检查POSITION/NORMAL/TANGENT/UV均有效（019/evidence/D066-imported-geometry-check.json），新增原生灯0，仍32。019正式构建D066-A-post-temporal-build已成功，manifest d5cfa5b4；正面/斜面实际Engine见D066-A-front、D066-A-oblique，已查看轮廓/厚字。发现原3.5发光亮度低于现有Bloom阈值，当前仅以原生材料实例把A粉紫发光校准到10，保原GLB/源/曝光/其他灯；D066-A-led-hdr-build正在构建，最终图还未交付。

方块雾影已进一步定位：实际D065-gallery-taa-off保持雾/阴影而关TAA时，明显方块污染消失；此前改变阴影精度和低分辨率深度gather未解决。失败gather源/图保留D065-volume-gather-actual及history/D066-before-volume-order，当前恢复原WGSL采样，仅修native合成所有者：表面TAA先完成，体积雾使用自有时间历史后合成到独立HDR目标，不能写回TAA history.currentColor，随后照常Bloom/曝光/色调映射。实际d5cfa5b4运行图D066-post-temporal-gallery/gallery-0/1（frames230/264）已清除所复现二楼顶棚/风管方块，最终TAA/雾/四原生阴影均保留；这是此机位实证，不称全部动态/所有视角验收。原SDK/53664/D060归档未动，光学剩余项继续开放。

以下D065和此前段落为历史过程；“待选A/B”和“尚无A的3D”等已由本节替代。

# 最新D065：用户否定字体装饰，转原创字标设计；阴影继续纠正

D066最新用户已选A机械楔形。已在原WorkBuddy Opus5.5任务真实提交020/USER_CHANGE_04_BUILD_WEDGE_A.md，UI已处理1s/思考中/Stop，回执020/logs/wedge-A-dispatch.json。用A源27171007制作真实金属厚字、内嵌LED、先并集相交笔画防共面，去旧亮矩形门头感；只写020，当前在制作，尚无本轮3D成果，不再等待选A/B。

用户明确否定r3仍是普通字、没有艺术造型。该版本不再当可验收字形，保留实际源/GLB/截图供技术对照。原WorkBuddy Opus5.5按020/USER_CHANGE_03_CUSTOM_WORDMARK.md已真实完成5m15s并停在2D：A机械楔形、B错落硬边，各为手工多边形笔画SVG及PNG，没有字体加载或后续3D。Codex已实际查看并展示两张黑白PNG，已询问用户选方向，尚待回复；不自行把未选字形做成新模型。回执020/logs/delivery-receipt-wb020-wordmark.json；A源SHA27171007/PNGdcbc2e61，B源ef96ef6e/PNGa28b6cd5。019临时r3的技术接入不代表用户美术认可。

二楼方块异常进一步单项诊断：D065-gallery-fog-off保持实体/阴影，关雾后表面干净；因此仅调阴影1536/偏移并未解决，转查体积雾合成。019独立Shader源码现改为先按每个低分辨率采样的真实深度筛选，再混合光学颜色，取代先双线性混色/固定中心权重造成的轮廓污染；不关闭最终雾。首编译因WGSL整型到浮点向量转换未显式写明而失败，实际Naga报错/失败保留；显式转换修正后完整WGSL parse/validate通过，证据019/evidence/D065-volume-naga.json。正式原生source shader build-2已成功，实际published shader manifest变为e6da075d（前版12c95230），说明没有沿用旧预编译shader；D065-volume-gather-actual正在真实出图，尚不能称异常已修。

用户恢复发送后，原WorkBuddy会话实际接到完整D064要求，保持Claude-Opus-5.5，最终UI已完成18m41s。实际艺术字源020/source/WB020_stage_led_art.blend为b865314f、精选GLB为0e1c27d2（1,474,584字节/17,362三角面），可编辑SVG为65450dcb；原黑体版已原字节归档history/r1-original。实际DCC正面/斜视及舞台上下文已交付，Codex实际查看r2正面；当前最终r3仍须以Engine图为准。发送按钮灰色是历史阻塞，没有重复派发。Codex正式导入Scene01a19ba1-52e0-7466-a68d-7b76ebdc023e并切换019活动资源，新艺术字尚在D064-art-shadow-build正式构建中；旧初版已可见的D063-led-actual不能冒作新字形。

019已出十张移动吧台近景D063-overlap-orbit，frame299..641，实际查看0/5/9未见整块跳层，尚未全场动态验收。D063-shadow-lens-build-2实际运行后，D063-lens-shadow-on/off显示真实舞台返听音箱投影与较干净表面：光源移至实测0.197m镜头外0.215m，原生shadowCasterChannels仅排除灯具对自身光源的遮挡；灯具仍可见、仍向其他灯投影。桌椅/楼梯实际图均无fatal，已查看；二楼俯视D063-gallery发现新的方块明暗，shadow-off同机位大部分消失，因此未签全场无闪烁。当前按宽顶灯的真实投影范围把阴影图改1536、宽顶灯normalBias .045m/PCF5（近吧台.003m，舞台.012m），保持32灯及四张原生阴影容量；D064-art-shadow-build后须实看二楼，不能靠关闭阴影交付。最新typecheck通过；漏MeshRenderer导入及诊断read返回值的中间错误保留且已修。原SDK、53664和D060归档未改。

新字牌10个真实glTF primitive已逐索引核POSITION有限、索引范围、单位法线及UV有限，证据019/evidence/D064-led-geometry-check.json。Blender导出警告字形缺TANGENT已披露，当前各材质均未用normal map，不把此检查称完整切线/法线贴图通过。玻璃当前不透明式黑影、掠射酒液高光及完整多层/焦散仍未完成，不套用本轮实体阴影结论。

# 当前D063恢复点：显示层级/阴影与舞台LED并行（2026-11-02）

用户补充全场检查、重点显示层级。Codex019实际扫描1626源GLB网格：精确跨对象重面主要是已隐藏旧屋灯、相邻卡座/包间共用内接面；不把正常内部接触当闪烁原因。原生透明排序器此前distance模式忽略Layer且不消费SortKey；019已补Layer主序/SortKey次序和真实包围中心距离，实际9项排序检查通过（非GPU效果）。透明酒液深度改只读，装饰叠面使用受限raster bias，严格同材质同朝向重复三角面才去重；布局/碰撞/原资产保护。当前4Spot阴影名额分配L01/L19/L24/L25，后两盏旋转灯此前未开启阴影。当前正式构建中，尚未签实际无闪烁/阴影通过。WorkBuddy020已真实派发，Opus5.5在制作精确“天工引擎”LED和安装结构，UI活动17m45s；已有源/GLB但尚未宣告收件集成。

019两层玻璃首轮侧视可见内部酒液，但掠射俯视liquid-light-3仍白亮环，未完成光学；D063-before-stage原生返回ok但PNG仍加载页，已保留并判为无效舞台证据，不冒称检查通过。后续捕获必须等待真实场景帧。原SDK/原53664/D060归档未改。

# 当前进度与恢复入口

### D062恢复点：已获核心授权；019独立引擎/完整场景候选构建中（2026-11-02）

用户已明确批准“允许在独立副本中扩展引擎”，不再等待旧D061授权问题。工作副本Engine_Optics_019/sdk/engine和game已真实建立，BASELINE.json记录原SDK/游戏与D060回退提交。原SDK入口与源码不改；原Engine_Workspace作者9项SHA已恢复为D059/D060精确字节，正式稳定构建D062-original-stable-build另保，53664仍为原工作版本。D061窄波/两次透射失败/焦散自投影都保019/original-game-experiments、014/rollback和016/d061，不把白环/黑边候选当稳定版。

019已真实修改复制的native Render源：systems/pass-selector.ts、pipeline/standard-pipeline.ts和standard-forward-lane.ts。普通未标记Forward为内层0，5件重点玻璃Forward显式RefractionLayer1；内层酒液完成后由原生graph再拷背景，再画外层玻璃，仍原Renderer和资源所有者。完整Standard玻璃/TransmissionBack只在019启用；保真实波面和一次液深吸收。该阶段是有限两组屏幕空间层，不等逐像素介质栈/任意深度剥离/完整场景光追，后续按图推进。

实际本地source rebuild编译636个Render源文件，5个公开entry输出.mjs；最初esbuild缺匹配Mac原生包，继而发现默认输出.js未覆盖.mjs导出，两次过程保日志，现已显式outExtension.mjs并核fork入口与原SDK不同。check-layer-routing.mjs实跑8断言通过，确认旧材质不重复、外玻璃不在内层提前覆盖，非GPU验收。019游戏类型检查通过。

019官方CLI首/第二次完整构建因载体未复制原node_modules外层的Mac可选绑定失败（第二次探测optionalDependencies被载体精简，未新增绑定）；已实际链接原安装同版rolldown1.0.3、lightningcss1.32.0、rollup4.60.3、esbuild0.27.7的darwin-arm64绑定，不联网升级。当前第三次有实质环境修复的构建evidence/game-layered-build-3.json、exec session74532进行中；不要重复同条件重试或在构建中改源码。

下一步：确认正式build成功且bundle含transmission-outer-backdrop，使用019官方preview另开53665；单native owner依次拍liquid-light/drinks和liquid-top，实看酒液不被外层覆盖、无黑边再继续介质/焦散。019/TASK.md为接续入口。静态焦散Cookie当前在019未绑定：D061实际自投影产生白环，不可称物理正确；需台面接收专用lightingChannels隔离后再接，不把离线102400光线数据当GPU通过。完整核心目标未完成，不发布/上传候选。

### D061恢复点：窄高光已出图；完整透射覆盖液体，已保失败；焦散投影编译中（2026-11-02）

D060已上传版本保持。Codex014/016以相同源接续，已读取原生Standard/specular-AA/TransmissionBack源和契约，未改SDK。开放杯波幅2.2→0.55mm、慢波0.60→0.08mm，保体积约束/真实网格与法线。第一版正式构建与硬件实图014/evidence/D061-two-phase-light/liquid-light-1.png：宽粉白高光明显缩成小斑，HUD24FPS；run错误0。但D061-two-phase-drinks侧视实际显示完整杯壁透射覆盖内部液体；未称通过。该源build与图保留，dist身份另在rollback/D061-full-transmission-failed。

实际原生pipeline只在背阶段和整个透射后缀之前拷一次背景，不能把TransmissionBack称任意嵌套玻璃/液体全光路。新候选保杯后壁原生透射，前壁保Fresnel反射合成，以保内部酒液；液体只吸收一次，不追加背面重复吸收。这仍是部分路径，不是完整多层折射。完整引擎扩展的用户授权已通过异步问题请求，答复前不修改引擎核心；依据AGENTS原规则。

Codex真实Blender5.2.3 CLI用当前两只开放杯的D052玻璃与D050液体网格、原L02灯位、IOR1.5/1.34/1.36与Beer吸收，追102400条光线/46367次界面事件，输出016/source/d061/two-glass-caustic-source.blend、真实光线汇聚cookie和原始irradiance数据。651路径达到16界面截断，原始结果/限制保logs/d061/photon-bake.json，峰值比1.166，不人为增强假焦散。当前候选将其作为现有L02原生Cookie，双倍灯强与半幅cookie编码相消，保持32灯；固定两杯/静止波面/固定接收台面近似，不称全场动态焦散、硬件RT或完整camera折射。

首次受限Blender在Metal初始化崩溃，backtrace已读，原log保photon-bake-sandbox-failed；允许正常进程后实际计算成功。候选类型检查已通过，正式build会话50667进行中；不要在编译期间改Engine源。完成后capture-built-D061.mjs先liquid-light/drinks/liquid-caustic查看实际效果，失败不得用第一版旧图冒称新源成功。新HTML/远端不自动覆盖。

### D060上传完成：工程、新HTML与画面回顾已更新UGit（2026-11-02）

UGit已登录UI实际推送main成功，提交 **2cb2e09bca237f6ab8f9e224e20efe3e36854749**；本地HEAD、origin/main与真实UGit历史的origin&main一致。95项变更全在既有Cyberpunk-PDR-2026-11-02，78新增/17修改；Cedar旧树没有提交改动，原未物化LFS状态保留。32个唯一新LFS对象合计245312563字节，提交指针与实际文件SHA/大小一致；686项快照checksum全相符，共687个交付文件。实际最终回执014/evidence/D060-upload-receipt.json留当前项目，远端快照记录的是提交前收件状态。

已上传D059当前Engine源码/GUID与WB018 GLB、可编辑Blender源/纹理/脚本/真实生产证据，以及更新的单HTML143631358bytes/SHA0b51d843…82a2e/152内嵌资源。精确新HTML已在普通Chrome前台点击进入后出整馆，HUD33FPS仅该帧；file直开/新控制路线未测，不称整体美术/光学终验。照片回顾Deliverables/Progress_2026-11-02包含4静图+1真实采样动图与说明/SHA，D052桌椅图明确历史、D059图片保原构建身份。旧版可从Git parenteb5761a7恢复，014/rollback/D060-before另保旧HTML。本轮未更新桌面副本。

### D060归档候选：新版HTML已出图，UGit同步中（2026-11-02）

官方已修CLI成功导出当前D059源，HTML143631358字节、SHA **0b51d84398b697f3f6163a3b31b1e6be53813a93595338b2cce58e2e7ba82a2e**、152内嵌资源；正式package会重建dist，因此新manifest **db03b29dd8b5f0ac54299d35a9c4f825c5b18177678aa6064f87d73fa50101b3**与D059照片3ec38e2b不同。已逐项核9个D059作者源SHA未变，不能把新构建身份说成旧截图身份。当前普通Chrome实际打开精确新HTML、前台点进入一次后成功显示整馆/HUD33FPS，fatal/loading隐藏；回执014/evidence/D060-html-open.json。file直开/新路线回归未做。旧HTML保rollback/D060-before及Git历史。

用户要求近期画面回顾：Deliverables/Progress_2026-11-02含4张真实静图+1实采样GIF、来源SHA/版本与说明；照片原字节未提亮或AI补画。D059总览/舞台/酒液，D052椅子明确标历史阶段；不冒称严格AB。镜面灯位酒液高光过宽等未完项保留。准备更新既有UGit目录Cyberpunk-PDR-2026-11-02，原Cedar未物化LFS状态不纳入提交，实际上传结果另记最终回执。

### D059当前交付：酒液透明、液深和移动高光已有实际画面；WB018已接入（2026-11-02）

当前入口 **http://localhost:53664/**，ForgeaX0.4.18正式browser build/preview，最终distManifest SHA **3ec38e2b24a867867b7ecc48c6fd68ba5e105297d75638150681976145f91f7d**。液深近景 `?view=liquid-top`、真实灯光反射角 `?view=liquid-light`、舞台 `?view=stage`。无参数仍门口第一人称，控制不改；J可扰动杯面。D058远端归档与桌面HTML仍为旧D057快照，本轮未重新打包/上传。下方较早D059“正在派发/流动待诊断”均为历史，不再是当前状态。

酒液使用原生Standard显式diffuseTransmission层与黑漫透射分配，去掉清酒液不应有的大面积粉白漫散射；保闭合真实体、测量液深吸收和随波更新的法线/切线。313液体对象中近域最多18件动态变形，开放杯毫米级波面和缓慢平流微波保体积约束。近域128px/once/priority20原生ReflectionProbe采真实场景；仅L02_BAR_CANOPY从18恢复到65cd、粉白[1,.45,.70]，使实际顶灯照亮杯面/柜面。其他31灯强度与全馆曝光不改，32原生灯保持。没有发光液体、反光动画贴图或SDK改动。

最终源真实硬件画面在014/evidence/D059-canopy-reflection：12帧中启动预热后的6–11可见顶灯高光沿真实起伏液面改变位置/形状，同时透出底纹及液深染色；两张已实际查看。liquid-real-timed-samples.gif只用6张真实帧、按原始采样时差播放，无插帧，不冒称连续高帧率录屏。常规角度杯底/冰与颜色深浅在实际liquid-top画面可见。只读HUD诊断显示18active、updates89→97、位移约1.04–1.11mm、lastError=null，作为运行补证而非肉眼运动替代。镜面灯位角下高光仍可覆盖较大浅粉区域，虽然随波移动，仍需进一步细化高光尺度，不能称所有视角白板问题彻底消失。原生光学仍有singleLayer/薄壳近似，未实现完整多层折射、焦散或CFD；不称全部材质/美术验收通过。

WorkBuddy原任务实际Claude-Opus-5.5完成20m2s（13:37 UI），已实看R11/R12和16视频截帧，只写018。实际Blender5.2.3 CLI生成.blend **284a0c66…51483db**、4节点GLB **badb10cd…12c022**及5机位前后DCC图。Codex正式asset import得到Scene GUID01a19ac5-5ad3-745b-a280-3f341ab888de，并已串行接入：前厅折线宽灯带、柱脚粉灯槽、舞台两侧编织板/竖灯箱、原样屋灯带冷色替换；隐藏旧对应屋灯条。复用L13至新灯带下方，1100cd不增灯；未采用其全馆ambient候选。真实最终Engine图014/evidence/D059-final-entrance/entrance-1.png及D059-final-stage/stage-1.png已出图/实际查看，fatal=null、console/page错误0，不用DCC图冒充Engine。WB018/logs/codex-received.json保存收件与集成身份。

最终入口/舞台实际HUD约27/35FPS，仅短帧观察，非全馆性能保证。保新二楼、18桌椅、六吧凳、人体尺度、前厅干燥少雾/深厅湿雾及193碰撞绑定；未追加用户已取消的AB/独审/路线回归。完整氛围、材质和光学仍可继续改进，当前为实际迭代交付，不是3A或独立终验结论。

失败仍保留：014/evidence/D059-final-liquid因Codex保留query临时Row导致屋灯查找失败，已改为遍历时复制Name/EntityHandle，后续实际运行成功；不是WB资产丢失。asset add旧文档命令不可用，正式asset import成功。静态preview明确不提供dev RHI tape，未伪称新GPU replay。源与失败图/备份均保留；详细当前源与图片SHA见014/evidence/D059-current-receipt.json。

D059用户浏览器补记：已通过真实CUA打开Chrome酒液页并保留为交付。初次新标签后台启动复现30s handshake timeout，证据D059-user-browser-open/initial-background-failure.txt；选中并置前后只重载一次，实际杯底/冰/透明酒液出图，HUD25FPS，fatal/loading面板消失。当前留在http://localhost:53664/?view=liquid-top。这不是后台启动根因修复，也未追加键鼠路线回归。回执D059-user-browser-open/foreground-result.json。

### D059当前：恢复酒液修复 + WorkBuddy丽姿参考纠偏（2026-11-02，进行中）

用户恢复酒水材质修复，新增WorkBuddy继续对照原作真实图/视频修场景。Codex负责014/016酒液/Engine；WB018独立局部美术候选，仅018写入。已实际查看原任务，UI Claude-Opus-5.5，最后HTML任务已取消，无活动生产；本次018交接已通过原任务真实UI提交，当前Claude-Opus-5.5，观察到“已处理1s/思考中”和停止按钮；回执018/logs/dispatch-ui-receipt.json，不等于产出完成。D053E显式diffuseTransmission:true/黑漫透射与017参数已构建，尚需当前实拍，不把D053D旧图当新源效果。D058 UGit快照/HTML保留不自动覆盖，不新增无关测试/独审循环。

### D058 上传完成：UGit当前工程与精确HTML（2026-11-02）

已通过UGit已登录UI将新目录Cyberpunk-PDR-2026-11-02推送到引擎pdr工程 / git.woa.com/arkliang/forgeax-cedar-forest的main。实际commit为eb5761a7e46abc1e60e8a9382375a2f728a92ef9，与UGit更新的origin/main相同；历史UI也显示main和origin/main同指该提交。609个快照文件，另仅根gitignore放行；旧Cedar源码、引擎与恢复资源无提交改动。约480MB，167个LFS引用/131个唯一新对象；HTML仍143080018字节、SHA328eaf68aefd7c3cc08e2dad4d26427690470928f2a790ecbd85ab484c10881e。原始复制文件SHA、最终SHA256SUMS和提交资源已核对。回执014/evidence/D058-upload-receipt.json。

包含当前ForgeaX0.4.18工程完整assets/GUID/脚本/skills/lockfile、WB015最终上层Blender源与纹理、Codex d050-d052 Blender源、相关d053脚本、冻结9原型及原目录已有小型历史、项目长期文档与规则、单HTML打包修复源和许可证。排除node_modules、DDC/.forgeax/.forgeax-debug、游戏dist、旧大型回滚和第三方参考视频；HTML内含运行资源。README给本机loopback查看及工程恢复命令，未声称跨机重装验收。

首次命令行push缺用户名，改用授权UGit UI；LFS上传后首commit被committer-check拒绝。本机默认私人邮箱不符合该仓库已有身份，以单次git命令使用已确认arkliang企业身份修正本次未发布提交（原adbf5ea3留本地codex/d058-pre-committer-fix），第二次UI推送成功；未更改全局Git配置或强推。克隆期间旧资源LFS下载已停止，遗留index.lock经无进程/无占用确认后改名留存；旧工作树未物化LFS造成的状态不纳入本次提交。场景修复仍暂停，截图已按用户取消，不新增验收结论。

### D058 当前任务：UGit工程归档上传（2026-11-02，进行中）

用户取消截图，要求新文件夹上传当前工程和HTML。目标已在UGit UI确认：引擎pdr工程 / https://git.woa.com/arkliang/forgeax-cedar-forest.git，main基线ed732c15。新本地工作树UGit_Upload/forgeax-cedar-forest；克隆的fetch/checkout完成后停止无关旧LFS资源下载，旧树有未物化LFS，不纳入本次提交。正在准备Cyberpunk-PDR-2026-11-02，只上传当前源码/资产/DCC/设计记忆/最新HTML，不改场景；远端上传尚未完成。D057启动成功与后续截图尝试再次启动超时均保留，归档不代表修复或新验收。

### D057 current delivery: actual Chrome startup succeeded; desktop updated (2026-11-02)

Current HTML: 143080018 bytes, SHA256 328eaf68aefd7c3cc08e2dad4d26427690470928f2a790ecbd85ab484c10881e. Project Deliverables and Desktop/Cyberpunk-PDR.html are identical. Full official CLI project package succeeded. All133 embedded compressed payloads and MIME types exactly match D056; distManifest remains334e54ce. Scene/material repairs remain paused.

The visibility-only attempt still failed with handshake timeout; its HTML, receipt and actual error remain in D057-visibility-candidate and D057-browser-open/visibility-candidate-failure.txt. The browser control channel reported visible while the native Chrome tab was not selected, so visibility gating was insufficient evidence. Final packaging owner uses an explicit enter-scene button before Engine initialization; the original30s bounded Engine timeout remains. Payload nodes retain private references after detaching from the DOM; no resources removed.

Actual regular Chrome HTTP reload displayed the button, an actual click started the scene, fatal/loading panels were hidden, captured error/warn logs empty, HUD31FPS. Evidence: D057-browser-open/click-start-result.json and click-start-running.png. This is a user browser, not a headless substitute; FPS is a momentary observation. The live page http://127.0.0.1:53861/Cyberpunk-PDR.html is marked deliverable and remains open. Desktop replacement was atomic and hash-verified. Direct file:// navigation remains untested because browser URL policy blocks it; no bypass was used. User should click the enter button and keep the page foreground during loading. Do not claim all file/open failures fixed or resume scene production.

Earlier D057 visibility-only/packaging-in-progress statements below are historical. The direct public-writer attempt used raw dist rather than CLI bundle preparation, was not delivered, and is retained. The first full CLI attempt failed only on its operation-history directory write; FORGEAX_HISTORY_DIR was moved to the writable project folder before the same CLI succeeded.


### D057 用户浏览器启动修复（2026-11-02，进行中）

用户反馈桌面HTML空白/一直加载。桌面与项目文件SHA同为d924d61c，未损坏。真实Chrome允许HTTP网页首次在后台打开复现plugin-startup-failed / app-execution-deadline-exceeded / phase handshake；证据014/evidence/D057-browser-open/http-handshake-failed.png。通过正式CUA Browser API在前台reload后同一HTML实际出图，截图http-foreground-running.png、HUD约28–30FPS、fatal面板隐藏。原生App的几次按钮刷新未观察到状态变化，不当成功刷新。前次headless成功不足以证明用户普通浏览器可靠启动。

源码核实30秒握手预算包含完整createRealm和场景装载，单HTML资源/模块解压也计入；初次后台失败、前台成功支持添加启动前可见性等待，但不宣称已穷尽所有file://失败根因。仅在官方隔离打包所有者加入进入前台后才import入口；不延长Engine超时，不改场景/SDK。保留资源节点引用后从DOM脱离，减少大data-script对网页检查的负担，仍内嵌同一数据。正式project package完整发布流程正在重导。尝试直接public writer复用raw dist时发现会绕过CLI资源bundle阶段（5188对133文件），未交用户，候选保D057-unbundled-stage-not-delivered，已恢复原文件再使用完整CLI。

file://浏览器策略仍拒绝；未绕过或将HTTP说成文件直开通过。实际本地网页已为用户打开并标记保留；当前URL http://127.0.0.1:53861/Cyberpunk-PDR.html。材质/场景生产保持暂停。


### D056 当前任务：修复官方单HTML打包冲突，场景修复仍暂停（2026-11-02）

**当前交付：单HTML已实际出画面**。文件Deliverables/Cyberpunk-PDR.html，143078733字节，SHA256 d924d61c2253d7c30d4c9d75b90da94b946bbd4f964579e6899c3d98487d1af9。官方project package成功回执014/evidence/D056-native-package.json，distManifest334e54ce100cd75e432b7921228d94302774f5edd157dbc4eadecc6cb7a05d1e，与本次冻结场景构建一致。133个逻辑资源（JS保共享身份，不重复封装）内嵌，gzip无损/内容去重，未降模型或贴图质量。

精确同一HTML经本机loopback HTTP由ForgeaX专用capture硬件owner实际出1600×1000图：014/evidence/D056-html-http/exported-scene.png。run/observation.json内记录engineFrame116、rendered=true、fatal=null、console/page错误0、资源缺失0、外部请求0，HTTP只取HTML本体一次，其余253次资源命中内嵌表。入口可见新二楼/主厅/舞台/灯光及原HUD，193/193碰撞就绪仅为绑定状态，未重跑移动/碰撞验收。截图HUD31FPS是该帧观察，不作完整性能保证。使用Apple Metal3 WebGPU/ForgeaX0.4.18；场景修复仍暂停，D053液体和WB017参数不签视觉品质通过。

**边界**：file://浏览器工具策略拒绝，未绕过；工具对大HTML页面UI读取又超64MiB，因此未完成文件直开/用户键鼠验收。完成的实际运行证据是同一精确HTML的允许HTTP原生观察，不冒称file直开已经实测。用户可将HTML交桌面Chrome手动打开，点击画面WASD/鼠标/Space；本轮不做新场景测试循环。当前loopback预览http://127.0.0.1:53861/Cyberpunk-PDR.html由仅服务Deliverables的Python静态host提供，不需要ForgeaX开发服务。旧localhost53664不是本轮交付入口。

以下保留本轮故障过程，较早“正在/待启动”以本节当前实际结果取代：

用户要求暂缓场景修复并导出单HTML，随后明确不要反复更换方案。已停止自定义importmap路线，128672415字节候选尚未启动验证，移至014/evidence/D055-abandoned-importmap-unverified.html留存，不交作成品。回到官方project package --format single-html，直接修DevKit打包所有者。原SDK/store/运行时不改，隔离工具副本014/tooling/devkit-single-html-fix内有等效source patch和实际dist diff。

已修嵌套Worker IIFE/code-splitting配置及临时目录realpath规范化；后者实测/var路径被Vite规范成/private/var，使原namespace原始依赖回退失效。具体小用例原版实际失败，修后官方bundle+write成功（regression-before/after.json及D056-native-regression.log）。扩展小用例加入URL资源中的Worker，实际查出并修复输出namespace、直接URL依赖缺失：保留输出目录归属，raw资源在临时generated目录使用硬链接别名，不新增第二个发布图。gzip按内容去重并用原生资源解码器异步无损解压，小用例核对同数据共用payload、二进制往返相同和bootstrap语法。当前全部小用例已通过，官方CLI已实际成功导出207962169字节单HTML（candidate1 SHA e0b3499a…576ca4），不是最终启动通过。浏览器工具file://协议被安全策略拒绝，不走其他UI/浏览器命令绕过；IAB/Chrome的同文件HTTP预览又超过64MiB传输上限。政策允许的同一loopback HTTP文件由引擎专用原生截图接口实际检查：GPU Apple Metal3可用、仅1次HTML HTTP200，无资源失败；但Worker把同源已嵌入shaders/manifest.json误判为external，root启动失败/白画面，故未交为可运行成品。旧HTML和capture保D056-native-first-unverified及D056-html-http。

已在同一官方单HTML加载器内修同源URL归入父页面内嵌表，跨源仍阻止、不开放网络回退；主/子Worker传递sourceOrigin。小回归及CLI语法检查通过，正在用相同project package流程重导。此前文件协议原生观察脚本还因超120s允许预算而失败（180s参数），未获取file://运行证据，且政策拒绝后不重试；后续仅使用获准HTTP源检查。本地CLI镜像曾因shebang被加到第三行而SyntaxError，已修并node --check通过；失败receipt独立保留，不当引擎/场景故障。D053/E酒液及WB017参数此前已合并编译，因用户暂停尚未最终实拍，不称美术/光学通过；本轮只做打包、实际文件启动/必要错误修复，不恢复场景迭代。原型/模型/纹理/控制源保留。

D056补记：candidate2（HTML SHA15e52442…fb49f）同源shader路径修复后实际资源无缺失/外部请求，但仍白屏：VFX启动 duplicate decoder kind "particle-effect"。完整run/PNG保014/evidence/D056-html-http-candidate2-failed，HTML原字节保D056-native-candidate2-duplicate-vfx.html。未改VFX重复检查或Engine渲染，故障归因于单HTML每个URL图分别闭包造成共享runtime重复实例。当前在同一官方single-html所有者改为保留dist逻辑模块身份，以标准System.register注册/链接，主线程和每个Worker各自单例注册表；嵌入SystemJS6.15.1 MIT运行库及许可证，无CDN/网络加载、无游戏依赖或原SDK/store写入。TypeScript6编译明确处理其System格式弃用诊断；小用例还发现import后本地re-export需转为源re-export，已修并实际验证同一单例、初始化一次、live binding更新、import.meta逻辑URL和顶层await。日志D056-module-identity-regression.log中的原版Build failed是预期红用例，随后固定所有者绿；不是完整场景启动通过。当前相同官方CLI完整重导中，场景修复仍暂停。备份脚本首次因系统Python pathlib缺hardlink_to在写前退出，随后用os.link成功保留candidate2，未删失败产物。

### D053/D054 当前恢复点（2026-11-02，酒液修复中；WorkBuddy已真实派发）

用户恢复电脑控制后，正式 cua_repl 在原 WorkBuddy 任务“按原型制作Cyberpunk PDR完整3D场景”实际提交017后处理交接，模型选择器 Claude-Opus-5.5，10:08 UI 出现“已处理1s/准备中”和停止按钮；最初等待模型响应，随后真实运行命令，10:22原任务显示已完成13m40s。实际已交付post-profile.ts（SHA6d8b80e1…3bdb30）、INTEGRATION.md（881eaa0b…606b3c）、15源文件读取SHA回执、类型检查和参数自检日志。它们是生产参数，尚不是实际运行效果通过。提取的脱敏UI回执在 Production_WorkBuddy_017/logs/dispatch-ui-receipt.json。其唯一写入白名单017，Engine/014/016/旧015只读，不启动第二引擎；实际收件回执017/logs/codex-received.json。Codex已将模块原字节复制到Engine/assets/pdr-post-profile-wb017.ts，串行接现有Camera Bloom/GTAO/SSR及瞬移historyVersion，保ACES/曝光/TAA/32灯，未新建管线；当前合并源类型检查通过、正式构建中，待实际图。D054修改前源在014/rollback/D054-before。前次UI不可用/插件权限not_installed是历史状态，不再要求用户重复授权。

酒液仍未完成：D053修改前D052源/完整dist在014/rollback/D053-before。首轮Standard深度纹理材质实际build manifest 1f27ede20cc930cf3c0f8b68abdbf1bb8ddde946d067266a83ae09053a38aa4d，六张实际图仍偏平，保014/evidence/D053-standard-depth和016/exports/history/D053-standard-depth。第二轮原生single-layer-medium build manifest 3ed3718376c645fddf0724423bc7a8bfcbfe6101a36d5bb25e2337a6a5950101，八张真实图液体几乎消失，不可交付；源和失败图保D053-medium-unbound。此路径未完成诊断，不能把未声明可选动态输入的事实直接当作消失根因；仍不可拿编译成功称效果正常。

当前回到原生Standard透射/真实闭合液体，候选C使用正式作者Surface明确外部界面法线及实测液深吸收纹理，新增真实行进细波/随形法线切线/体积补偿，不改SDK。CPU源液面法线总体向上，因此白板根因未证明为CPU翻面；C候选正式构建与五张实拍仍粉平，已保D053-standard-surface。D候选尝试diffuseTransmission=1/黑色漫透射以清除无散射酒液的漫反射，但实查发布WGSL没有diffuseTransmissionTint：原生可选层默认false，参数存在不等于已编译启用，画面确实未改善；源/图保D053-diffuse-switch-off。现E候选按真实static-switch契约显式diffuseTransmission:true，保原生镜面接口/吸收/背景透射，与WB017参数一起正式构建，尚待实拍。保D051干燥少雾前厅、深厅湿雾、布局/二楼/18椅/六凳/32灯/1600×900及第一人称。仍非CFD/完整嵌套折射/焦散。默认PATH调用pnpm缺入口已留错误，使用项目既定工具链；类型检查发现nullable材质值和可选passes，按真实类型收窄处理中。不追加无关回归/独审循环。

### D052酒水清玻璃细化与真实多机位交付（2026-10-31，已构建运行）

**入口：http://localhost:53664/**。可直开[酒水](http://localhost:53664/?view=drinks)、[桌椅](http://localhost:53664/?view=chairs)、[舞台](http://localhost:53664/?view=stage)，均为同一完整真实场景的预定义相机；普通入口仍门口，R返回门口。当前正式preview PID50109/会话8752，关闭后双击Engine/open-built-scene.command重开。ForgeaX0.4.18未升级，SDK核心未改，WorkBuddy/Cursor未恢复。当前build manifest SHA **de8e499a59993de5a94a22a60d870be76025fe5f017741f22818fee32516c95f**；014/evidence/D052-build.json是真实成功receipt，WASM URL/chunk-size警告原样保留stderr。没有使用validation-only材质配置。

Codex016独立Blender5.2.3实际提取原GLB五件重点杯瓶的内外轮廓，保原米制尺寸与实例位置，128周向细分、最大0.45mm真实倒圆，保内外壁厚/杯沿/瓶口/底缘，输出UV/平滑法线/切线；不是AI图或Gemini产物。源 **016/source/d052/hero-glass.blend** SHA c835358e37161a6b68e1bf581278566e6f93931d0befc6186ce8e893e15b7495，正式导入Engine/assets/PDR_Hero_Glass_D052.glb SHA7c813d4660d1d36fc4fe0da1ce3b743a13b23174f6f0be6701ca0c9735328d64。五件分别26880/32000/24320/21760/10240三角形，仅替换原五件重点外壳；不是全馆313件都换高模。实际脚本、receipt、尺寸在016/scripts/d052与logs/d052。

313饮具外壳改为正式Standard Surface作者材质→正常shader cook→Pack/GUID加载：去灰白漫反射、视角Fresnel覆盖、原生GGX/IBL/直射反射，前向清透、斜边受光。内部液体保原生体积透射/吸收，并增加m3小幅重力毛细模态、J扰动瞬态衰减，保闭合网格/体积校正及随形法线切线。**外壳仍无真实折射/多层光路/焦散，液面是受约束模态近似、不是CFD。** 酒液上表面部分粉白高光仍偏平，未宣称完整光学或美术通过。

当前同源实际Engine图在 **014/evidence/D052-built/**：drinks-0..2可见清玻璃/酒液/冰块，stage-0..2可见同一固定视角下两真实灯头与光束转向，chairs-0..2可见桌边普通椅朝向桌心，entrance-0..2可见干燥低雾前厅及保留的新二楼。官方Engine capture API使用自己的headless hardware owner，Apple Metal3；未操作用户标签/发送键鼠，URL机位是本项目闭集功能，不提供任意代码/坐标写入。各capture JSON内嵌独立完整report，12图fatal均null、console/page0、资源请求失败0；HUD193/193碰撞就绪仅表示绑定，不是重跑路线验收。没有重复AB、回归或独审报告。

短采样：酒水帧号差/实际采样时差约24.16..24.35帧/s，舞台29.44..30.22、桌椅29.49..29.82；首张HUD分别24.0/29.9/29.9，门口29.9。没有这些机位低于10的证据。含截图开销、headless硬件owner的**提交帧观察**，不是GPU完成时钟/全馆最低保证，也不能与D051 headful窗口称等条件提速。保1600×900上限及全部现有后处理。

保D051前厅干燥/几乎无雾、深厅连续积湿与动态雾、18椅/两套悬挂扫射Spot、二楼/人体/六凳/32灯；未擅改建筑。旧完整源码及dist在014/rollback/D052-before可恢复，D051/失败图保留。下一步仍为液面高光层次、远处细水滴可读性与材质受光美术细化；完整嵌套折射/焦散、全馆性能最低值、旧HMR根因不签通过。D048不追加重复验收循环继续生效。

### D051干燥前厅、桌边普通椅子与桁架旋转射灯（2026-10-31，已构建运行/实际出图）

**当前交付入口：http://localhost:53664/**，官方`project build --target browser`+`project preview --port53664`，当前服务PID28515、exec会话78618，服务dist，不依赖有问题的DevKit热更新。Vite监听IPv6回环，`127.0.0.1:53664`不是可用地址；关闭后双击Engine/open-built-scene.command重开，源码有改动须先重新build。真实构建manifest SHA **df511a064f6176af4d2a902221b7c3c65cdda1055fd513eff40811033bd7d2a5**，receipt/evidence/D051-dry-floor-build.json。ForgeaX0.4.18/Apple Metal3 hardware、正常browser产物，未用validation-only材料配置、未改SDK/换引擎。

最终实际图在014/evidence/**D051-built-dry/entrance-0..3.png**：0为门口干燥前厅，1为前厅向桥下移动，2为桥下干湿过渡，3为舞台前湿地/雾与两束桁架射灯。文件名entrance来自采样器，**不是四张都在入口**。外部输入发生于采样期间，后3张键盘已接收/鼠标锁定/视角移动；采样器仅调用第一方Engine capture API，没有操作用户浏览器、发送按键或改相机。不能称固定机位测试、Codex完成了指定键鼠路线或碰撞回归。四图native rendered=true、fatalError=null、console/page均0，HUD碰撞193/193就绪；新椅Mesh先于物理建体接入，未另跑路线验收。

画面实际纠偏：首个构建的前厅仍像湿镜面（旧图保留D051-built/），发现材质同时绑定原ORM与已包含ORM.G的自定义roughnessTexture，造成粗糙度重复相乘。已去原packed绑定（原颜色/AO保留），并将前厅干燥瓷砖roughness下限设.58、局部.58..65；后舞池仍.09..115湿面/保粗糙砖缝，z=-29..-22平滑过渡。新门口图不再有清晰灯带镜像/满地水感，舞台前仍有SSR/Probe反射。两束蓝/粉Spot实际可见，真实灯头/光向按源同步24Hz扫射；非生成锥体。源里18个普通桌椅已换真网格并重排朝向，实际场景可见，但没有单独近景美术终验。

**帧率边界**：最终4张HUD依次29.9/28.0/31.9/29.9FPS；同一实际构建帧号356/462/566/668，约10.849s、312个已提交帧，分段28.33..29.19帧/s。来自有截图开销、且视角在变化的短采样；不是GPU完成时钟、严格固定负载基准、全馆最低值或保证。前厅/舞台这些实拍未见低于10，初次加载仍有shader/资源预热。保持1600×900内部像素上限，不能把它与旧1920×1080的9..25FPS称等画质提速。原测普通完成帧窗口因live服务失联未运行，不能拿本采样冒充。原始record/timing/report在D051-built-dry/capture-and-frame-observations.json。

热更新阻塞保留：9d949虽曾出首帧，随后无源内容变化时反复reloading/starting（f645→4ad7），已核授权源哈希零变化/观察到mtime也未改；**根因未确定，不怪用户/WorkBuddy，不声称SDK已修**。为停止自动重载耗费，已正式dev stop，采用同一项目既有公开build/preview路线。static-dist-host不支持dev RHI capture，不等引擎效果没渲染。第一次built抓图因用IPv4地址被拒，另一次在preview监听前启动抓图被拒；随后确认localhost正式manifest HTTP200才重拍，错误保留，不循环盲重启。

剩余：玻璃仍为D050薄壳近似，多层折射/焦散未实现；独立细水滴的远景清晰度、液面高光与完整材质美术仍待改进；没有本轮完整空间/美术独立终验、全路线碰撞回归或全馆最低帧率保证。按用户D048未追加这些验收循环。原二楼/门墙/人体/六吧凳/32原生灯/完整主布局保留，WB/Cursor未恢复。

此前失败恢复记录（已转构建预览）：378ccbf0首轮新源启动实际失败于installMovingHeads迭代Name查询时新增Visibility组件，报QueryIterationInvalidatedError（3013→3014）；完整错误evidence/D051-start-after-stale-owner.json。已正式stop后将待替换灯具先采成实体清单再新增组件，tsc再次通过，以修正后的9d949c35启动；后续热更新失稳与正式构建交付见本节顶部。原始资源与失败证据保留，非同条件盲重试。

最新资产：GLB SHA bffccc574b25eea0ffd0925d7647772c69b166eee0019ec6fa19f0cb24b97462；Blender源在保存独立资产库显示布局后SHA eda72b6a2f2b3094fda251ae0e1faa3e8bed9ef67c2a7719184319c1bc02106b，4个Mesh几何与正式导出相同，库内位移仅用于编辑预览。四Mesh GUID从正式Meta读取：chair01a19043-06fe-7abd-bee2-3bbc7a1d954a、head01a19043-06fe-7abd-bee2-3bbdc32f9c5c、mount01a19043-06fe-7abd-bee2-3bbe2acfb9a9、yoke01a19043-06fe-7abd-bee2-3bbf12acefd4。Pack已实际引用。014/probes/D051-stage-pose.js、D051-chairs-pose.js、D051-current-state.js和measure_D051_frames.py为随后必要原生画面/普通Render完成帧测量入口；不是已经执行完成。

用户最新明确前厅几乎无雾且地面干燥，取代D049全公共区积湿。014将同一雾/湿地mask改为深厅主体，在Engine z=-29..-22连续衰减，前厅/入口为0；删除三个前厅体积源，保舞池全高动态与SSR，真实前厅灯未关闭。全域源5→2、合局部喷口7→4。深厅主介质extinction .038→.018，以减弱此前舞台粉罩；不是最终雾品质签收。

用户确认修的是桌边普通椅子。016独立Blender5.2.3实际制作共享椅1432三角形（.47m宽/.4855m深/.8344m总高，座面.46m）、安装座1168/云台476/灯头1668三角形；源source/d051/chair-and-moving-head.blend，导出exports/d051/chair-and-moving-head.glb。原始GLB普通椅背位于局部-Z，上轮摆放按-Z当朝前，出现背朝桌心；本次资产明确前方-Z，修18个RTABLE_E/W普通椅，桌位不变、座面朝桌心，中心距.76m/桌边至座前约.1775m，在物理碰撞建体之前换Mesh/Transform，因此碰撞引用新椅网格。六吧凳/12上层包间椅保持。

灯具正式asset import为assets/PDR_Fixtures_D051.glb，当前Pack声明4个Mesh依赖；2套真实mount/yoke/head夹装在原STAGE_TRUSS上，光心y4.82/top夹具约5.47、x±2.2/z-39.6。复用原L24/L25，950cd/inner5°/outer11°，灯头与Spot真实方向24Hz同步缓慢扫射，保另四盏舞台wash和全场32灯。沿用真实体积介质，不生成装饰锥体；最终可见光束仍须看实际引擎新图。

性能：已实拍9..25FPS是D050局部HUD读数，非稳定基准。最新启动恢复后端口61291又ECONNREFUSED/进程不存在，D051椅前截图与CPU基线因此未取得；错误文件均留存，不伪造前图或推定GPU崩溃。官方dev start先报stale owner配置冲突，已用正式dev stop清理该失联登记，再以**新源**启动，并非同错循环。引擎源优化：删除前厅无效体积/复用深厅密度缓冲、去水滴逐顶点临时数组、相机viewport/lens仅输入变化时写；将内部上限1920×1080改1600×900属于**新的画质配置**，不能据此声称等画质提速。保全部现有后处理效果。新源tsc通过；正等378ccbf0真实运行后测普通完成帧窗口，不跑整套回归/独审。

失败/修正保留：首版Blender导出前向转换(-Y实际映为+Z)在运行前发现，已旋转真实chair/head网格180°并明确GLB为-Z前方；首版源/导出在016/exports/history/D051-coordinate-attempt，014旧导入副本移到rollback对应目录，采用正式新源身份。第一次集成脚本cwd路径错误在读文件时停止，默认PATH的pnpm找不到其包；随后用正确项目根及已知工具链完成集成/编译。DCC产品图首跑无World报错、显式创建World后成功，均不是新引擎效果图。实际DCC图016/renders/d051/D051-DCC-chair-and-fixture.png。

### D050独立水滴与酒液动态（2026-10-31，已接入/实际出图，品质仍有缺项）

当前持久实现revision918cde49-d8ea-437f-afeb-8397f14d2267已实际运行，源内固化薄壳饮具、液体体积补偿和五盏吧台灯18/8cd粉色照明。实际PNG：014/evidence/D050-persisted-drinks.png（酒水组）、D050-coupe-close.png（液面近景）、D050-stage-water.png（舞台雾）、D050-nozzle-near.png（喷口附近方向）。2400×1766实际渲染、各capture的console/page错误均0；首轮缺切线白屏已用含切线的真实网格修正，而非关阴影或改SDK。实际液体10项近景更新/313个饮具薄壳/183模板匹配，160容量水滴两个网格批次，运行中约108..122滴；这些数字不代表肉眼质量验收。

液面新增按真实闭合三角形有向体积梯度计算的补偿；固定XZ时Y位移对体积线性，含非对称冰孔，在浮点误差内约束体积。液体仍保原生IOR/厚度/吸收/透射，饮具外壳用原生受光alpha薄壳适配singleLayer=true/背景仅复制一次的引擎限制；没有外壳真实折射/多层光路/焦散。实际仍可见：部分液面高光平、容器叠加次序/穿透不够自然；舞台仰视雾偏亮并有带状/三角形分区读感，细水滴在远景和当前近喷口图未形成清楚可追踪运动。这些品质缺项保持开放，不能用状态计数关闭旧N01/N02或宣称高保真完成。

真实液面固定机位8帧采样在014/evidence/D050-liquid-motion/，原始时码1.40..20.92s、frame2310..2821，按实际间隔生成D050-liquid-motion-sampled.gif（22.305s/无插帧、非连续录屏）；只作当前实际动态展示，不据非零差值宣布可见波动达标。D050-spray-motion/也是8帧实际采样，但仰角过大、主要拍到顶棚，**不是合格的水滴动态证明**，保留不删除。采集后预览页关闭，status为waiting/bridgeConnected=false，明确错误Target page, context or browser has been closed；不是已证明GPU崩溃。D050-return-entrance及capture因此失败，留证不冒称成功。已对这次关闭执行一次官方stop/start恢复，恢复后的入口以本节随后记录为准，未追加AB/回归/独审或操控验收。

最新：首轮b5b792a6虽启动ready，但真正出图时shadow_caster报顶点slot3切线缺失，白图/结构化错误已留D050-first-failed-run，不能当渲染完成。液体原生状态已有313对象/183模板匹配、近景10项更新/无数据错误；水滴112/160及地面终止计数在更新，这些不抵消GPU失败。已在自有水滴批次加入正交单位切线流及动态切线更新，使用标准布局打包；保阴影和SDK不变，以明确源修正重新启动。没有同条件盲重试。

用户要求继续，Codex016在独立Blender5.2.3 CLI实际制作五类细化闭合液体和2.4mm直径水滴模板；不是WorkBuddy/Gemini调用。以当前bcf6514f真实液体顶点/索引为输入，Simple线性细分保原边界和冰块孔洞，不改杯瓶/家具/上层/人体。源source/d050/liquid-droplet-templates.blend SHA b5c31f0a；导出exports/d050/liquid-droplet-templates.glb SHA e14010f1，正式asset import已建立六个Mesh GUID并在原Pack声明依赖。第一轮脚本路径parents写错在读输入时失败，尚无越界写出；修正后完成，失败日志保留。

新增pdr-liquid-motion.ts：在原313液体实例里按尺寸匹配细分模板，近处最多18项更新，远处静态保留；小幅角向重力/毛细波、固定接触边缘、均高一阶保持，更新位置/法线/正交切线，液体按原颜色吸收/IOR/真实厚度走原生透射，无自发光。J触发短暂扰动，9保原酒水近景。pdr-water-droplets.ts用两批原生PBR闭合网格表示最多160水滴，真实米制半径.45..1.55mm，重力9.81/线性阻力/风漂移/中央地面Y0终止；没有为每滴加人物碰撞体。属于受约束运动近似，非全场碰撞/双相CFD/倒酒或焦散模拟。雾、湿地、二楼和32灯保留。

一次编译检查发现原生Camera实体号需EntityHandle类型转换，已修正并通过最终编译；没有运行测试套件/独审循环。当前正式启动实际Engine。最初欲拍旧酒水机位时已有实例revision不断变化，release/eval/capture均stale，失败证据D050-bar-*及D050-drinks-initial保留，不能说取得基线截图。已停止旧运行服务，采用新实例继续，未循环重试。浏览器读取工具明确报Work设置禁用；本轮不操作用户浏览器页，仅用工程CLI/DCC/原生渲染接口。修改前回滚014/rollback/D050-before。

### D049 FX continuation: implemented and running (2026-10-31)

Final entry: http://127.0.0.1:53664/ ; revision69416cee-c2ed-430f-8f9c-53d9d8910601 is ready on hardware WebGPU after attribution-comment-only HMR. The effect code is unchanged from the505e78e4 actual images/GIF below. Final screenshot:014/evidence/D049-current-entrance.png. Codex open request returned queued; use the clickable entry to open immediately. No new acceptance claim.
沿用已集成的WB二楼bcf6514f，不修改GLB/布局/人体/控制。旧owner夜间已断开，已正式停止再编辑源；修改前014/rollback/D049-before。当前增加共享publicAirMask米制边界，用于门口→前厅→桥下→深厅及吧前公众通道的连续雾/积湿，不将二楼或VIP一并打湿。前厅照明复用三盏原天花灯，深厅复用原L31/32，主密度5源+喷口2源，原生灯仍32。新雾为较低背景/高空间对比的横竖平流与卷散密度，代替仅明暗变化；全高技术界9.7m高于实际屋盖8.6，避免人工平顶。

两喷口体积已从未过的R06局部烟云换成按发射年龄运输的三维扩张雾团：向上3.7m/s/减速1.1m/s²、向前漂移与横向滚动，高处扩散后回落，非固定锥体。属于实时光学近似，非真正液滴/双相CFD；R06源/缓存历史保留。相同公共范围地面沿用D047非周期微法线/砖缝粗糙/干湿过渡+原生SSR/Probe。原20相机增加原生GTAO半分辨率中档、TAA与明确ACES常量，Bloom保原低强度，未改SDK。实际revision505e78e4/URL52710硬件WebGPU已出帧。7体积owner/accepted/4pass/235,357,056bytes；SSR admitted/deferred/history stable，两个Probe accepted/active各2、generation1/12faces；TAA stable/history committed。相机实际ACES=4、TAA=3、AmbientOcclusion.algorithm=1（GTAO）、中档/半分辨率，实际ssao-calc/blur与taa-resolve等工作存在。旧tonemap=1并非ACES，已用明确常量纠正；不把旧截图倒写成ACES。此处是接入/实际运行事实，不签全项光学或美术终验。


同源真实图：014/evidence/D049-entrance.png（前厅覆盖/反射），D049-stage-source-view.png（舞台前全高），D049-wet-floor-current.png（干湿地砖/招牌与灯带反射），均实际PNG无console/page错误。10帧固定舞台前采样时间1.4..26.6s、原始帧号6603..7223，按实际间隔生成D049-fog-motion-sampled.gif，总显示27.98s；约每2.8s一帧，非连续高帧录屏/无插帧或加速。高空/边缘云团位置与形态有可见变化，但不以采样图或tick数宣布独立美术通过。动态仍属三维密度近似；独立液滴、酒液流动和最终材质/舞台美术保持未完成。

拍摄时dev camera set返回observer新位，但图仍为门口；释放observer再用源内inspectAsset后取得实际台前视图，D049-stage-flow.png因而是门口旧机位，不能当台前证据。未确定其一般根因/未改SDK或关Worker。最后仅整理两处源文件作者注释（R8地面/WB二楼/CodexFX、旧R06历史），引发正常HMR，效果实现无改；已恢复，最终入口见本节顶部。按用户D048未追加AB/回归/独立审查，旧开放项不自动关闭。

### D048按用户要求直接替换二楼（2026-10-30，已接入并启动）

用户要求不再测试，直接用WorkBuddy二楼替换当前素材。本轮已停止追加AB/回归/独立审查；不声明新上层已通过验收。采用015最新r4真实blend 0de38371/GLB52763844，在014选择性组装：保R8一楼/舞台/吧台六凳，替换二楼平台/走廊/四间门墙VIP/家具/双梯玻璃/顶棚与相关安装构件。D047 v2湿地反射、现有雾、第一人称控制均继续使用原代码；新增包间等实体加入碰撞名册193项，此数字是接入清单，不是路线验收结果。

合并资源assets/Club_Upper_WB015_bcf6514f.glb SHA bcf6514f4651839ea20ec9022897be81ca7e05c394ea22302e8fcf9eb7e39f78，74,275,732bytes；通过正式asset import生成新Meta与Scene GUID 01a18cc0-f159-7553-a50c-527de6f6d645，并已更新原Pack/forge入口。保32原生灯，四房用4个现有灯名额；L31/L32身份保留位置随上廊调整。WB原源/导出不改，旧R8与源码在014/rollback/D048-before可恢复。

必要导入修复留证：第一次误用旧Meta的source/index导致pack-orphan-meta；随后正式导入指出WB specularColorFactor=1.1超glTF规范、两个匿名Sampler歧义。在集成副本将物理参数夹到1.0并命名Sampler后正式导入成功，不冒称SDK修复。失败副本在014/D048-failed-import及evidence/D048-*。实际ForgeaX已启动：revision cf16774e-c795-4191-a345-984c2d0c3926，硬件WebGPU，入口 http://127.0.0.1:50893/ 。实际交付截图014/evidence/D048-upper-corridor.png可见升高屋盖、二楼玻璃和包间门墙；名称是拍摄用途，画面从桥下看上层，不当走廊第一人称证明。193/193碰撞绑定就绪可见于HUD，未另走路线/回归测试。已向Codex提交打开新入口请求，工具返回queued（本聊天显示时打开）；原5/6固定上廊、N楼梯入口、R门口及WASD/鼠标/Space控制代码保留，本次未重新验收输入。本次二楼直接替换工作完成，按用户不追加测试要求结束对应自动监管；旧开放问题记录保留，不自动签通过。

D047补记：v2实际revision f7f1e36e出图与源已留存，非周期微法线、粗糙砖缝和干湿边界已实际可见；相应真实图evidence/D047-v2-*。旧下一节“待重新启动出图”为历史状态。连续运动/全前厅雾等旧开放项未被本次直接替换自动关闭。


### D047雾区积湿反射已实际接入，薄膜质感修正中（2026-10-30）

用户要求雾覆盖地板水反射。Codex在014串行新增assets/pdr-wet-floor.ts及原pack绑定，只改三地面网格的UV1和两类地砖材质，原GLB不改，WorkBuddy015不参与。当前实际雾footprint为深厅x±8.2/z[-43,-22.5]，不是前厅雾已完成；湿区按此限定。原位置/索引/UV0原生逐项精确相等，169碰撞仍ready（D047-geometry-proof.json）；人体、主布局和32灯保持。修改前回滚在014/rollback/D047-before。

首版实际revision2986caf0/URL61879，native verify2400×1766/errors0，类型检查/项目检查和5项相关控制测试过。原生SSR admitted/deferred、history stable、六项pass roster；两个Probe各activeGeneration1/无pending/合计12faces，screen外仍依靠Probe，不叫硬件RT；hitCount未测为null。六张同源真实AB图D047-AB-*（湿/干均SSR ON、湿SSR OFF/ON、低/侧），曝光.6，雾冻结；实际干湿和SSR贡献可见，不仅配置。独立审查初版重复sin波让薄膜像池水，砖缝未独立保粗糙。初版源/图身份保留016/exports/history/D047-wet-v1及014/evidence；运行normalScale.22试验减波但会连干区法线压低，不直接作为最终源。

现已在停止owner后改为非周期细微高度梯度，仅wet分支变平，并从实际原ORM的高粗糙砖缝/崩口保粗糙（源G分布已读，Dance高值约173..194/255、Floor约242/255）。原base/AO保持，湿rough候选.09..115、干粗糙从源图采样，linear world maps升1024×2048。此修正仍待重新启动出图，不能拿首版技术通过套新源；尚无本轮最终IAB输入/reload验证。雾N01/N02/N03、湿地动画/水滴和全套后处理未被该项自动关闭。

### D046已实际恢复WorkBuddy，S30产物与独立玻璃P1（2026-10-30 18:42起）

用户新指令“看一下，然后再继续做”后，Codex实查原任务仍停17:06的11159；按D046新授权，在同一任务18:42实际提交一次保存点接续，仍Claude-Opus-5.5，只二楼。已核UI停止按钮/生成与实际Blender5.2.3 CLI；不是仅排工。TASK当前入口与handoff/07已更新，证据015/logs/D046-user-resume-*及D046-resumed-full.ax.txt/png。喷雾/下层/Engine仍未派回WorkBuddy。

S30实际首跑反打机位踩桌椅失败（run1/fail1原样留存），生产者调整至通道，run2真实S30_OK。新source/club-workbuddy015-upper-final.blend SHA d4341ccb26569cbce851e7ddaea0a6944330771b6ffcfb9c149313081d0a89cf；完整GLB394b14c5ea56437dbd7402bf9a167930f169e2e7b00a2cfedab1986b23a8553e、57398836bytes。Codex逐字节核并冻结validation/codex_supervision/s30_snapshot；旧ccef输入不变。当前尚未替换Engine。

接续实际运行约16分钟时已生成20张原夜景二楼图，渲染脚本与receipt可查；WorkBuddy自检指出两张楼梯着陆图被VIP南横墙挡住，需重拍，不能因射线距离≥.6m就认为构图通过。原夜景组已保留为renders/failed_r1_d4341ccb/upper_final_night，不将这批失败/旧SHA图作后续新源验收。工作光诊断另行后台运行，不当夜景/原32灯交付。具体东梯玻璃纠偏已在原任务队列真实可见，未停止其正常生产；等待其实际消费、修源及新SHA后再关闭P1。

随后生产者实际S30 run3补DOORIN/楼梯下看和着陆构图，输出源af69cf1af14f63a1ccbf17bebe492ada28d3fa283bf172241ead1e9325b6b3b4、GLBd3969beaf28d6d34af0586aae780baf9eb8190edf2cb9905941a99cec164aa0e，已另冻s30_r3_snapshot。这是合法二楼机位工作，不是已修玻璃：当前生产脚本玻璃q分支仍保原东梯绕序，独立东梯P1不能仅凭新hash关闭；用户纠偏在下一安全小步队列，待实际新几何复验。无引擎覆盖或新美术终验。

该af69源的26张Cycles夜景现已实际完成，render-receipt-night逐张SHA全部核对，并冻结到s30_r3_snapshot/night；曝光1.45、原源灯光、无雾，与另跑的工作光诊断严格区分。已交独立美术Agent检查二楼/四VIP/梯廊，不派其重做下层。实际UI处理28m41s、1后台任务、Stop及Claude-Opus-5.5仍可见，未再出现11159；东玻璃纠偏仍在队列，尚不称已修。最新UI留证015/logs/D046-current-active.png。新上层仍未导入ForgeaX。

19:12监管：WorkBuddy实际30m6仍活动，开始四个着陆/下梯低清预览，没有重新派工或取消。独立26图报告s30_r3_snapshot/review-visual.md已完成：门墙/SHOW座面及上廊玻璃有实证改善；CAM16两图仍近墙挡、东玻璃P1保留，软包重复/高屏围笼/酒店式外廊未过。已把报告与限定上层修正顺序追加到原排队08 handoff，等待安全小步消费。不得把曝光1.45与旧S20曝光0之差称照明改善。

本轮Codex尝试D045零密度GPU对照前，IAB连接实际browser.user unavailable，原生eval可返回调参资源，但随后verify因live-revision-stale失败（D045-zero-positive.json记录actual revision0ffb6eb3）；没有取得新的对照截图、没有修改雾源码或清零默认参数。不能把本轮称单owner/GPU零密度验证通过；旧c468七图只保原身份。继续使用可行的原生观察路线前需解决观察实例身份，不能循环恢复或拿状态/tick替代像素。

独立空间检查查出实证P1：STAIR_E_GLASS六片闭合但全部内向，每片有向体积约-.0053756m³，Blender总量-.0322536578m³；西梯六片/四上栏64片正且外向，没有负缩放。东梯doubleSided=false存在剔除/折射体积风险，生产者UV/N/T“FAILS0”不能覆盖。10新机位支撑/站立/头顶/视锥实际通过；梯踏步等非填充与下层/6凳保持。证据s30_snapshot/review/glass-orientation.json等。已实际把handoff/USER_CHANGE_08_EAST_GLASS_NORMALS.md送入原任务安全小步队列，要求仅修东梯玻璃材质面，保夹具/西梯/上栏，重导后以新SHA复验；没有取消正常生产。UI同时有原夜景二楼渲染后台任务，尚不签终验。

Codex雾v2实际验证revision c468df09、URL50712；7张真实新图/状态/renderer在014/evidence/D045-v2-*，结束已恢复animate=true。类型修正后通过，World.insertResource已正确注册有界调参。独立确认比v1遮蔽下降，但N01色罩/N02可追踪翻卷仍未过，不能用更大的像素差签运动。另IAB实际Digit5看前厅（D045-v2-front-uncovered.png）暴露范围遗漏：仅按ARCH_DANCE_FLOOR标签覆盖漏掉约188㎡前厅中央空地，与185㎡舞池同量级。独立真实测量在s20_snapshot/review/fog-coverage-bounds.json/FOG_COVERAGE_NOTES.md。下一步须先补门口→前厅→桥下→深厅连续全域及吧前公众通道，保全高度；以单owner零密度对照核真实GPU动态，再补真实时差连续运动证据/横向穿视线流动，不继续只改数值后宣称完成。水滴回落、局部湿地SSR、五项后处理与新二楼原生接入仍待完成。

### D044/D045全场全高动态雾：首个原生版本被独立否定，v2验证中（2026-10-30）

用户先要求整个中央空场地覆盖且流动（D044），再否定平顶、只低处分布和静止观感（D045）。Codex已取消低位Gaussian主层，当前全域密度范围x±8.25、z[-43,-22.5]、y[-.5,9]，覆盖实际舞池x±7.06/z[-37.66,-24.54]及舞台/入口余量，延到两种屋盖之外；由真实建筑遮挡限定可见高度。较均匀的全高度密度与3D翻卷是目标，不把上下密度平均值或非零像素变化签成可见运动。

D045首版Point实际revision d8ba6f66/URL65195，native verify2400x1766/console0/page0，同源front A/B、frozen-on、灯OFF、体积OFF、upper、side七图在014/evidence/D045-*.png。Renderer实查owner4/accepted、pass4、132710400samples/135824256bytes、selectedLight.kind=point；均emission0，复用原32灯中的L31/L32全向受光与L24/L25局部喷口灯，无新灯。169主碰撞及8喷口检查体ready。完整脚本validate_D045.py已真正运行；旧d8首版代码保留016/exports/history/D045-point-v1及哈希。独立016/validation/visual-review.md确认全高度可见、未见旧低雾平顶，但N01粉紫雾罩过浓洗平细节、N02肉眼流动不足均未过。A/B实际相隔约9.24s/75ticks，ROI只有约2RGB变化，不能因数据在动宣布视觉流动通过。原生水滴回落/湿地SSR/新S20二楼均未验。

现v2把全域extinction .13降.055，改为两层3D value-noise的实际世界坐标平流、横竖warp，工作参数速度1.15m/s/背景.045/云团增量.38。高度无低层Mask；局部R06仍是未过的离线Gas升散候选，贡献弱化.02而非签水滴。新增有界的自研项目资源cyberpunk.mist.tuning供原生调参复验，使用公开World.insertResource，未改SDK。首次误用setResource被类型检查拦住，失败日志保留；已stop编译owner，按真实World契约修正，typecheck-D045-flow-v2-fixed通过，再启动同源硬件实例，等待实际新图/运动证据。CPU新场2s密度变化23–24/255仅是函数采样，不是GPU可见运动验收。旧版本及D044拒绝图全部保留，不能拿它们冒新v2。

此前R06原生验证发生worldIdentity/revision切换和reload60s超时，证据014/evidence/manta-r06-*。单owner devstop/start后实际D044 revision661774fb出帧并验证，未改SDK或把stale当通过；多个浏览器页会影响观察身份，现技术验收先只用native owner，最后再恢复IAB真实用户页并验reload/键鼠。WorkBuddy仍限定二楼、17:06重复11159已停止，禁止自动重试；S20源/GLB/独立10张Cycles图见下一节与s20_snapshot/review/visual，未冒称已经接Engine。

### D043分工已实际改派；二楼新源导出留存，Codex独立流体测试（2026-10-30）

用户要求WorkBuddy只做二层调整，水雾由Codex做。已实际取消含喷雾扩展的资源排队，并在同一任务16:40提交USER_CHANGE_06_UPPER_ONLY，仍Claude-Opus-5.5。WorkBuddy实际执行S20相机修正并导出54.27MB完整GLB，随后17:06再次11159、无Stop；按一次同错恢复上限不再点击重试/新建重复任务。错误完整脱敏AX及实际UI图在015/logs/D043-upper-only-error-11159.ax.txt、D043-upper-only-active.png（文件名active是拍摄用途，实际画面已报错，不代表仍活动）。二楼后续出图受该错误阻塞，Codex016雾效不依赖其模型服务。

已冻结015/validation/codex_supervision/s20_snapshot：blend ccefde6f465c1125de429e49d4c053df35dcd0fc7083c920e462ec4f3bd5b03b、GLB547cc6a19562913ea06bdded831dd52cfb1b824fd644487376716b0c9c3d5c42。独立review/REVIEW.md实际关闭四VIP机位0.03694m贴门：西两机中心1.26957m/东两机3.87446m命中卡座；24相机与导出位置误差0。95关键几何真实索引world包围对源最大约1.907e-6m，213626三角形索引UV/法线/切线/手性无所查错误，32灯位置误差0。上层/双梯/下层关系与S10保持。不能据此签新源DCC美术或Engine：尚无新上层实际Engine、碰撞或用户键鼠验收。

Codex_FX_016实际独立Blender5.2.3 CLI生产，不占WorkBuddy会话/不写015源。已实际采样B站体积雾、Mantaflow域/缓存/噪声片段，并通过浏览器读取官方Flow/Domain设置；来源、采样限制和无效seek帧在016/references/OBSERVATIONS.md。热茶教程所看段是UV透明平面，不用于冒充真实体积。R01实际96帧VDB及5张Cycles图，雾过浓；R02实际192帧、7张图，已稀薄上升扩散但高处平均速度仍向上，回落未过；R03实际240帧，过强下降气流压低喷雾，不合高空要求。全部失败源/缓存/图保留。R04降低下降气流，实际240帧已烘焙，正在多时刻渲染/速度检查；均是离线Gas密度/速度近似，不是双相水CFD，也未签Engine实现。细滴、最终持续升散回落形态、湿地/SSR与独立美术审查待完成。

当前Engine仍R8源加Codex014运行覆写，稳定revision2a39d5c6、URL49877。D041低雾已持久化pdr-stage-mist.ts（旧下一节“未持久化”是当时状态）：两原生体积密度、灯OFF/ON及体积OFF/ON、不同时间和实际用户页reload/行走图已留014/evidence/mist-*。技术证明介质受光，独立ground-mist-visual-review认为仍像两条平滑雾带，且已被D042高空喷散目标取代；不是新水雾完成，不是新二楼接入。局部湿地SSR、D038后处理、剩余舞台屏风与全场照明/美术仍开放。

### D039挡板修复与D040/D041贴地水雾试验（2026-10-30）

用户已认可楼梯玻璃，并要求其余bug挡板修/换。Codex实查通道低屏风及卡座M_PERF白孔。卡座玻璃粉雾/实板闷亮均未过独立美术审查，失败图保留；已实际改成28实例共享的一套实体钢网格，3mm厚/4mm网条/45mm节距，其余家具索引序列和原屏风包络不变。通道三段玻璃，原六组梯栏玻璃保持。持久源为assets/pdr-glass-guards.ts、pdr-other-screens.ts、pdr-booth-grid.ts及pack；typecheck通过，相关5项控制测试通过。稳定revision12624b85/URL63830实际booth-grid-persisted.png：2400x1766、console0/page0；29/29屏风绑定和169碰撞ready。独立other-screens-review确认真实钢网格可作临时修白方向，材质/安装/运动闪烁及新015源终验待续；原MASK通用根因未解。014授权hash已更新，非WorkBuddy越界。

D038五项后处理已落决策，现有低Bloom/tonemap1不是全部通过。D040双动态水雾实际用两个原生VolumetricFog、linear r8unorm 3D密度10Hz更新、复用L24/25不增32灯；native accepted2/4pass/约69.5MB，verify无console/page错误。初版锥体被用户否定，spray-volume-first保留。D041已撤竖锥，改贴地层和滚动雾团（spray-ground-fog-rolling、spray-ground-puffs），emission0，非透明板。此雾仍是运行试验，未持久化/未reload；侧视、运动、灯OFF/ON、形态独立复核及湿地SSR未完成，不报完成。

WorkBuddy015实际15:48模型错误11159，脱敏AX留存；15:54同任务作该错误的一次检查点恢复，仍Claude-Opus-5.5，D037/039/040补充实际提交。其后已有wb015-s10-receipt和新版blend，尚未冻结独立审/新导出/引擎接入，不套旧通过。同错再出不能循环。辅助engine_audit Agent容量失败未生成spray notes，Codex从SDK公开源继续实际试验，不伪称独立报告已完成。

### WorkBuddy015真实Blender基线读取（2026-10-30 14:45）

回合仍Claude-Opus-5.5活动/停止按钮，已实际生成read-receipt-wb015和scripts/wb015/s00_inventory.py，Blender5.2.3 CLI日志成功读取32691e9d源并输出INV_OK1987及实际对象包围/灯源清单；addon注册日志不是MCP调用。独立重算冻结9图全匹配，014授权运行基线文件零变化，013源/GLB仍交接SHA。尚无新的上层源/导出/站眼图，保持生产进行中，不新增视觉验收，不打断；监督快照015/validation/codex_supervision/monitor-latest.json。


### WorkBuddy015交接读取已实证、一次接续（2026-10-30）

原任务首回合44s后Completed空正文，展开“运行命令”后实际看到3条读取AGENTS/D036/015 TASK/manifest/上层JSON和sha检查的命令，不是已建模；已发一次短指令从读完状态直接编写/运行Blender脚本，UI重新处理/停止。证据015/logs/continue-after-read.ax与codex-dispatch.json。尚无新二楼模型，不假称生产完成；后续出现真实产物再独立验收。


## 用户D036：Cursor停止，WorkBuddy015已实际恢复（2026-10-30）

用户在Gemini继续尝试后再次失败，明确迁回WorkBuddy。Cursor最新实际UI Completed/无Stop，未再恢复、已有源32691e9d与GLB4f2d3ec7保留；D033仅新增upper-vip-revision.json，无实际二楼模型。已在Production_WorkBuddy_015复制完成D030候选源/导出、当前脚本/纹理/设计/冻结9图，并生成真实SHA的handoff/manifest与TASK；此源未独立验收，非Engine已采纳版。旧011/013只读，不从头建馆。

原WorkBuddy任务“按原型制作Cyberpunk PDR完整3D场景”仍实际Claude-Opus-5.5，Codex已点击发送新交接，UI出现已处理/思考中与停止按钮。证据015/logs/submitted.ax.txt（过滤localURL token）/submitted.png，Cursor非活动证据cursor-inactive.ax.txt。模型身份是UI显示名，不等底层APIID。现只确认接续回合已开始，不冒称新模型/源已完成。监管原workbuddy-3d已通过正式工具update改为WorkBuddy015及D036/035/034，绝不恢复Cursor；后续独立验收和014串行集成继续。

本轮另外已实际浏览用户指定B站BV15r4y1N7ge的主厅/上层/吧台关键画面，来源/采样范围及真实截图见References/video_BV15r4y1N7ge/OBSERVATIONS.md；不是完整逐帧观看或4K/原游戏RT设置证明。D035要求建筑大灯带/底座/柱门框做有来源主照明，D034光学/动态液体/局部体积另验，014/optical-capability-audit明确当前未接Fog/Volumetric/SSR/area/GI，普通WebGPU不证明硬件RT。

舞台014原生4灯重瞄实图stage-before/stage-after-direction，独立stage-visual-review只确认台面/楔箱/背板受光改善；造型/器材与材质SV01..03未过。已持久化lighting.ts、typecheck-stage通过，新revision155b2367/URL49654。白孔实际stair-through-before/all-light-zero复现，全部受光关闭仍白；真实texture171 RGBA8 alpha0=360320/1048576、255=647552，和源一致。cutoff1整板白、cutoff0仍孔；合法Forward-only克隆也无改善，均已恢复原槽/cutoff.5。根因未确认，不签修复，不私改SDK。浏览器连接重置后已恢复，先前browser.user故障与RHI capture100s挂起保留；当前运行关闭仅录制以恢复正常观察，不是删渲染插件掩盖错误。


## 当前用户反馈：楼梯白色异常与舞台缺光（2026-10-30，进行中）

用户在61770实际观察楼梯装饰挡板透看白色异常、舞台丑且无打光、全馆氛围不足。独立离线几何审计014/stage-light-audit证实L22..27六灯光锥均不覆盖真实台面（台面y.45,z[-43.996,-38.69]，灯光全部投舞池），不是仅主观亮度问题。四灯重瞄候选脚本014/probes/stage-light-candidate.js尚未实际执行，不报修好。挡板独立审计定位STAIR_E/W槽4 M_LATTICE_STEEL，双面MASK、前后4mm平行薄片，非玻璃，无白色贴图；成因尚未像素证明，不能推定SDK故障。拟固定机位probe/environment/直射分开AB。

实际工具阻塞：IAB控制接口在绑定已列出tab3时返回browser.user is unavailable，文档替代入口也失败，不能伪称本轮已看用户当前视口。ForgeaX rhi capture实际100s超时，后eval返回live-eval-running；文档devreload40s超时转starting，已devstop成功，保持同源以capturefalse重新启动进行非录制诊断；当前backend编译仍活动，源未并发编辑。错误及待证据在014/evidence/stair-rhi-timeout.txt/stair-before-pose*.json；尚无本轮新GPU tape或对照图，不套旧截图。

Cursor实际UI出现Rate limited by model provider,retrying；D033恢复回合尚无upper-vip模型/JSON产物，不连续重发恢复。追加013/USER_CHANGE_03_STAGE_LIGHT.md已实际排队同任务，不恢复WorkBuddy/不擅换模型，继续Gemini4ArgonMedium。当前二楼/舞台美术仍未过，不因修色或脚本存在报完成。


## D033 本轮确认与实际运行补充（2026-10-30）

用户已明确：二楼恢复有门、有隔墙的独立包间。D033及013/USER_CHANGE_02_UPPER_VIP.md已记录。Cursor实际读取该文件并保存D030检查点后，UI在Thought304s后显示Completed，未发现upper-vip改版产物；Codex已在同一任务发送一次明确继续指令，UI重新显示Stop generation/Planning next moves，仍Gemini4ArgonMedium，证据013/logs/D033-resume-once.ax.txt。不能把交接或旧开放卡座当新包间完成。

粉紫默认源已稳定编译：ForgeaX实际revision51aa676c-0d29-4b84-adb4-8142a198ba13，URL http://127.0.0.1:61770/ 。原生verify实际rendered=true/2400×1764、console0/page0；截图014/evidence/pink-default-final.png与重置门口后的pink-default-entrance.png。原生反射探针activeGeneration1、六面/54过滤步骤、pendingfalse，仅证明管线就绪；不签全馆反射/液体或GI。真实IAB加载169/169，实际点击/R/W/A/Space/Esc执行后HUD键盘已就绪；独立审查IL01光池覆盖、IL02二层偏白面、IL03材质受掠射仍开放。页面已作为可见交付保留，新二楼几何尚未接入。合法集成hash见014/authorized-runtime-baseline.json；没有修改SDK。


## 人物迁移实测通过，粉紫恢复与二楼独立包间新授权（2026-10-30）

Runtime014同revision d2724e4d原生Rapier意图测试已实际通过7项：跳高.8984m且落地；墙前Z-.295阻挡、吧台前X9.825阻挡；西/东两梯分别地面→3.2m→地面、落地稳定。证据evidence/routes-summary/physical-acceptance及逐case trace，初次多页面revision切换失败原样保留；不把早先stale capture当通过。169实物ready，旧11模型已退出assets归档。最终用户页reload键鼠仍需复验；新上层改版不能继承这套空间结果。

原生reflection probe实际inspectRenderer已见pipelineReady、1accepted/active、activeGeneration1、6faces、pendingfalse、captureRevision相等；这是技术readiness，不是美术/全场光学通过。用户否定冷白主光后Codex运行时恢复粉紫并实际capture pink-purple-entrance.png（已实看），保亮暗覆盖，当前粉紫配置已持久化正在HMR等待，尚未签最终稳定版。

D033用户明确要求二楼高/宽与恢复独立有门隔墙包间。已将USER_CHANGE_02_UPPER_VIP.md实际提交Cursor队列（D033-user-steering.ax），当前材质小步保留后优先统一平剖/真实改全馆上层：工作目标屋盖8.6、楼面3.2/双梯保、廊宽5.7/通道净≥1.8、包间4间初版/净高3.3–3.5/门≥.9，具体须实际校核，不称用户精确指定。当前运行R8二楼尚未加宽/加高/恢复包间，不能宣称已修。Cursor仍只写013，Codex集成014串行。监管配置已更新新授权和合法runtime变更，禁止恢复WorkBuddy。


## 用户追加真实光照覆盖纠偏（2026-10-30）

在新场景进入运行后用户反馈光源局部发光强但全场仍暗。Codex保持当前人物迁移任务并增加原32灯Engine受光纠偏：原导出实际高cd形成强光斑，运行调整每组真实cd/范围/顶灯锥角、蓝底/暖座区与基础漫反射；不是只加曝光/发光材质，不能说实现GI。新运行源pdr-newlayout-lighting.ts，pack增运行调参/读回接口，后续同机位AB验证。曝光/ambient从旧复制值改为工作候选.6/[.7,.85,1.2]，此时尚待最终出图，不签效果通过。TS的Point/Spot联合读类型错误已修且typecheck通过，保留失败日志。热更新阶段private验证live-not-ready导致路线测试未执行，不能算碰撞失败或通过；最终稳定revision后重验双梯/墙家具/跳落。旧11模型已退出assets可恢复归档，无活动旧可见几何。


## 新场景引擎替换与人物迁移进行中（D-032，2026-10-30）

Codex已从稳定R8 GLB3132cbe3制作运行副本c4f5dc68：二进制mesh/material/texture不变，仅32灯补有限range和10个运行观察相机。新pack pdr-newlayout.pack.ts沿用原根GUID/原Rapier控制器及焦点HUD，映射新机位、门口[0,1.64,-1.1]；碰撞清单按新语义169实物，去掉旧BS/SF故障强依赖，禁止二次轴变换。原11GLB/meta及oldpack已从引擎assets移动到Runtime_Integration_014/retired-old-models可恢复归档，forge.assetRoots只新GLB/newpack/UI；未删除历史证据或自研引擎。

首次实际启动URL56814，native verify revision70aff7b8实际出帧2400×1764/console0/page0、169/169碰撞就绪、胶囊地面落稳，IAB实际点击/W/Space后提示键盘就绪和环视开启。首帧过曝已保留，曝光改.08/ambient[.15,.21,.30]正在HMR重建；最终revision/reload/双梯阻挡跳落验收尚未完成，不把首次通过套最终。类型通过，5针对性测试通过（旧出生点断言已更新；失败原日志保留）。首轮pnpm用户PATH不正确已改项目既有forgeax-toolchain，未升级或改SDK。

正式脚本/回执/回滚/运行图在Runtime_Integration_014；新入口打开新版夜总会.command已建，旧v3入口转发新入口。当前旧运行保护SHA变化属于Codex本次D032合法集成，不归咎Cursor；Cursor继续013材质不碰运行工程。验收完成前不声明新人物全部可用或美术/光学通过。


## Cursor接续首次实际DCC检查（2026-10-30 13:05）

Cursor实际UI仍Gemini4ArgonMedium活动，59文件/5搜索/8命令；已生成read-receipt及Blender基线材质审计。真实Blender5.2.3日志AUDIT_OK：从不可变R8源读取并解包41贴图、all_match_r8=True、66材质，ROOTS99；不是只有派工。初次exit139记录保留，生产者诊断sandbox服务限制，随后实际重跑成功；该原因未由Codex独立系统复现，不据此说环境始终正常或当前阻塞。新光学受控图尚未出现，D030/最终引擎仍待验证。冻结9图/13保护文件以及WorkBuddy源410f955a保持。

## Cursor-013已实际派发（2026-10-30）

用户已选沿用Gemini4ArgonMedium。Cursor新建Cyberpunk/ThisMac任务后默认High，Codex实际改Effort到Medium并核显示名，再点击Send。UI出现独立CURSOR-013消息、Planning next moves/Stop generation，模型仍Gemini4ArgonMedium；真实提交证据Production_Cursor_013/logs/cursor-submitted.png及AX、codex-dispatch.json。旧Workbench任务已取消的AX也保留。当前只确认已开始模型回合，阅读回执/实际Blender与新材质成果待核；不得因新消息称已做完或假报调用。优先D030受控材质光照实验，继续监督013，不恢复011。


## 执行者切换：WorkBuddy已停，Cursor交接准备（2026-10-30）

用户额度考虑要求转Cursor并选Gemini4ArgonMedium。实际WorkBuddy停止按钮点击后显示“已取消10m7s”，源R8及部分未完R9保留；未声称原有运行子进程自动全部退出。新Production_Cursor_013已复制完整R8打包源410f955a及GLB3132cbe3，生成handoff/manifest与TASK；当前脚本/外部纹理未完R9隔离，不能误绑定R8。新制作只写013；011/引擎/冻结9图均保护。

监管原id workbuddy-3d已正式update改名Cursor接续，保留每10分钟安静检查，禁止恢复WorkBuddy。Cursor实际既有界面选Gemini4ArgonMedium，用户已确认沿用；新任务提交与真实执行尚待下步核实，不能称已开始。首任务D030受控真实材质光照交互，不重建新布局。


## 材质光照交互重点落盘与R8复验（2026-10-30 12:35）

用户强调材质与光照交互真实感，D-030已记录；Codex_Assist_012的HANDOFF/MATERIAL_SPECS补固定源/曝光、灯位与视角分别变化、皮革/金属反射差异、玻璃液体/灯罩OFF/ON、冷暖响应和最终Engine验收。该要求已通过同一WorkBuddy任务实际送达，模型仍5.5活动；这些是待执行测试契约，不是已通过光学。

R8最终源410f955a及连接表、主夜景/有效结构诊断及R7ref已冻结r8_snapshot_1235，独立视觉审查进行中。WorkBuddy自评首次构件落不可见区后改可见位置，失败2e9f保留；不以其可见像素比或自检直接签美术。输入9图与13保护文件本轮无变化，最终Engine未验。

## Codex隔离辅助材质设计（2026-10-30，D-029）

用户明确授权WorkBuddy不足时Codex补材质/内容设计，或隔离试高精度模型再接入。已在Codex_Assist_012补material-detail-board-v1.png（实际内置image_gen设计目标，参考当前卡座）、MATERIAL_SPECS.json（皮革/黑漆钢/乳白塑料/墙面覆盖顺序与建议参数）、HANDOFF.md。图已实际检查，钢材锈磨偏重记录局限，实际按更克制接触mask制作；它不是PBR maps、Blender模型或Engine图。本轮未制作新高精度模型、未改WorkBuddy活动源/冻结9图/原引擎。后续整合由唯一写入者串行执行，不能并发覆盖。


## R7冻结与结构性下一轮（2026-10-30 12:15）

WorkBuddy12:09实际交R7并空闲，自评顶棚网络仍稀疏、美术未过。源9f8c71e9已冻结r7_snapshot_1215（含卡座中性细节、舞池框关闭对比与frustum源），独立视觉复验进行中。反馈006实际发送同一任务并出现停止执行状态，要求以现有梁跨建立全馆服务网络可执行连接源，再实做粗主管/中支路桥架/细线缆吊点，让CAM01/CAM06主图可读；不继续只提亮主管，不为单镜头乱降顶；补有效非黑中性图、保净空，先针对性图不重复全套。界面变化首次输入未执行，重新读取当前状态后单次重试发送成功，证据feedback-006-submitted.*。当前输入9图/13保护文件SHA无变化，仍不签美术或引擎。

## R6独立结果与R7活动修复（2026-10-30 12:05）

R6快照0cdf0f79独立空间/GLB报告r6_spatial_review_1155：原建筑/旧家具根矩阵无移动，两梯mesh不变；采样真实全场网格（含MEP、吊灯、家具）路线净空上廊2.44m/桥2.70m/深侧2.30m等，未发现所查有效路线侵1.75m人体。保留审查自选x±7.6撞屏风失败候选，实际绕x±6.6并经y29缺口成立，不称屏风可穿。GLB实际索引UV/N/T/w及164753方向测试通过，32灯/315.684MiB文件预算成立，仍非KCC或Engine运行。

独立visual_review_r6_1155：桥粉板分段改善；顶棚主机位仍无足够层次。4张中性顶棚实看近全黑、无效，旧CAM03同名回执与新文件不匹配不能当AB；需真实重拍有效工作光，不后期提黑图。卡座中性切剖/受光仍不足，VIS02..05不签。WorkBuddy当前同5.5实际读取R6报告（含空间）并在构建R7验证链，不额外重复派发或打断，待新图及新源复验。冻结输入和保护文件SHA无变化。

## R4/R5审查与接续（2026-10-30 11:45）

R4冻结8171e0f4独立视觉报告visual_review_r4_1135.md：减雾保留，但连续粉板抢主导、顶棚中景仍稀疏、墙面从等密变局部抽空、营业围合仍不足，VIS02..05未过。R5源a65f149e已冻结r5_snapshot_1145，独立审查进行中；初步实际看4主机位+2诊断（非全6主机位），结构/座区塑形仍停滞，新增地面亮粉矩形强化规整演出厅感。

WorkBuddy11:41实际已完成空闲，承认未过并停在建议。按用户继续监管授权，反馈005已在同一任务实际发送并恢复运行（新消息/清空输入/停止按钮证据），要求固定视锥分析遮蔽受光、安装连接、真实家具PBR/局部光；降低管桥须给净空，禁止自发光家具假补照明，保持冻结原型/布局/六凳/32灯。仅先三主机位针对性A/B，不重复全部30图。不将一次正常接续误报成网络阻塞或需用户处理。9图与13保护文件SHA本轮无变化。

## R3针对性独立复验与R4进行中（2026-10-30 11:25）

R3源38315ea7及6张haze0/.004诊断图已冻结并独立核SHA，visual_review_r3_1115.md确认CAM05灰幕大幅改善、实体灯罩/厚壳/吊杆/进线/桥架近景可见；不再将真实构件说成不存在。顶棚中景仍过规整稀疏，VIS03未关闭；桥新增粉白带抢眼和上下层座区偏暗，全馆VIS02未过；VIS04/05无新完整闭环。雾由06_render.py临时渲染添加，未存blend/GLB，不能称Engine体积实现。

WorkBuddy11:21实际答复承认整体未过、VIS04未修改且VIS05部分改善，随后当前同模型5.5继续R4图形/喷绘及build修改，未停止/需用户批准。避免再向活动任务重复同类消息，等待实际新图及新SHA再审。受保护13文件与冻结9图本轮无变化。

## 监管续查（2026-10-30 10:55）

90638版十机位独立视觉复验已完成visual_review_latest_user.md，确认局部冷暖/稀疏海报有改善，但VIS02..05保持P1未通过，与用户实看不满意一致。WorkBuddy当前同5.5实际审R1/R2同机位A/B，五套真实渲染已完。反馈004已实际送达同一任务，转交用户反馈/独立报告，要求先CAM05减雾诊断、顶棚实体构造中景、卡座材质细节和针对性A/B，不只报告或重复全套无变化渲染。输入9图及保护13文件SHA未变。尚未实查其按004修改；不把送达当修复或验收。

## 用户确认继续监管：当前美术仍差，保持返修（2026-10-30）

用户实际查看最新多视角与冻结原型对比后明确“确实还很差，继续监督吧”。该版维持美术未通过，不晋级高保真或最终交付。现有workbuddy-3d监管继续，不创建重复任务/监控，不改变批准原型及空间约束。后续优先关闭顶棚构造可读密度、两侧营业设施/家具材质层次、蓝粉暖局部光和灰粉雾；要求真实模型与同机位A/B复验，不能仅增亮/报告完成。独立视觉复验user-review-latest仍为当前待办；原引擎最终运行验收继续保留。


## 用户实图查看：新版10机位夜景与原型对照（2026-10-30）

按用户要求实际检查WorkBuddy UI：Claude-Opus-5.5，后台Blender全套渲染执行中。新night10张（九机位加CAM04B）已完成，Cycles1600×900/128spp；render-receipt-night绑定源90638cdf2545286d5027c6fbeedddfe2b334601202f66eb77aabf4185fffddd9，10PNG独立哈希全部匹配。当前源/GLB为90638cdf/c781f901，不自动继承1044版几何通过。已冻结10图/回执/日志及3张批准原型于codex_supervision/user-review-latest；提供确定性拼版prototype-vs-blender.png、latest-six-views.png，仅缩放留边与标签，无调色/AI修饰/裁切，机位不同明确标记。

Codex实际看入口/吧台/卡座/舞台/反向/上廊/酒液：真实几何与透明液体成立，墙纸稀疏及卡座细化有改动；整体仍比批准原型空、顶棚低密大黑面、座区暗、反向灰粉雾重，不签美术通过。已派独立视觉Agent对新冻结10图复验；新版仍非Engine截图，最终运行未验。用户展示不新增制作或改变原型。

## 复验与返修交接（2026-10-30 10:24）

冻结1014版blend8701fe4d/GLB2bca38f独立解析确认旧酒标270正交/732UV及椅架残差清零；还剩两款霓虹共8局部翻折面（P2，无normalTexture），详export_review_1014，不能由1%阈值WARN=[]掩盖。独立看九夜景/酒液AB及工作图、核30条图回执SHA：CAM06主遮挡关闭；VIS02冷暖层次/灰粉雾、VIS03顶棚、VIS04海报壁纸、VIS05卡座细节仍未通过；当时顶/墙灯工作图拍背面或裁框，最新10:20替换图待复验。DCC组合电路下酒液受光变化成立，非Engine验证。

WorkBuddy生产回执状态待独立审查；UI仍实际5.5工作，未运行新场景引擎。反馈003已实际进入同一任务（首次UI变更导致停在草稿，读取新状态后成功发送并核对新消息/输入清空），要求读取1014报告、按问题ID返修真实模型照明，保布局尺度，不重复已修项。证据codex_supervision/feedback-003-submitted.*。9图及13保护文件SHA本轮无变化。下一检查先确认反馈处理与修订，不把发送等于修完。

## 最新审查：DCC数值部分通过，美术及导出待修（2026-10-30 10:04）

冻结8374c660真实DCC独立审查完成：6凳、18普通椅、两梯、1m/1.75m标定存在；CAM05正确移至台上、站眼1.64，SP02关闭。梯最小净高3.52m、扶手间约1.258m、楼廊净带.975m，实际引擎KCC连续通行未验。玻璃/液体焊接拓扑闭合、液体顶点在腔内约.495mm间隙，非光学终验。三款酒标各122面UV退化为明确问题，报告codex_supervision/dcc_review_0954/REVIEW.md。

独立视觉未通过：VIS01栏杆遮上廊主体；VIS02粉雾/粉白同质；VIS03工业管线灯壳层次不可读；VIS04海报重复小彩块；VIS05两侧营业设施暗弱。报告visual_review_0954.md；保持建筑尺度，要求真实同机位A/B而非新概念图。

完整GLB实际导出约38.7MB，SHA3e999c8d5f5b2693da2361578ce5a97fcf86caeb7d782e44c702d37ad63e26b3，新blend2d818d3f；已冻结export_snapshot_1004。生产者实际校验报270正交失败/732退化UV，手性大面积告警可能是校验口径，独立GLB复核进行中，不盲目判定/翻w。监管反馈002已实际发送至现有任务（截图/AX在codex_supervision），WorkBuddy仍5.5正在诊断导出；未签导出/美术/引擎。9图及13保护文件SHA仍无变化。

## 最新里程碑：WorkBuddy完整DCC首版与四机位预览出现（2026-10-30 09:54）

实际source/club-opus55.blend约32MB，SHA8374c660d815809327332d855d859366c7e564ba9fa3a596114d06d4a3ee5b6c；04_build.log显示Blender5.2.3真实保存，统计1675对象/1384网格对象/93唯一mesh/56材质/244瓶为生产者导出统计，待独立复算。logs/preview_r2有4张960×540 Cycles实际夜景预览及绑定源SHA回执，Codex已实际查看吧台图；这些不是Engine截图。完整GLB尚不存在，最终九机位/光学/美术未验收。

已冻结源、build日志/统计及4图于validation/codex_supervision/dcc_snapshot_0954。独立空间Agent对快照实际DCC审查，独立视觉Agent对4图与冻结原型比较，均不得触碰活动制作源。当前WorkBuddy UI仍Claude-Opus-5.5执行中，反馈001可见但尚未核实其逐项响应。9图SHA及13受保护运行文件仍一致。下一步接收真实独立问题→必要纠偏→复验，不因有blend/图就签完成。

## 最新：WorkBuddy持续监管与首轮独立空间审查（2026-10-30）

用户要求Codex监管WorkBuddy并负责验收。现有任务“按原型制作完整3D场景”实际桌面模型Claude-Opus-5.5，昨日取消后用户今日09:10继续；本轮实际见其执行Blender API/导出探针、全馆平剖数据、原创图形和PBR贴图脚本。9张冻结输入SHA独立复查全部匹配。当前尚无完整source/club-opus55.blend、exports/club-opus55.glb或全馆真实渲染，不称完整3D交付或引擎通过。

已创建本聊天每10分钟监管，automationId=workbuddy-3d，ACTIVE；无变化保持安静，偏航/阻塞/重要交付才通知。监管规则、冻结设计快照、13个旧运行文件当前SHA基线和独立审查在Production_WorkBuddy_011/validation/codex_supervision。基线只用于后续对比，不证明全部历史文件从未变化；机器/应用不可用时记录未执行，不承诺无限实时监控。

独立空间审查未发现已证实厨房/后场、非矩形、多凳或多舞台违规；22卡座与平面相符。仍未验收：18普通椅无实际transform/bbox、楼梯到楼廊开口/栏杆净宽缺数据；CAM05地面眼高2.09而非1.64；净高3.6只算屋面、凳端距是中心距而非座缘。以上是覆盖缺口/口径问题，不虚构已证实互穿或危险净高。CAM06栏杆遮挡和全部相机FOV仍待真实模型/图像。

监管反馈001已通过现有WorkBuddy任务实际发送；AX出现新消息且输入清空，发送按钮恢复停止。证据feedback-001-submitted.png及脱敏AX，反馈正文feedback-001.md；要求边制作边补正、追加DECISIONS回执勘误，避免重做9图/重复探针，不打断正常生产或代建模型。下一步由监管检查实际响应和产物，逐项关闭问题；有真实blend/GLB后独立检查几何/UV/PBR和多机位，随后现有自研引擎导入、实际运行、输入/碰撞与视觉验收。WorkBuddy自报完成不等于验收。


## 最新：9图当前原型包、6吧椅微调与WorkBuddy生产交接（2026-10-29）

实际执行补记：WorkBuddy任务已自动命名“按原型制作完整3D场景”。UI实际显示读取PROGRESS及运行SHA校验，声明9图SHA全部匹配、正在逐图查看，模型选择器仍Claude-Opus-5.5。此时尚无新.blend/GLB，不称完成生产。当前两张最终减椅图已独立复验：S01六把可辨；物件英雄/正视六把同款无背、转角0。新增独立更新报告在Production_WorkBuddy_011/validation/design-handoff-review-update.md；未修改已冻结输入图或数值。原始物件近景的材料/液体光学仍只是概念目标。

交接已实际提交：WorkBuddy桌面选Cyberpunk根工作区、开发类型、Claude-Opus-5.5，点击发送后出现运行中/停止按钮，证据evidence/workbuddy-opus55-011/submitted.png及脱敏AX。9张冻结输入在Production_WorkBuddy_011/input，SHA与ACTIVE当前一致，MASTER648480e6。独立复审AP01/02/03已关闭，读图数值/字幕/AIR/灯具OFF覆盖见TASK.md。当前仅能证明任务实际开始；源blend/GLB、Blender调用和3D完成仍待实际执行证据。

用户明确原型完成后由WorkBuddy Opus5.5制作3D；桌面新任务已选Cyberpunk工作区，实际模型选择器Claude-Opus-5.5，尚未发送生产指令。当前原型在Design/ACTIVE_PROTOTYPES：1整馆/3区域/5物件，均image_gen二维设计。MASTER和区域/吧台图已按6把无背凳/转角0微调；首轮双舞台、上层假舞台及独立有背凳失败保留history，替换版正在独立复审。图片标尺以CONSTRUCTION_TARGETS纠正，S01字幕被图像编辑抹暗，制作依据MASTER+objects04保留字幕。旧稿不再纳入交接；后续只冻结当前9图及manifest，不将R1/R2当基线。下一步：完成当前复审/哈希清单→实际向WorkBuddy派发→验证真实阅读和工具/产物，不把UI选模型或任务文案称3D已生成。

## 当前用户范围纠正：只修改设计图，停止建模（2026-10-29）

回到二维设计后已用内置image_gen修订整馆总览，保存在Design/v3-reprototype/design-only-r3/whole-venue-rectangular.png：去掉原东侧厨房式服务房间与后台、改公众座区/楼廊、取消多边形入口和主要斜边。仍为AI概念候选，不签严格前后几何一致；未继续R2模型或导入引擎。完整提示词同目录PROMPT.md。

用户明确指出本轮要求继续调设计图，不应开始制作。Codex已承认将空间连贯问题越界推进到Blender校核模型；停止R2建模、渲染修订及相关子代理检查。此前隔离R2文件保留，仅为未确认实验，不作为已批准空间/设计或生产基线；本轮未将其接入引擎。当前只继续二维概念设计：无厨房、无后场、规则矩形建筑、前后连贯，沿05认可的前厅视觉语言完善全馆设计图。后续不因文档旧校核条款自行推进建模，须遵循用户本次范围限定。

## 最新纠偏：规则建筑、前后连贯、无厨房且无后场（2026-10-29）

用户否定全馆R1前后不连贯、无依据折角，并先后明确不设厨房/不设后场。R1的S1–S4服务带、D1后台、员工梯和06后场通道图不作为新设计目标；旧文件保留。新增深厅正反AI图存在真实左右反转问题，独立报告已指出；不得将AI多图称同一已验证空间。当前优先建立同源矩形建筑灰盒与机位：原后场面积改为公众舞池/卡座/楼廊，舞台位于北端墙前；无独立后台/员工通道/储藏设备后场。各视角先由同一几何实际投影，再讨论美术，不继续独立随机生成建筑。

## 最新：用户要求全新空间原型及多视角（2026-10-29）

最新反馈：用户认可紧凑地下俱乐部方向，但认为太小，希望沿前方继续有空间，并要求LED字幕、性暗示及个性化图像灯具。已用01作编辑参考生成05-expanded-signage：前景吧台/卡座继续，前方门洞可见第二片活动空间，加入AFTER HOURS / LIVE NOW与NO SIGNAL点阵字幕、嘴唇、非露骨成人剪影、眼睛/闪电/鸡尾酒异形灯具。实际图已查看并保存，完整提示词EXPANSION_PROMPT.md。仅概念提案，字幕动画/灯光/空间通行未在引擎实现；旧01–04不是05的同版多角度，不混称一致性通过。用户认可方向不等于已批准生产尺寸或拆改工程。

用户否定旧场景和沿用大开放舞台厅的hero-v1，明确要求“重新做，换个新的”，随后要求多视角。暂停010酒水继续精修，保留全部旧源/失败/审查。基于实际R11/R12开发者参考、R06概念，使用内置image_gen制作新的紧凑地下俱乐部；4张图在Design/v3-reprototype/new-club-01-entry、02-reverse、03-gallery、04-stair-booths.png，完整提示词见同目录PROMPTS.md。全部是AI概念，不是Blender/Engine结果或真实资产。03是楼廊边缘斜看，实际高度未校核；多视角楼梯/家具/平面严格一致性未通过。新方向尚未自动替换旧71实例/19机位或已保存工程。后续须以同版完整平剖/灰盒/尺度/灯光材质资产设计重新校核，不将图片推断为已验证空间。

技术暂停点：R9仅持久化BS三灯scale .04，native实际启动URL54598、revision2acc4399。depth-write探针通过公共assets.update临时修改8光学材质Forward.depthWriteEnabled=false；Result不可序列化导致回执报错，但随后实际读回证明修改已执行。r9-depth-before/after保留，尚未视觉复审/源持久化，不称修复通过。旧IAB53168已停止。新概念不依赖运行页，不将临时材质探针混称最终状态。

## 2026-10-29：全场光照、装饰、酒水精修010进行中

恢复点：Gemini最终源467c2a32 / 全res GLB8b34f5b4及Codex runtime纹理profile0f02d184已分别独立通过源/导出闸门。R6原ForgeaX实际硬件启动成功，revision0c4854c8，完整九机位PNG、native verify console0/page0及1995/1995碰撞就绪均保存于evidence/art-refinement-010/engine/r6-*；同一原生物理模块墙/椅阻挡、地面跳跃落地和主梯0→2.6→5.2轨迹通过。44瓶新几何与装饰在实际引擎可见；8种玻璃/液体材质实际读回volume/IOR/attenuation有效。全res原生R5失败available content bytes budget保留，运行配置仅48张normal/ORM2K→1K并归一，32张color/emissive2K字节保留，level0 RGBA8估算1280→704MiB，不改源/几何/材质参数/SDK预算。

独立Critic已实看R6九机位：全场明暗与实体彩灯/瓶款改善成立，但吧台白粉双光核仍P1、地面受光均匀及VIP饱和粉紫各P2，整场美术未验收。r6-liquid-off/on实际是VIP沙发，Camera CLI状态并未切换显式CameraView，明确作为失败证据，不能证明酒水响应。为此增加source-owned inspectAsset固定CameraView姿态，typecheck通过；R7实际启动backend build timed out，旧URL65383已停。R8正式stop后同配置恢复启动中，未提供当前可用URL；待有效液体近景/同镜头灯A/B、实际用户页操作及独立续审。恢复先查dev status和r8-recovery-start.json，不能盲目再开多个owner。

R8恢复实际成功：URL http://127.0.0.1:53168/ ，revision331435a2，native verify rendered2400×1766/console0/page0。有效酒水宏观CameraView r8-liquid-off/on/oblique已实看：高光和受光随BS灯变化成立，但多数瓶内灰蒙、液面不清，未达到DCC透明液体效果，不签水光学通过；实际材质/闭合体存在不掩盖视觉不足。IAB实际打开同URL，门口1995/1995就绪，点击/W800ms、空格、鼠标拖动、R/Esc已拍并实看，保留用户页。R8吧台局部BS .28→0→.04 A/B已拍，低值减少白核，尚未持久化；独立Critic正在续审。

已验证旧检查点：R4-lighting010 / 原GLB055d5548，旧入口58673已停止，不再作为当前URL。Codex在现有32 Point/Spot组件上调整HF/ST/周边灯cd、范围、方向与色彩，曝光仍0.68，ambient irradiance .75/1.05/1.5；同机位实图显示入口脚下、家具/楼梯可读性改善。独立审查发现吧台白粉眩光，实际做Bloom .20/1→.06/1.6及BS尺度 .70→.28 A/B后已持久化，未整体压暗。native verify 5d3ce4e3实际出帧/console0/page0，IAB实际点击/W/空格/R/Tab及1834碰撞就绪已拍。源几何与71/19不变。实际灯表/截图见evidence/art-refinement-010/engine，独立预检Art_Direction_v4/reviews/lighting010-preflight.md；这不是高保真终验。

Cursor桌面实际Gemini4ArgonHigh完成初始图形/阅读回执后，三次Provider Error（含新短上下文重试）已留AX/PNG。实际切同模型Medium后，已调用隔离Blender5.2.3 CLI产生完整v4 blend、44套细化瓶壳/液体/封盖/标签及真实DCC近景；作者/命令/哈希/日志见010证据，不把Codex执行算Gemini。首轮截图裁瓶口/瓶底且night不是受控on/off，已要求补拍；并继续全场实体彩灯/原创装饰及最终GLB，不停在子步骤。新源仍在生产，尚未接入引擎。

独立几何冻结bdb68和c542两版：368保护实际表面、71家具根关系/尺度、19相机均0变化；44瓶与液体自身闭合、UV/法线无零退化，但10/12唯一组合相交、9/12有液体顶点在玻璃材料内，影响41/44瓶，最坏径向穿入由1.350到2.239mm。保留两版失败和真实检查，不晋级；制作者现已按共享真实内腔轮廓/crest限径重建17:19版，独立复验进行中。新图形初始裁字/UV风险/SVG与PNG排版不一致已反馈并修订，亦待复验。

原生RHI捕获/summary成功，inspect缺Dawn回放插件；材质preview另超时、跨客户端capture revision变化，完整错误已入引擎feedback。实际原生MaterialAsset读回115个相关旧对象：玻璃/液体transmission有效、portable budget16采用shared且无冲突，但旧材质thickness=0/attenuation白，不能称体积吸收已实现。待新GLB独立几何通过后导入，需实际复验volume厚度/吸收与native灯光A/B，保留frontend/UI/入口/物理控制。动态流体、焦散、完整嵌套玻璃液体光学未验收。

## 2026-10-29：门口默认起点与实时操作提示已接入

当前入口 http://127.0.0.1:63749/ 。用户将默认起点最终指定为门口，覆盖最初“通道”要求。默认及R/P复位为主入口内侧Engine米制眼位[16.7,1.64,12.4]、朝室内，使用可移动FP_AISLE观察器，原19个保存机位/建筑/71家具/源GLB不改。门口邻域源网格包围检查未见侵占，IAB实际初开/刷新后均在入口，能前进与跳跃。UI源assets/pdr-navigation.ui.html/.css及前端pdr-navigation-hud.ts通过原生UiAsset/mountUi和frontend root挂接。显示WASD/Shift/空格/鼠标/Esc/R/N/1–9、键盘状态、环视状态与真实碰撞1834/1834。

键盘就绪由实际canvas焦点+可见性、Source端焦点确认、碰撞就绪、自由第一人称和新鲜心跳共同决定；失焦会清空实际移动意图，提示非固定文案。实际验证：未点击显示“未接收”；点画面并W前进后显示“已就绪”；Tab移出焦点显示“未接收”；1切固定机位显示“固定机位，按R回门口”；R返回入口；环视、空格跳跃及刷新后输入已实拍。证据evidence/spawn-hud，5项针对性Vitest/typecheck通过，native verify f983cf79实际出帧/console0/page0。CLI asset import不识别.ui.html的失败保留；采用SDK现有显式ui producer sidecar并在实际构建/加载成功，不伪称自动导入成功。重开启动器已恢复frontend GUID和第三个UI source root。

最新用户追加美术问题：全场过暗、装饰和彩灯不足、酒水几何及瓶中液体需提升并对灯光响应。已重新实看R06原作概念/R07玩家调色参考，不能将调色图当物理曝光标定。该轮真实3D精修尚未交付；HUD通过不改变高保真美术未通过状态。继续保持布局、尺度、碰撞、门口起点与HUD；精修需真实DCC→导出→引擎→灯光A/B与独立视觉审查，动态流体/晃动未承诺。

## 最新：原生碰撞、楼梯及鼠标环视（2026-10-29，D-024）

移动失效反馈复查：未刷新或重置当前用户页；点入画面后实际S后退1200ms、A/D各600ms均有位移，已退到通道。截图evidence/movement-stall保留。眼前吧台有碰撞；此前焦点状态无法重建，不唯一归因为碰撞或失焦。未复现全方向冻结，因此未改动控制代码。原生CLI private验证浏览器已关闭而报live-app-bridge-unavailable，当前IAB仍实际渲染并可接受输入，两者不能混为一谈。

已在原ForgeaX0.4.18接入Rapier3D静态三角网格与1.75m胶囊KCC，替代上一轮高度采样。当前入口 http://127.0.0.1:59686/ ，内置浏览器已实际打开并保留。全部1834实物网格admitted，95个标定/激光投影/水面/图形叠加网格排除。源GLB哈希055d5548不变；71家具实际引擎尺寸与R4表相比最大变化0m。站眼1.64m、胶囊直径0.56m；不改变建筑、家具、灯光、原19机位。下方旧的“无碰撞/高度采样”说明属于历史检查点，现由本条取代。

实测证据在evidence/physical-navigation：墙前中心Z13.704916（墙内面14m）；椅子前Z3.4925、实际阻挡；地面跳高0.899034m并落地；主梯0→2.60→5.20m→2.60→0，南北舞台台阶均到1.10m，楼梯踏步起跳后落地。所有路段使用同一FixedUpdate/原生moveAndSlide，诊断仅设置起点和控制意图，不按步传送、不使用floorAt。完整轨迹/原生截图保存于engine/basic-summary、stairs-summary、extended-summary及route-results.json。第一次跳跃探针起点误落家具区域，短时长楼梯探针未走完；原回执另存failed-probes，后续使用清空地面与足够行走时间重验通过。

鼠标修复：锁定状态不再要求按右键；内置Chromium拒绝W3C锁定（UnknownError）的实际告警保留。增加点击画面启用、Esc退出的环视兼容模式，仍可右键拖动；不谎称内置浏览器原生锁定通过，未锁定时光标受窗口边界限制。最终内置页刷新后实际W前进受阻、持续W不穿过、Space起跳/落地及鼠标环视均实拍；iab-reload-*为原图，browser-verification.jpg仅按记录的16:9视口(0,287,411,518)裁切拼接，无AI或调色。已逐图查看；键盘截图与private执行的数值轨迹分别归因。

检查：project check、typecheck、3项针对性测试通过；最终native verify revision7346b66a-90fa-4827-ba84-ce50aaeacdd4，实际rendered=true/console0/page0，compat-verify.json。完整楼梯轨迹来自同一未变物理模块的前一执行ed3a5e75，后续只添加鼠标兼容状态；最终1834/1834就绪再次验证。内部渲染尺寸上限1920×1080，保持16:9/FOV及场景内容；最终内置窗口观察约49–54FPS，非性能保证。旧失败包括借用查询行快照错误与就绪保护失败，源码基线、回执和诊断更正均保留。实际作者Codex，不称Gemini执行；美术终验仍未通过。

操作：点击画面后鼠标环视；WASD、Shift、Space；Esc停止环视，R/P复位；原九机位及标定快捷键保留。重开根目录“打开地下俱乐部v3.command”，使用它实际输出的端口。

## 上一轮导航记录（历史）

2026-10-29 最新：第一人称四向移动与跳跃已接入原ForgeaX完整场景。当前真实运行入口 http://127.0.0.1:62217/ ，Chrome已打开；重开双击根目录“打开地下俱乐部v3.command”（端口可能变化）。默认站立第一人称，点击画面后WASD四向、Space跳跃、Shift加速、右键拖动/方向键转向、R/P复位、Esc释放鼠标。1–9仍为原展示机位，Z恢复第一人称。此轮仅Codex修改观察器及导航模块，原场景资产/灯光不改。

验证：typecheck与4项Vitest通过，日志evidence/first-person-navigation/{typecheck,tests}.log。真实worker诊断起跳并落地，峰高0.8989587m，engine/jump-summary.json明确标为非键盘证据。Chrome实际按键的keyboard-reset/keyboard-jump-visible、key-w/s/a/d截图另外保留，已实看四向与起跳画面变化；wasd-check.jpg及keyboard-jump-comparison.jpg仅缩放拼接原截图，无生成/修图。多客户端CLI键盘遥测读回live-revision-stale未通过，失败原回执保留。当前高分辨率Chrome约18–21FPS/约6GB，曾瞬时2FPS，性能待优化。沿用楼面/楼梯高度采样，尚无完整墙体家具碰撞。此结果不改变既有美术未终验结论。

R4 交付补记：最终 renderer snapshot 的 1808 个 mesh 材质绑定均 ready、无 diagnostics，61 个 resident 纹理 handle。用户 IAB 已实际执行 H / Z / F / 后退 800ms / 恢复固定及舞台机位，画面显示椅凳进入前景，页面 error 日志空；该 IAB 坐标未测，不借用 private 目标轨迹。

Blender 已打开 `Runtime_Integration_v3/viewer.blend`：完整模型的可编辑查看副本，配置 Cycles / Metal GPU 夜景；工作视口是材质检查环境，不能称为引擎效果。Canonical A1 未改。Gemini 最终 export-only manifest 曾沿用历史 PNG 库存，已保留原 manifest / 旧图，补 8 张实际 A1 重渲并署名 Codex；不能把历史图伪绑为当前源。

更新时间：2026-10-29（Asia/Shanghai）。最新用户优先级为Art Direction Correction v3（D-020）：在保持空间/尺度的前提下实际3D纠偏并复用合适旧舞台。旧S1/S2状态是历史，不阻止用户新授权的尺度修复或v3完整衍生；不代表高保真终验通过。

## 当前恢复点：v3真实完整场景纠偏检查点已落地（R4）

本节是最新状态；下方历史快照不代表当前成果缺失，也不能反向据此把全部高保真签过。v3核心方向/真实呈现成立，完整高保真终验仍未通过。恢复必读Art_Direction_v3/BRIEF.md、ART_DIRECTION_BIBLE.md文末Codex补记、reviews/acceptance.md及D018～D022。当前原ForgeaX0.4.18，不更换引擎、不开发玩法、不采用Vertical Slice。

**用户实际可开：** 根目录“打开地下俱乐部v3.command”按Runtime_Integration_v3/active-candidate.json恢复当前两文件assetRoots/root并启动原生硬件WebGPU；当前URL http://127.0.0.1:62217/（每次重新启动可能变端口）。1–9原机位、Z/X第一人称、C/V人体对照、B/N/M/T/Y/U通道梯与上廊；F固定/自由、H显隐标定人体、L仅诊断。Blender已实际打开完整可编辑源；源Art_Direction_v3/underground-v3.blend SHA a1c2486de122613bb5e5312edab0e916262a2faaf4c95cc21fad650d3bb47664，GLB055d55482c4b6fa41e814a3dfb0541c61d5ac2c45445d2728f36c73f2cc7837e。Af06旧源已另存并与A1独立语义指纹相同，保存字节变化原因不推断。

**真实生产归因：** Cursor客户端Gemini 4 Argon High实际008/009执行Blender CLI及Python/NumPy/Pillow，制作完整衍生、七张原创SVG、PBR贴图、旧舞台49网格适配、真实3款椅/异质凳、服务湾与维修/海报层、12连到真实结构的顶灯吊装。旧源WorkBuddy V7的62件提取库不整栋覆盖当前布局；31件逐顶点复用、18件保截面裁切有独立证据。Gemini没有MCP调用证据；Codex执行MCP查看、原生导入/观察器/后处理标定。最终额外8张Cycles真实重渲由Codex执行，绑定A1源且源不改，在evidence/art-direction-v3/pbr-final-dcc；不能把它们叫Engine结果。

**当前原生实际验证：** assets/Underground_V3_R4_055d5548.glb，Scene GUID01a1860a-3440-7818-9d8f-897cfb88e4bb；root eba7fdae-a1c8-5e0c-bf15-eec5e3817a29。Native verify7f61ba6b-293a-47e8-a6a4-088836dbc5b6/frame10816/rendered=true/console0/page0。r4-final-camera01..19为CALIB_ON；r4-art-camera01..09为CALIB_OFF，均实际原生截图及镜头回执；presentation/仅裁记录的视口，原图/哈希保留。32灯requested/admitted、2Spotshadowed admission；未据此签阴影像素。三柜灯实际230→41.4、250→45、10.4→1.872cd，其他29源cd不改；曝光0.68不改、Bloom.20/threshold1/smooth.15。真实A/B关闭吧台白核遮牌问题，29s BS02自然故障的0/45cd与Visibility同步已实际读回。

**尺寸与保护：** 71家具实际Engine CPU顶点经GlobalTransform测量，全匹配DCC，最大bbox差4.2096e-7m/AABB回退0；cube[1,1,1]、站人高1.7499999925m。证据r4-furniture-71.csv与r4-runtime-evidence-summary.json。368保护建筑/梯栏杆/屋架、71root/19cam保持，12真实吊装接触成立。唯一新增装饰tray去倒角44→12tri/bbox不变已D022披露接受，不称全部无损。自由梯导航仍是楼面采样，非物理碰撞/消防验收。

**失败和局限保留：** 原生300s pack超时曾两次；官方支持的file assetRoots把历史1765额外entry排除本轮准备，旧源/meta全保留；实际启动曾63/77/113s，不改SDK。R3 BLEND+transmission原导入拒绝、504零basis/虚标原灯台账均保留；最终7透射材Alpha1/OPAQUE+KHR透射/IOR，32灯台账程序读真实baseline。UV修复后68个Mikk失败basis由真实双精度UV导数重建，独立逐项核对零basis为0；整体normal-Y/UV手性像素仍未过，不把unit/dot/w误称全部PBR通过。R1/R2/R3失败实体/原图、纯alpha适配临时预览和R4最终源均有不可变快照；快照manifest逐文件决定准确版本，不能把不完整checkpoint当全包。

**独立美术结论：** 全19、净9、A/B与A1 DCC图已实看并保存hash。已脱离豪华酒店/统一套装方向，重点吧台/舞台/门边三层改装、原创图形/异质家具/设备白折线成立；不宣布3A。剩两类：06/14–16水边/下梯与04/11/18观察面照明不足；09/13/维修节点材质年代与接触工艺细层弱，部分引擎映射未验。下一轮仅针对真实问题做既有灯组/开口覆盖及材料接触层精修，维持原完整场景、71关系/尺度/9机位/32cap；再跑DCC→导出→原引擎→截图→独立审查，不增加概念图或随机杂物。

**保留的其他工作：** Scale_Calibration的before/after、实际往返与71表/19图、Open Scale Calibration.command仍可复用（该启动器已有自身file roots）。Gemini007独立高质量吧台probe仍暂停、局部修订未全部复跑/未独立Engine验收；不能拿v3完整场景冒充该代表性资产专项通过。全部旧成果/失败记录不删除。

## 前置方法论轮次已完成（历史记录）

- 原教程普通提取失败后通过浏览器成功读取完整文字正文：导言、工具选择、W1–W6、Desk Racer、可用渠道及下一步。标题、作者、2026-10-13发布日期经页面核对。视频未逐一播放，案例未复现。
- 系统提炼六工作流并区分原文、用户要求、项目工程扩展和未验证能力。
- 检查本地 Cyberpunk 目录、V3 提示和物件材质打光清单、现有子工程 AGENTS 与相关 README；识别现有0.4.18版本声明及旧 Afterlife/Lizzie/WorkBuddy 实验。
- 创建项目 AGENTS 及五份 docs 文档，建立全场设计闸门、角色分工、派工回执、独立视觉审查、问题闭环、重复调用和回滚协议；根工作区建立导读。
- 本轮未制作场景、未生成图片或3D资产、未修改旧资产和引擎代码，未调用 Cursor Gemini 或 Blender。

## 前置轮次实际验证与结论（后续状态见末尾）

原始正文：已成功阅读；网页工具只提取壳，浏览器 AX 返回全文。嵌入视频：未验证。新文档：已检查七份入口/项目 Markdown 文件非空、UTF-8、五份 docs 齐全、Markdown 本地链接有效，以及关键约束与六工作流归因存在；人工复核了下列七类冲突。检查仅针对文档，未验证引擎或资产。现有项目可运行性：未验证。历史截图来源/效果：未复核，不计为当前引擎验收。

## 文档冲突审查

- 教程 Three.js 与自研引擎约束：已分离，原示例不作为实现选型。
- 原文复杂项目可选平面图与本项目完整设计强制前置：采用用户更严格要求，增加剖面/灯光/材质/资产规划并归因。
- 旧 Afterlife 文件与丽姿目标：作为历史资料，禁止据旧名称更换目标。
- V3 清单称“已确定”而提示称“提议尺寸”：方向与布局约束继承；数值精度待精确图纸复核，不谎称原作尺寸。
- 子工程模板含 vertical slices 举例：不构成制作策略要求；本项目禁用 Vertical Slice。专有 ForgeaX closed loop 不自动启用。
- 原文至少三个缺陷/9分停止与证据诚信：记录实际问题，不凑数；硬性失败和缺证据不能靠评分通过。
- 候选坐标转换与导入器可能自动转换：保留待验证，不在本轮改代码。

## 前置轮次未解决问题（历史清单，后续已部分验证）

1. 原作官方参考集及逐图分析未建立；已有概念并非精确原作证据。
2. 完整、同版、可量测的全场设计包未完成；历史楼板净高、楼梯/入口/水带通路和尺寸链须校核。
3. Cursor 模型身份、实际调度途径、子代理可用性和文档可见性未验证。
4. 当前引擎工作版本、实际启用能力、资产导入/PBR/阴影/局部反射/体积/透明/后处理及截图路径未实测。
5. 平台、输出分辨率、性能目标、预算、最终演示路径和资产许可范围待明确。
6. 可重复生成与回滚协议尚未通过资产生产和实际恢复演练。

## 下一步：S1→S2

先重读 AGENTS、DECISIONS 和本文件，再按 PRODUCTION_PLAN 首批顺序核实工具与参考、校核全场平面/剖面、完成全场概念/灯光/材质/资产设计并组织审查。本轮停在方法论与持久化规范阶段，不自动开始制作。

## 恢复及更新格式

每次更新记录日期、阶段、task/run ID（实际执行才填写）、变更文件与版本、实际检查与证据路径、失败或未验证项、开放问题、下一步、恢复点与相关决策 ID。任何“已验收”须附真实验收依据。新会话不能把本文件的待办解释为已有成果。

## 正式执行轮次 2026-10-28 / RUN-DESIGN-001（进行中）

用户MASTER DIRECTIVE已读取；D-010更新授权。Codex并行子代理负责参考库、引擎只读审计和设计Bible，不冒称Gemini。Cursor桌面端真实创建Cyberpunk会话，选中“Gemini 4 Argon Medium”，提交CURSOR-GEMINI-DESIGN-001；UI显示已探索14文件/4搜索/1命令，成果尚待核验。底层模型ID未从UI取得。CLI 2026.07.23-e383d2b已安装，models命令认证失败；已请求用户本机完成login，不索取密钥。日志见evidence/cursor/。

Blender MCP status和scene_info均连接失败；本机Blender 5.2.3 LTS后台Python 3.13.13执行成功，glTF导出操作符存在；详见evidence/blender-cli-probe.log。未制作资产。图像生成工具已开始制作原创风格板，状态待结果。Substance/Houdini未发现应用，不假设可用。

引擎审计发现README当前为V7 56×36m等历史配置，与V3基线冲突；保留原工程不覆盖，正式设计仍40×28m。渲染特性和旧验收声明不计本轮实测。

### 用户纠偏D-011

首张style-board-v1已生成并实际查看，但用户明确否定，已撤出设计基线，不能称已通过。总控补看原作主厅R11/R12、吧台R07并记录六项具体偏差，通知Bible Agent和Cursor Gemini禁止使用旧板。新版image_gen正在以三张实际参考作为输入重做。空间任务继续；不依靠生成风格板决定建筑数据。

## RUN-DESIGN-001 后续实际成果与检查（进行中）

- 7指定URL逐一尝试，References建立13张实际审图+精确URL/作者/权利状态/哈希，CreativeUncut图片403未分析。
- Cursor Gemini真实输出空间JSON；大修轮Provider Error保存截图，003单点修复和004执行脚本成功。原作者/脚本作者/执行者分列，未偷偷换模型。CLI官方login也实际尝试，但需账户登录，未完成，继续桌面通道。
- 7建筑SVG及PNG、20材质族/55类资产/38候选灯的Bible和设计数据已生成；已发现并修正若干引用/数量问题，正绑定完整c708修订。不是生产资产/引擎配置。
- 空间1.1有71家具和9相机，独立checker实际7pass/0fail/5unverified；真实3D细构件和引擎像素还未验证。
- 风格板v1用户拒绝；v2有主要问题；v3为带限制视觉候选，有原创斜肋/百叶SVG设计源，示意非比例。
- 6场景概念v1已实际生成、逐张审查；存在视锥外卡座、折返梯变直梯、额外阵列等问题。02/06与01/03/05的v2修订正在生成，不能写全套已通过；04需按新机位再审。
- 当前没有正式资产生产、引擎改动、实际引擎渲染或Benchmark结果。用户设计闸门尚未通过。

恢复：先读AGENTS及D-010…013；当前空间输入hash c708a29b…；Gemini已完成004，绘图/Bible Agent正在统一重绑；图像工具修订任务待结果后独立复审。原始v1与history保留以回滚。

## 最新恢复状态：D-014参考一致性纠偏

此前段落是历史快照，不能据“未调用/无引擎渲染”推断当前工具状态。当前仍在完整设计阶段S2，未获整套内部验收或用户批准，禁止正式批量资产生产。

- 用户批评有依据：原图已实际读取，但入口v2仍呈普通演出厅。独立Critic重看R11/R12/R07后确认冷蓝底层、原创图形密度和可见异质廉价材料不足；见Design/v1/reviews/reference-fidelity-review.md。01/02/03/05局部几何/表面修复不构成风格通过。
- 入口v3已实际以01-v2与三张原作参考为输入生成，保存图和提示。独立复验确认冷蓝与图形有所改善，但舞台过重、图形扩散/偏离格栅源、材料仍统一且新增裂纹，未通过风格审查。它仅为单视角研究，不自动推广。具体修订任务源为Design/v1/bibles/REFERENCE_REMEDIATION.md。
- 04-v1左面板仍出现CAM05视锥外卡座；06-v2折返梯和桌数仍不一致。两项保持开放，不以生成次数代表进度。
- 已用Blender CLI从冻结空间数据生成单个折返梯设计研究及三个检查机位，实际运行成功。它是局部几何验证，非完整场景、正式生产资产或引擎输出。
- 水带派生横剖/平面与8cm齐平排水条已落盘；独立核对470个包围数据，0数值错误，新增构件不侵入1.6m干路。仅关闭S2该技术设计缺口，未制作真实构件或引擎验证。冻结空间c708未改。
- 历史引擎V7已实际进行一次硬件WebGPU探针，截图和原始回执在evidence/engine-runtime-probe。profile上限32，30灯admitted；旧场景并非新PDR，未代表画质通过。阴影0、SSR未请求、probe0等不能假称新PDR能力已启用。
- Bible灯预算改为核心29、每次最多一组可选3灯；独立重算两模式均不超过32。新PDR绑定与性能实测仍未执行。Cursor Gemini004实际执行成功，CLI仍未认证，继续桌面通道；无需用户为本轮研究先配置CLI。
- 审阅页按concept-selection.json显式选择候选并展示未通过范围，失败历史保留。

下一步：先落实参考一致性三项根因修订的具体设计源（灯光分配、三处原创图形、可见材料工艺），独立复验后再统一其余视角；用真实梯研究修06、按CAM05修04；完成同版全套审查后才提交用户设计批准。未进入正式制作或集成。

## RUN-DESIGN-002 本轮设计体系交付（D-015/016）

恢复入口：Design/v2/DELIVERY.md、index.html、reviews/dual-gate-review.md。当前冻结空间仍c708；底版7e0cc；当前可执行美术源6d9d62a21370cdae6f18bb740f831bc9cc9730d1f58727716d32b4aeee49daf7。历史状态以上文快照为准，本节为最新进度。

已实际完成：原作八项特征对比板；原创SVG广告/标识与一张有真实image_gen出处的2D印花；213美术对象/17材质/38候选灯的统一源；71主家具/9固定机位的完整Blender设计灰盒；24灰盒/ID/线框/真实深度PNG与米制buffer/相机矩阵/遮挡记录；9张同源Cycles设计图；中性/彩光8主材+裸钢样板；真实32灯活动快照；88内收接缝和38中空灯壳/安装点设计。全部是S2设计校核，不是生产资产或引擎结果。

实际修复：整包络实心挡住六屏（6条真实测试由6遮挡变0）；整柜发光改17分格前板；冷暗不可读/单蓝线主导改灯光覆盖、分时32灯与局部粉紫；VIP由黑洞变可读；软包补内收倒角/浅槽接缝。构造后71家具仍0 occupied越界，原网格变换不改。每次中间源和图均有history，不放宽检查凑全过。

Cursor Gemini桌面同模型实际完成DESIGN-005和006，写全场制作计划/回执，006原稿已保留；总控另外写最终构造绑定，未冒称Gemini。CLI仍未认证，底层API模型ID未知；没有要求用户先解决登录。实际模型显示名Gemini 4 Argon Medium，证据在evidence/design-v2。

一次以真实DCC/灰盒/ID约束的image_gen细化仍有局部漂移与新增物件，独立Critic拒绝其几何晋级；保留受限材料/受光研究，不批量生成其余图。当前直接DCC九机位作为空间权威。

独立最终审查：G-D1已审空间一致性成立，但不扩大为全场生产路径/门扇扫掠通过；G-D2总体未通过。已关闭VIP黑洞、蓝线主导、软包无接缝与原生灯无壳体等子项；仍须补白折线罩体/挂点、材料接合与经营改装图形层次、CAM06下梯/水边检视。未签发正式生产许可，未询问用户提前批准。下一步按DELIVERY的有界设计修订与最新AG问题执行，双门和用户批准后才按Gemini全场计划进入S3。

最后验证：150个旧文件保留检查0变动；9最终渲染哈希与源绑定实算匹配，原生活动32；PBR样板4ba输入与6d9材质字段逐项相同，未虚称17全样板。独立Critic实际看九机位、灯壳诊断、原作和对照板。新场景SSR/反射探针/实际阴影/性能仍未运行验证；引擎代码未改。本轮不把文件数、工具成功或零fail当作设计通过。

## 最新优先级：完整v2临时几何引擎可视化（D-017，进行中）

最新用户授权暂停v2.1概念和美术迭代，先将现有完整v2几何临时接入原自研引擎；无需等旧美术闸门通过才做本次可视化。该授权不表示美术通过或正式资产生产获批。

只读内容审计已完成，证据为`evidence/runtime-integration/content-audit.md/json`。实际用Blender打开现有完整灰盒与艺术集成.blend，两者均有71个带真实网格后代的家具root、9个匹配c708的相机；现有九张同源图是Cycles设计渲染。Cursor Gemini可核实工作为JSON编辑/修复脚本执行及005/006计划与回执，尚无其运行Blender证据；旧V4 GLB/旧引擎截图不能充当当前v2结果。

下一步由主线程推进完整几何导出、原引擎导入、实际运行和截图，再独立审查；后续Gemini任务同样必须留下“DCC→导出→导入→运行→截图→独立审查”执行链，分别记录作者与执行者。新v2引擎运行结果在主线程实测确认前保持待验证，不在本次文档追加中写成功。空间、源、历史图和既有失败证据均保留。

### 紧急完整场景引擎接入：实际结果（2026-10-28）

已暂停概念修订。实际Blender5.2.3 LTS打开v2完整设计，并保留viewer.blend可重开副本。v2设计GLB真实导出/导入ForgeaX0.4.18；首次依赖容量与灯range错误证据保留，采用无损mesh去重1261→342及源有限range修复，不改SDK。旧V7资源/入口保留，forge.json engine根切到独立pdr-v2.pack.ts。

实际原生dev verify通过（revision631328b9-142b-42de-a899-36c3b4c104f1，frame1628，rendered=true，console/page各0）；截图已目视核查。真实View加载并Play，原生场景两页查询1375实体、1261mesh实体、71家具根、9相机、22Spot+10Point。9夜景/9诊断补光实图已检查；设计低保真几何/导出材质降级、夜景过暗、阴影/SSR/probe/体积未通过保持未完成。

用户可双击根目录“打开完整3D场景.command”或“打开引擎编辑器.command”再次打开；1–9机位，WASD/QE自由飞，方向键/RMB转向，Shift加速，L诊断补光开关。详情和实际路径见Runtime_Integration/README.md。

工具局限保留：原生载体前期bridge丢失/App stopped原因未确认；最终单页面验证恢复通过。View分页revision类型错误与Inspector资源身份映射缺失仍有证据，不称全部编辑器功能通过。Cursor Gemini实际有证据为JSON/修复脚本/计划，未证明它执行Blender；本轮导出接入由Codex执行。

下一步只对真实引擎画面与资源问题开展修正，不回到随机概念图；终美术仍须完整设计双重验收。

### D086 正门地板装饰交叉与卡座底部闪烁修复 + 舞台射灯还原（2026-11-03）
- **状态**：已验证（硬件 WebGPU 实机截图 `Deliverables/D086_runtime_views/{entrance,stage,chairs}-0.png` 零报错通过，11/11 单元测试通过，单文件 HTML 已重新打包并同步至桌面 `/Users/arkliang/Desktop/Cyberpunk-PDR.html` 与 `Deliverables/Cyberpunk-PDR-D086.html`）。
- **修复内容**：
  1. **舞台射灯还原**：恢复 `L22` (`620 cd`)、`L24/L25` (`540 cd` / `setLights 400 cd`)、`L27` (`600 cd`) 舞台射灯参数与体积光束表现。
  2. **正门地板装饰交叉（`ARCH_FLOOR_INLAY`）**：将 `ARCH_FLOOR_INLAY` 在 `y = 0.0090m` 重建为无重叠、无 T-junction 裂缝的分段流形网格，并排除前厅嵌条区与卡座下方的 `ARCH_FLOOR_PATCHES` 贴片，彻底消除正门通道十字交叉口闪烁。
  3. **卡座底部闪烁（`BOOTH_*`）**：修复局部坐标卡座被世界坐标 `isRoomFacingNormal` 误删 `+X` 正面的问题；移除卡座 `y < 0.57m` 下所有双面渲染朝下底面、角铁微小螺栓与内置焊缝；将底部粉色发光踢脚 `M_OPAL_PINK_DIM` / `WB015_M_OPAL_PINK_DIM` 重整为 `y in [0.008, 0.165]` 的 3 块不重叠 U 型内凹面板，消除卡座底部与地面、桌底座及座框之间的共面闪烁。

### D087/D088/D093 舞台前缘两侧纯体积雾喷出与全场水雾融合校准（2026-11-04）
- **状态**：已验证（硬件 WebGPU 实机截图 `Deliverables/D093_runtime_views/{stage-0,stage-1,entrance-0}.png` 零报错通过，11/11 单元测试通过，单文件 HTML 已重新打包并同步至桌面 `/Users/arkliang/Desktop/Cyberpunk-PDR.html` 与 `Deliverables/Cyberpunk-PDR-D093.html`）。
- **修复内容**：
  1. **关闭 3D 实体水滴网格，100% 采用纯体积雾表达（`pdr-water-droplets.ts`）**：按用户要求将 `lit-water-droplets` 隐藏关闭（`enabled = false`），彻底去除喷口处的 3D 实体颗粒，使喷口喷出与场景水雾全部由原生 3D `VolumetricFog` 表达。
  2. **收敛两侧体积雾喷出亮度与过渡（`pdr-spray-density.ts`, `pdr-stage-mist.ts`, `pdr-dance-floor-mist.ts`）**：将两侧喷口体积雾的消光与散射辉光下调至温和水平（`extinction: [0.082, 0.076, 0.092]`, `emission: [0.105, 0.062, 0.165]`），使左右喷嘴上方呈现轻柔、内敛的纯体积雾升腾动态，并在向外翻滚时自然融入全场紫粉水雾中。

### D094 墙面海报与壁面装饰优先级提升及内嵌/穿插修复（2026-11-04）
- **状态**：已验证（硬件 WebGPU 实机截图 `Engine_Optics_019/evidence/D094-v3-{entrance,stairs}` 与 `D094-v2-{chairs,gallery,stage,upper-vip}` 零报错通过，11/11 单元测试通过，单文件 HTML 已重新打包并同步至桌面 `/Users/arkliang/Desktop/Cyberpunk-PDR.html`、`Deliverables/Cyberpunk-PDR.html` 与 `Deliverables/Cyberpunk-PDR-D094.html`）。
- **修复内容**：
  1. **恢复主渲染通道与 2.5mm 物理立体展板（`pdr-display-hierarchy.ts`）**：将所有墙面海报与壁面装饰恢复至 `Layer 0` 主 GBuffer 通道以正常参与 GTAO、SSR 与延迟光照；保留每张海报/装饰的正面及 4 个物理侧边（仅剔除贴墙背面），消除无厚度浮片感。
  2. **建立严格墙壁装饰优先级层级与 3D 构件避让**：按 `墙体基底 < M_WALL_COLLAGE (+6mm) < M_PLASTER_PATCH (+9mm) < M_STENCIL (+12mm) < M_POSTER / M_BIG_POSTER (+15mm+) < M_STICKER (+21mm+)` 排序并叠加光栅深度偏移（`depthBias: -2, depthBiasSlopeScale: -0.25`）；修复 `DECOR_BIG_POSTERS_PANELS` 东西墙画框的 X 轴法线偏移、柱面与音箱前脸贴纸基准面、越界 UV 切割以及与壁灯/吊架/线槽/扶手的三维穿插。







### 2026-11-18 七层地狱主厅 · 柱腰、门楣与灭火器挂架贴图

恢复四个同源机械贴花的连续透明度和浮雕法线。两处灭火器挂架按 Blender 原图重烘焙标签。墙面技术板保留原材质的光泽，颜色与 ORM 升到 2K、法线升到 4K。共改动八个材质，三个 GLB 的网格和顶点数据未变。

ForgeaX 0.5.0 实际渲染版本 3d2ec900-97d5-427d-91ec-be0df8a2fff9。五处固定视角有 Blender、修改前与修改后实拍。localhost:4196 新包重新进入场景无页面或控制台错误。对照图在七层地狱-原版主厅重建/预览/柱面面板与设备贴图-原版及实拍.jpg，运行记录在该项目移植/hall-light-touch/texture-detail/published-check.json。柱帽、门板的红蓝反射仍比原版宽亮，成因待隔离。

### 2026-11-18 七层地狱二楼海报廊 · LOWLINE 夜班车系列

原七块竖屏共用一张 128×128 图集，灯箱画面只占其中约 127×73 个纹素。以 imagegen 生成两幅原创 1024×1536 夜班出租车广告，灯箱画面和薄侧边分配独立材质，双面重新排 UV，同墙交替。外框另有 28 根压纹框条，将低分辨率硬截断贴花改为连续透明度与浮雕法线，保留原钢支承。首版小字碰到中央压条，最终印面每侧内收约 6.4%。ForgeaX 正面、贴近、斜视复拍及独立复核通过，灯箱文字完整，三机位均未见旧白点。实际运行 revision df257dd3-99a1-433c-8c64-8874c3a92b0b；已更新 localhost:4196/?v=lowline-2。原画、提示词、修改前源和三机位对照均留在七层地狱项目的移植/hall-light-touch/original-adverts。

### 2026-11-19 D189 后区铺装与墙面
- 入口、吧台和卡座以 ForgeaX 三机位为基线，用 ChatGPT Image 基于吧台机位设计。概念和提示词在 `evidence/D189-rear/`。新 3D 资产覆盖入口至桥前 19.8 米，卡座背墙与入口两翼做局部分格。
- UGit 工作副本新增 `art-source/rear-finishes/` 和 `assets/D189-Rear-Finishes.glb`；四种 PBR 饰面，12 张颜色、法线、粗糙度/金属度贴图。原舞台包沿用。类型检查和 56 项资产测试通过；索引法线、切线、UV 及材质槽记录在 asset-check.txt。
- 第一版独立实机复核发现立桌底盘和门前踏板被饰面遮住。原底盘顶标高为 12 mm，第一版石板顶为 14.5 mm，修正后为 2.9 mm。铜嵌条用平切收边，石面压暗并降低浅色骨料对比。首轮实机图保存在 first-pass/，最终版待三机位复验。
- 最终复验：ForgeaX 构建成功，Chrome 在本地 64696 打开吧台机位。after/ 三张实机图均在 184/184 碰撞加载后截取。独立视觉复核确认四张立桌底盘、卡座机位桌脚和门前踏板均恢复可见，铜色收边和大小板分区清楚。视觉差异为吧台前地面受粉光影响、部分砖缝高光偏亮；复验范围为三个静态机位。

### 2026-11-19 D189 后区高墙、吧台与铺装
根据吧台、卡座的两个实机机位，用 ChatGPT Image 做了同一空间的双视角设计。概念与生成提示词保存在 evidence/D189-wall-bar/。后区 Blender 包新增钢板竖肋、包框和阶形柱头；L 形吧台两个临客面做酒红釉面、窄灯缝、黄铜脚杆和矿纹石台面。地板延续 2.9 mm 收面，缩窄接缝、取消薄边高光倒角并增加两道深色横带。钢板、陶釉和蛇纹石各有颜色、法线与粗糙度/金属度贴图。已验证索引顶点与切线，结果见 asset-check.txt。类型检查与 56 项资产测试通过。
- 独立复核发现第一版框线与高墙图文重叠。二次制作按引擎上抬 0.45 米后的眼形灯牌定位，海报和点阵字所在带让开竖肋，单独调整 BAR_BACK_BAR 两个灯材质。最终版在 Chrome 的 64698 端口完成三个机位复验，灯牌落框、图文避让、立桌接地及铺装分区可辨。剩余差距为酒架中下层部分浅色瓶标仍受粉白背光影响。首版和最终实机图分别位于 first-pass/ 与 after/。

### D189 多视角设计与后区还原
采用 ChatGPT Image 三次独立生成（吧台、卡座、回望入口），第二、三张参考第一张的材质识别。完整设计与英文生成词在 evidence/D189-three-views/design/。根据图例重做灯箱铜网与漫射底、卡座皮革竖槽和石壁柱、入口门套/编号/铜护板/地垫。前厅三组岛座改为朝主通路开口，四张东侧散台调整为两组并同步移动饮品。前厅顶光改为局部暖光。资产为 51 个网格，类型与 56 项原资产测试通过，几何抽检见 geometry.json。首构建在浏览器启动时因查询视图复用而找不到旧灯具；已改为遍历时保存名称与实体再查找。
- 最终构建已于 Chrome 的 64702 端口载入，三个专用机位分别截取 184/184 碰撞加载后的真实画面；compare.html 对照三图。独立视觉复核确认灯箱、吧台正面、墙面和门套的材质分区可见，未见新增遮挡或桌脚埋没。整体仍与概念有差距：前厅比例较宽，座椅黑围板与白踢脚过强，门扇偏暗，地面暖反射不足；本轮状态为已进行实机对照，整景美术未验收。

### D189 原布局赛博朋克材质纠偏
基于 evidence/D189-rear/before/ 的三个原机位直接生成材质改稿。实装恢复前一轮移动的三组卡座、四张立桌及随桌饮品的摆位，使用原吧台顶棚。饰面包替换为烟黑检修板、百叶、紧固件、青色指示灯和拉丝钢嵌条。13 个网格通过实际索引法线/切线检查，4 套材质共 12 张贴图，56 项资产测试通过。ForgeaX 最终构建与 Chrome 三机位加载成功，端口 64703。独立同机位复核确认门、踏板、桌脚、桥、楼梯与吧台对应原版，记录于 evidence/D189-layout-locked/compare.html。卡座下围板细节、门玻璃反射与地面局部高光仍弱于设计目标。

### AFTERIMAGE 前厅设计
用户否决的红蓝唱片方案已撤出场景资产；版本号仅用于工程追踪。ChatGPT Image 重新生成双曝光摄影灯片及吧台、卡座、入口三个空间角度。Blender 实装五段连续灯片、双侧影轮廓与 AFTERIMAGE 字标、错落的暖白灯和偏蓝绿搪瓷前板。前厅岛座转向，四张东侧站桌分成两组。校验通过 32 个网格，原 56 项资产测试通过。

### D189 西墙卡座与前厅动线
三组嵌墙卡座使用四片深 2.56 m 的端墙、一块连续顶板和一条龛口灯。座椅前缘位于 x=-11.475 m，龛口位于 x=-11.40 m。最北端墙止于 z=-9.67 m，西梯首级前缘位于 z=-14.46 m，两者纵向间距约 4.79 m。三组岛座、东西侧独立高桌、随桌酒杯和过道隔屏已撤去，对应碰撞名单和台灯锚点同步调整。座位和材料修改通过 TypeScript 校验，场景资产测试 56/56。
浏览器发布构建成功。引擎第一人称控制器从 (-13.3, -10.5) 的西梯前厅出发，上到二层，脚底标高 3.650 m，测试期间跳跃 0 次、阻塞 0 帧。引擎机位与行走结果见 evidence/D189-open-aisle/。

### D189 西墙连续墙面
Blender 已导出整高的西墙龛体、龛口灯槽和梯侧斜收墙。引擎龛口在 x=-11.98 m，座椅前缘在 x=-12.278 m。梯侧斜墙在 z=-13.14 m 接回原西墙，首级前缘位于 z=-14.46 m。ForgeaX 资产验证和正式浏览器构建通过，场景资产测试 56/56。浏览器同框实景及示例见 evidence/D189-wall-recess/。approach-walk.json 实测从末席外侧斜向转入梯口后走上二楼，脚底标高 3.650 m，零跳跃、零阻塞。旧轴线测试 west-walk.json 的起点在新增实墙内部，不能作为可走路线。

### D189 西墙板材与卡座底灯
西墙龛体、上部面板及通往西梯的斜墙改用石墨色涂层钢板。模型包含专用颜色、法线和粗糙度/金属度贴图，梯侧斜墙增加窄分板缝。只给 BOOTH_F11–F13 的底部灯带指定 0.56 发光强度，其他灯光设置沿用前版。ForgeaX 构建与 56 项场景测试通过。Chrome 同框机位在 64707，截图和亮度抽样位于 evidence/D189-west-satin/。相同画面内，底灯区域平均亮度 94.03→86.58，前景地面 162.18→162.14，楼梯 50.98→51.08（显示像素亮度，0–255）。

### D189 恢复 UGit 原版卡座
按 UGit 提交 3c5f1a20 恢复前厅三组靠墙、三组岛式卡座及主厅两侧卡座的位置、比例和朝向。卡座桌上酒杯、灯锚和网格碰撞同步恢复，撤去西墙新增龛体，将摄影灯片和上部饰面移回贴墙位置。TypeScript 校验及 56 项场景资产测试通过。浏览器加载后碰撞 176/176 就绪。三个实景截图位于 evidence/D189-original-booths/，本地预览端口为 64708。

### D189 AFTERIMAGE 原型物件、总装与 ForgeAX 实景

按 D189-design-detail 的 16 个设计视角完成三张物件设计板、前厅与舞台构件、三种卡座、两侧楼梯看台及四处 VIP 门套。完整可编辑总装位于引擎工程 art-source/afterimage-assembly/D189-Afterimage-Club.blend，75 个审阅机位、61 个灯位，图像已打包；重开文件并完成六个 Cycles 视角。浏览器保留原建筑外壳、天工引擎舞台标识及前厅 AFTERIMAGE 灯片。

ForgeAX 0.5.0 的最终浏览器发行包成功生成，155 个产物、232700769 字节，逐文件复核清单 SHA-256。已同步默认 dist；本机预览 64709。TypeScript 校验和 56 项测试通过。16 张浏览器实景在 evidence/D189-production/runtime/，同目录 runtime.json 记录 176/176 碰撞就绪、无页面/控制台错误，15 个灯光采样视角各有 32 个活动点光、面光与聚光合计。具体物件及灯型在 evidence/D189-production/制作说明.md，原型/实景对照在 实景对照.html。

视觉对照：舞池高差、舞台标识、两翼、卡座锚点、东侧出品吧台、包厢观演方向已在实景核对。当前版本的 VIP 窗在舞台暖光下仍有较强的红橙色反光，吧台上排酒瓶高光及透明卡座屏风边缘与原型仍有差距。艺术还原留待用户审阅。

### D189 按压缩包内 Blender 材质重做墙地与原生像素显示

已直接核查七层地狱 .blend 的大黑砖七层、技术墙板八层及独立小砖。前厅更新磨石、玄武岩、检修件、墙裙和吧侧暗铁红包边；主厅与二楼增加矿物大砖、拉丝钢板、窗下墙裙及地毯金属收边。四间 VIP 包厢内墙与窗边走道均已改造，恢复版卡座及天工引擎标识保留。主墙地纹理实际打包为 2048²，近景嵌件为 1024²。Blender 总装重开并完成六个机位渲染。

默认 dist 已更新并核验 155 个产物，总计 284406108 字节。本机预览 64712，八个墙地机位全部完成回拍，无页面或控制台错误，碰撞 176/176 就绪。TypeScript 验证、60 项项目测试及 2 项局部捕获适配回归测试通过。WebGPU 实测 DPR 2 时，1280×720、1920×1080 CSS 分别得到 2560×1440、3840×2160 主色、深度和 TAA 附件。大视口改用局部反射探针以满足 SSR 预算。核查记录和逐机位对照均在 evidence/D189-surfaces。视觉上，吧前暗铁红边带远看仍较连续，二层包厢走道近处反光偏亮。

### D189 墙面原位换材、舞池与卡座靠背

已按物件分槽追查旧纹理。局部新增饰板下的建筑外壳仍使用旧细格砖，这次在 26 个结构物件上直接重绑并调整米制 UV，覆盖 66 个在引擎内实际绘制的材质分段。Blender 的 67 条源槽规则含 1 组已剔除的共面柱壳。浏览器实际切换饰面 开→关→开 后三次状态正确。旧墙贴花按引擎去重规则处理，独立灯箱、海报、釉砖装饰及天工引擎标识保留。

前厅 6、主厅 10、二楼 8 组卡座已绑定新的 L / U 形软包网格。原靠背存在近 0.4 m 断口；实模改成有腰托和后倾的连续靠背、圆弧内转角、封闭顶角盖板和搭接包边。与原座面和占地逐项对齐，浏览器读回所有 24 个网格和各材质槽。地板分区核验修正舞池横向纹、舞台前三级踏步、防滑钢板位置、吧前边砖和梯沿暖灯。玩家胶囊已实际从池底走上舞台并返回，未使用跳跃。部分前厅磨石沿用上轮结果。远看舞池蓝线比设计图细、门槛偏冷，皮革高光在转角近景仍稍粗亮。

发行包 157 项、289451043 字节，逐文件校验后已同步默认 dist。本机预览 64713。19 组常规实景及 1 组近景对照在 evidence/D189-upholstery/实景核验.html。碰撞 176/176，无页面、控制台错误。类型检查、60 项游戏场景测试、2 项渲染适配回归及资产清单核验通过。ForgeAX 的全目录 project test 会将 SDK skills 内使用 Node 原生测试运行器的脚本当作 Vitest 套件，未通过；游戏资产测试和 Node 回归分别用各自的 runner 核验。

### D189 旧件穿模与整座软包

已查明旧卡座直排和侧臂的矩形坐垫在转角重叠约 52 mm，外壳平板也在转角相交。上一轮的单件靠背闭合检查未覆盖此处的拼装形体。已用连续圆角坐垫、成型外壳、齐平琥珀端盖重做三款卡座。前厅、舞台与楼梯的清理、家具支承测量和改前机位已归档于 evidence/D189-legacy-cleanup。

最终默认发行包 157 项，290238411 字节，预览端口 64715。前厅 6、主厅 10、二楼 8 组卡座在场景安装全部结束后逐个复读网格和材质，24 组与导出模型对应。72 件固定家具的相交检查从 9 组降为 0 组，6 个隐藏旧件的碰撞体已移除。碰撞 171/171，舞池到舞台往返及吧台接触面实测通过。已复拍 18 个普通机位与 8 个卡座角度，浏览器未报错，独立审查确认内角连续、端屏收口和接缝清楚。皮纹仍比打样稍粗，前厅与二楼的上沿金属较亮；酒架上层高光、VIP 观演窗反射仍明显。全部对照见 evidence/D189-legacy-cleanup/实景对照.html。

### D189 前厅卡座缺翼与旧灯具穿模

19:40 的用户截图暴露了上一轮整座检查的遗漏。前厅外壳在生成时走 U 形路径，靠背和坐垫只生成 L 形；背面的皮革在后排末端穿过琥珀侧条。已把前厅两翼按各自的外壳长度生成，调整背面厚度与坐深，并增加对实际组成网格的可见面回归。用前一版总装和新模型同点采样，前厅右侧座面 40 个位置由 8 个命中皮面变成 40 个；外侧采样首个可见面命中红皮由 11 个变成 0 个。主厅 L 型和二楼 U 型也分别检查了每条侧翼。前厅布局沿用原始机位尺寸。本轮证据在 evidence/D189-booth-returns。

64716 正式包逐件校验并更新默认 dist，157 项共 290408467 字节。引擎逐组复读 24 个卡座的最终网格与材质，171/171 碰撞就绪。八组同机位实景经独立复核，确认双翼连续、金属端盖收口和外侧转角，西墙灯臂和接线盒移出人像，四台舞台摇头灯通过吊杆与原桁架连接。四台活动外壳与桁架、两件旧壁装件与画面均为零三角面交叉。类型检查、60 项场景测试、2 项渲染适配回归与资产源验证通过。舞台镍板高光仍亮，二楼红光下皮革起伏的对比较低。多角度前后对照见 evidence/D189-booth-returns/同机位对照.html。

### D189 前厅人像墙与卡座软包

64717 已生成正式包并切换默认 dist，157 个文件共 290707475 字节逐件校验。Blender 总装核验 21 组卡座、42 杯与 58 盏灯；ForgeaX 实绑逐组核实网格、三角面数与材质。169/169 原生碰撞就绪。原岛席路线连续步行 9.94 米，零阻挡；角色从地面踏上 14.4 厘米低台，无需跳跃。27 个已撤关联节点复查无残留。浏览器复拍七个同机位；证据在 evidence/D189-soft-junction/实景对照.html。类型检查、60 项场景测试和 2 项渲染适配测试通过。

另补拍前厅软包内角与侧翼收口，避开桌灯。独立复核可沿接缝追踪坐面和靠背，端头包边完整，两张近景中未见破面或互穿。下背高光较概念图窄亮，侧翼分缝有短亮边；总览机位中一盏吊灯与画中人像嘴部重叠。以上差异记录为美术差距。

### D189 前厅席宽与西梯墙面统一

64718 实景验证三席单组平面尺寸均由 2.665×2.137 米改为 3.118×2.457 米。实际皮革剖面的后排净坐深为 50.5 厘米，两侧为 44.9 和 42.9 厘米，桌沿与座前缘水平净距约 6 厘米。西墙两层饰面贯通到梯段末端，四机位实景见 evidence/D189-foyer-scale-wall/实景对照.html。21 个座组渲染实绑与 169 个碰撞体均已复核；中廊连续步行 10.13 米，无受阻帧，低台踏入实测 0.14414 米。Blender 总装与六视角复核、类型检查、60 项场景测试及资产验证通过。默认 dist 已切换，157 个发布文件逐项校验。

64719 复核发现并修正了加厚后墙对西梯墙侧扶手的遮挡，按原走向重建银色扶手和五组墙座，最小净空 80 毫米。五个实景机位覆盖原四视图及西梯全段，最终包逐件校验 157 项、290544432 字节并切换默认 dist。复测中廊 10.08 米、踏入低台脚底 0.14363 米，均无跳跃、无受阻帧。扶手包含在 Blender 总装及最终发布包中。

### D189 沿墙长吧台与酒架

64721 按四联右下角重做顾客侧斜切金属端头、八块钴蓝饰板及四个真实穿孔折罩。酒龛背板前移遮住背后红砖，调整两盏局部暖色矩形面光与三个操作面灯，清除罩后旧海报。处理全部面被移除的遗留网格和相应碰撞后，正式包 168/168 碰撞就绪，21 组卡座实绑正常，两侧通行复测均无阻挡。239 只酒瓶在 Blender 中逐只命中搁板。点单位顶排固定取样区域的近白像素占比由 37.07% 降至 0%。独立复核四个实景机位，未见明显穿模；较概念图，端头侧面偏暗、蓝玻璃厚度和透光感仍弱，罩下近景仍能看到一小段粉色灯弧。默认 dist 已切换，157 个文件共 295565405 字节校验通过。实景与对照在 evidence/D189-bar-fitout/实景对照.html。

### D189 吧台背墙至东梯平台

64722 将东墙原本只覆盖酒架上方的旧局部覆板换为与西墙一致的 84 块金属面板，釉砖与上墙铺装都延伸至东梯平台。替换东梯墙侧银色握杆并固定至新完成面。退役罩后残留旧唇形霓虹，保留 AFTERIMAGE 主标；酒架固定机位中旧粉弧区域的粉色像素 73→0。正式包四个机位实拍无页面异常，167/167 碰撞就绪，类型检查、60 项场景测试和资产验证通过。默认 dist 已切换并保留上版备份，发布清单 157 项共 295277505 字节逐项校验。四视图见 evidence/D189-bar-wall/实景对照.html。

### D189 吧台玻璃水光

64723 正式包已切换为默认 dist，158 项、296857437 字节逐项校验。三机位实拍、36 帧约 5.8 秒动态实录及运行时相位检验保存在 evidence/D189-bar-water。固定机位 0、1、2、0 秒验证水纹向下移动并恢复实时播放。167/167 碰撞就绪，无浏览器控制台错误，类型检查、60 项引擎工程测试通过。八块玻璃均使用颜色、法线、金属粗糙度和自发光纹理，16 条窄透镜用于边缘背光。

### D189 吧台夹层与 ImageGen 双视图

64724 已发布三层正式包，158 项、297214904 字节；4 个真实机位无控制台错误，167/167 碰撞就绪。清玻璃厚 8 毫米，至水幕前缘至少 18.07 毫米，蓝装饰背板与水幕后缘有 9 毫米净距。实景、约 5.8 秒动图、真实网格剖面、ImageGen 双视图归档在 evidence/D189-bar-water-cavity。当前实时水光仍呈较宽的蓝色光斑；概念图则是由上沿垂落、时聚时分的亮水束，并绕过吧台短边。

### 2026-11-20 · D189 吧台三面拟态流水

ForgeaX 0.5.0 本机预览 64727 已更新默认 dist，158 个交付文件逐项校验，共 307129811 字节。对比基准为 64724 的相同机位。最终包七机位无浏览器错误，167/167 碰撞就绪，类型检查、60 项场景测试和两项捕捉适配测试通过。Blender 总装、六个机位与资料见 evidence/D189-bar-cascade。新水幕从长边绕过斜角接到短边；夹层内 224 条主束、支流与细丝由重力导向的顶点及法线动画驱动，配独立钴蓝背板、8 毫米外玻璃和底部回水面。最终静态水面距外玻璃、背板分别至少 7.70、6.23 毫米，均无三角面相交。厚银色台沿、折角铜脚、七片穿孔罩与四组酒架同步完成，四盏局部斜射聚光控制金属反光。全景已能辨认水束，近看仍有局部强反光，宽水股比概念参考更规整。参考与引擎实景.jpg、夹层流水.gif 及 after/机位.json 为最终图像证据。

### 2026-11-20 · D189 梯口和吧台参考还原

64729 正式浏览器包已切换为默认 dist，158 个交付文件逐项核验。实际 Chrome 通过 ao=off 的兼容入口进入吧台，167/167 碰撞体就绪，此入口单独控制 GTAO。类型检查、60 项场景测试和两项捕捉适配测试通过。11 个实景机位和短边动态图见 evidence/D189-left-bar-corner。新机位从过道反看首级与砖带；三道铜罩、四组酒龛、水膜和铜脚已同步至 Blender 总装。独立审查确认三面水幕和梯脚铺装衔接，指出水膜局部相邻水缕弧线相似、底槽亮度偏匀，罩体孔光在远景偏弱。保留参考、修改前及正式版本同机位对照。

### 2026-11-20 · D189 吧台薄层流水，正式包已验证，参考图还原待美术确认

64729 的固定 S 形水光未通过用户目测。新水膜已改为从顶部供水、沿钴蓝背板输运和从底部排水的厚度网格；Blender 封底取自背板接触面，并加入导水唇和集水槽。总装重建完成。重新导入修正了新槽体和原灯槽托架的标识冲突，原有子资产标识和材质覆盖均保留。64731 正式构建已设为默认 dist，可回滚到旧版。158 项发行文件校验通过，167 个碰撞体就绪，类型检查、61 项场景测试与两项渲染适配测试通过。

正式浏览器机位实按 K 依次关泵、排空、开泵。关泵后上部先清，下部仍有水光；恢复时水从上部重新出现。同机位站姿和近景测试中，摄像机未随开关移动。以 evidence/D189-water-film-flow 的实际视频和核验记录为准。水膜用厚度网格作守恒输运，局部折射聚光与水面细褶属实时近似。独立审查记录近景高光偏软，部分水褶间距相似，底槽落点仍弱于参考。

### 2026-11-20 · D189 吧台回水槽微泡，64733 正式实景已验证

底槽收集网格读取水膜末行实际离开的体积，微泡按各段累计入水量生成；局部聚光按截面流量和浅水表面曲率变化。64732 初验中，0.2885 m 高的槽口及常亮白边使局部落点难以辨认。复验版将下灯收进遮光折边，斜向承光面从 0.294 m 下降到 0.2747 m，前端遮光折边高度 0.2778 m。已重导至后厅 GLB 及可编辑 Blender 总装。在蓝色背板区域按膜厚调节实时折射的采样距离，近板缝收敛。类型检查、62 项资产测试、2 项捕捉适配测试及资产验证通过；最终视觉证据归入 evidence/D189-bar-impact。

64733 在吧台折角及槽口微距实按 K 复核，167/167 碰撞就绪、无浏览器报错。预热、排尽、复水初期、恢复四阶段的存活微泡数分别为 63、0、0、77；排尽后槽底的动光消退。四次操作没有移动相机。独立目视确认折角可辨局部落点，微泡需近看，强落点个别暗斑仍偏软。厚水区折射位移为易读性适度放大，没有更改夹层模型的实际尺寸。

### 2026-11-20 · D189 吧台金属、龛内照明与瓶标修复

核对原版 Blender 的吧台节点后，为银色台面、铜底脚、青铜穿孔罩和钴蓝夹层分别制作底色、微表面法线和粗糙度／金属度贴图，修正引擎复用同材质时吞掉相邻部件独立表面参数的问题。正式 GLB 的五种关键表面逐张解码，确认贴图存在且通道有实际变化。独立 Blender 总装与引擎酒架保持一致，239 瓶调为 46 瓶，三层四龛，每格 3–5 瓶，八款瓶标分别使用独立向外纸面。

首次正式预览 64734 的近看复验仍发现纸标两侧有六道贯穿缝。依次关闭瓶体与酒液后缝隙仍存在，源网格有 192 个索引，实际绘制仅 156 个。问题来自旧场景建筑网格去重误删相近曲面；已在酒瓶的纸标、瓶盖与瓶塞上保留原始几何。同步收敛龛背高光，并把折罩的暖光面移到穿孔口附近，以改善客人斜视时的透光。

最终浏览器包 64735 已设为默认预览。158 项构建产物逐件校验大小与 SHA-256，63 项资产测试和 2 项捕捉适配测试通过。七组固定机位与 64733 旧版姿态相同，167/167 碰撞就绪，采集期间浏览器错误 0。正式包逐件读取 46 瓶的 138 件瓶标、瓶盖与瓶塞，索引与源模型一致，瓶标均保留 192 个索引；正面、斜视和单瓶实拍未见此前的贯穿竖缝。最终证据存于 `evidence/D189-bar-finishes-stock/`，其中 `64734初验/` 保留第一次检查结果。

### 2026-11-20 · D189 穿孔罩旧灯与吧台端面

据两张用户实景生成双视图修复参考，复现并定位 FIX_UPLIGHT_E 旧灯总成，清掉旧工作台六根细腿、底搁板及突出横杆。完成实体长短端封板、薄台边、回转铜脚和员工侧下柜，重导 Blender 总装与引擎资产。64736 五个原机位实拍复核确认罩前黑筒和裸露底板消失，吧台端面、员工柜及铜脚闭合。实景端板较 Image 参考偏亮，转角偏方。浏览器清单哈希与磁盘一致，167/167 碰撞就绪、零浏览器错误，63 项资产测试与 2 项捕捉适配测试通过。正式包已设为默认；实景证据见 `evidence/D189-bar-endcap/灯罩与台端同机位对照.jpg`。

### 2026-11-20 · D189 端头暖炭灰圆角

覆盖 64736 原吧台端头和两处客侧机位。端板实体半径从 64 扩至 360 毫米，银台边与铜脚沿同心弧回到长边，更新了 Blender、引擎资产与材质。64737 初检发现清理建筑重复面时误删成排的小三角；修正后 64738 正式包实测保留弧形台沿 80/80 个三角，三机位同姿态复核，铜脚连续。原端面同曝光同一区域灰度由 43.57 降至 24.75。浏览器已打开原 bar-endcap 机位；正式产物校验并设为默认，167/167 碰撞就绪、零浏览器报错。前后实拍与运行索引见 `evidence/D189-bar-rounded-final/`。

### 2026-11-20 · D189 常亮灯与西侧人像墙

64738 基线按相机位置每 140 毫秒给本地点光和面光重排名额，还按玩家所在区域更换阴影灯。改为固定分区、合并同区覆盖、四个固定阴影位，21 张卡座桌面按局部 UV 烘焙暖光。位于西墙的五套旧黑罩、白球和安装底座已从原合批中按位置及材质精确移除，画框上方用隐藏光槽洗墙。
64739 初验在 1.6 至 11.6 米七个距离验证常亮，32 个活动灯位名单稳定；但桌面灯旁和桌缘仅差约 4 灰阶，二楼廊道照明主要落在檐口背面。正式终调前，按原机位对照桌灯七档，并将二楼面光移至檐口前侧、重新校准强度。

64740 恢复了桌灯周围有方向的暖光，七距测试持续通过；但二楼玻璃后红通道接近饱和的像素过多，收光后重发 64741。最终同像素比较，二楼侧墙灰度由 64738 的 24.87 升至 44.52，卡座红通道超过 245 的比例从 64740 的 39.27% 降至 1.30%。前厅灯旁与远侧桌缘同区域灰度分别为 168.05 和 91.27。1.6–11.6 米七处机位活动名单保持 32 盏，固定阴影位四个，30 盏强度稳定、两盏舞台灯按演出变化；167/167 碰撞就绪，零浏览器错误。哈希已验，已切为默认并用 Chrome 打开截图机位。最终证据见 `evidence/D189-house-lights/`。

### 2026-11-20 · D189 上层平台、桥底、墙面与吧台清理

对照用户五图、既有 Image 吧台收口设计和前版楼梯/舞台参考，从活动基础 GLB 实际删除 67 个旧节点、19 个网格、14 种材质和 10 张独占贴图。裁回两端穿过墙体的软包饰件，完成平台踢脚及门槛、桥柱和桥门框承托；吧员侧旧钢芯退到新台沿下方，删除重复盖面并切齐操作台的重叠接头。删除两台喷雾设备的生成、喷射、液滴原型及碰撞。总装同步，天工标识、21 组卡座、6 组圆桌与常亮灯保留。
正式 64742 对照六个原机位、两处喷口近景和 46 个相同的沿台连续视角；原可复现的黑齿和横向破碎带消失，金属本身的深色纹理仍可见。上下层墙面、平台、桥底已独立复验；142/142 碰撞就绪，西梯上桥、横过桥面、桥下入舞池均走通。159 个构建产物字节及 SHA 核验后设为默认，已从浏览器打开桥下机位。对照图、视频、源资产与运行验证见 `evidence/D189-fixture-cleanup/`。

## D189 · 一楼卡座、入口、吧台与实物配光（2026-11-20，64747）

以上一发布版 64742 为基线。先使用 ChatGPT Image 结合用户原型修订方案，再重做前厅三组及舞台侧十组卡座、门框回边和标识托板、穿孔折板和蓝色背板散射图。按原版七层 Blender 打包数据核对实际灯具与扩散面的位置。四处宽射灯改成贴合实体灯槽的矩形光，酒架层板与舞池灯头同步对位。Blender 总装重开及六机位渲染成功。场景的 64 项测试、类型检查、资源核验通过；直接扫描整个目录会把 SDK 示例误收为测试，其中 35 套无法运行，未计入场景测试通过数。

64746 的实机独审发现水盒太暗、反射盒遮孔、卡座背屏不透，随后调小反射盒、增强背板局部散射并改为独立透光屏。64747 最终八机位已独立复验，142/142 碰撞就绪，32 灯，浏览器无报错。159 项正式资源逐一核验，设为本地默认 dist。平视折板仍比原型薄，背屏的琥珀渐变及踢脚地面光晕较弱，待用户美术确认。原型、同机位对照、正式包清单摘要及运行记录见 evidence/D189-prototype-refit；原版灯具核验见 evidence/D189-mounted-lighting/reference.json。

### D189 返回入口报错、吧台折面与正门上墙（2026-11-20）

64747 收到 R 键返回入口后渲染中断反馈。根据错误中的实体 875 定位 Folded pewter guest counter：可见台面使用第二个材质槽，已废弃的首槽没有对应三角形，引擎法线预处理仍读取该槽。导入时对完全未用的历史空槽补同一网格的有效材质，保留可见面绑定和原槽序；错误重试保留原先的环境光遮蔽配置。补充两项回归测试。

吧台中央向客侧推出 320 mm，台面、十二格水盒和铜踢脚共用折线；台面外挑约 89 mm，铜踢脚比玻璃内收约 5 mm。三片错层穿孔折板替换旧薄檐。入口门楣以上整幅墙板与左右墙使用同一石墨面板材质和物理纹理尺度，中央留实体分缝与缝底。Blender 重开总装并完成六视角渲染，入口 3.51–8.90 m 多点射线区分了板面和缝底。材质取样见 evidence/D189-entry-bar-correction/实际门墙材质.txt。

64748 完整浏览器包通过 66 项场景测试、类型检查、资源校验。Chrome 普通入口实按 R、3、R、W、R，全程无渲染报错；另从 2、5、8 三个展示机位分别回到 FP_AISLE，验证实际行走位移。142/142 碰撞就绪，32 盏原生灯。正式资源逐项核验后设为本地默认包。六组同机位独立复核未发现明显穿模；正视的上两层折板局部重叠，门框对墙的暖光较原型弱。完整对照和复测结果见 evidence/D189-entry-bar-correction。

### D189 正门原型与吧台水景迭代（2026-11-20）

按桌面正门原型校准外门套至 5.32 × 3.80 m，增加折回金属面、内凹门楣、竖向槽灯及有固定座的门扇拉手。吧台造型以桌面 15.36.07 的折面台沿、分格酒架和错层穿孔铜檐为基准，增加檐后暗衬。早期独立概念图出现大圆角和水帘，中间方案为独立雨珠与较深常驻积水。统一参考见 evidence/D189-door-water/雨珠全景.png 及 雨珠近景.png。

雨珠中间版本使用分开的水滴和底槽蓄水。按约三成玻璃视窗确定约 20 cm 水深，入水点单独产生扰动和微泡；关闭滴水后在途雨珠继续落完，底槽水位不变。修前 64748 实拍显示阀门已有反应，蓝色背板前的下落形态难以辨识；修前实拍保存在 evidence/D189-door-water/before。

最终用户选择整条充水的连续玻璃气泡墙，常开自动演示。玻璃与背板沿实际折角连续；撤除十二格的竖框、隔板及逐格灯，保留八组错位曝气。暗蓝背板压低静态反光颗粒，小气泡随水流摆散，观察通道内保留暗区。最终参考见 evidence/D189-door-water/一体玻璃微气泡参考.png。模型导出采用空气绝对折射率1.0003，实时气泡外观按水与空气界面计算。

64752 运行时能读到气泡，但首轮实拍的水腔近黑，不能作为完成依据。对外玻璃、水体和气泡分别做 GPU 对照之后，调整背板蓝色亮度、小气泡的像素覆盖和边缘反射，使用露出曝气口的机位。64753 的完整包通过 68 项场景测试、类型检查、资源核验和浏览器六机位实拍；同一水腔自动运行取样两次，分别有 349 和 374 个气泡。142/142 碰撞、32 灯，三个机位按 R 后能返回行走，页面及控制台未报错。远景微泡仍比 Image 原型稀淡。证据见 evidence/D189-door-water/final、自动上升气泡.webp 及正式包校验.json。

### D189 一体水墙蓝色与曝气密度（64755）

按用户提供的蓝色水盒样本提高水体可见度。保留一体水腔、八组曝气和自动演示，增加各组的出泡频率和横向扩散，扩大侧光及底光对泡边的照明。64754 青蓝试色在相同近景的水体中部偏绿，按样本重新烘焙背板并调亮底缘，蓝色试色 64755 已设为本地默认。相同近景画幅取样：64753 水体中央 RGB 中位 8/23/54，64755 为 24/86/141；最新参考样本主体约26/40/93，本版更亮、更偏青蓝。两个时刻计数从旧版349/374到1465/1449。68项场景测试通过，六机位实拍无页面报错，142/142碰撞、32灯。证据见 evidence/D189-brighter-water。

### D189 舞台金属翼、钴蓝灯带和两侧通道

修订参考与六个固定实机机位保存在 `evidence/D189-stage-aisle/`。旧版 64755 的东西两侧通道各有三张散桌、九把椅子，总共八处旧柱套露出细杆和发光底座。这些实例和对应碰撞已从生产场景移除，沿墙两侧各五组卡座、外排结构柱和舞台两侧音响保留。

舞台左右各用三片带折脊的金属板。六片正面投影面积合计约 45 平方米，后方支撑退到暗色背衬后；橙色天工引擎标识两侧各装一条 3.70 米钴蓝灯芯，带槽壳、内侧蓝色反射面和端部固件。修订参考、Blender 总装与源资产均已同步。

候选 64756 的两侧通行与空间清理通过实机复核，金属片上半部偏白。最终材质调整保留相同网格，将翼片的折面改用烟钛银及暖香槟两种金属，并降低灯芯表面对外部白光的反射。第一轮浏览器截图和通行记录保存在 `64756材质初稿/`。

64757 已设为本地默认并打开舞台正面。六个机位实拍通过，东西侧廊沿原内排底座位置分别行走超过 10 米，碰撞 117/117、常用灯位 32、三个展示机位按 R 返回后均可继续行走。场景 68 项测试通过，正式包 202 个文件逐项校验。独立图审确认六片折翼深浅可辨、标识两旁钴蓝灯完整可见。与原型的剩余差异是台阶蓝粉色反光较强、金属板近景细纹较弱。

### D189 场景雾范围与主舞台光束

按用户修订，撤回逐盏射灯的体积雾方案。64759 仅扩展两片既有主厅体积雾至左右约 11.8 m、高 6.25 m、纵深至桥前并渐隐，增大散射。五个实拍机位、雾开关及 117/117 碰撞通过，32 盏原生灯。独立对照确认主厅的雾更明显，舞台标识、折翼和台阶清楚。用户从正面仍看不清射灯光束，64759 画面保存在 `evidence/D189-room-fog/`。

### D189 主舞台两盏摇头灯的可见光束（2026-11-22）

按用户范围，不新增逐灯体积雾，保留 `pdr-dance-floor-mist.ts` 中两片既有主厅体积雾的范围与强度。`pdr-stage-light-shafts.ts` / `pdr-stage-light-shaft.wgsl` 生成两条前向 additive 锥形散射体，由 `installMovingHeads()` 的 `onAim` 用 L24_STAGE_HEAD_3、L25_STAGE_HEAD_4 的真实光学源点、方向、旋转与开关逐帧驱动；`lit && stageMist.isAttached()` 让光束随场景雾开关与单灯 mute 显隐。未新增原生灯，未改引擎核心。

DDC 按 pack 源 revision 缓存：仅改 WGSL 时重建包与旧包逐字节相同，画面不变。同步更换 surface module 名 `cyberpunk_pdr::stage_light_shaft_d189` 与锥体分段数后才触发重新 cook；右束由与暖背景混同的橙色改为粉紫，并以亮核＋柔边代替平板状渐隐。

最终包 `dist-d189-stage-shafts-v3`（203 项、373766224 字节），预览 64763。真实 Chrome 157 的八个 case 全部无 console/pageerror/requestfailed、无 fatal，FPS 39.9–51.0；正面两时刻、舞池距离、东西斜角、雾开关两条路径、单灯开关与灯头实时方向读数均通过，两时刻方向变化量 L24 0.4043、L25 0.5422。默认 `dist` 与 `dist-d189-room-fog` 未改。基线、两轮中间构建与最终证据见 `evidence/D189-stage-shafts/`。

### D189 二期外围环廊 · 原型待确认

已交付四面环廊、首层原梯口通道和左右外廊双梯的动线示意、Image 剖视图和三机位原型，见 `evidence/D189-phase2-ring/`。剖视图用于看总体空间，首层两处原梯口和楼梯下端的关系以动线图为准。二楼接驳、净宽和扩建边界待实测，尚未进入引擎制作。

### D189 主舞台一楼舞池两侧沿墙卡座（2026-11-23）

按 `evidence/D189-stage-side-booth-concept/` 两张本轮唯一参考图重做主舞台前方一楼、舞池两侧沿墙的十组卡座。新建 `art-source/stage-side-booth/` 可编辑 Blender 源与 `assets/D189-Stage-Side-Booth.glb`：把 U 形酒红软包、矮薄烟琥珀竖纹玻璃低隔屏、细暗铜框、两端固定件、基座和 6 mm 槽口底灯做成同一件可复用模块；圆桌与台灯拆成独立 mesh（`D189 Stage Side Booth Table`）。保持原座高 `.504 m`、背顶 `1.063 m`、桌面 `.690 m` 和占地 `2.13 × 2.55 m`，玻璃顶 `1.178 m`、端柱 `1.192 m`，不改动东西侧席位坐标、通道净宽和柱位。

运行时由 `pdr-other-screens.ts` 把十个 `BOOTH_DE*/DW*` 根绑定到新模块（GUID `01a20441-ef87-7ab0-a9b6-7cc3f86ef8c0`），并在同一根变换上生成十个独立 `SSB_TABLE_*`（GUID `01a20441-ef88-765d-95f6-75749ae16277`）；Foyer/VIP 仍用原 donor，主舞台射线光束与主厅雾效的安装调用未改。`pdr-practical-lights.ts` 的台灯槽位改从独立桌灯解析，`pdr-display-hierarchy.ts` 把两个 refit mesh 排除在历史 R8 三角面清理之外，十个独立桌灯加入静态碰撞名单。可编辑总装 `D189-Afterimage-Club.blend` 与 `verify.py` 同步，六张复核视图重渲染通过。

最终候选 `dist-d189-stage-side-booth-v1`（207 项、376956385 字节），预览 `64765`。真实 Chrome 157 的 12 个 case 全部无 console/pageerror/requestfailed、无 fatal，FPS 22.0–30.0；HUD 碰撞 `127/127 已就绪`（原 117 加 10 张独立桌灯），诊断读到 21 个席位、10 张独立桌灯、42 处杯具。西侧与东侧沿舞池边分别用原生 Rapier3D 逐帧行走 `6.996 m` / `6.999 m`，`grounded` 为真且 `blockedTicks` 均为 0。实拍确认正反面、隔屏与靠背接缝无漏缝，底灯从近到远连续转弯且常亮，铜边与玻璃亮度受控，主舞台两条射灯光束与主厅雾效保留。为让独立静态包自身可核验，pack 另提供同 realm 全局与 App-owned MessagePort 命令桥，避免依赖 DevKit live host（详见排错记录）。证据见 `evidence/D189-stage-side-booth/final/`，含 `verify.json`、`browser/capture-report.json` 和 12 张实拍。默认 `dist` 与 `dist-d189-stage-shafts-v3` 未改，未提交、未推送。

用户指出首轮轴测和实际大厅不一致。以现有 `D189-Afterimage-Club.blend` 的正交渲染及世界坐标包围盒重新对齐。现有横桥位于舞池朝入口的一侧，二楼平台标高为 +3.65 m，原梯位置、吧台和舞池轮廓取实际模型。二期环廊和双梯叠在两张实际俯视底图上，成果见 `evidence/D189-phase2-ring/实景对齐-*`。彩色俯视及机位图为美术原型，新增结构以实景底图上的动线定位为准，尺寸仍待三维核对。

### D189 主舞台一楼卡座 v2 返工：补齐右翼、放大沙发（2026-11-23）

用户复核否决了上节的 v1（`dist-d189-stage-side-booth-v1` / 64765），反馈「右边明显短一截，整个沙发太小了」。v1 的证据与 PASS 记录保留在 `evidence/D189-stage-side-booth/final/` 和 `v1-复核/`，仅作为返工前过程材料，不再是交付候选。

复核两张本轮唯一参考图后定位：旧 Hall donor 把远端回臂截短，v1 实际是 L 形。低 Y 臂到 `x=2.13`，高 Y 臂只到 `x≈1.09`（外壳 `1.09`、内轨 `1.14`、软包 `1.14-.085`），左翼约 1.47 m、右翼约 0.48 m，底灯线也只走 L 形。修复为：

- `art-source/stage-side-booth/stage_bench.py`：外壳与内轨两条 `plan()` 的 `far` 都改为 `end`（2.08 / 2.13）；
- 新增本轮自有源 `art-source/stage-side-booth/stage_upholstery.py`（复制自旧 donor，不动 `afterimage-booths/upholstery.py`），`far_end_x=end_x`；
- `art-source/stage-side-booth/build.py`：只对整个模块顶点做平面缩放 `PLAN_X=1.20 / PLAN_Y=1.08`，Z 不缩放。座高 `.504 m`、背顶 `1.063 m`、玻璃顶 `1.178 m`、端柱 `1.192 m` 全部不变（SCALE_STANDARD.md）。沿墙只放大 8%，因席位中心间距 3.0–3.9 m、原相邻最小间隙 0.37 m；进深放大 20%，舞池侧通道仍有余量；
- `art-source/stage-side-booth/render_views.py`：相机与灯光按同一平面比例映射，隔离检视图取景随模型同步。

自检确认内轨、外壳、软包三条路径的双翼端点 X 差均为 `0.0000 m`；低隔屏路径由 5.4279 m 增至 6.4179 m，即第二支臂的玻璃、铜框、端柱和底灯都跟着补齐。模块由 73943 顶点增至 83857 顶点，占地 `2.556 × 2.754 m`（真实包围盒 `2.556 × 2.837 m`）。

独立圆桌与台灯**不随平面放大**：保留真实 1.0 m 直径和原局部中心 `(1.34, 1.30)`、灯罩 `(1.53, 1.54)`。场景里 `DRINK_BOOTH_D*_COUPE/TUMBLER` 是 baked root（`(1.36,1.18)` / `(1.14,1.45)`），若把桌子一起挪到 `(1.608,1.404)`，TUMBLER 距桌沿只剩 25 mm 且总装点光源会与灯罩脱节。保持桌灯原位后，桌心距放大后 U 的平面中心仅约 80 mm，杯具接触面、`.136 m` 抬高与台灯材质槽解析全部无需改动。

`assets/D189-Stage-Side-Booth.glb` 重新生成并 `asset import`：两个 mesh 节点名、`[3.2,0,0]` 节点平移、`extensionsUsed`（仅 `KHR_materials_emissive_strength`）、14 张唯一贴图、11 个材质槽名和全部 29 个 GUID 逐一不变。运行时 TS、`forge.json`、碰撞名单、主舞台射灯与主厅雾效的安装调用因此都无需改动。`art-source/afterimage-assembly/build.py` + `verify.py` 重跑通过（21 席位、62 原生灯、`externalImages: []`），verify 新增回归断言：左右两半平面最大局部 X 相等（在 v1 donor 上会失败）、放大后包围盒尺寸、相邻席位间隙为正、十组杯具仍在桌面内；六张总装复核视图重新渲染。

最终候选 `dist-d189-stage-side-booth-v2`（207 项、377122319 字节、208 个文件），预览 `http://localhost:64766/`。真实 Chrome 157 的 12 个 case 全部零 console/pageerror/requestfailed、无 fatal，FPS 20.0–28.9；HUD `127/127 已就绪`，`readCollision()` 为 `ready:true / expected:127 / pending:0 / admitted:127`，`readOtherScreens()` 返回 21 席位、10 张独立桌灯、42 处杯具。西侧与东侧沿舞池边用原生 Rapier3D 逐帧行走 `6.996 m` / `6.999 m`，`grounded` 为真、`blockedTicks` 均为 0，说明放大后的卡座没有挤占通道净宽或现有柱位。实拍确认东西两侧两翼等长、U 形底灯从近到远连续常亮、隔屏与靠背接缝无漏缝、主舞台两条射灯光束与主厅雾效保留。证据见 `evidence/D189-stage-side-booth/final-v2/`，含 `verify.json`（PASS）、`browser/capture-report.json`、12 张实拍、7 张单组检视图、可编辑源码与构建日志；排错记录补充了第 11–13 节。默认 `dist`、`dist-d189-stage-shafts-v3`、`dist-d189-stage-side-booth-v1` 均未改，未提交、未推送。

### D189 卡座 v3：补齐门口 3 组，一楼 13 组统一（2026-11-23）

用户复核 v2 时指出「没改完整，门口的 3 个还没改」。核对后确认前厅入口的
`BOOTH_F11/F12/F13`（`foyerWallCentres = [-2.06,-5.4,-8.74]`，`x=-13.7`）仍绑
`Afterimage Foyer Booth` donor：包围盒 `2.457 × 3.118 × 1.483 m`、带 1.487 m 高
隐私隔屏与金色端板、坐在 `.144 m` 的 `Portrait lounge plinth` 上。参考图左图从
门口到舞台是同一列马蹄形卡座，因此这 3 组必须与舞池两侧使用同一件模块。

**模块 GLB 本身未改**（仍是 v2 的 `D189-Stage-Side-Booth.glb`），本轮只改运行时
绑定与可编辑总装，29 个 GUID 与全部材质槽保持稳定：

- `assets/pdr-other-screens.ts`：`installOtherScreens` 由 4 个 donor GUID 缩到 3 个，
  退役 `boothFoyer` GUID（GLB 与 Foyer mesh 留在磁盘，不删除）。`BOOTH_F1*` 与
  `BOOTH_D*` 都绑同一个新模块，`BOOTH_U*` 仍用 VIP donor；独立桌灯由 10 张增至
  13 张（`SSB_TABLE_F11/F12/F13`），完整性断言改为 `tables.length!==13`。
- `assets/pdr-practical-lights.ts`：原逻辑只让 `BOOTH_D*` 从独立桌灯解析台灯材质槽，
  前厅换模块后 booth 根已无 `M07 Satin aggregate table` / `Warm lamp lens`，会启动
  失败；改为「`BOOTH_U*` 查 booth 根，其余 13 组查独立桌灯」。
- `assets/pdr-newlayout.pack.ts`：`Plugin.Object` 类型、调用与 config 去掉 `boothFoyer`。
- `assets/pdr-newlayout-collision-names.ts`：新增 3 个 `SSB_TABLE_F*` 碰撞源，
  期望碰撞数 `127 → 130`。`pdr-display-hierarchy.ts` 的 refit 保护按
  `SSB_TABLE_` 前缀识别，自动覆盖新桌灯；`installFoyerRefit` 的退役规则只涉及
  楼梯/海报/吧台，不会误删新模块三角面。
- `art-source/afterimage-assembly/build.py`：`style in ('Foyer','Hall')` 共用新模块
  与独立桌灯；`lamp_x` 去掉旧 `.22 m` `tableShift`，避免复核点光源浮在灯罩外。
- `art-source/afterimage-assembly/verify.py`：新增 13 组共享同一模块/桌灯 datablock、
  前厅三组仍在平台内且相邻间隙为正、矮隔屏高度 `1.192 m`、26 处杯具仍在
  `.495 m` 桌面内的断言；六张总装复核视图重渲染，`前厅卡座.jpg` 显示金色高隔屏
  已消失、U 形底灯与桌灯保留。

几何复核：新模块 `2.556 × 2.837 m` 落在平台 `x[-13.84,-10.53] / y[0.3,10.63]` 内；
前厅相邻中心距 3.34 m，间隙由 0.222 m 增至约 0.50 m；杯具 baked root 局部
`(1.58,1.18)` / `(1.36,1.45)` 含旧 `tableShift=.22`，相对新桌心 `(1.34,1.30)`
距离 `0.268 m` / `0.151 m`，都在桌面内。二楼 8 组 `BOOTH_U*` VIP 卡座不在本轮
两张一楼参考图范围内，保持原 donor 不变。

最终候选 `dist-d189-stage-side-booth-v3`（207 项、377122003 字节、208 个文件），
预览 `http://localhost:64767/`。真实 Chrome 157 的 16 个 case（含 4 个新增门口机位
`foyer-seat-front` / `foyer-booth-row` / `seating-foyer` / `foyer-cushion-joint`）
全部零 console/pageerror/requestfailed、无 fatal，FPS 18.9–28.0；HUD
`130/130 已就绪`，`readCollision()` 为 `ready:true / expected:130 / pending:0 /
admitted:130`，`readOtherScreens()` 返回 21 席位、**13 张独立桌灯**、42 处杯具。
西侧与东侧沿舞池边原生 Rapier3D 逐帧行走 `6.986 m` / `6.999 m`，`grounded` 为真、
`blockedTicks` 均为 0；主舞台两条射灯光束与主厅雾效实拍保留。证据见
`evidence/D189-stage-side-booth/final-v3/`（`verify.json` PASS、`browser/` 16 张实拍、
单组检视图、总装与门口复核、可编辑源码与改动 TS、`verify-tools/`），排错记录
补充第 14 节。v1/v2 证据分别保留在 `final/`、`v1-复核/`、`final-v2/`。
默认 `dist`、`dist-d189-stage-shafts-v3`、`dist-d189-stage-side-booth-v1/v2`
均未改，未提交、未推送。

### D189 合并版 UGit 发布与二期派工（2026-11-23）

通过已登录的 UGit 推送 WorkBuddy 合并提交 `810ad7fe356fcd76ad18525bb0c5372c81d16927`，推送回执后本地 `main` 与 `origin/main` 指向一致。提交仅包含 PDR 引擎目录，包括舞台双射灯、一楼 13 组卡座及 `dist-d189-stage-side-booth-v3`。发布前核验正式包 207 项清单文件和 116 个本地变更所涉 LFS 对象。二期任务已在 WorkBuddy Hy4 启动，以这笔提交和实景对齐的两层动线图为基线，在隔离工作区制作及实测四面环廊、原梯口通道、左右外廊双梯和二楼接驳。

### D189 二期环廊取回与验收修复（2026-11-23）

取回 WorkBuddy 的二期工程、Blender 源和浏览器实测材料，在独立的 `d189-phase2-acceptance/afterlife-engine` 副本构建 `dist-acceptance-final`。修复双梯落台顶部漏白、楼梯长窗旧饰面残片、红砖墙裙共面闪烁与双梯护栏穿模。正门 F 键加入操作距离、门扇范围占用检测和开门净空判断。Blender 源与引擎资产一并更新，校验环廊净宽为 3.30 米，二楼接驳标高为 +3.65 米。

[本机验收预览](http://127.0.0.1:64784/) · [验收记录](../evidence/D189-phase2-ring/acceptance/验收记录.md)

最终包校验 212 个文件，TypeScript 类型检查通过，71 项测试通过。Chrome 157 实拍 19 个机位，执行 11 条导航路径，17 项浏览器验收检查全部通过。155 个碰撞体全部就绪，四面环廊可走通，双梯双向通行，两侧扶手能阻挡横移，二楼横桥东西互通。正门开合通行和刷新后键盘行走均已验证。机位对照确认漏白、长窗残片与墙裙闪烁消失。环廊和梯间受光、酒架后可见的门洞包边及西侧两处砖端小缺角列入美术精修。候选保存在本机，UGit 的 `main` 仍指向 `810ad7fe`。

### D189 二期封闭外梯与收口（2026-11-23）

左右外梯和二楼短接驳改为全高实体墙与顶板，撤去新增扶手和朝向大厅的长窗。踏步、落台、环廊顶板及门洞收齐，补了两处宽 25 厘米的梯脚地板。重做首层原梯口墙砖和背板裁切，修正梯脚和二楼铜门框的共面闪纹。Blender 源及两份 GLB 已重新导入并验证资产目录。

最终候选 `dist-acceptance-enclosed-stairs-thresholds` 已校验 212 个文件。Chrome 实拍 21 个机位、走 13 条路线，18 项检查通过，155 个碰撞体全部可用。双梯上下、侧墙阻挡、二楼横桥、环廊、正门和刷新移动通过复验。独立图审确认左右梯脚漏白消失、门框收齐、旧扶手和长窗退场。候选保存在本机。

[本机验收预览](http://127.0.0.1:64789/) · [封闭外梯验收记录](../evidence/D189-phase2-ring/enclosed-stairs/封闭外梯验收.md)

### D189 二期环廊美术原型（2026-11-24）

以封闭外梯验收包重拍西侧包间预留段、东西梯口、前环廊转入西侧和舞台后廊。ImageGen 以对应实机和用户提供的宝石青走廊截图为输入，完成三个机位的原型。原型采用暖色掠光、玄武岩浅浮雕、深铜、酒红墙裙及局部绿植，待用户选定方向后再进入建模。 [实机与原型对照](../evidence/D189-phase2-ring/2026-11-24-corridor-concepts/实机与原型对照.md)

按用户反馈深化三个机位的赛博朋克细节，加入包间门禁、梯口楼层导视、后台检修面板与小面积青绿状态光。保留暖铜基调与现有通道关系。v2 为效果原型。 [前后对照](../evidence/D189-phase2-ring/2026-11-24-corridor-concepts/原型v2/赛博细节对照.md)

### D189 二期包厢、门位与材质深化（2026-11-24）

通过 UGit 下载 `e1d7ac1a` 的 Heavy Hearts 三楼归档，SHA-256 通过，压缩包内含索引中的全部 3,775 个资产。使用封闭外梯验收版补拍三处实机。平面保留西侧原三处门位与左右封闭外梯，西梯入口侧新增 W04，右梯之后预留 E01–E04。完成两侧门位、W04 室内和六组材质样板共四张 ImageGen 原型。原型、坐标与材质规格已归档，模型和材质进入引擎的工作尚未开始。 [方案与材质说明](../evidence/D189-phase2-ring/2026-11-24-corridor-concepts/包厢与材质/方案与材质说明.md)

### D189 二期 W04 包厢与环廊试做（2026-11-24）

在封闭外梯验收版上，接入 W04 可通行包厢、两侧八处门位及原创墙地材质。W04 配置壁挂待机电视，影音架用两只紧凑音箱和一台控制器。独立看图后补齐花槽底板、恢复滑门墙内收纳并加上植物灯罩。最终 `dist-acceptance-vip-w04-v3` 通过六机位实拍、W04 往返、东侧预留门阻挡、双梯和刷新复测，163 个碰撞体已就绪。与原型相比局部受光和植物层次仍需美术精修。候选和 Blender 源保存在本机。 [试做复核](../evidence/D189-phase2-ring/2026-11-24-corridor-concepts/包厢与材质/ForgeaX实机/试做复核.md)

### D189 东西侧廊与舞台后廊饰面重做（2026-11-24）

以 W04 试做版为基线，两条侧廊加入有厚度和倒角的错缝石板、消光大厅侧饰面和楼层牌。新做舞台后廊两组外扩式绿植龛、吸音板、三组检修柜、走线、地毯和灯具。由 Blender 生成并导入 ForgeaX，采用同一建筑、包厢门位和原生灯光预算。候选 `dist-acceptance-ring-relief` 通过 9 个 Chrome 实机机位、164 个碰撞体和 8 项运行检查，确认后台东西通行、东侧转角、龛位阻挡、W04 往返和刷新。独立图审确认分块与布局，暖色掠光和植被近景仍与原型有差距。 [教程、改动与实拍](../evidence/D189-phase2-ring/2026-11-24-corridor-relief/教程与环廊改造.md)

### D189 二期环廊按 Heavy Hearts 三楼汉兹套间走廊修订（2026-11-24）

解包核对汉兹走廊两个场景分区、直纹乌木、条纹短绒和花槽材质依赖。按用户截图在两条侧廊和舞台后廊重做实体浅浮雕、藏灯、深色中毯、暖木边带、植物龛与菱格软包。13 个植物龛在最终 Blender 模型中按顶点量过左右余量。原作浮雕图样用原创刻纹重绘。独立图审确认浮雕侧光与植物窗的收边，近景叶片变化、盆土与木地局部反光仍有差距。

本机候选 `dist-acceptance-hands-gallery` 有 12 个实机机位和 11 项通过的运行检查。引擎 178 个碰撞体就绪，舞台后廊可连通东西两侧，W04 可进出。ForgeaX 发布清单 211 项文件逐项校验通过。 [原作与实机](../evidence/D189-phase2-ring/2026-11-24-hands-gallery/原作与两版实机对照.jpg) · [材质与验证记录](../evidence/D189-phase2-ring/2026-11-24-hands-gallery/三楼走廊对照.md)


### D189 汉兹走廊植物、木地受光和正门前廊（2026-11-24）

核对 Heavy Hearts 三楼原包两个汉兹套间走廊分区，以及乌木、灯具、植被、花池和配光依赖。舞台后廊、包厢侧廊和正门前横廊改用实体分层顶灯、两侧灯槽、按竖灯位置衰减的木地固定照明。15 个植物龛重新分配叶形与疏密，正门两处龛背岩面离结构墙至少 4.89 厘米。

最终 ForgeaX 候选 `dist-acceptance-hands-front-final` 通过 14 项浏览器运行检查，180 个碰撞体就绪。14 个实机视角、54 帧往返采样覆盖前廊、后廊和转角。按约定阈值扫描的共面重叠从 300 对降到 0 对。独立复核确认两翼岩面收边和多处灯具，龛灯色温、阔叶厚度仍与原作有差距。[同机位对照](../evidence/D189-phase2-ring/2026-11-24-hands-front-lighting/走廊同机位前后对照.jpg) · [资源与实测](../evidence/D189-phase2-ring/2026-11-24-hands-front-lighting/汉兹走廊复核.md)


### D189 舞台后廊植物龛近景与八扇包厢门（2026-11-24）

依据 Heavy Hearts 三楼实包与汉兹走廊截图，Blender 重建薄尖阔叶、蕨叶分枝、龛口垂枝，以及有凹入格栅、棱镜灯芯和紧固环的顶灯。舞台后龛采用隐藏的冷绿固定照明，岩面回折至左右侧壁和上沿。十五个龛的叶缘与侧框最小净距为 9.2 厘米。最终候选在原扫描阈值下同向共面矩形重叠为 0 对。

为 W01–W04、E01–E04 建立实际门洞、独立滑门和 F 键控制。W04 沿用原影音陈设并默认开门，其余七间是有座位的可进入预留空间。Chrome 实机验证全部八扇门内外双向开关、闭门阻挡、开门通行、门槛防夹、彼此独立，以及正门、远距离 F 键和刷新恢复。碰撞体 201 项就绪，最终发布清单 211 项校验通过。类型检查和 29 项自动化测试通过（27 项 Vitest、2 项 Node 测试）。最终版浏览器验证无报错。

独立图审确认冷暖光区、尖叶、实物顶灯与两种包厢门后的纵深。相较汉兹截图，龛背受光范围偏宽、岩面高光偏蜡质，E01 预留房背板中段存在较明显的亮暗分界。候选 `dist-acceptance-hands-niche-final`。[植物龛、顶灯与门的实机对照](../evidence/D189-phase2-ring/2026-11-24-hands-niche-doors/汉兹植物龛与包厢门.md)


### D189 一楼八间包厢扩建与高模家具（2026-11-24）

W01–W04、E01–E04 沿环廊外侧扩建。净面积 40.9–75.1 平方米，W04 约 70.7 平方米。每间配置实体软包长沙发、弧背单椅、磨边石桌及壁挂影音设备。实机 17 张照片覆盖各房间、入口和家具近景。226 个碰撞体全部就绪，八间均通过走廊开门、入室走至座位旁、返回及防夹测试。独立图审复核了 W02 扶手闭合和 W04 单椅收边，近景皮革压槽仍偏规整。本机候选为 `dist-acceptance-grand-suites-detailed`，211 个发行文件逐项校验。 [实机图与逐间记录](../evidence/D189-phase2-ring/2026-11-24-grand-suites/包厢扩建实机.md)

### D189 宝石青包厢、环廊饰面与主厅接口（2026-11-24）

查验宝石青与 Heavy Hearts 三楼原包，以现有 W04 机位和游戏参考先出 Image 示意与材质样板。八间包厢加入分层铜管吊灯和深绿石背墙。环廊四角连续斜拼，木饰、短绒、石、铜实际使用十二张底色、法线及 ORM 贴图。35 盏装饰顶灯的扩散片嵌入内框。实机复查并修正过白的绒面掠射反光、灯片露角与木地偏红。门框和墙面分开收口，两侧首级铜鼻均退至门框后 32.4 厘米。

ForgeaX 候选 `dist-acceptance-sapphire-ring` 已在 Chrome WebGPU 中复测，226 项碰撞就绪，八扇包厢门通过 F 键开关，东西楼梯通过往返，浏览器测试无报错。类型检查、72 项 Vitest、2 项 Node 测试通过，211 个发行文件逐项校验。独立图审确认顺光地毯恢复为炭灰、格栅内暖光可辨。木地局部高光、远处织纹与包厢吊灯层次仍与原型有差异，当前待用户美术验收。 [示意、材质与引擎实机前后对照](../evidence/D189-phase2-ring/2026-11-24-sapphire-ring/原包与实现.md)

### D189 八间包厢重塑、主厅轮盘与廊灯光晕（2026-11-24）

宝石青 01F/99F 和 Heavy Hearts 03F 两份本机原包已交叉核对材质设置与逐层遮罩。轮盘轮体 9 层、汉兹沙发 6 层、办公椅和宝石青地毯各 4 层。使用用户实拍生成两张 Image 设计。自研引擎内四间宝石青主题包厢采用扇形铜墙和阶梯管灯，四间汉兹主题包厢采用 L 形低沙发、双鸟线雕、暗红地毯与小吊灯。主厅入口原三组卡座已移除，现有酒红与深绿两张轮盘及一台托盘侍应机。台面文字和 37 格轮缘数字在近景可读。

首轮实机发现套间与台呢过亮、印字镜像及三个过期碰撞条目。修订版在固定曝光下测得廊灯周围 7 至 24 像素区域的平均显示亮度，关闭光晕为 26.38，开启为 56.35。实走两桌外侧 6.77 米畅通，向桌沿行走受到阻挡。234 个碰撞体全部就绪。八间房均通过走廊开门、入室抵达座区前、返程、门槛防夹与彼此独立测试，主入口开关与刷新恢复通过，两轮最终浏览器记录无报错。

ForgeaX 候选为 `dist-acceptance-club-suites-final`，213 个发行文件通过长度与 SHA-256 校验。类型检查、73 项场景 Vitest、2 项 Node 插件测试通过。独立图审复查了九个机位，先前的桌面辨读和过曝问题已解除。坐垫高光偏哑、正视双鸟略显平面、走廊局部反光偏宽，当前待用户美术验收。[实机、设计与原包读值](../evidence/D189-phase2-ring/2026-11-24-club-suites/美术与材料.md) · [八间实机合照](../evidence/D189-phase2-ring/2026-11-24-club-suites/实机/八间包厢/八间实机.jpg)

### D189 四间大包厢、电子接待前厅与汉兹光像（2026-11-24）

一层西、东各保留两间大包厢，四间净面积 108.0–120.9 平方米。西侧主厅入口设置两台电子轮盘与迎宾机器人，街口至主厅的门框、侧墙与到达路线同步重做。W01/E04 使用独立投影台、两尊有厚度的守卫犬和错位石龛。首次实机复查后，已将粗光带改为约 5–8 毫米宽的光片，品红收至掠射边缘，并细化石面、木节和板边。

终版 GLB 共 460 个网格、1,989,690 个三角形，源索引/法线/切线框架检查通过。`dist-acceptance-holographic-lounges-final` 发行清单 213 个文件长度及 SHA-256 核对通过。ForgeaX 的 15 个 1920×1080 机位无浏览器报错，TAA、原生分辨率、GTAO、SSR、动态阴影、泛光及雾均已实测。207 个碰撞体就绪。W04、W01、E01、E04 四门的原生角色入室、到座区、返回、防夹、独立开关，以及刷新恢复均通过。走廊木地细节每米约 853 纹素，后廊玄武岩雕纹每米约 558／634 纹素。独立复查确认了双兽前后层次与发射台附近青色受光，也记录了远看深青轮廓较暗。状态为待用户美术验收。[终版实机与量测](../evidence/D189-phase2-ring/2026-11-24-holographic-lounges/设计与验收.md)

聊天中的街口预览已修复。原地址切换到支持 HTTP 分段读取的 ForgeaX 服务，并对吧台气泡的动态写入加上距离和内存保护。普通桌面 Chrome 在原地址完成进场、移动、往返吧台与汉兹包厢、刷新重进，两次加载共记录 3478 次分段响应，207 个碰撞体全部就绪。77 个美术包与修复前逐字节一致。首次报错中 GPU 纹理视图丢失的直接原因仍未单独复现。[原链接实机复验](../evidence/D189-phase2-ring/2026-11-24-holographic-lounges/启动修复/原链接实机复验.json)

重新核对 Heavy Hearts 03F 与宝石青 99F 原包。已通过办公室任务点、两个实际场景节点、实体启用外观及本地材质实例确认，汉兹背后是带卧姿动画的双猫，猫体与眼睛各用一份 hologram_v2 材质，扫描线和品红点云各有深度采样，双眼有独立曝光和菲涅耳强度。电子轮盘有独立的筹码粒子、光束与数字干扰轨道。本次完成原包复核，现版守卫犬轮廓和悬浮圆环与上述效果的差距已记入设计与验收，光像美术仍待修订。[原包核对与现版差异](../evidence/D189-phase2-ring/2026-11-24-holographic-lounges/设计与验收.md#汉兹办公室与宝石青电子轮盘的原包核对11-月-24-日)

### D189 汉兹会客室玻璃展柜与动态全息猫（2026-11-24）

W01、E04 两间会客室各置一座闭合玻璃展柜和两只原创卧猫。首轮实机暴露了远眼穿过侧脸、眼盘过亮、体内品红光点过大的问题。按用户反馈重塑猫的眼睑、眉弓、短鼻和前爪，改用单面眼片及独立光轴判断，体表扫描线和内部点云分别调光。新版实机图覆盖正侧面、斜向、近景和进入链接时的实际画面。固定机位 5.86 秒内四猫头部转动幅度为 29.1–32.7°。219 个原生碰撞体加载完毕，八次朝玻璃正面、两侧冲刺和正面起跳用例均在柜外停止，无浏览器错误。

`dist-holographic-cats-revised` 的 215 个发行文件校验通过，原预览链接和双击启动器已切换到这一版。已完成独立实机复核，待用户美术验收。正脸鼻口对比较弱，转头瞬间细纹略软。[原包依据与实机验证](../evidence/D189-phase2-ring/2026-11-24-glass-cats/玻璃展柜与全息猫.md) · [游戏内录屏](../evidence/D189-phase2-ring/2026-11-24-glass-cats/展柜里的全息猫.mp4)

### D189 埃及卧猫高模与全息材料（2026-11-24）

对照盖耶–安德森猫等两份三维扫描、大都会博物馆的卧猫及猫雕刻教程，重新制作四只巴斯泰特卧猫。每只 116,068 个三角面，前爪收在胸前，头颈与躯干采用同一片渐变蒙皮。GPU 单独显影五组材质，复核了表皮扫描与体内点云的前后关系、近眼的竖瞳和下颌暗部。已将开工调研、反复比对、可编辑高模与分层材质写入项目和个人共同使用的技能。

原预览及启动器已切换至 `dist-holographic-bastet`。216 个发行文件及 16 张场景纹理完成核对，原地址支持 HTTP 206 分段读取。八张实机照片、10.47 秒转头实录及八次展柜碰撞测试已完成。219 个碰撞体全部就绪，无浏览器报错。独立图审确认原先遮挡下颌的颈柱已消除，记录了暗相位嘴鼻辨识度及东室品红光量与参考的差距，待用户美术验收。 [依据与实机](../evidence/D189-phase2-ring/2026-11-24-cat-neck/巴斯泰特/造型参考.md) · [分层材质图](../evidence/D189-phase2-ring/2026-11-24-cat-neck/巴斯泰特/全息猫材质分层诊断.jpg)

### D189 四段环廊的嵌灯、刻石和木地面

图 15、22 的同机位复核定位到三处问题：灯具内外轮廓同时通白，石面微法线淹没雕刻，木纹被低空间分辨率的第二套颜色覆盖。已完成 35 组深藏式八格顶灯及分段上射槽，重建石板、错缝橡木和中央织毯的分层材料。Blender 工程与 GLB 已更新，正式导入保留 670 个沿用资源的身份；全部 498 个网格的索引、法线、切线和 UV 通过检查。类型检查和 76 个项目测试通过。新走廊增加第一人称直达机位。[设计依据与资源检查](../evidence/D189-phase2-ring/暖光环廊/设计与复验.md)

正式包 `dist-gallery-optics-release` 的 216 个文件逐项通过散列和大小校验，Blender 5.2.3 已重新打开高模源文件。聊天里的 `walk-gallery` 实际进入后廊，219/219 个碰撞体就绪。独立 Chrome 实按 W 前进 3.97 米，另验东廊原生行走；相同曝光下保存 11 张图，1600×900 原生分辨率、TAA、SSR 与 GTAO 均在真实运行时读回。对 69 帧后廊直行的独立复核未见明显闪烁或跳面。该段约 17 帧/秒。相对图 15、22，顶灯外框仍更显眼，右墙中段明暗变化和前景植物较少。待用户美术验收。[后廊步行](../evidence/D189-phase2-ring/暖光环廊/实机/后廊步行.mp4) · [四廊实机图及复验范围](../evidence/D189-phase2-ring/暖光环廊/设计与复验.md)

旧展柜入口附加回归经历一次跨机位重新加载超时及一次独立启动读取子资源失败。使用同一未修改的正式包另起 Chrome 后进入展柜，四只猫的头部骨骼均有旋转，浏览器错误列表为空。启动失败的底层原因仍待查。[单独重试记录](../evidence/D189-phase2-ring/暖光环廊/实机/展柜正式包重试.json)

### D189 预览启动时的分段资源读取（2026-11-25）

旧包加载走廊时，浏览器收到 HTTP 206，响应头声明 78,161 字节，实际响应体为空。SDK 把空数组送去做整包 SHA-256 校验，父插件随后报启动失败。另在两个最大资源包上复现了静态文件服务对单字节与后缀范围的错误响应。[旧版读取现场](../evidence/D189-phase2-ring/启动分段读取修复/旧版失败现场.json) · [修复前分段实测](../evidence/D189-phase2-ring/启动分段读取修复/修复前分段实测.txt)

正式包 `dist-gallery-startup-fixed` 校验 216 份文件，77 个二进制美术包与旧版逐一一致。预览服务从已验证的资源提供字节范围。引擎核对区间与实际长度，遇到空包或错段会跳过 HTTP 缓存请求完整资源，校验成功后继续当前场景。重测旧现场的 78,161 字节与磁盘逐字节一致。类型检查通过，加载器与构建适配相关测试 10 项、项目场景测试 76 项通过。[正式包校验](../evidence/D189-phase2-ring/启动分段读取修复/发行包校验.json) · [修复后分段实测](../evidence/D189-phase2-ring/启动分段读取修复/修复后分段实测.txt)

原地址的走廊、汉兹展柜、前厅分别完成冷启动和刷新，独立测试端口又对每个入口的冷启动、刷新各注入一次空分段响应。12 次均在同一文档进入场景，219/219 个碰撞体就绪，6 次注入均观察到同一资源的整包补取。聊天内置浏览器也在原地址重新进入了走廊。当前登录会话后台服务使用原端口 64811，三个双击入口共用新包。[实机复验记录](../evidence/D189-phase2-ring/启动分段读取修复/实机启动回归.json) · [走廊截图](../evidence/D189-phase2-ring/启动分段读取修复/走廊实机.png)

### D189 四段走廊的玻璃植物展龛与浮雕石板（2026-11-25）

15 个展龛分别布置了 50 株植物，采用扇掌、鹿角蕨、鸟巢蕨、羽状蕨、银斑垂藤和红背竹芋六种形态。独立叶背、卷边、叶轴和附生支木均保留在可编辑源文件中。每龛具有前玻璃、两侧回边、盖板、密封条与把手，叶片至前玻璃内侧最少留出 35 毫米。旁墙 28 块浮雕沿用整板尺寸，每板约 25.6 毫米几何起伏，采用整面 UV、4K 刻线法线、2K 石色与粗糙度纹理。[植物造型与分柜](../evidence/D189-phase2-ring/植物展龛与刻石/植物参考.md) · [刻石的几何与贴图](../evidence/D189-phase2-ring/植物展龛与刻石/浮雕参考.md)

原预览与双击启动器已经切换到正式包 `dist-gallery-botanical-release`。216 份文件、16 张材质纹理、76 项场景测试及 10 项启动相关测试通过。聊天内置浏览器进入原地址后显示 234/234 个碰撞体就绪。另在正式包直接走向无遮挡的东三龛，角色中心停在玻璃前 0.295 米。独立图审复核 22 张照片，15 龛全部可辨玻璃和叶色，鱼鳞、鸟羽及石粒在近景清晰。部分窄龛偏疏，刻石较参考图规整，待用户美术验收。[制作与实机记录](../evidence/D189-phase2-ring/植物展龛与刻石/制作与复验.md) · [十五龛全览](../evidence/D189-phase2-ring/植物展龛与刻石/十五个植物展龛.jpg) · [浮雕前后对照](../evidence/D189-phase2-ring/植物展龛与刻石/浮雕同机位对照.jpg)

本次正式包在原端口也完成了走廊、汉兹展柜和前厅的冷启动与刷新。在这六次启动中分别注入一次空分段响应，六次均在原页面补取完整资源并恢复。[新版原链接启动复验](../evidence/D189-phase2-ring/植物展龛与刻石/原链接启动复验.json)

### D189 按用户澄清恢复原装饰，仅修正原浮雕材质（2026-11-25）

此前的植物展龛与换图石雕方案已经撤回。活动 Blender 工程、生成脚本及运行时均已恢复原走廊的几何、原图案、植物陈设、灯位及碰撞。以改前工程为基准，498 个导出网格和全部节点一致，109 张导出图中仅浮雕的四张贴图发生变化。原稿最紧裁切只剩约 677 个横向源像素，原烘焙又叠加了平滑和较弱的间接光刻线对比。本次重新烘焙原色、法线、粗糙度和局部间接光，沿用原 UV、图案及 2K 尺寸。[材料诊断与范围核验](../evidence/D189-phase2-ring/原浮雕材质修正/材质诊断.md)

独立复核五个原机位，鸟腿、羽纹、花叶、鱼带和后廊陈设均与改前对位。石底和刀口的近景反差增强。类型检查、76 项项目测试及 10 项加载与构建适配测试通过。216 份发行文件通过核验。聊天原链接与双击启动器指向材质版 `dist-gallery-original-material`，全场 219 个碰撞体就绪，待用户美术验收。[原图案同机位对照](../evidence/D189-phase2-ring/原浮雕材质修正/原图案同机位对照.jpg)


## D189 四廊四室材质核查、植物与原龛玻璃（2026-11-25）

在 1600 × 900 原生渲染、TAA、固定曝光 0.56 下，对原版、首版和最终版各拍摄 77 个机位。前厅脚垫的织纹被纵向拉长，四室单人椅的座面封口 UV 不连续，W01、E04 全息展示后的石质背衬缺独立法线。已记录材料和真实画面。

活动工程沿用原框、座凳及原浮雕材质。113 个原种植点改为八种株形，15 处壁龛各补一片 10 毫米厚的夹层玻璃。实拍后复调六株，提高三个原靠背上方的可见叶冠。由可编辑源独立重建，复核 513 个环廊网格和 111 个环廊碰撞体，15 个玻璃节点在原生物理世界逐一就绪。两处无座凳侧龛均实测挡住角色。76 项项目测试与 10 项加载和构建测试通过，216 份发行文件完成哈希核验。双击启动器和原聊天入口已指向最终包 `dist-gallery-plant-variety-final`，内置浏览器重载后显示 234/234 碰撞就绪。待用户美术验收。[材质诊断](../evidence/D189-phase2-ring/全廊与包厢清晰度/材质抽查.md) · [三阶段实机复核](../evidence/D189-phase2-ring/全廊与包厢清晰度/视觉复核.md) · [模型与玻璃](../evidence/D189-phase2-ring/全廊与包厢清晰度/种植与原龛玻璃.md)

## D189 宝石青正门与环廊照明（2026-11-25）

用户要求按已选设计图重新校准街门，四段环廊提升墙地受光。已完成实机诊断版与原版同机位拍摄，记录了门扇视窗发白、轴线上的顶灯压过扇纹和空气光锥遮挡饰面的问题。模型现采用烟色窄窗、斜向护板、分格琥珀顶罩、石板门槛和齐平门斗灯槽。独立重开 Blender 高模，191 张贴图全部内嵌。环廊直射照明已移除空气光锥。最终发行包为 dist-gallery-sapphire-corridor-entry-gallery。原生 1600 × 900、TAA、曝光 0.56 的 27 张实拍完成独立视觉复核。连续前进实测停在 Z 6.905 m 的外门，234/234 碰撞就绪。217 份发行文件、20 个关键贴图通道、76 项工程测试及 11 项构建与加载适配测试通过。原聊天 64811 正门入口完成冷启动和刷新；两次注入空响应后均成功整包重取，全程各一次页面导航。正式预览和双击启动器已切换。待用户美术验收。[制作、图像与引擎证据](../evidence/D189-phase2-ring/2026-11-25-corridor-rebuild/制作与验证.md)

## D189 街门石地、折板与烟色视窗（2026-11-25）

门前石板按局部磨光程度反射两侧竖灯，分缝和铜嵌条仍可辨。门扇的斜折面、抛光边和内凹窄窗分别响应视角。1600×900、TAA、固定曝光 0.56 的同机位实拍中，门前石面第 98 百分位的显示亮度由 60.32 升至 89.31，中位数由 54.68 降至 41.85。外墙和顶部暗槽的中位数均与改前相同。原型中央的暖色倒影稍长，实机反光更局部。正式街门入口通过冷启、刷新及各一次空分段补取，碰撞 234/234。[街门与原型](../evidence/D189-phase2-ring/2026-11-25-正门材质/正门参考与实机对照.jpg) · [分区亮度](../evidence/D189-phase2-ring/2026-11-25-正门材质/同机位亮度.json) · [启动实测](../evidence/D189-phase2-ring/2026-11-25-正门材质/正式入口冷启动与刷新.log)

## D189 从前厅进入主厅的宝石青内门（2026-11-25）

读取本地宝石青归档的 40 个场景分区，在 01F、99F 各确认两个装饰双门实例，共用 M 型外观。另核对其三层乌木、阳极钢和抛光金，以及归档内 E 型磨砂玻璃门的分层。新作 Image 原型与可编辑 Blender 双扇门保留本项目铰链、通行和 AFTERIMAGE 标识。首轮实拍定位并移除了遮字的旧门套，细化玻璃和金属的近景反射。独立复核六个机位，字标、扇纹、木格和玻璃可以辨认。主厅的蓝光比原型突出，正面玻璃边纹和金字较淡，待用户美术验收。[设计依据与原包数据](../evidence/D189-phase2-ring/2026-11-25-宝石青主厅内门/内门设计与制作.md) · [原型与改前、本版对照](../evidence/D189-phase2-ring/2026-11-25-宝石青主厅内门/内门原型与同机位实拍.jpg)

64811 聊天入口和双击启动器已指向 dist-sapphire-inner-door-optics。229 份发行文件通过字节数与 SHA-256 复核，18 张内门贴图均启用 mip 链。类型检查、76 项项目测试及 11 项加载与构建测试通过。真实浏览器冷启、刷新各注入一次空分段响应，均恢复，并在另一会话刷新后实按 F 开门进入主厅。双向行走、角色防夹和材质绑定共 17 项实测通过。85° 开门净宽 1.700 米。[正式入口冷启与刷新](../evidence/D189-phase2-ring/2026-11-25-宝石青主厅内门/正式入口冷启动与刷新.log) · [双向实测](../evidence/D189-phase2-ring/2026-11-25-宝石青主厅内门/实机/双向开合与实物验证.json)

## D189 环廊实体墙垛、软包植龛与移动光（2026-11-25）

四段环廊的整段浅石与木护墙接到门洞和转角；对东、西、前、后共 132 个原接头分别核对了几何和 UV。28 处浮雕侧墙垛能遮挡后方，种植龛增设 30 道实体侧边。8 组卡座重新制作坐垫、滚边、下陷的拉扣与表面展开，首轮实拍发现的坐面对角亮痕经第二轮复拍消失。15 个玻璃龛保持原框和座位，34 块闭合磨边玻璃后可看到前后错落的主株、幼叶、落叶及接触土面的根茎，四个落地盆增设细杆竹椰。独立复核 15 个实机机位，近看仍可见少数浅绿长叶弯折偏规整。角色实际顶向墙垛、平墙和龛边，三处中心距碰撞面均约 0.295 米。[同机位实拍](../evidence/D189-phase2-ring/2026-11-25-门楣闪烁/墙垛与陈设/环廊同机位对照.jpg) · [制作与量测](../evidence/D189-phase2-ring/2026-11-25-门楣闪烁/墙垛与陈设/制作与核对.md)

街侧门楣原有五块琥珀件底面与遮光框共面，现错开 5 毫米。内门字形和扇纹内部的重合面一并处理。四条轨迹各 31 帧，独立复核未见整片闪灭，细金属边和字笔画保留轻微像素变化。走廊区域照明改按实际灯槽和透镜的固定世界坐标分配。西廊沿三盏灯前进 9.57 米再原路返回，固定浅石的取样灰度由改前 110–209 收窄至 147–148。实拍另记录了远距切换相机与实际行走的区别。[几何核查](../evidence/D189-phase2-ring/2026-11-25-门楣闪烁/几何复核/复核说明.md) · [最终独立视觉复核](../evidence/D189-phase2-ring/2026-11-25-门楣闪烁/最终独立视觉复核.md)

正式聊天入口和走廊启动器已切换至 dist-sapphire-gallery-joinery。229 个发行文件均已复核字节数与 SHA-256。类型检查、77 项工程测试与 11 项加载和构建测试通过。正式地址用 Chrome 冷启动和刷新各注入一次空分段，均完成整包补取，单次导航进入场景，292/292 个碰撞体就绪。状态为待用户美术验收。[发行文件核对](../evidence/D189-phase2-ring/2026-11-25-门楣闪烁/发行核对.json) · [正式预览启动记录](../evidence/D189-phase2-ring/2026-11-25-门楣闪烁/正式走廊冷启动与刷新.log)

## D189 无电视会客墙、包厢门袋与走廊金黄灯带（2026-11-25）

W01、W04、E01、E04 四间已移除电视、屏框与城市图像。3.558 米的深色角砾石背板上安装 13 片折面铜叶、双弧和扇轴，两侧嵌烟青玻璃和双单元音箱。整场 GLB 和每个包厢的正面、斜侧均完成核验。W04 沙发看向侧墙的距离较远，音箱振膜的暗部较深。[两角度实机](../evidence/D189-phase2-ring/2026-11-25-走廊金黄灯带/会客背景墙/正面与斜侧实机.jpg) · [整场核验](../evidence/D189-phase2-ring/2026-11-25-走廊金黄灯带/会客背景墙/整场导出复核.json)

四门各有两片滑叶，每扇行程 1.255 米。关门、F 开门、双向走过、身处门口阻止关闭均用原生角色实测。四廊顶槽从 520 毫米宽的面光改成对齐 24 毫米发光玻璃的金黄色光源。西廊同机位木地板亮度由 173 降到 63，顶槽 RGB 从 248/243/236 变为 242/214/133。步行沿途 19 个灯位采样和 11 个路径帧通过。石、木护墙与地边更新了微表面粗糙度与法线；角色视角下中央地毯比原版暗。[四门实走](../evidence/D189-phase2-ring/2026-11-25-走廊金黄灯带/滑门/四门通行.json) · [复核与灯组隔离对照](../evidence/D189-phase2-ring/2026-11-25-走廊金黄灯带/独立复核/最终独立视觉复核.md)

正式发行包 dist-sapphire-amber-media 已上线本机 64811。229 个发行文件校验长度和 SHA-256，81 项工程测试及 11 项加载/构建测试通过。1600×900 共 30 个实机机位，292/292 碰撞体就绪。新增 walk-suite-salon 可从包厢内直接起步。[发行完整性](../evidence/D189-phase2-ring/2026-11-25-走廊金黄灯带/发行完整性.json) · [正式入口冷启与刷新](../evidence/D189-phase2-ring/2026-11-25-走廊金黄灯带/正式入口冷启动与刷新.log)

## D189 ForgeaX 0.5.1 首帧双引擎缺陷定位与稳定化适配（2026-11-26）

升级至 `@forgeax/engine@0.5.1` 后，高精候选包 `dist-sapphire-hq-v1`（288 文件 / 592 MiB）虽 1320/1320 资产加载正常，但在真机 Chrome WebGPU 卡死于 `90% · Waiting for the first frame`。经运行期探针与引擎源码核对，定位出两处串联的 `0.5.1` 渲染器缺陷并记入 `afterlife-engine/docs/feedback.md`：
1. `makeShaderDeviceAdapter`（`material-shader-policy.ts:155–171, 255–264`）仅以 `WeakRef<ShaderModule>` 缓存异步编译模块，大场景首帧 8 个 `ReflectionProbe`（48 面）编译 25 个前向模块时被 V8 新生代 GC 反复回收（`uniq=25 / derefDead=2756 / fin` 以 24 整数倍递增至 264），形成无限重编译活锁；
2. `prewarmPostProcessPrograms`（`webgpu-ready.ts:765`）因 `!isShaderTemplateManifestRow(entries.taaResolve)` 跳过 `0.5.1` 模板化 `forgeax_view::taa_resolve` 的启动预热，导致 `ANTIALIAS_TAA` 首帧在 `taa-secondary-reactivity-rows`（`typed-render-graph-primitives.ts:1389`）抛出 `RhiError` 崩溃并触发 `?forgeax-startup-retry=1` 循环。

经用户批准，工程在构建期新增 fail-closed 适配器 `scripts/render-051-stability-plugin.mjs`（附 3 项单测，全部 15 项构建/加载适配单测通过），在 `makeShaderDeviceAdapter` 维护与适配器同生命周期（源码变更 / `invalidateModule` / `dispose` 释放）的强引用表，并恢复模板型 `forgeax.taa-resolve` 启动预热，不改 `node_modules`、保留完整 `ANTIALIAS_TAA` 与 91 盏集群实光。

新发行包 `dist-sapphire-hq-v2`（288 文件 / 620,822,151 字节，逐项长度与 SHA-256 通过，`forgeax asset verify` 通过）已上线 `http://localhost:64812/`（原 `0.5.0` 基线 `dist-sapphire-amber-media` 于 `64811` 保留不变，`dist-sapphire-hq-v1` 失败包保留归档）。真实有头 Chrome 158 WebGPU 实测：
- 冷启动（89.1s）与同标签刷新（87.9s）均单次导航完成，无重启，292/292 碰撞就绪；
- 1600×900 原生分辨率、TAA、SSR、GTAO、动态阴影、泛光、体积雾与 91 盏集群活动光源下完成 30 个机位实拍，浏览器错误 0；
- W01 / W04 / E01 / E04 四间包厢滑门原生角色关门阻挡、开门入室、防夹与返回全部通过，浏览器错误 0。
当前技术运行已验证；视觉终验状态仍为待独立视觉审查 / 待用户美术验收。资产体积减重（430 MB GLB、未压缩 PNG、冗余 clearcoat/doubleSided 与 8 探针优化）单列后续项。[冷启与刷新日志](../evidence/D189-phase2-ring/2026-11-26-051-hq-v2/冷启动与刷新.log) · [30机位实拍状态](../evidence/D189-phase2-ring/2026-11-26-051-hq-v2/十机位/实拍状态.json) · [四门通行记录](../evidence/D189-phase2-ring/2026-11-26-051-hq-v2/四门/四门通行.json)

## D189 ForgeaX 0.5.1 帧率修复、UASTC/BC7 硬件压缩与动态平衡系统（`v5`，2026-11-26）

针对 `dist-sapphire-hq-v2`（`0.5.1`）在真实有头 Chrome 158 WebGPU 下稳态仅 `0.5–1.0 FPS`（对比 `0.5.0` 基线 `14.26 FPS`）的问题，经 CDP Worker CPU 剖析、V8 `--trace-gc-nvp` 与 WebGPU 显存探针逐层定位并完成全部修复与动态平衡接入（技术细节同步记入 `afterlife-engine/docs/feedback.md`）：
1. **引擎补丁（`scripts/render-051-stability-plugin.mjs`，18/18 单测通过）**：
   - 修复直接绘制路径 `drawFrame()` 每帧新建并泄漏 `RenderReadLease` 导致的每帧全场景 `reconcileComposition() -> invalidate()` 与 345 材质 `structuredClone` 风暴；
   - 修复 `copyRangeBytes` 写入交错属性范围时内循环逐顶点 `subarray()` 分配导致的 GC 风暴。
2. **核心根因修复（488 张贴图启用 UASTC KTX2 → 硬件 BC7）**：
   - 定位到 11 个核心 `.glb.meta.json` 未声明 `compressionMode`，在 `0.5.1` 默认 `'none'` 下产生 `~6.3 GB` CPU 未压缩像素 + `4.77 GB` WebGPU `rgba8unorm` 显存，使 V8 `global_consumed_size` 达 `12.934 GB`（超过 `8.59 GB` 硬上限），触发永久 `external memory pressure` 全量 GC 抖动（占 70.6% 帧时间）。
   - 为全部 11 个 `.glb.meta.json` 启用原生 `"compressionMode": "uastc", "mipmap": true`（保留原 2K 分辨率与全部既有 GUID），同步关闭默认 `DynamicResolution`（避免切镜触发 Render Graph 重建，保留手动开关）。
3. **场景减载与动态平衡（`tsc --noEmit` 0 错，Vitest 4/4 通过）**：
   - 体积雾 3D 网格减载（`20×14×28` 交替单区 6 Hz 更新）、非英雄探针降为 `64`、吧台气泡近距激活收紧至 `6 m`、鸡尾酒液面合并单次 `writeRange`；
   - 接入室内分区动态灯光调度（`assets/pdr-suite-corridor-hq-lights.ts`）与原生 GPU-Driven 多级 LOD（`assets/pdr-dynamic-lod.ts`，排除吧台英雄近景网格，实现远低模、近高模）。

新发行包 **`dist-sapphire-hq-v5`**（240 产物 / 646 MiB）已上线 `http://localhost:64815/`（保留 `64811` `0.5.0`、`64812` `v2`、`64813` `v3`、`64814` `v4` 全部基线不变）。真实有头 Chrome 158 WebGPU（`1600×900`）实测：
- 冷启动首帧：**`36.37 s`**（较 `v2` `89.1 s` 提速 `2.45×`），探针预热 **`21 s`**；
- GPU 纹理常驻显存：**`1,658.1 MB`**（较 `v2/v3` `4,766.7 MB` 下降 `65.2%`），V8 `global_consumed_size` 峰值由 `12.934 GB` 降至 **`7.356 GB`**（远离 `8.59 GB` GC 悬崖），稳态 15 秒全量 GC 由 `~170 次` 降至 **`2 次`**；
- 稳态实机帧率：`walk-inner-door` **`14.57 FPS`**（`p50 = 68.3 ms`，`p95 = 70.5 ms`，超越 `0.5.0` `14.26 FPS`，较 `v2` 提升 `15×–29×`）；`cam-1` 主厅 **`14.41 FPS`**；`cam-4` 赌场舞台 **`14.90 FPS`**；`cam-9` 吧台近景 **`11.93 FPS`**；控制台/运行错误 **`0`**。
- 四机位实机截图已核对无材质/折射/字标劣化；当前状态为技术运行已验证、待独立视觉审查与用户美术验收。


## D189 四廊固定灯光与植物龛溢光（2026-11-26）

在 ForgeaX 0.5.1 的 v5 同机位与原生角色路线复现了植物龛外侧白斑，以及按观察位置切换灯组的亮度跳变。移除了 15 盏位于玻璃外侧的宽角补光，金黄顶槽按 24 毫米实体玻璃分段挂接固定矩形灯，顶灯射灯回到实体透镜出光位置。包厢灯改为固定灯位，走廊无需借用舞台射灯与上层灯组。前廊、后廊和两侧都用相同曝光对照。

新版 `dist-sapphire-hq-fixed-corridor` 在 [64816 走廊预览](http://localhost:64816/?view=walk-gallery) 可打开。240 个发行文件逐项验证长度和 SHA-256，86 个资源束与 v5 一致。类型检查、39 项场景测试及 5 项渲染构建适配测试通过。Chrome 158 WebGPU 以 1280×720 采集四个同机位和四段角色行走共 32 点，66 个受检灯位的坐标及亮度一致。刷新后可再次走过西廊原切换边界，浏览器报错 0。西廊植物龛上沿同区域画面灰度中位数由 233 降至 113，相邻顶槽石墙采样为 111。工程工具的快速检查仍提示现有 pnpm 12.10.1 低于 0.5.1 校验要求的 12.15.0。

[西廊同机位](../evidence/D189-phase2-ring/2026-11-26-走廊固定灯光/西廊同机位.jpg) · [东廊同机位](../evidence/D189-phase2-ring/2026-11-26-走廊固定灯光/东廊同机位.jpg) · [前廊同机位](../evidence/D189-phase2-ring/2026-11-26-走廊固定灯光/前廊同机位.jpg) · [后廊同机位](../evidence/D189-phase2-ring/2026-11-26-走廊固定灯光/后廊同机位.jpg) · [灯位、走测与刷新记录](../evidence/D189-phase2-ring/2026-11-26-走廊固定灯光/修后灯位和行走.json)

### 材质清晰度复盘

以早期材质审计包 `dist-gallery-original-material` 为对照，在当前 64816 复拍西廊全景、东廊浮雕、西廊木地、后廊木地和东廊植物龛。五处均用相同的相机位置、目标、曝光 0.56、TAA 和 1600 × 900 输出。浅石墙孔隙、木护墙竖纹、展龛背板的块状构造与玻璃边界比早期更容易辨认。木地近看有更集中的暖反光，后廊最亮处的木纹仍会被高光盖住。东廊浮雕对比的是已经完成材质重烘焙的早期基线，两版近看细纹接近。浮雕原始模糊版本的同机位对照单独记录了同为 2K 的重烘焙结果，能看出莲瓣和细刀口的改善。

64815 v5 至 64816 的 86 个资源束 SHA-256 逐项相同。西廊植物龛外侧白斑的灰度中位数由 233 降到 113，相邻顶槽石墙保持 111。这里的改善归因于局部杂光消除。早期至 64816 的总体差异包含材质、几何和照明变化，不能用截屏整体锐度或引擎版本为其中单项归因。已将按两方向查实际纹素、分层输出和同机位隔离灯组的排查流程写入项目与个人共用的参考制作技能。

[五机位逐对照](../evidence/D189-phase2-ring/2026-11-26-走廊固定灯光/五机位材质清晰度对照.jpg) · [实拍参数](../evidence/D189-phase2-ring/2026-11-26-走廊固定灯光/五机位材质核对.json) · [原始浮雕同机位对照](../evidence/D189-phase2-ring/原浮雕材质修正/原图案同机位对照.jpg)

## D189 主厅建筑与场景示意（2026-11-26）

基于宝石青和汉兹资源目录、现状包络与已验收的外梯接驳绘制布局底图。交付两张 ImageGen 概念图，建筑图覆盖一二楼、纵横剖面和天花分区，四视角图覆盖入口总轴、桥上观演、赌场和酒吧。纠正初稿遗留的主厅内梯与桥下落地柱，舞池保持开阔。当前为概念提案，空间、材质及灯光等待灰盒和引擎验证。[建筑图与设计说明](../evidence/D189-phase2-ring/2026-11-26-主厅建筑与场景示意/设计说明.md)

## D189 主厅分厅与二楼建筑审查（2026-11-26）

完成首层分厅、舞池标高及二楼看台概念调整。西侧赌场分前后两室，东侧前厅设贵族包厢，公共吧台移至舞池东侧。二楼东侧为开放露台，西侧为退进卡座及独立旁通，两侧错位。完成米制底图和三道剖面、ImageGen 建筑概念图、首层四视角及二楼三视角。概念上核对西侧前排坐姿、东侧站姿和舞台边缘，西侧后排仍会失去同侧台口局部视野。状态为概念提案，栏板竖框、拥挤遮挡、坡口和通行待灰盒复核。[图纸与视线计算说明](../evidence/D189-phase2-ring/2026-11-26-主厅分区与错层/设计说明.md)

从现有场景量测和舞台标志 GLB 核对天工引擎标志节点与安装位置。概念底图附官方原图，标出舞台背墙中央的原标志宽 2.76 米及 +2.02 至 +4.70 米安装标高。[舞台正面旧版实拍](../evidence/D189-stage-aisle/final/舞台正面.jpg)

舞台完成一楼正面及二楼斜视的 ImageGen 深化图，复核折面翼墙、灯架、琥珀 DJ 台与原位 Logo 在画面内可辨。阶段为概念，舞台深化待灰盒遮挡和安装核对。[两视角舞台深化图](../evidence/D189-phase2-ring/2026-11-26-主厅分区与错层/05-舞台深化参考.png)

## 2026-11-26 · Afterimage 主厅重建与退役资源清理

活动作者工程为 UGit 下的 D189 phase2 acceptance。主厅重新建模，西侧前后赌场分别一桌和两桌，东侧前厅为贵族包厢，公共吧台在舞池东侧。中央缓坡接 −0.30 米舞池，东开放看台和西卡座以 +3.65 米一条横桥接外梯。舞台采用实体折面、格栅灯桥、两侧钴蓝灯槽和琥珀石 DJ 台，沿用 2.76 米官方天工引擎标识。Blender 的三个复核机位已回读渲染。

运行场景直接加载新版主厅。旧饰面、舞台、吧台、地毯等清出活动构建清单。旧建筑库裁剪出屋顶、正面墙、门柱和相机。环廊资源实际删除 77 个被取代的旧前厅和赌场节点、12 个材质及两张不再引用的贴图。与旧环廊导出逐项核对其余 1,057 个节点的变换、网格通道和保留猫骨骼。

主厅 GLB 有 510 个网格节点、247,448 个三角形、100 个碰撞来源和 50 个实体灯位。几何回读的法线、切线和 UV 三角形校验通过。玄武岩地面两向约 1,280 纹素/米，拉丝铜最弱方向约 1,310 纹素/米。TypeScript 检查、39 项场景测试及 6 项打包和材质检查通过。[源模型渲染与资源证据](../evidence/D189-phase2-ring/2026-11-26-主厅重建/)

采用 ForgeaX 同一 Rapier WASM、项目胶囊参数及导出的实际碰撞三角形离线走测，中央缓坡、右侧吧台通道、首层东门、东侧二楼接横桥和烟色玻璃护栏五项通过。发行包正在编译。UASTC 已完成，取样定位到着色器变体缓存解包和复制。Chrome 首轮启动暴露出已删除的旧内门依赖。源代码移除了旧门替换回调。等效修正的本机 Chrome 诊断会话实测 271/271 碰撞、四间原包厢门、四个猫的骨骼实例、五项通行及重载，均通过，浏览器错误为 0。正式本地 Chrome WebGPU 包为 `dist-afterimage-webgpu-verified`，清单 SHA-256 b8d780d2604d30714cf65638f8c62348d86a83ff1ba859deb73833881f58c3ae。最终包用浏览器直接启动、实拍八个机位、五项通行和重新加载，均通过，碰撞 271/271，浏览器错误为 0。原标识宽度 2.76 米。活跃材质从 383 降至 157、纹理从 536 降至 231，退役 1,054 个旧资源 GUID，封装资源从 613 MiB 降至 379 MiB。实拍中烟玻璃有青绿色，舞池的局部反光比 Blender 预览强。新版入口为 http://127.0.0.1:64817/?view=afterimage-hall。

## 2026-11-26 · 前厅开放门洞与包厢高模

按首层四视角重建西侧电子厅和东侧贵族包厢的开放门洞。深缎面铜面、抛光折边与发黑钢凹槽分别绑定，门套保留可编辑的三段斜接折面。西厅顶 +3.35 米、东厅顶 +3.05 米、中轴顶 +6.05 米，实体侧板衔接各房低顶，外墙顶与原结构顶有 25 毫米搭接。门洞净宽分别为 1.334 和 1.954 米。独立复核从两侧各发射 713 条穿过门洞的射线，均无阻挡。

以连续弧形皮沙发、实体压缝、旋压铜茶几、折带雕塑、背墙浮雕和玻璃展龛替换对应占位资产。两间前厅侧室共 19 株不同形态的植物，叶正面、叶背和茎部对应独立图集坐标，土床采用泥炭、树皮和矿物层。透明玻璃保持 15 毫米可见厚度。三个电子赌桌保留可辨识的悬浮芯片与计分，原触屏及其钳制采样器清出活动清单。GLB 几何回读验证 653 个节点、748,971 个三角形、124 个主厅碰撞来源和 88 盏灯，法线、切线及 UV 三角形无异常。TypeScript、39 项场景测试和 6 项构建适配检查已通过。[高模、门洞和资源核查](../evidence/D189-phase2-ring/2026-11-26-前厅门与墙顶灯光/植物与门套参考核对.md)

正式本地 WebGPU 包为 `dist-afterimage-high-detail`，133 个发行文件全部核对大小和 SHA-256，发行清单 SHA-256 `c9608801c5aa037e8b263190f5c912696370551e8568e9c859167bedb67f6198`。本次构建进程复用了已验证的只读材质快照，正式游戏包仍由 ForgeaX 0.5.1 生成。真实 Chrome 实拍 11 个机位，主场景碰撞 295/295，五组墙顶接缝、两侧门洞双向通行及刷新复走通过，浏览器报错 0。独立实机复核记录了西侧门洞暗部偏深、石地与顶面反光偏锐。启动脚本改为默认打开前厅视角。[新版前厅](http://127.0.0.1:64818/?view=afterimage-foyer) · [实机照片与走测](../evidence/D189-phase2-ring/2026-11-26-前厅门与墙顶灯光/)


## 2026-11-26 · 五类实物建模能力对照与单件高模验收

专项已完成九项源码与样例核查、五种实物 A–E 共 25 件、E2 五件修订、25 次隔离几何重放、两件高低模烘焙，以及在 ForgeaX 0.5.1 中的独立实机审查。B 的五视轮廓平均交并比由基线 0.877 升至 0.893。原 E 达到 0.934，但每件都检出自交。E2 消除了已检出的自交，平均轮廓回落至 0.885。原始 30 件均保留检查及驳回。路障和皮椅实测了减面、绑定贴图及单通道开关，逐物记录近景误差和包体成本。[专项入口与复跑](../ModelingLab/README.md) · [独立评审](../ModelingLab/review/独立评审.md) · [九项源码研究](../ModelingLab/research/九项研究核查.md)

额外预算深做 YCB 019 水壶，独立签核六件可编辑主体、材质版和引擎近景。薄壁、双指槽、三处盖托与 H 形把手可分别编辑、量测。六片握把面域的交并比从 0.314–0.472 提至 0.894–0.916，全壶五视均值 0.9767。四个同色模压标志在引擎近景均可见。最终包 SHA-256 为 `2e11d9ab927e207fa89bc7ca55d607f9884f7b72d5b653a669ba2d30dc72897d`（资产 GLB）。引擎留下 16 张实拍，127,308 三角形与模型外包围逐件回读一致，最终单件帧间隔 P50/P95 为 16.84/22.43 毫秒。该样本不计入五组等预算评分，也不能替其他类别放行。只有已验证的多视、截面及实际交付检查写入既有建模 Skill。[水壶独立签核](../ModelingLab/review/单壶延伸复核.md) · [最终实机读数](../ModelingLab/engine/final-frames/verification.json)


## 2026-11-26 · 澳门银河所用 Genesis Crest 43J 独立观察场

使用厂商三屏规格、双机宣传图右机和新加坡展会实拍左机，完成 43J 外观高模。首轮侧视暴露顶屏支架悬空；补下锚后，按照片校正操作台和下柜的进深与高度，第四版灰模独立放行。材质版在 Blender 重新打开得到 148 件可编辑网格、106 处倒角和 11 张内嵌图。105 排顶点构成 J 形有效面，展开对角为 1092.2 毫米。几何三角形 112,204，材质 16 种。修正 32 个无效切线后又用前缘透镜复拍。台前透镜在五个截面实测外露 5.214 毫米。两个斜整机机位中连续青线覆盖由 69.5% 和 72.9% 分别增至 100%。后壳及底座尺寸仍属推定，极细的扬声器孔在整机距离有采样干涉。[高模、脚本与依据](../MacauCrest43J/README.md) · [独立视觉复核](../MacauCrest43J/Review/成品独立复核.md)

独立 ForgeaX 0.5.1 工程从启动器打开本机 Chrome WebGPU，入口为 http://127.0.0.1:64961/ 。终版 GLB SHA-256 为 `5aee46c13e8011686dad74fee8a80c4d7f6335c25ae10976d4c3d63879dfb3ff`，在隔离目录重建得到相同哈希。正式包 86 个文件完成完整性检查，发行清单 SHA-256 为 `ef391b96924c2e4aa36b62761f7555e80bbba98ccff17cc4cc7b036f5312daec`。十一机位实拍、环绕缩放、刷新及零浏览器错误已核验。单机 1600×900、64 个帧间隔中位数 16.46 毫秒、第 95 百分位 19.86 毫秒。当前结果限于单台观察场。[源文件复核](../MacauCrest43J/Model/源工程复核.json) · [引擎原始记录](../MacauCrest43J/实机验收/光导终版/run.json)

## 2026-11-26 · 前厅建筑五十年改造概念

按当前前厅双入口实机机位完成两张 ImageGen 概念图。职工礼堂旧票窗、夜班演出明装线槽与电子厅检修窗为叙事提案。首稿将西入口画成半高窗口，修订图已分出独立通行门洞和检修面板。现阶段交付为概念图，未写入场景模型。[示意图与出图依据](../evidence/D189-phase2-ring/2026-11-26-前厅五十年改造概念/方案与出图依据.md)

本轮按用户纠正重出[酒红与银钢版前厅](../evidence/D189-phase2-ring/2026-11-26-前厅五十年改造概念/酒红与银钢/2077前厅.png)与[票窗年代对照](../evidence/D189-phase2-ring/2026-11-26-前厅五十年改造概念/酒红与银钢/票窗五十年.png)。本轮图像以场景实拍锚定结构，放弃前版绿白砖和金铜配色。概念尚待用户评图。

## 2026-11-26 · 恢复主工程西侧赌机入口

主厅启动器已选用 dist-afterimage-final-console，默认机位 afterimage-machines。133 个发行资源验证通过，Chrome 在本机 64820 打开相同清单，1600 × 900 实拍、307/307 碰撞就绪，验证会话未记录浏览器错误。保存了用户提供的宝石青常态渲染参数并核对赌场区域、场景灯和设备材质。运行版沿用此前赌机参数。[电子厅实拍与对照记录](../evidence/D189-phase2-ring/2026-11-26-主工程赌机与宝石青常态参考/电子厅渲染对照.md)

## 2026-11-26 · 按 11:31 的对话分界恢复原主厅

11:25 的对话仍在核对走廊材质。11:31 用户首次提出按宝石青与汉兹重排主厅，分界前最后一个可运行版本为 11:18 的 `dist-sapphire-hq-fixed-corridor`。本次恢复该包及主工程的可编辑场景装配，覆盖此前默认打开下午电子厅的决定。舞台、赌场实机均使用原发行清单。Chrome WebGPU 1600 × 900 实测两个机位均有 292/292 项碰撞就绪，浏览器错误数为零。[舞台实拍](../evidence/D189-phase2-ring/2026-11-26-回退至1131前主厅/原主厅舞台.jpg) · [赌场实拍](../evidence/D189-phase2-ring/2026-11-26-回退至1131前主厅/原赌场.jpg)

从午前源码记录、现存美术清单和历史副本恢复 8 个 TypeScript 文件，逐文件核对历史 SHA-256。ForgeaX 配置恢复至 22 项资源入口。上午发行清单的 240 个文件和程序清单中的 273 项输入全部匹配。场景的 27 个测试套件共 84 项、6 项材质和构建适配测试以及 TypeScript 检查均通过。下午发行包和被覆盖的源文件另存供回查。[源工程校验](../evidence/D189-phase2-ring/2026-11-26-回退至1131前主厅/源工程校验.json)

用恢复的可编辑主工程另行构建成功。240 个发行文件中 238 个逐字节相同，其余两份索引经解压和逐字段核对，仅 45 处资源观测时间及对应的索引哈希变化。原主厅的模型、材质、程序及资源束均与上午相同。[重新构建比对](../evidence/D189-phase2-ring/2026-11-26-回退至1131前主厅/重新构建比对.json)

## 2026-11-26 · 11:18 原主厅调色与五项场景修复

主工程启动器当前指向 `dist-original-hall-sapphire-r4`。已在 Chrome WebGPU 核对主厅、走廊两个入口以及全部 237 个发行文件。碰撞就绪 292/292，两侧现有楼梯均可步行至 3.65 米顶平台。调色仅在主厅区域生效，赌场稳态强度为 0。Cursor 的修改已整合，全部 28 块浮雕按整板映射，四处门洞采用折边金属。二楼包厢镜球在 12 个相位均未重现外廊白斑。

独立对比 1600 × 900 同路线 11 帧，窗楣、窗台和地砖的高频波动分别降低约 15%、58%、24%。斜向窗楣仍有少量闪点，上平台地脚灯附近仍有较强暖反光。已复查图像、GPU 采样尺寸及材质读数。[同机位图、运行记录与复核方法](../evidence/D189-phase2-ring/2026-11-26-原主厅宝石青常态调校/实机修复记录.md)

## 2026-11-27 · 通高浮雕与后廊设备拆除（R5）

当前主工程发行包为 `dist-original-hall-sapphire-r5`，沿用 11:18 原主厅及 R4 常态调色。全环廊 28 块浮雕已由完成地面接至吊顶，后廊 SVC 01 及专属铜管和接线盒已拆除。逐块读回核对了板高、宽度和与门洞及柱子的距离。Chrome 七组同机位实拍核对了浮雕上下收口、完整鸟鱼图案和设备原位；碰撞就绪 292/292，浏览器错误 0。92 项场景测试、18 项构建和材质测试、类型检查及 237 个发行文件校验通过。主厅启动器已切到 R5。[实拍与验证记录](../evidence/D189-phase2-ring/2026-11-27-通高浮雕与服务面板拆除/改动记录.md)

## 2026-11-27 · 主工程发行 R6 Step 1，高模与走廊灯光修复

基线为 R5 的 11:18 原主厅、宝石青常态调色、28 块通高浮雕和已拆除 SVC 01 的后廊。默认主厅启动器使用 `dist-original-hall-sapphire-r6-step1`，ForgeaX 0.5.1，材质配置 `webgpu-storage`。本机 R5 原包及其 `play-engine.command` 留作回退。

舞台返听、东西线阵音箱及吧台 POS 与防滑垫已换为高模。四间 VIP 增设门禁终端和房间标牌，W01、E04 沙发底座搭接改为 2 mm 工艺缝。34 盏走廊顶灯垂直向下，两侧墙槽灯强度从 82 调到 16。吧台 POS 屏幕 UI 的背面剔除留待 Step 2 翻正。

发行清单内 246 个文件已逐项核对字节数和 SHA-256，含 90 个资源束，全部吻合。清单 SHA-256 为 `a51a20afc5c6b18ec493cb6c22e997e57914ab8faf34dd6d9943ade461280178`。制作方回报类型检查通过、20 套共 48 项测试通过。归档 Chrome WebGPU 九机位记录显示浏览器错误 0，活跃灯 164。本机可直达[走廊](http://127.0.0.1:5173/?view=walk-gallery)和[舞台](http://127.0.0.1:5173/?view=stage)。[实拍与运行记录](../evidence/D189-phase2-ring/2026-11-27-R6-Step1高模与走廊灯光修复/verify-r6.json)

**UGit 发布回执。** 发行包、预览启动器和九机位验收资料已推送至 [main 的 R6 提交 90564366](https://git.woa.com/arkliang/forgeax-cedar-forest/commit/9056436668aaccbf861c24878b4659c8bf04f1d0)。UGit 历史显示本地与远端指向同一提交。对该提交的全部 246 项重新核对，93 个 Git LFS 条目的对象哈希与大小均匹配发行清单。发布复测时类型检查通过，20 套 48 项测试全部通过。Apple Metal 上的 Chrome 158 从发布副本经本机 HTTPS 实际提交 305 帧并成功重载，浏览器、静态资源和已监听的 GPU 错误为 0，走廊实拍显示 292/292 碰撞就绪。[发布复测](../evidence/D189-phase2-ring/2026-11-27-R6-Step1高模与走廊灯光修复/release-https-check.json) · [走廊实拍](../evidence/D189-phase2-ring/2026-11-27-R6-Step1高模与走廊灯光修复/R6-发布副本走廊.jpg)

## 2026-11-27 · Cursor R6 Bugfix 后续，主厅模型重面修复

以 Cursor 本地验证过的 R6 Bugfix（清单前缀 `83f28618`）为基线，纳入随后重导的七张舞台设备与吧台终端纹理。二楼东西包厢共墙各保留一套几何，吧台柜侧在折银包边后退 3 mm，桥柱在横梁下留 1 mm 接缝，地坪纵向嵌条在横向门槛内缘收头。上述三个接头的同朝向共面交面积复测为 0。七个实际网格的中、远景减面测试分别从 1,144 和 930 个同向重面降至 0。已通过类型检查、52 项场景测试和 18 项构建相关测试。[几何核查及复测条件](../evidence/D189-phase2-ring/2026-11-27-主厅重面与显示优先级/geometry-audit.md)

**本地发行与实机复查。** 主厅启动器已切至 `dist-original-hall-sapphire-r6-hall-surface-fix`。最终清单 SHA-256 为 `91b16f10c81f58cd2a8c7c2b22b24e67660ea4890787f1d957adcf6d69c5931b`，246 个文件按大小和哈希全部验证，含 90 个资源束。构建期间 Cursor 正在接入 Step 2，故使用隔离副本锁定 R6 源入口，签名与并行编辑开始前一致。Chrome WebGPU 从最终包横移复核十个机位，碰撞 292/292，重载后通过键盘实际行走 0.47 m，记录的浏览器错误为 0。实机读回旧模型渲染组件移除 73 个，剩余可渲染数 0；5 个高模替代件均在场。吧台 POS 服务侧显示彩色界面。采集末次读数 4 FPS，不作性能验收。此次为本地发行。[舞台预览](http://127.0.0.1:64835/?view=stage) · [同机位与重载记录](../evidence/D189-phase2-ring/2026-11-27-主厅重面与显示优先级/candidate/motion.json)

## 2026-11-27 · R7 Step 2 前厅与主厅防闪烁同步

本地启动器切到 Cursor 的 `dist-original-hall-sapphire-r7-foyer`，默认进入西侧三桌前厅。R7 的装配入口已沿用 R6 的旧模型移除逻辑，并将被新版前厅替代的模型加入同一清理流程。六个防闪烁源模块和 Step 1 高模及其导入清单与锁定版本逐字节一致。本轮类型检查通过，23 套共 53 项场景测试通过。R7 发行清单 SHA-256 为 `aa1cfa8a583869f1b58e306057c43796ba1a2d9a48a5d150fd1d8e37d4d88c0e`，251 个文件含 94 个资源束，按大小和哈希核对全部匹配。[源码与新增网格检查](../evidence/D189-phase2-ring/2026-11-27-R7前厅防闪烁同步/source-sync.json) · [发行核查](../evidence/D189-phase2-ring/2026-11-27-R7前厅防闪烁同步/dist-verified.json)

Chrome 用户窗口实际显示西侧赌场，碰撞 283/283。新横桥打开中央视线，保留上层通行面。西侧抬高地台上有三张赌桌、全息计分柱和沿墙卡座；南入口可见新的门廊。首次打开遇到本机预览服务切换中断，原清单在服务恢复后成功启动。独立机位以取得游戏首帧和相机位置回读为准。新赌场地台上层的香槟铜压边拐角在源网格内仍有四个完全同向的重复三角形，均使用同一铜材质。[前厅实拍](../evidence/D189-phase2-ring/2026-11-27-R7前厅防闪烁同步/cursor-r7/casino-wide-3.jpg) · [横桥实拍](../evidence/D189-phase2-ring/2026-11-27-R7前厅防闪烁同步/cursor-r7/bridge-front-3.jpg) · [宣传封面](../Deliverables/AFTERIMAGE-项目宣传封面.png)

八个机位各做五次横移取样。运行时确认前厅替换 114 个旧渲染对象，全场合计 187 个，仍可绘制的旧对象为 0；五处 Step 1 高模在场，液面与玻璃顺序分别为 10 和 20。重新载入后键盘实际移动 0.47 米，运行时碰撞 283/283，复测错误为 0。采样时约 1 FPS，本轮未通过流畅度验收。[八机位同角度对照](../evidence/D189-phase2-ring/2026-11-27-R7前厅防闪烁同步/前厅八机位实拍对照.jpg) · [重载行走记录](../evidence/D189-phase2-ring/2026-11-27-R7前厅防闪烁同步/walk-retry/motion.json)

## 2026-11-27 · R7 稳态低帧诊断

在 Apple M5 Pro、48 GiB、Chrome Metal 上复测 64833 的 R7（发行清单前缀 aa1cfa8a）。默认采样窗口 1280×720，实读初始内部附件 1920×1080，抗锯齿 TAA。等待正式首帧后，每组取约 12 秒的渲染 Worker 呈现纹理间隔并对照引擎 HUD。玻璃安装逻辑 pdr-glass-guards.ts 每次 tick 全量调用 assets.read，拿到资产私有快照后才检查所等待的部件。等待清单一直含已退役的 STAIR_E、STAIR_W、RAIL_DECK_SOUTH 和 RAIL_BRIDGE_NORTH。默认前厅 Worker 的 65,805 个 V8 样本中，35,681 个属垃圾回收，12,323 个在该玻璃安装调用栈内。主页面线程空闲样本占 98.4%。

独立窗口单独暂停这条尚未完成的重试。前厅原样→暂停→恢复→再暂停依次为 1.63、7.75、1.45、7.86 FPS；环廊原样 2.02，暂停后 8.72 FPS。环廊截图保留同机位灯带、玻璃、浮雕和 283/283 碰撞。正式发行和作者工程未改。正式修复应在本版场景装配完成后一次性处理仍在使用的玻璃与门材质，以网格句柄去重，防止已退役/缺失部件把扫描带入逐帧循环。永久跳过整个材质安装会遗漏仍使用的材质。

前厅原始状态单独关闭阴影 1.64 FPS，灯光面板全部关闭 1.76 FPS；同轮前后默认 1.46、1.61 FPS。冻结重复读取后，原画质约 7.8，低档雾 8.45，关闭雾 8.95；继续缩小窗口至 640×360（画布 960×540）后为 13.73 FPS。尺寸切换后画质面板内部附件读数仍保留旧值，故缩窗数据仅注明实际画布尺寸。前厅截获 74 个渲染/计算阶段，transmission-forward 单个阶段记录 351 次绘制调用；GPU 阶段可能重叠，未将各阶段时间直接累加来归因。环廊资产按源网格计 3,646,286 三角形，按节点实例计 3,962,558，两者均不能直接代表逐帧提交量。[同机位分组数据](../evidence/D189-phase2-ring/2026-11-27-R7帧率诊断/frame-rates.json) · [Worker 采样](../evidence/D189-phase2-ring/2026-11-27-R7帧率诊断/cpu-sample-summary.json) · [环廊原始实拍](../evidence/D189-phase2-ring/2026-11-27-R7帧率诊断/r7-gallery-ab-original.jpg) · [暂停重试后](../evidence/D189-phase2-ring/2026-11-27-R7帧率诊断/r7-gallery-ab-paused.jpg)

## 2026-11-27 · R7 护栏逐帧卡顿修复

原 R7 前厅和环廊装配完成后，旧护栏安装器仍在等四个已拆除的部件。修复版在清退旧模型后一次绑定存续的 WB015 护栏、观察窗和门玻璃，共 11 个对象、11 个网格，运行时待处理数归零。类型检查及 24 套 54 项场景测试通过。ForgeaX 0.5.1 本地发行清单前缀 eeb5790b，251 个文件全部校验通过，94 个资源束与原 R7 相同。默认主厅启动器已切换，原 R7 可回退。

同机、同画质、串行启动 Chrome Metal，游戏画布 1920×1080，169 盏灯，TAA、SSR、雾、阴影和 Bloom 开启。以前台渲染 Worker 的实际呈现间隔采样约 12 秒。前厅 1.86 → 8.35 FPS（4.49 倍），环廊 2.07 → 9.47 FPS（4.57 倍）。碰撞 283/283，键盘行走 0.47 米，187 个退役对象仍可绘制数为 0，五处高模替换在场。三处独立静态对照通过，未逐间核验 VIP 或覆盖动态闪烁。仍低于 30 FPS。前厅单关 SSR 8.08 FPS、恢复后 7.94 FPS；透射阶段采样仍有 351 次绘制。下一轮优先用同机位单独测量视野外玻璃、封闭区域提交的实际代价。[同机位前后数据](../evidence/D189-phase2-ring/2026-11-27-R7护栏性能修复/comparison.json) · [新版护栏实拍](../evidence/D189-phase2-ring/2026-11-27-R7护栏性能修复/foyer-rail.jpg) · [发行文件校验](../evidence/D189-phase2-ring/2026-11-27-R7护栏性能修复/dist-verified.json)

## 2026-11-27 · R7 玻璃缓存修复后，前厅与后廊性能对照

在清单前缀 `eeb5790b` 的本地修复版上，以 Chrome Metal 渲染线程取呈现纹理的间隔计帧，引擎 HUD 交叉核对。全部干预均在隔离预览内，正式包和启动器沿用上条记录。每组保持机位和窗口，切换条件后约采样九秒；不同组基线存在漂移。

- 赌桌和后廊各连续三帧，351 条透射绘制命令中，分别只有 1 条和 4 条在遮挡查询中有通过的样本。暂时跳过这些命令，赌桌从邻近对照 6.37 到 6.35 FPS，后廊从 8.90 到 9.12。该试验仍有渲染准备及背景纹理成本。隐藏 225 个包厢内装网格后实发透射命令降为 317，未观察到稳定的整帧提升。
- 在实时回读相机位置的赌桌机位，169 个启用的灯光面板条目中，关闭 38 盏指定包厢及远段走廊灯为 6.74 FPS，按预设视锥关闭 90 盏为 6.99。原样 7.20，恢复 6.40。单关 67 盏面光为 10.93，关闭可映射的 141 盏直射灯为 13.07。后廊全关面光为 9.81，前后原样 7.77 和 8.44。关灯为诊断条件。赌桌关闭阴影 6.95，恢复 6.49；低档雾 6.69，恢复高档 6.49。打开动态分辨率后该采样终点回读仍为 1920×1080。
- 1280×720 CSS 窗口和 TAA 下，后廊 1920×1080 的起止对照为 9.79、13.02 FPS，1600×900 两轮 15.17、15.31，1280×720 为 17.51。赌桌对应为 7.13、6.45，7.40、8.19，以及 10.16。后廊首次尺寸切换后相机位置改变，该组废弃；有效后廊试验每次切换后重新定位并回读。首轮灯光试验亦有一次启动在舞台朝向，单列记录。下一步优先局部受光及可选采样档，移动中的细线闪烁、进出门时亮度连续性仍待验收。[逐组原始数据索引及统计](../evidence/D189-phase2-ring/2026-11-27-R7透射与分区实测/comparison.json)

赌桌面光按实际覆盖范围进一步隔离。五次取样均锁定同一相机，过程中修正位置次数为零。关闭 3 盏赌场局部补光，原样 9.51 → 10.98 → 恢复 9.98 FPS。关闭 5 盏范围至少 10 米的面光，9.98 → 11.68 → 恢复 10.01 FPS。中央固定区域的 8 位灰度均值原样为 81.38，两项分别降为 60.09、63.62，围座、地毯及墙面各有光感损失。两组独立测试，收益不能相加。下一轮候选为收紧大范围灯的覆盖并复核反光，或将固定墙面与地台的漫反射烘焙后保留实时材质高光。[赌桌同机位灯光对照](../evidence/D189-phase2-ring/2026-11-27-R7透射与分区实测/赌桌同机位灯光对照.jpg)

## 2026-11-27 · R7 平衡档发行与远景简化试验

本地主厅启动器已切换至 `dist-original-hall-sapphire-r7-perf2`（清单前缀 `4d985bef`）。平衡档控制场景像素预算，同包支持 `sampling=high`。以 Chrome 1280×720 窗口在同机位依次测高清、平衡、高清的 Worker 呈现间隔。前厅为 7.95 / 8.47 / 7.91 FPS，后廊为 8.77 / 10.43 / 8.75 FPS。独立对照 20 张图片，地毯、浮雕细纹稍柔；本轮未覆盖高速转身的动态闪烁。再次打开后第一人称实走 0.65 米，碰撞 283/283，浏览器报错 0。251 个发行文件校验通过，94 个资源束与 perf1 一致，24 套 55 项自动化测试通过。原 perf1 可回退。

单因素试验涉及灯照距、阴影图、舞池雾更新、反射与环境遮蔽。放宽动态远景筛选后处理 251/255 个候选，对比原来的 44/133，前厅仍为 7.93 FPS。灯槽由 28 减至 15 的试验待全廊光照验收。两者均未并入默认场景。五件独立远景候选已完成逐材质几何抽查，含 7,548 面的内门。4,270 面地毯因包边缺失被淘汰。后续优先验证内门、卡座的引擎内距离切换，以及静态漫反射对赌桌面光开销的替代效果。[实机测量、资产审计与各试验的去留](../evidence/D189-phase2-ring/2026-11-27-R7平衡档与优化复验/优化复验.md)
