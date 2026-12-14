## v56 · GLB 更新后复核纹理编码（2026-12-14）

ForgeaX 0.6.0，WebGPU storage。v55 的 D189-Hall-Fittings 和 PDR-R8-Bar-Stool 侧文件有显式 UASTC 及 mip 设置，吧凳当时不含贴图。D189-Stage-Side-Booth 和 PDR-Step2-Sapphire-Foyer 未配置这两项。v55 四包实际交付 24 张 UASTC 和 38 张 RGBA8。更新四个 GLB 并导入后，v56c 四份侧文件均缺少 `importSettings.compressionMode` 与 `mipmap`。网格 GUID 仍有效，类型检查也不报错。此时增加了 29 张贴图，发行中 91 张全部为 RGBA8 并在运行时生成 mip。此样本不能断定所有导入路径都会复现。

建议引擎在重导入时保留已有的显式项目选项，或在改变时列出差异。v56 系列已停用，v56d 构建已中止。v57 从 v55 的原始包出发，只替换六个网格的几何数据。导入后用 [四资产检查](../art-source/pdr-v57/check_import.py) 恢复 UASTC 和预生成 mip，运行 [Vitest 回归测试](../assets/__tests__/pdr-detail-budgets.test.ts)。[发行检查](../art-source/pdr-v57/verify_dist.mjs) 解包复核了 200 个子资产标识和 62 张纹理，实际均为 UASTC 和预生成 mip。引擎核心未改动。图像数量、纹理编码和几何在实验中同时改变，不足以推算任一项对 GC 的单独贡献。

## R8 · 后轮盘的 SMAA、阴影与水面逐帧分配（2026-11-30）

在同机位约 12.6 秒的独立内存采样中，以正式 JS 文件摘要和堆栈位置核对了三个函数。图重建重复解码 SMAA 固定表，阴影绘制逐次计算相同的变体，水面泡沫流程对没有水面接收者的视图也展开绘制清单。项目适配器复用私有解码数据，按实际有效裁切掩码及变体区分阴影结果，将标准绘制清单的复制推迟到确有水面行需要匹配时。按三处路径合计的估计分配速率由 12.76 降至 1.41 MB/s。检查具体引擎路径和 GPU 结果后再上游合并，验证自定义迭代器、水面即时出现、设备重建时的纹理上传和动态裁切。[原始分配及正式包对照](../../../../../../Cyberpunk/evidence/D189-phase2-ring/2026-11-30-R8逐帧分配修复/实机验收.md)

## R8 · ForgeaX 0.5.1 的重复渲染准备（2026-11-30）

在 Apple Metal 3 上运行 PDR 默认版，主厅和后轮盘两个采样窗分别呈现 75 和 60 帧，两处每帧都重建渲染图。平面反射捕获槽和探针工作项确实变化，图中的物理资源绑定需要跟随变化。另有相同的场景资格标识两次进入结构签名，约 1858 行的清单在两处展开使整键超过 440 万字符。项目测试保留原资格记录，用有界的全串相等映射生成内部编号。开发者查看重建原因时，编号指向资格变化，原始资格仍可从场景资格对象读取。[实机定位](../../../../../../Cyberpunk/evidence/D189-phase2-ring/2026-11-28-R8等画质性能/当前版本瓶颈实测.md)

新建渲染图也为同一主视图绘制阶段创建新的请求对象。项目第二个实验按全部八个原生字段和同图出现次序识别标准请求，从每视图已有的绘制阶段缓存读取对应项。每帧继续执行原生队列更新和提交。摄像机回调、自定义选择器、捕获及未识别字段走原路径。原始请求、图内查找、附着纹理及 GPU 资源生命周期均由原生实现管理。[对照条件与测量记录](../../../../../../Cyberpunk/evidence/D189-phase2-ring/2026-11-30-R8十帧复验/)

## D115 最终有限结果（2026-11-09）

最终07a7导出沿原scene身份，19keys/15shared GUID稳定，source空间及8张新Engine图有限通过；HTML85e161ff/playerae7ba90c/raw041b97ce，实际HTTP启动/输入/reload成功。13项既有场景/灯光/湿/控制不变。早期7–8与旧预览关闭后延长10/12保留，未证全性能或根因；用户自然视口12–24。低斜pose今在毯内只签纤维，桥图前景遮挡，不借参数签完整鼻边/全馆光学。RHI无新tape，下面导出/operation history/retired overrides过程保留；没有SDK新修改。

## D115 连续一楼地毯接入中（2026-11-09）

Blender源79810818/最终GLB07a7fab4产生左右2连续翼，原13块ground rugs已退役，4VIP/8节点保留。作者场景仍沿用PDR_Carpets_D113与Scene GUID。D114已发现的重导入retired sourceOverrides缺口仍在：本轮正式import后检查新subAssets，保存侧文件，只删26条与冻结基线逐值一致、仅materialSlots且已退役的地面网格声明，再正式reimport；保15共同source-key/GUID（上层8+公共7）。这是已知生产者问题的项目数据修正，不是新package失败、SDK全局修复或换工程。首import因忘指定可写operation history目录返回operation-history-write-failed；按明确hint设当前工程operations后同一命令成功，失败JSON保留。首导出d625的2个上层TANGENT scalar数值差已按冻结4223原值仅回填5bytes，首导出/诊断/可重复脚本保留；source与新地面其余字节未变，首候选package主动取消exit130不当运行失败。独立核实BAR_COUNTER_L三角808–811为12mm金属框脚，在固定柜脚局部压毯0.000297㎡，非通路/墙柱侵占，不声称绝对零交。最终运行/图审状态见D115-receipt与项目PROGRESS。

## D114 最终有限验证范围（2026-11-09）

柔边R2真实源573d3251/GLB4223cc08已正式import（41keys/GUID稳定），package6b0ded08/playera6aa50e8/raw e1f074e3。6张原生图无console/page错误，独立确认覆盖/花纹/密实短绒/圆角渐薄边及灯带OFF受光响应；不是逐毛发/全光学/全动态回归。实际最终HTML在HTTP IAB首启/W900/兼容环视/reload再进入/W650/再环视观察成功，193/193；直接fileD114未观测，未绕过先前URL策略。没有新增SDK改动。原三GLB/32灯/控制/干湿域/后处理保持。下面保留首包unknown-source-key失败及元数据修正，不能称SDK全局缺陷已修。

## D114 实际glTF重导入残留失效网格引用（2026-11-09）

新地毯保Scene/材质/图像GUID，但旧18模板网格变为34个有独立绒面网格；正式asset import保留已删除source-key的旧sourceOverrides，后project package报pack-malformed-meta/unknown-source-key。安装engine-gltf/src/parse-gltf.ts在toAssetPack直接spread旧overrides后生成新网格，未剔除已退役键。未改SDK。保存失败meta/包日志；只移除与D113基线逐值一致、仅含materialSlots且已无subAsset的18条失效声明，保所有现存GUID/新声明/用户自定义值，再正式import得到34条有效声明。记录D114-stale-overrides-repair。不是改构建输出或换引擎逃避；生产者缺口保留，当前项目作者数据修正后继续构建。

## D113 最终有限交付与UI边界（2026-11-09）

正式package af425c06/raw d8a44534/player1b672502，四房/吧台/桌椅+2OFF实图共8，独立有限通过顶灯/照射与干燥地毯分区。细纤维和遮挡VIP毯面不算通过。原三GLB/湿地/后处理/人体控制不变。实际file首启/W/兼容环视成功；Escape+CmdR后AX30s超时、一次重新绑定仍30s；库存恢复后页面连接器file协议被策略拒绝，停止该观察、不绕过，重载待验（D113-html-ui.json）。不是Engine已崩溃的证据，也不是重载通过。RHI仍无tape。当前8张正常图与failed书签/assetRoot/启动证据分开；不把textWitness500字截断JSON当引擎错误。第一次地毯bar采集受本机listen EPERM阻止，改为获批准的本机浏览器进程后成功；原工具输出在对话，bar运行日志随后由成功运行替换。

D113 actual first vip-w1 capture showed entrance. Inspection found HUD closed bookmark allowlist omitted new views though Engine registry/capture helper admitted them. Retained wrong-view image/HTML and interrupted next capture; no intended-room acceptance. Replaced duplicate HUD list with pure source registry shared by Engine/HUD, retained original saved9 cameras and bounded helper list. Diagnostics now expose applied observation bookmark. This is author routing, not evidence that fixed lights were rendered.

D113 formal package first failed pack-output-reference-missing for the actual carpetScene GUID. The project has an explicit forge.json.assetRoots allowlist; the new external .meta was missing there. Added only assets/PDR_Carpets_D113.glb.meta.json, preserved all existing roots/identity/GUIDs; retained failed build evidence. This was an author inventory omission, not invalid geometry or an Engine defect.

## D113 current investigation and repair

Actual before frame D113-before-upper-vip reproduced dark interior (old bookmark partly seat-occluded; new inspection poses based on actual CAM_VIP_*_IN translations). Source audit: four ceiling strips are shell slot13 WB015_M_OPAL_PINK_DIM, globally remapped to nontextured M_OPAL_PINK_DIM rose*.22, not an opaque/black emissive image. Only W2/E2 have native roomRects; W1/E1 missing. Match actual emitterbottom6.590m with source6.584m; no phantom height correction. Scoped repair uses four ceiling emitters only and reuses two old8cd plaque-bounce slots for missing roomRects; total32. No global exposure/ambient/Bloom change, no SDK edits.

RHI capture live-unreachable (old refused endpoint61598), officialstop cleared staleowner; one clean recorder start timedout, status starting->reloading with bridgefalse and changingrevision despite all16 frozen gameinputs exact. Officialstop completed, no tape/GPU-binding proof. Failed requests/status/hashproof retained in evidence/D113-rhi-*. No repeat recovery loop. Continue source-owner/material and actual native-frame comparisons.

Independent carpet spatial audit found4 table-rug/column intersections, retained firstsource, R2 notches requested; eastVIP6mm underlay requires explicit+6mm rug level adjustment, not wall intersection or architecture change. Asset not yet accepted. Prior notes below historical.

## D112 current closure - runnable iteration, style still partial

Six same-source native Engine captures passed with no fatal/console/page errors (raw2afe4bf4). New public Standard Surface runs; fine nativeUV0 tile data no longer baked into coarse world maps. R2 dark coated panels preserve geometry/identity. Actual wall light OFF and prior specular OFF support diffuse/light-band response; SSR OFF reduces identifiable floor reflections. Source4K/runtime2K profile fixed the reproduced1GiB content-budget failure without changing SDK/budget. Desktop singleHTML SHA4a5d2886 opened via file://, W movement and unlocked fallback mouse turn observed, then same-file reload/inputs repeated. Locked raw relative mouse motion not separately proved. This is not full industrial style acceptance: broad continuous mirror/purple wash and region variety remain; carpet researched but not produced. RHI recorder did not bridge/capture a tape, blocker retained. Prior candidate/pending notes below are historical, not current closure.

## D112 actual runtime budget failure and scoped repair

Native capture D112-tile-detail failed before any scene frame: AssetError asset-budget-exceeded. Formal cook had succeeded; that alone was not startup proof. Read-only cooked scene closure found 1046.184MiB texture body in main root, over default1GiB before meshes. Preserve 4K DCC source/library; runtime profile only downsamples four tiles base/normal to2K (renormalized normals), retainsORM2K and exactnames/materialparameters; saves384MiB decodedtexturebytes. Reimport/repackage/recheck pending. No SDK/budget changes. See artwork/D112-tile-repaint/runtime-profile.json and failed run.json.

# Game feedback

## 2026-10-27 — SDK launcher and pnpm 12
- Scope: local bootstrap tooling.
- Reproduction: SDK 0.4.18 launcher through Corepack 0.33.0 and 0.36.0 with pnpm 12.10.1.
- Expected: resolve the installed pnpm entry.
- Actual: Corepack attempted a missing bin/pnpm.cjs, while this pnpm release uses bin/pnpm.mjs.
- Evidence: /tmp/afterlife-sdk-init.log (first failure recorded during setup).
- Status: recovered using the SDK-supported direct pnpm invocation in an isolated toolchain PATH. No SDK files changed.


## 2026-10-27 — Lizzie V3 import and local playback

- Scope: pinned Engine/View/SDK 0.4.18; native glTF import, scene Pack, first-person Rapier controller, local fog and emissive circuits.
- Reproduction: build the current project, run the standalone browser preview, click the scene, move with WASD and ascend the right staircase.
- Expected/actual: V3 stage, water ribbon and usable two-storey layout load; actual native Chrome interaction reached the upper lounge. Pointer lock was observed true after a trusted click. Keyboard turning and walking were observed. Automated mouse dragging did not establish a mouse-look observation, so mouse-look visual behavior is not independently qualified by that action.
- Evidence: `artifacts/lizzie-v3/initial.png`, `artifacts/lizzie-v3/runtime` and `runtime.json`; dev verify revision `fd4b83d9-f2f8-45d9-9ab4-522ff7f364f2` passed with zero console/page errors in its hardware Chrome execution. That diagnostic dev execution was subsequently stopped. The delivered static preview at http://localhost:5173/ was separately tested in the user's Chrome tab, including traversal and refresh.
- Observed limits: roughly 18–27 FPS during traversal, depending on view and fog/light coverage. No measured optimization target was requested or qualified. Some upper room partitions/guardrails/small props are visual-only and need future collision refinement. Blender Cycles appearance is not identical to Engine tone mapping, punctual lighting and fog.
- Status: imported and locally playable; visual/performance/collision refinement remains. No Engine upgrade, Studio dependency or public deployment.

- Refresh follow-up: the delivered static Chrome tab reloaded and moved again with W; final page kept open in front.
- SDK guide discrepancy: the guide example `asset add` is absent from the pinned 0.4.18 command tree (`tool-command-not-found`); discovered and used `asset import --path` successfully. No runtime workaround was added.

2026-10-28 V4 import: gltf-accessor-type-mismatch at accessor 81 (23,512,856 vertices after stool subdivision). Runtime derivative now removes subdivision modifiers before export; user source untouched. Evidence: Cyberpunk/WorkBuddy_V4_Import_export.log.

2026-10-28 V4 startup: explicit standard-light-budget-exceeded (74 > 32) in pinned Engine Standard profile. Runtime derivative consolidates illumination to 30 authored local lights while preserving all emissive fixtures. Initial failure: /tmp/v4-start.json. User source unchanged.

## 2026-10-28 — WorkBuddy V4 local delivery

- Recovered import and startup: final derivative is 31 material batches, six baked maps and 30 local lights. Existing native FPS, atmosphere and neon owners retained. Original V4/V3 untouched.
- Engine 0.4.18 hardware Chrome dev verify passed at revision dde8d1fa-dcef-49d5-8245-26c46cd60da0, zero console/page errors; screenshot viewed. Evidence: artifacts/workbuddy-v4/dev-verify.json and runtime.png. Diagnostic execution then stopped.
- Delivered dist separately observed in user Chrome at http://localhost:5173/: walking and keyboard turning, trusted-click pointer lock true, 33-tread staircase ascent to +5.6 m upper lounge, then refresh and walking again. Screenshots: upper-lounge.png and playable.png. Browser tab retained. Approx. 28–42 FPS observed after diagnostic execution stopped, not a performance benchmark.
- Limits: Blender-to-Engine appearance differs, especially bloom, fog and light falloff; no claim of pixel matching. Water is a static imported surface. Small stools/foliage are visual-only. Mouse lock was observed; automated input did not independently qualify physical mouse-look behavior.
- Checks: 11 tests, typecheck, project check, asset verify and final production build passed. No public deployment or Engine upgrade.

2026-10-28 V5 static-preview reload: asset-dependency-failed for mesh 01a18078-9d28-7efe-9848-e2e68131dbd4. On existing preview process 75658, served body was 491964 bytes / sha256 ed2e07d25a2bfd2c5f31a4f990c694c95506cfdfbc74a7d2eb9d6bc4a312fad7, while current dist and manifest expected 735324 bytes / sha256 ae0e677153153451ca7f13080530fa83323cad9c1fc9e4a911051a33bd34a183. Restarted the confirmed project preview process after build; checking same URL again. Indicates stale served binary across in-place dist rebuild; no source asset deletion or Engine upgrade.

## 2026-10-28 — V5 grade, furniture and jump

- Scope: Camera output grade, local fog, emissive strength, V5 furniture, Space jump. Engine stays 0.4.18; no Studio, upgrade or publication.
- Exposure uses the real Camera columns (`exposureMode` 0 = manual, `exposure` multiplier) with Reinhard-extended tonemap. Grade lives in `assets/atmosphere/grade.ts`: exposure 1 → 0.68, bloomIntensity .24 → .11, bloomThreshold .9 → 1.6, bloomSmoothWidth .01 → .4, bloomRadius .62 → .22. The first-person plugin no longer sets its own bloomIntensity.
- Fog extinction Stage .022 → .0075, Dance .016 → .0055, Bar .009 → .0026, Upper .012 → .0038; albedo .88–.96 → .62–.74; emission reduced ~3×. Neon circuit gain 4 → 2.4; exported GLB emissive strength ×0.55 (neon 12 → 6.6).
- V5 source: `cyberpunk_bar_v5.blend` from untouched V4 (SHA-256 d65b6a24…) via `make_cyberpunk_bar_v5.py`. Export adapter reads V5; GLB sidecar unchanged; 30 lights, 6 baked maps, 31 batches, 562,765 vertices, 215 colliders.
- Checks: 21 tests, typecheck, project check, asset verify, production build passed. Fresh hardware headless `dev verify` revision 64e8a1ed-8e7d-40ee-bbc0-75d29576d5ca returned `verified: runtime`, zero console/page errors (artifacts/v5-tuning/dev-verify.png). A stale unreachable dev owner (live-configuration-conflict) was stopped first.
- Pending: user Chrome acceptance of appearance, jump feel and stair traversal on http://localhost:5173/.

2026-10-28 V5 delivered Chrome QA: restarted project preview now serves mesh body with matching 735324-byte length and manifest digest; static startup recovered. Observed reduced washout and visible floor joints/props, Space jump/landing/re-press, hold Space without automatic repeat, refresh and movement/jump, full ascent to upper lounge. Screenshots and exact observations: artifacts/v5-tuning/manual-qa.json, playable-ground.png, jump-air.png, upper-lounge-qa.png. Stair side rails are visual-only and walking off the narrow tread edge drops to ground; this was not changed by the requested furniture pass. Native dev verify passed; its diagnostic browser was stopped after verification.

## 2026-10-28 — V6 seating layout and field of view

- V6 authored in WorkBuddy against the supplied spatial-design board: 12 mixed social tables, three large front booths, grouped bar stools, reduced upper seating. Source V4/V5 unchanged. Runtime asset identity retained.
- Corrected Camera.fov interpretation: it is vertical. Previous 84-degree vertical lens made furniture appear smaller; lens.ts keeps 84 degrees horizontally with actual aspect conversion. Capsule/eye height unchanged.
- WorkBuddy native startup was blocked by its brokered file policy during DDC head overwrite (commit-failed/source-package-ddc-failed). Narrow generated-cache permissions were approved in its UI, but a subsequent session remained starting without bridge. After stopping that task and its stale owner, the independent local CLI started hardware Chrome and dev verify passed, zero console/page errors, revision 6e7ebe1a-7507-41ae-b043-a5a48b8ee862. Evidence: artifacts/v6-layout/dev-start-qa.json, dev-verify-qa.json and runtime-qa.png. Earlier failed WorkBuddy reports remain alongside for traceability. No Engine or SDK source was changed.
- Project preview was restarted against final dist to avoid the previously observed stale body cache. User Chrome separately loaded and walked the updated layout, inspected adult-scale table/chair relationships and traversed social seating to the dance-floor edge. Screenshot: social-qa.png. Diagnostic private browser then stopped. This is functional/visual acceptance, not a performance benchmark.

V6 final static reload follow-up: user Chrome refreshed successfully, walked back into the new social seating and Space jump remained functional. Final screenshot: artifacts/v6-layout/social-final.png. Manual observations: manual-qa.json.

## 2026-10-28 — V6 layout / V7 furniture mass and scale calibration

- V6 (`make_cyberpunk_bar_v6.py` → `cyberpunk_bar_v6.blend`): board-based layout, 12 social tables, 3 booth islands, 27 grouped bar stools, 3 lounge groups. V7 (`make_cyberpunk_bar_v7.py` → `cyberpunk_bar_v7.blend`) keeps V6 counts/positions and rebuilds every piece heavier (four-top 1.70 × 0.95 × 0.75 m, chair 0.56 × 0.54, seat 0.47, overall 1.06 m; booth table 2.8 × 1.2 m; sofa 2.6 m). Export adapter reads V7 and strips `15_Calibration`.
- Lens finding: Camera.fov is vertical; V4–V5 used 84° vertical ≈ 116° horizontal at 16:9. `assets/player/lens.ts` now keeps 84° horizontal (≈ 53.7° vertical). GLB check: 61 root nodes, no hierarchy, all unit scale except Plant_Leaf Y 1.25.
- Runtime calibration (off by default): KeyC toggles 1 m ruler + 1.75 m adult at R4a; Digit1/Digit2 stand 1 m / 2 m from its near edge under normal gravity; read `afterlife.calibration` reports live fov, aspect, eye height and world scale. Runtime values are not yet measured.
- Checks: 43 tests, typecheck, asset verify, build passed; sidecar unchanged; 30 lights, 6 maps, 31 batches. Native `dev verify` blocked earlier by a DDC rename refused by the WorkBuddy file policy (`commit-failed`); user runs native verification and Chrome acceptance.

## 2026-10-28 — V7 actual first-person scale and aspect correction

- WorkBuddy rebuilt furniture volume against an adult-scale reference, preserving V6 counts and main layout. Calibrator supplies 1/2 m player presets, ruler and adult; hidden by default. Initial adult placement was outside the camera view; moved to the far-right side and tested for visibility and capsule clearance before runtime acceptance.
- Actual native measurement initially found autoAspect false, Camera.aspect fixed 1.77777779 while the canvas was non-16:9. Unit X/Z world scale was already about one and eye height about 1.60 m. This camera configuration compressed the image horizontally; enabled autoAspect and real drawing-buffer aspect without changing the target horizontal lens.
- Final measurement: autoAspect true; Camera.aspect 1.362608075 vs drawingBufferAspect 1.362608117; horizontal FOV 83.999996 degrees; eye 1.5999996 m above floor; 31 imported mesh batches at X/Z scales about 1. Evidence: artifacts/v7-scale/runtime-scale-final.json.
- WorkBuddy's final build was blocked on a cumulative 1465-item deletion confirmation with insufficient per-item scope. That cleanup was canceled; source edits were retained. Standard project CLI build from the confirmed game root succeeded independently (build-final-qa.json). No global permission or security configuration was changed.
- Final hardware dev verify: dbcb9aa3-341b-452d-b077-403ca4658ce1, zero console/page errors, screenshot runtime-final.png viewed. Diagnostic browser stopped afterward. Final dist preview restarted at localhost:5173; actual user Chrome reload, 1/2 m calibration views, reference toggle-off, walking and Space jump observed. Screenshots first-person-1m-final.png, first-person-2m-final.png and first-person-clean-final.png. Normal view kept open. This is scale/functional verification, not photoreal-material or performance acceptance.


## 2026-10-28 — Historical runtime probe: complete Renderer inspection is not CLI-serializable

- Scope: installed Engine/SDK0.4.18, existing afterlife-engine/WorkBuddy V7 historical scene, hardware headless WebGPU with Engine/Render Workers. This is interface evidence, not new PDR or art acceptance.
- Reproduction: from this game root and the pinned local toolchain, start an owned dev session, read its actual revision, then run `pnpm exec forgeax dev eval --revision <current-revision> --code 'return await execution.inspectRenderer();' --timeout-ms 10000 --json`. The App README explicitly documents this Worker inspection entry. Probe revision: `94e99ef4-223f-4cf3-ad7c-19cbb3f933c7` (now stopped; do not reuse it).
- Expected: the documented complete detached RenderInspection Result can cross the CLI JSON response, or a precise bounded unsupported-field diagnostic identifies the nonserializable subject.
- Actual: CLI exit1, `script-result-unserializable`, expected "the live DevKit service to accept the request", hint to return plain JSON and omit cyclic values/BigInt/functions/handles. Exact nonserializable field/root cause has not been isolated. Direct renderer root was absent in Engine Worker eval; this was resolved through the documented `execution.inspectRenderer()` route, not by changing Worker topology.
- Supported read-only observation workaround: call the same execution inspection API, select actual existing facts, JSON.stringify that subset inside eval, and return the resulting string. Selected profile/capability/shadow/SSR/volume/probe/Bloom/output fields succeeded; this is explicitly a subset, not complete-inspection success. Function omission/BigInt conversion is disclosed in the retained script.
- Evidence: project-level `../../evidence/engine-runtime-probe/worker-renderer-inspect.json` (failure), `worker-renderer-summary.json`, `worker-renderer-features.json` and read-worker-renderer*.js (actual calls), `runtime-probe-summary.json`. Screenshot `historical-engine-probe.png` was viewed; frame1519,1280×720,console0/page0,fatalnull. These paths are relative to the game root, not this docs directory.
- Status: open tooling serialization issue; selected-field read recovered. No Engine/core/source/asset modification, installation, upgrade or speculative bug fix. Full result remains unqualified; no performance or new-design acceptance inferred.

## 2026-10-28 — Historical runtime probe: caller startup budget expired before owner became ready

- Scope: persistent DevKit startup and external caller observation budget on the same historical game/toolchain. The initial `dev status` was stopped; no other active session was replaced.
- Reproduction: run `pnpm exec forgeax dev start --headless true --backend hardware --json` under an external Python `subprocess.run(..., timeout=60, capture_output=True)` wrapper. The start schema has no startup-timeout argument;60s was the observer budget, not an invented CLI parameter.
- Expected: caller receives a completed startup response within its chosen budget, or can determine the actual persistent owner state after the observer wait ends.
- Actual order: start began2026-10-28T07:41:57.528524Z; the60s wrapper expired without stdout/stderr. One subsequent `dev status` returned ready with revision `94e99ef4-223f-4cf3-ad7c-19cbb3f933c7`, hardware/WebGPU, healthy world and frame3. No second start was issued. Exact ready timestamp and startup root cause were not measured; this is observed startup latency/caller-budget behavior, not a proven engine-startup defect.
- Later observations: original owner served real screenshot and read-only Worker inspection; after evidence collection, `dev stop` succeeded and final status returned stopped. The diagnostic URL is no longer handed over as a live preview.
- Evidence: game-root-relative `../../evidence/engine-runtime-probe/dev-status.json`, `help-dev-start.json`, `dev-start-hardware.json`, `status-during-start.json`, `status-before-stop.json`, `dev-stop.json`, `status-after-stop.json`.
- Status: safely recovered by status inspection of the existing owner; startup timing cause remains uninvestigated. Future callers should retain timeout evidence and inspect status before retrying or replacing an owner. No blind retry, upgrade or author change was made.

## 2026-10-28 完整 v2 首次运行资源容量失败
- 复现：原生 `forgeax dev start --headless false --backend hardware --rhi-capture true`，加载1261 mesh的Cyberpunk_PDR_v2.glb。
- 实际：backend构建完成，但scene加载抛出 `AssetError asset-budget-exceeded / available dependency capacity`，未产生有效v2引擎画面。默认maxDependencies=1024（assets-runtime AssetRecords）。
- 证据：../../evidence/runtime-integration/engine/first-start-failure.json及dev-start.json。
- 处理：保留原导出及错误，尝试无损网格资源去重；不修改Engine核心。状态：修复验证中。

- 第二轮：去重342mesh后通过资源容量加载，但Scene实例化因SpotLight.range非有限f32失败。导出GLB无range，原生导入未提供可实例化有限值。原始错误保存在../../evidence/runtime-integration/engine/dev-start-dedup.json。运行专用副本按已有源source_range_m填有限范围，并采用源intensity_cd_candidate，32灯不变；原始导出保留。

- 后续原生private-browser载体曾ready后App进入stopped，dev capture/eval返回app-not-started，原因尚未确认；独立IAB相同工程实际渲染和数字1–9切换成功。View旧编辑目标在源热更新时实际显示host-assembly-invalid: one unambiguous project host binding（chunk-O7QEAHSA hotUpdate）。不把通用device-lost提示当GPU丢失确证，不修改SDK核心。

- View已原生打开完整scene资源且实际显示视口/前1000个实体，证据view-editor-loaded.png。点击Load more后原装UI请求scene.tree.get携带revision字符串2349，但contribution要求integer，错误$.revision: expected integer；保留AX证据。使用原生CLI显式整数分页查询，不改SDK。


## 2026-10-29 scale calibration reload during authoring
Native live file watcher attempted compilation while Pack/forge.json/import membership were being updated. Actual plugin-bootstrap-failed reports source changed during plugin compilation, membership changed, and forge.json SHA mismatch. Evidence: Cyberpunk/evidence/scale-calibration/engine/reload-before-build-failure.log. Recovery: stop original live owner, finish author/import transactions, then fresh native dev start. No SDK changes. Acceptance pending fresh execution.


## 2026-10-29 glTF reimport orphaned source overrides
Reimporting a changed deduplicated mesh inventory under the same external source returned ok, but subsequent startup failed pack-malformed-meta with ajvErrors unknown-source-key. Native-generated sourceOverrides still referenced old mesh keys absent from refreshed descriptors. Evidence: evidence/scale-calibration/engine/invalid-reimport.meta.json and invalid-reimport.log. Archived source+sidecar intact outside assetRoots under .assetlib/staging/scale-invalid-reimport; recovery uses fresh versioned source names and native imports. No hand-edit of sidecar or SDK.


## 2026-10-29 scale derivative lighting unit regression
Actual before-verify.png and camera suite show gross overexposure. Compared lights by exact name: new Blender exporter KHR values BK-01=5163.38 vs prior runtime candidate49, BS-01=11413.8 vs10.4, BT-01=1195.73 vs2.2. These are different units, not geometry scale. Restore prior verified candidate intensities by name in both comparison GLBs; keep source ranges. Do not grade around the error. Failed pixels preserved separately; corrected runtime verification pending.


## 2026-10-29 FPS navigation / multi-client observations

ForgeaX 0.4.18 hardware backend with RHI capture: native verify and diagnostic jump succeeded. Opening the live URL in Chrome alongside the CLI/private client was followed by repeated live-revision-stale on status/eval (surface-observation, keyboard-navigation, surface2-observation in ../../../evidence/first-person-navigation/engine). Expected stable revision or explicit target selection; actual world/revision changed. Correlation observed, cause unconfirmed. Chrome AX reports about6GB; actual screenshots18–21FPS and transient2FPS. No SDK changes. Open performance/bridge issue. Independent native UI keyboard screenshots verify visible navigation, not telemetry readback.

## 2026-10-29 underground v3 R1 native backend cold-build timeout
Frozen Gemini GLB04bf100c (55MB,489mesh/36material/56textures) imported via native authority. New observer typecheck passes; existing2Spot shadow requests and no newPoint/Spot. Native dev start fails live-not-ready: live project backend build timed out after owner300000ms bound (source live-dev.ts1083); no browser/frame and no render acceptance. Exact start JSON and startup-timeout-r1.log under evidence/art-direction-v3/engine. Standalone native project build selected to diagnose/warm the asset closure without bypassing startup gate. No SDK edit or raised timeout.


## 2026-10-29 collision adoption readiness (consumer fix)
Initial physical-navigation run attached colliders immediately after scene instantiation, when imported MeshFilter handles were still zero. Runtime readCollision reported requested/admitted=0; controller fell below ground. Startup/render verify passed but interaction failed: it was not accepted. Evidence: ../../../evidence/physical-navigation/engine/{collision-roster,query-source}.json. Fix in consumer observer: retain all expected solid mesh entities, attach when their managed Mesh refs are readable, and freeze KCC movement until every body is admitted. No Engine/SDK edits. Revalidation pending at this entry.

Collision diagnosis correction: the ECS query iterator reuses a borrowed row facade (ECS README Rows/iteration). Array.from(query) retained only the final row, causing the first zero-admission attempt and the later one-admission attempt. Evidence deferred-roster collision-roster.json: expected1834,pending1833,admitted1; the initial zero count alone did not prove global mesh async readiness. Consumer fixed to Array.from(query,row=>copied entity/name/handle). Managed reference readiness and the exact source-name coverage gate are retained as separate checks. Initial guard failure Incomplete imported collision roster:0 retained in start-readiness-fix.json; deferred-roster run froze navigation safely while incomplete. Final native retest pending.

Final collision fix verified:1834/1834 static mesh bodies; actual wall/chair block,0/2.6/5.2m main stairs up/down, both stage stairs1.1m, ground/tread jump landing. Immutable GLB unchanged;71 furniture world dimensions unchanged. Native final verify7346b66a/console0/page0. IAB W3C pointer lock returned UnknownError; consumer now supports click-to-look/Escape release without requiring native lock. IAB final reload and actual input screenshots confirm this fallback, not successful W3C lock. Lock warning evidence ../../../evidence/physical-navigation/iab-pointer-lock-warning.json. Input issue worked around; host native pointer-lock issue remains open. Render resolutionScale caps internal rendering1920x1080 without changing viewport/FOV.

2026-10-29 movement report follow-up: current IAB59686 remained rendering at about120FPS. Click canvas, physical S1200ms then A600/D600ms produced visible backward/strafe in actual user tab. No reset/reload/source change used. Initial near-bar view may block forward; prior focus state not reconstructable, so exact original trigger unconfirmed. Restored to aisle and released look with Escape. Evidence ../../../evidence/movement-stall/{before,after-backward,after-left,restored}.png. CLI status waiting and live-app-bridge-unavailable: private verifier browser had closed; does not establish IAB failure. CUA old mixed-browser binding browser.user unavailable recovered by REPL reset and same tab12 binding.

2026-10-29 entrance spawn and persistent HUD: frontend root4324f55b-d8bd-5e7b-a161-308f7656a06b, explicit ui producer01cf39db-5c41-4350-ba15-165fa6f1705e. CLI help asset add absent and asset import rejected.ui.html(source-package-importer-missing), while existing SDK template explicitly supports ui meta producer. Adopted that same handwritten author sidecar; actual native cook/load/mount succeeded. No SDK changes. Real canvas focus/visibility and source acknowledgement drive keyboard gate and HUD; source clears motion on lost focus. Five targeted tests/typecheck and native verifyf983cf79 console0/page0 passed. Actual IAB reload,click/W,jump,Tab loss of focus,fixed camera status andR entrance restore captured under ../../../evidence/spawn-hud. Existing source GLB/layout unchanged.


## 2026-10-29 native RHI replay provider unavailable (art010 baseline)
Native rhi capture and summary succeeded for the running R4 source (806716ee, frame19729; 4114 commands/36 passes/885 resources). Native rhi inspect --work-index 859 --fields '["pipeline","bindings"]' failed with replay-backend-unavailable: installed portable SDK lacks engine-dawn-node/dist/native/darwin-arm64/dawn.node. Evidence: ../../../evidence/art-refinement-010/rhi-transmission-structure.json and corresponding command JSON. No SDK/native addon rebuild or engine-core change attempted. This does not establish a live renderer defect or optical acceptance. Tape summary reports three unseeded resources, so replay pixels cannot be treated as complete evidence. Continue actual native live screenshots, material admission and controlled light A/B; transmission/refraction remain unverified until those checks. The original capture and failure are retained.

2026-10-29 art010 read-only baseline material preview: native asset material preview --guid 01a1860a-3440-7818-9d8f-897680ddf1bb --size512 failed tool-preview-timeout after owner120000ms. Evidence ../../../evidence/art-refinement-010/baseline-liquid-material-preview.json; no producer change or blind retry. Existing live IAB still rendered before/after this attempt. Native dev capture also returned live-instance-changed then, after fresh status inspection, live-revision-stale; exact responses retained under art-refinement-010/engine. Actual IAB baseline screenshots were recorded separately; these failures are not counted as optical or visual acceptance.

## 2026-10-29 v4 decoded-texture content budget failure
Native import of frozen61b734ba v4 GLB succeeded (574mesh/54material/84texture,712 inventory), but hardware dev start failed root app-execution-bootstrap-failed -> AssetError asset-budget-exceeded: available content bytes. Exact returned cause/stack preserved in ../../../evidence/art-refinement-010/engine/start-r5-optical-preview.json. No successful v4 runtime pixels at this point. AssetRecords default maxBytes is1GiB; actual GLB inspection finds80 embedded2048x2048 PNGs, estimated level0 RGBA8=1280MiB before geometry (old workingR4 has61 such images=976MiB). This is a decoded-content byte issue, distinct from1024 per-closure dependencies. Recovery selected: preserve full-resolution DCC/GLB, create an explicitly labelled runtime export profile keeping basecolor/emission2048 and resampling data-only normal/packedORM to1024 with normal-vector renormalization, then reimport and actually run. No SDK/core/budget-private-field edit or replacement AssetRegistry. Startup log also shows temporary frontend URLs replaced/closed; IAB connection-refused to63109 retained as failed observation, not scene evidence.

2026-10-29 v4 macro inspection: native dev camera set returned observer pose, but actual compositor still rendered explicit selected CAM09 CameraView; r6-liquid-off/on show VIP sofa, not bottles, so invalid optical evidence and retained as failure. Inference: custom explicit CameraView owns render selection independently of transient observer metadata. Added a consumer-owned fixed inspectAsset intent that selects an already imported camera/view and changes only its transient pose, preserving saved19 source poses. No SDK edit or renderer substitute. Actual macro revalidation pending. New runtime geometry wall/chair block, ground jump/landing and full stairs0/2.6/5.2 actual native solver probes passed under r6-physics.

## 2026-10-29 R7 macro inspection restart
Source-owned CameraView inspection pose added and typecheck passed; native start failed before readiness with `live-not-ready` / `live project backend build timed out`. Evidence: ../../evidence/art-refinement-010/engine/start-r7-macro.json and r7-recovery-status.json. No runtime acceptance from this attempt. Official dev stop then unchanged hardware/RHI-enabled restart R8 in progress; no SDK modification or deadline override. R6 actual nine captures and1995 admitted colliders remain previous-execution evidence.

R8 recovery succeeded with unchanged SDK/hardware policy, revision331435a2-0f9e-4e55-b8d0-982c750f1ddb, actual URL http://127.0.0.1:53168/. Native verify rendered2400x1766/errors0. Valid source-owned CameraView liquid off/on/oblique captures now obtained. They show different direct-light highlights/brightness, but most bottle interiors look milky gray and liquid boundaries are weak compared with paired Blender source; optical art acceptance is not passed. Off/on changes only existing BS lights(scale0/1), actual camera/exposure/state JSON retained. No assertion yet of a renderer bug/root cause. Existing `renderer.inspect()` eval fails because renderer is undefined in worker eval context; exact error r8-transmission-inspection.json retained. Do not work around with custom shaders or remove liquid geometry/optical parameters.

## 2026-10-30 新布局运行集成014 / 构建期间源变更（已定位，待稳定版复验）

Codex在首次场景启动成功后进行照明迁移，构建时又修复pdr-newlayout-lighting.ts类型读法，实际DevKit报plugin-bootstrap-failed，detail明确source changed during plugin compilation，expected ea9322a3 / actual2b472bda。属于本次作者改动时序，不归因SDK缺功能。保留Runtime_Integration_014/start-final.json和.forgeax/dev.log。现已固定源码，等待watcher重建/最终实际verify，不对失败执行签通过。另用户原PATH pnpm缺cache依赖，已采用项目既有forgeax-toolchain PATH，无升级SDK。


## 2026-10-30: full-scene RHI capture hang and alpha-mask white holes (unresolved)
Actual hardware runtime21799bb9 after recovery, asset c4f5dc68. CLI rhi capture on previous51aa runtime timed out100s, next eval live-eval-running; documented reload40s timed out then remainedstarting. devstop succeeded, same-source capturefalse start compiled~3min and rendered normally. Failed operations remain014/evidence/stair-rhi-timeout.txt and stair-before-pose*.json. No tape/GPU owner proof obtained; no core changes.
Native screenshot014/evidence/stair-through-before.png clearly reproduces white diamond holes through STAIR_W MASK material; probe0 screenshot unchanged. Actual handle172 M_LATTICE_STEEL alphaCutoff.5,alphaMode0,double-sided,no transmission/emission,texture171. Source uses parallel4mm alpha planes. Further alpha/depth and materials A/B required before fault attribution. User lighting complaint separate: all6 stage cones excluded deck;4 native direction/cone candidates actually rendered improved deck/monitor/backwall in stage-before vs stage-after-direction. Geometry/art remainsunaccepted; stage lamp-head articulation assignedDCC.


## 2026-10-30 R06 offline mist cache / live identity instability
Author added an actual Blender Mantaflow R06 3D-density sequence through public TextureAsset + VolumetricFog; typecheck passed. First live eval posed camera then returned script-result-unserializable; mutation may have succeeded, so it was not treated as rollback. Subsequent plain-read/verify calls failed live-revision-stale across423f0811/c798e5a4/080f2e70/824f723c, despite ready/healthy reports and no further Engine author edits. IAB scene was navigated toblank to reduce owners, but another operation stillstaled. SDK public source refreshBridgeStatus changes revision when worldIdentity changes; cause of replacement is not proven. No SDK edits. Documented devreload timed out60s; devstop succeeded. Evidence ../../Runtime_Integration_014/evidence/manta-r06-*.json. A new single-owner start follows currentD044 full-dance-floor density source batch; failed R06 exact-execution validation is not passed bytypecheck, Blender renders or earlier low-mist images.

Single-owner devstop/start recovery rendered D044 revision661774fb and verified2400x1766/errors0. This closes the transient blocked test setup, not the underlying world-owner cause or any fog art issue. UserD045 rejects the low2.4m layer/flat top; D044 rejected-low-layer.png preserved. Current source batch replaces it with approximately uniform-height 3D advected density bounds -.5..9m, beyond both roof candidates, broadens actual existing ceiling cones to78deg, and reduces failed R06 plume contribution. Pending new actual runtime/motion/upper views.

D045v2 author registration initially used non-existent World.setResource, caught bytypecheck-D045-flow-v2.log. This was an author API error, not an SDK feature failure. Stopped the compiling owner; read existing project and public World contract; corrected toinsertResource. New source uses two-octave advected3D value noise and source-owned bounded tuning resource. Previous D045native first version is independently rejected N01excess veil/N02weak motion; no art acceptance inferred fromtechnical verify.
# 2026-10-30 D047 local wet-floor / SSR integration

Pinned ForgeaX0.4.18; no SDK changes. Added only game-owned ground UV1/material adaptation and native camera ScreenSpaceReflection. First real runtime2986caf0 had SSR admitted/deferred/history stable with six SSR roster stages, two completed native reflection probes, actual fixed-pose dry/wet and SSR OFF/ON PNGs under ../../Runtime_Integration_014/evidence/D047-AB-*. Material maps were not AI images or stored mirror images. Coverage hit counts were null, not measured zero/positive.

Observed startup exceeded the client's100s wait while backend kept compiling; bounded status subsequently became ready at http://127.0.0.1:61879/ after roughly3min. Preserved client timeout; did not restart a healthy compilation. Earlier c468 runtime had repeated live-revision-stale with multiple observers, and IAB control reported browser.user unavailable. A fresh owner for the changed source had a stable revision for the whole six-frame AB sequence. This does not prove the general multiple-observer issue fixed.

Two early captures did not match the immediate inspection-pose readback; later reapplying the source pose produced the six correct main/low/side frames, independently viewed. Cause remains unconfirmed; no claim that verify, physics or SDK camera code is the root cause. Early mismatched frames are not accepted as fixed-pose evidence. First wet-film visual had overly periodic ripples; new game-owned material refinement awaits fresh runtime evidence. See project PROGRESS D047 for exact state and retained failures.



### 2026-10-30 D048二楼集成：已修复源登记与格式错误

Codex首次复用旧GLB Meta，但其source仍指向移出活动目录的R8，实际启动报pack-orphan-meta。已保存失败副本到Runtime_Integration_014/D048-failed-import，改用正式asset import建立新GUID闭包。导入器进一步真实拦截WB的specularColorFactor=1.1以及两个匿名sampler的重复sourceKey；仅在集成副本将范围夹到glTF上限1.0、赋唯一Sampler名，WB原文件不改。最终bcf6514f GLB/新Scene GUID 01a18cc0-f159-7553-a50c-527de6f6d645已导入并实际运行于revision cf16774e/URL50893，截图evidence/D048-upper-corridor.png。属于源集成错误已修复，不是SDK改造。按用户D048要求不追加回归/AB/独立审查，不把运行截图称全项验收。


### 2026-10-31 D049 FX and camera capture

Public-space fog/wet footprint connected; WB upstairs and32 lights retained. TONEMAP_ACES_FILMIC is4; the former value1 was not ACES. Actual505e78e4 camera uses GTAO algorithm1/medium/half-resolution and TAA3; native AO/TAA/SSR/Bloom/volume work is recorded. No SDK edits. A dev camera observer position initially did not match the captured entrance view; releasing the observer and using source inspectAsset produced the real stage view. General cause remains unknown. D049-stage-flow.png is an entrance image, not stage evidence. Correct stage/floor images and the original-interval10-frame GIF are in014/evidence. Final attribution-comment-only HMR is ready69416cee at http://127.0.0.1:53664/; behavior unchanged. Per userD048, no extra regression/AB/independent review; discrete droplets and moving drink liquids remain incomplete.


### 2026-10-31 D050 first native fluid-frame failure

The new droplet batch was authored with position/normal/uv0 but no tangent attribute. The actual held-page capture failed white with shadow_caster vs_main vertex attribute slot3 missing in VertexState; report014/evidence/D050-first-failed-run.json and failed PNG D050-drinks-live retained. Liquid resources updated10 nearby objects and droplets112/160, but this is not a rendered success. Repair is to supply an orthogonal unit tangent stream in the owned mesh and use the canonical layout, then restart the same game. No SDK edit, shadow/effect disabling or browser UI workaround.


### D051 / 2026-10-31: built preview delivery and remaining boundaries

- Project-owned startup error: adding Visibility during a live Name query invalidated its structure epoch. Fixed in pdr-fixtures-d051.ts by snapshotting the selected entities before additions; original native startup error retained in Runtime_Integration_014/evidence. Not an SDK fix.
- Live DevKit repeatedly entered reload/start while protected source bytes and observed mtimes stayed unchanged. Cause unresolved; stopped instead of allowing endless cold builds. Delivered the unchanged ForgeaX project through public project build/preview, localhost:53664 (IPv6 listener). Static preview does not expose dev RHI capture. No SDK edits or engine migration.
- Project floor material incorrectly multiplied original ORM.G by a custom map already containing ORM.G. Removed the original metallicRoughnessTexture from that composed material; dry front roughness >=.58, wet deep region remains low roughness. Original base/AO retained. First incorrect built images preserved separately.
- Final build manifest df511a064f6176af4d2a902221b7c3c65cdda1055fd513eff40811033bd7d2a5: four first-party Engine SDK captures, fatalError=null and empty console/page errors. Actual views include front, transition and stage; external input/camera changes occurred, so this is not a fixed-camera benchmark or an agent-driven collision route. HUD28..31.9FPS; submitted-frame observations28.33..29.19/s with screenshot latency. Internal cap1600x900 is a different quality configuration from the old1920x1080 baseline. No all-scene minimum-FPS or independent art acceptance claim.
- Nested glass refraction/caustics and distant droplet visibility remain unresolved. Do not restore full-front fog/wetness: latest D051 user explicitly wants a dry, nearly fog-free foyer.


## 2026-10-31 D052 — drink shell material adaptation and native build

Scope: project author assets only; ForgeaX0.4.18 unchanged. Previous uniformly alpha-blended glass shells retained visible gray diffuse under pink lighting. Adaptation uses public Standard custom Surface authoring and the ordinary Pack shader cook/GUID load: zero glass diffuse, Fresnel opacity and native GGX/IBL/direct specular, ONE/ONE_MINUS_SRC_ALPHA composition. Liquid alone keeps the native volume transmission backdrop. Five near glass meshes are actual refined Blender profiles at original dimensions, formally imported. This corrects the project approximation; it does not fix native singleLayer transmission or add exterior refraction/caustics.

Actual `project build --target browser` succeeded, with existing Vite WASM URL/chunk-size warnings retained in014/evidence/D052-build.stderr. Native built hardware AppleMetal3 pictures drinks/stage/chairs are at014/evidence/D052-built, including full capture/report JSON. No console/page/fatal errors in those observations. First-party Engine capture used its own headless hardware owner and fixed application bookmark links; no generic browser UI/input or user tab access. Full optical/art acceptance, full-scene minimum FPS and devHMR reload root cause remain open. No extra regression/AB/review suite run per user D048.


## 2026-11-02 D056 single-HTML duplicate runtime identity

Scope: official DevKit single-html exporter, isolated local copy only; game and installed SDK unchanged. After same-origin Worker embedded shader routing repair, exact candidate2 HTML (15e52442d6333524a0a418e8468367c913abc7604dcadbe84fd87401078fb49f) fails actual native hardware startup with plugin-startup-failed / vfx-host-loader-install-failed / duplicate decoder kind "particle-effect". Resource misses/external requests empty; no rendered frame. Evidence: Runtime_Integration_014/evidence/D056-html-http-candidate2-failed/run.json and exported-scene.png; raw failed HTML retained. Separate closure of URL-emitted graphs duplicates shared runtime module identities. Repair remains in single-html owner: preserve logical dist module identity, standard System.register linker per realm and existing closed embedded resource table. No silencing VFX registration checks, engine core changes, or network fallback. Small actual payload regression verifies singleton execution once, cross-owner identity/live bindings/import.meta/TLA. Full native project package and exact HTML startup pending; no SDK-release qualification claimed. The local copy includes MIT SystemJS6.15.1 license and source diff.

D056 actual closure: official CLI package success, exact HTML143078733bytes / SHA256 d924d61c2253d7c30d4c9d75b90da94b946bbd4f964579e6899c3d98487d1af9. Native hardware observation over permitted loopback HTTP rendered frame116 with fatal=null; zero resource misses/external requests/console/page errors, 253 embedded hits. Evidence Runtime_Integration_014/evidence/D056-html-http/observation.json and exported-scene.png. This closes the observed duplicate decoder startup failure for this HTML, not an SDK release qualification. file:// UI policy and >64MiB transport prevent tool verification of direct file opening; no alternate browser access used. Input routes/art quality not reaccepted. Scene repairs remain paused.


## 2026-11-02 D057 actual user-browser startup failure

User reports desktop single-HTML remains blank/loading. Desktop SHA matches D056 d924d61c…87d1af9. Actual normal Chrome at permitted HTTP URL http://127.0.0.1:53861/Cyberpunk-PDR.html reproduced plugin-startup-failed, detail.reason timeout, app-execution-deadline-exceeded phase handshake (native app AX and screenshot). Evidence Runtime_Integration_014/evidence/D057-browser-open/http-handshake-failed.png. Prior headless capture success is not sufficient proof of normal browser startup. Source inspection shows current startupTimeoutMs30000 covers Worker module load and full createRealm/scene activation, not only file download; no root cause asserted yet. file:// tool policy still denies direct navigation; no workaround used. A frontmost reload is being observed via documented CUA browser channel. Scene content repairs remain paused.

### D057 current delivery: actual Chrome startup succeeded; desktop updated (2026-11-02)

Current HTML: 143080018 bytes, SHA256 328eaf68aefd7c3cc08e2dad4d26427690470928f2a790ecbd85ab484c10881e. Project Deliverables and Desktop/Cyberpunk-PDR.html are identical. Full official CLI project package succeeded. All133 embedded compressed payloads and MIME types exactly match D056; distManifest remains334e54ce. Scene/material repairs remain paused.

The visibility-only attempt still failed with handshake timeout; its HTML, receipt and actual error remain in D057-visibility-candidate and D057-browser-open/visibility-candidate-failure.txt. The browser control channel reported visible while the native Chrome tab was not selected, so visibility gating was insufficient evidence. Final packaging owner uses an explicit enter-scene button before Engine initialization; the original30s bounded Engine timeout remains. Payload nodes retain private references after detaching from the DOM; no resources removed.

Actual regular Chrome HTTP reload displayed the button, an actual click started the scene, fatal/loading panels were hidden, captured error/warn logs empty, HUD31FPS. Evidence: D057-browser-open/click-start-result.json and click-start-running.png. This is a user browser, not a headless substitute; FPS is a momentary observation. The live page http://127.0.0.1:53861/Cyberpunk-PDR.html is marked deliverable and remains open. Desktop replacement was atomic and hash-verified. Direct file:// navigation remains untested because browser URL policy blocks it; no bypass was used. User should click the enter button and keep the page foreground during loading. Do not claim all file/open failures fixed or resume scene production.

Earlier D057 visibility-only/packaging-in-progress statements below are historical. The direct public-writer attempt used raw dist rather than CLI bundle preparation, was not delivered, and is retained. The first full CLI attempt failed only on its operation-history directory write; FORGEAX_HISTORY_DIR was moved to the writable project folder before the same CLI succeeded.



## 2026-11-02 D059 — liquid continuation after source/HTML archive

Current D053E explicit diffuseTransmission static layer was actually captured in D059-baseline: the old broad pink diffuse disk is suppressed; liquid still too dark/flat and lacks a readable nearby fixture reflection. No source-normal inversion established. Source shader shows the explicit black diffuse split removes reflected/transmitted diffuse terms while retaining Standard specular and Beer backdrop; do not claim this solves multi-layer glass. Actual static preview capability states rhi.capture unavailable (static-dist-host-does-not-install-dev-capture), so no new RHI tape/replay accepted. Existing recorder/replay limitations retained; continue supported real hardware compositor and source/contract evidence without SDK writes. Candidate adds one small native128px once-captured bar ReflectionProbe with priority20 (actual nearby fixture geometry, not a fake image), stronger still millimetre-scale pinned open-glass waves and measured-depth-dependent pigment absorption. No extra Point/Spot, exposure or scene layout change. Candidate status pending actual build/image.


D059 integration failure retained at014/evidence/D059-final-liquid: actual native startup explicitly threw "WB018 expected the existing roof-light-band object" although the exact node is in the current GLB. Codex integration mistakenly retained query Row bundles through Array.from before reading them; unlike the existing mapper pattern, iterator-scoped rows do not remain stable after advancing. Fixed both new roof/lamp lookups to copy Name+EntityHandle during traversal, then read components through stable handles. This is a project integration error, not missing WorkBuddy geometry or an SDK defect. Failed source is retained at014/rollback/D059-query-failed; fresh same-path build/runtime required. Installed CLI also has asset import, not the old guide's asset add; formal import succeeded, new scene GUID01a19ac5-5ad3-745b-a280-3f341ab888de.

D059 subsequent actual integrated run succeeded after the stable-handle query fix: D059-final-ready contains14 genuine liquid-detail frames, errors0. Viewed images still showed insufficient canopy illumination for a readable liquid interface. Local L02_BAR_CANOPY is actually at[10.85,2.52,-9], above the hero cups; D050 had reduced all3bar sources from280 to18cd while suppressing the previous white-diffuse surface. Candidate restores ONLY centralL02 to65cd/pink-white[1,.45,.70], leaving other31native light intensities/exposure unchanged (WB018 L13 relocation already separate). This illuminates the real counter/objects and native interface, not emissive liquid or a reflection image. Current source/build must be recaptured before acceptance; the previous darker14frames remain.

D059 actual opt-in HUD diagnostics (D059-liquid-diagnostics) show313 liquid objects,183 refined matches,18 active,updates89→97, max displacement1.04→1.11mm, lastError=null. This rules out a stopped CPU mesh updater in those frames; it does not by itself prove visible GPU motion. A new bounded optical-inspection bookmark liquid-light uses the mirror geometry of the actual L02 source over the coupe: eye[10.458,1.64,-8.817], target[10.55,1.2515,-8.86]. No object/lighting/material changes for this step; it tests the view-dependent highlight at the physical reflected direction, preserving existing saved camera poses and original bookmarks. Actual visual evidence still required.


D059 final actual observation: final build manifest3ec38e2b24a867867b7ecc48c6fd68ba5e105297d75638150681976145f91f7d, successful native Apple Metal3 hardware frames in014/evidence/D059-canopy-reflection show the real L02 highlight moving/changing shape with the actual liquid mesh after warmup (frames6–11). Transparent normal-angle views show counter detail/ice and depth-dependent pigment. The timed-samples GIF contains only those actual images at original sampled timing, no interpolated frames; CPU diagnostics are corroboration, not the visual-motion claim. Final entrance/stage real frames also show the WB018 selected geometry actually integrated, no fatal/console/page errors. No overall art acceptance, full nested refraction/caustics/CFD or new RHI tape claimed. D057 Desktop/UGit HTML snapshot remains unchanged.

D059 user Chrome startup also reproduced the known30s handshake timeout when createBrowserTab left the new scene tab in the background. Actual CUA diagnostics recorded at014/evidence/D059-user-browser-open/initial-background-failure.txt. Selected/raised real tab, then one foreground reload; result pending. Do not claim this known startup problem fixed or confuse headless success with user-browser reliability.

D059 foreground result: actual CUA regular Chrome completed scene startup after that one foreground reload, transparent liquid/ice visible, normal HUD25FPS, no fatal/loading panel; deliverable tab retained. Receipt014/evidence/D059-user-browser-open/foreground-result.json. Background-start reliability remains unresolved, not hidden by the successful foreground case.

D060 archive update: same repaired official CLI successfully repackaged unchangedD059author source (all9SHA checked), new packaged distdb03b29d and HTML0b51d843/143631358bytes/152embedded resources. Exact delivered HTML actually opened in regular foreground Chrome through CUA, enter-scene clicked once; visible full club, HUD33FPS, fatal/loading hidden. Evidence014/evidence/D060-package.json and D060-html-open.json. No file://, new route regression or overall art acceptance claimed; original D059renders keep their original3ec38e2b build identity.


## 2026-11-02 D061 — narrow liquid highlights and nested transmission boundary

Author wave slopes were reduced (open slosh2.2→0.55mm, advected crest0.60→0.08mm) without changing native geometric specular AA or camera exposure. Actual first candidate D061-two-phase-light/liquid-light-1.png shows a small highlight rather than the old broad pale disk. Four new hero glass/volume back/forward author passes were cooked through the ordinary Pack. However actual D061-two-phase-drinks/drinks-1.png loses the inner side-liquid volume behind full refracting outer fronts. Installed native source pipeline/standard-pipeline.ts and standard-forward-lane.ts copy one backdrop before all transmitting suffix draws, so a later glass front samples an image missing the preceding liquid front. A TransmissionBack pass adds another global phase, not arbitrary nested-medium camera transport. This candidate failed the requested full layering; source build receipt and native images retained, no SDK defect patched or independent acceptance claimed.

Hybrid candidate retains native glass backs and reflection-only front composition to avoid erasing the inner liquid; full front-wall refraction is explicitly incomplete. Liquid depth absorption is applied once, not duplicated in an extra volume back draw. Native capture pending on the new hybrid build.

Actual isolated Blender5.2.3 BVHTree photon bake uses current D052 glass and D050 closed liquids for two hero open glasses, actual L02 position, Snell refraction, Fresnel energy, Beer absorption and TIR.102400rays,46367interface events,651paths hit16-event cap; peak irradiance ratio1.166. This is fixed rest-pose/source/counter irradiance data, projected by existing native L02 Cookie with gain2 encoding compensation, not general realtime caustics, CFD or hardware RT. No random highlight image. Original irradiance.npy/source.blend/data and limits retained at016/d061. Initial restricted-process Blender crash is in Metal initialization; same installed app ran successfully with normal process access.

A core transparency/medium extension needs separate user approval under projectAGENTS; the question is pending. Original SDK/store untouched.


## 2026-11-02 — D063 local019 hierarchy/shadow correction
Actual source inspection found mesh DISTANCE sort ignored Layer, and SortKey was only captured for points/lines. Local native source now passes SortKey into mesh snapshots, respects Layer for DISTANCE, uses actual transformed bounds centre when origins coincide, and sorts native transmission draws too. Nine actual-sort-source checks pass; native scene pixels remain required. Four Spot shadow slots are the existing cap: runtime previously enabled only L01/L19, leaving the stage moving lamps unshadowed; local019 now selects four sources by room. This is bounded shadow allocation, not all32-light shadow support. Exact duplicate same-facing same-material static triangles are removed from derivative meshes; dynamic particles/liquids excluded. Original SDK/project protected under user D062. Evidence ../evidence/D063-* and project PROGRESS.


## 2026-11-02 D066 — independently temporal volume versus surface TAA

Actual gallery pixels in D065-volume-gather-actual show block-shaped fog/shadow contamination along the ceiling and ducts. Raising the shadow atlas/bias did not resolve it. Fog-OFF clears it; importantly TAA-OFF with volume and shadow ON also clears the large blocks. A low-resolution depth gather shader experiment did not improve the actual frame and has been preserved then reverted. Static preview RHI capture remains explicitly unavailable (static-dist-host-does-not-install-dev-capture), so no new tape/replay is claimed.

Local019 StandardPost now resolves surface TAA first, then composites the existing independently temporal local volume into a separate linear HDR target. It never writes fog into history.currentColor; Bloom, exposure and tone mapping follow normally. Deferred and standard Forward call the same typed owner; custom forwardOutput retains its prior path. Actual source build d5cfa5b4, Apple Metal3 frames230/264 at evidence/D066-post-temporal-gallery remove the reproduced ceiling/duct blocks with TAA, volume and native shadows all enabled. This establishes the reproduced gallery fix, not all-camera/global temporal acceptance or transparent shadow transport. Original installed SDK entry hash remains unchanged.


- 2026-11-03 D070 舞台字牌候选首轮构建报 `pack-output-reference-missing`。资源已导入，但 `forge.json#assetRoots` 仍声明旧字牌。更新活动字牌的资源根后重构建。原失败回执在 `../evidence/D070-headline-build.json`。

- 2026-11-03 D076 舞台灯牌构建。游戏目录的 ForgeaX 启动器解析到原 SDK 的 DevKit，产物 TAA entry 变为 9b219403，已拒绝切换并保存于 `../history/D076-before-poster-led/rejected-old-shader-dist/`。使用已有 019 本地绑定的 DevKit 重构后，着色器 SHA 632f519b 与上一活动版相同，成功启动并拍到新字牌。CLI 首次导入需要可写的 `FORGEAX_HISTORY_DIR`，切到项目 operations 后成功。project check 使用既有 Node 22.22.3 和 pnpm 12.10.1 工具链通过。实际回执见 `../evidence/D076-*`。

- 2026-11-03 D078 实体灯槽和旧灯罩复用。即时生成新 PBR 材质导致 `material-specialization-not-cooked`，第二个在 Pack 中单独发布同类材质的候选出现 `material-artifact-conflict`。复用现有灯带材质，并将新增灯罩类型绑定到已能运行的暖黄材质后，86f60d13 正常渲染三机位。失败回执见 `../evidence/D078-gold-entrance/run.json`、`D078-final-entrance/run.json`、`D078-rejected-practical-variants/run.json`。未改 SDK。

## 2026-11-03 — D081 单 HTML 首次启动握手超时

- 复现：桌面 Chrome 通过本机 HTTP 打开 SHA-256 为 `66a6656d23a93163b6272cfda7f5a47d25fd60f1b9012d2f5baf2b024f133f29` 的单文件，选择舞台并点击进入。
- 实测：首次返回 `plugin-startup-failed`，底层为 `app-execution-deadline-exceeded`，握手时限 30000 ms。同一文件刷新后正常渲染；再刷新也成功。舞台光晕、鼠标锁定及 193/193 碰撞就绪均已观察。
- 证据：`../evidence/D081-package-browser.json`（相对于游戏根目录）。首次超时根因未确认。


## D108 — 悬空点状主光与实际浏览器启动等待（2026-11-09）

- 基线 D107。实际入口左右及二楼对墙有强白圆斑，关雾仍存在；游戏作者源把原桌面 Point 移到顶棚但未匹配有限灯带形状，深厅宽角 Spot 还向二楼墙近水平照射。游戏侧改为 14 个公开原生 RectAreaLight，收束深厅辅光，保 16 Spot + 2 弱 Point = 32；没有修改 SDK 核心。D108-final-entrance/gallery 及独立 D108-review.md 有限确认圆斑消失，灯带有真实照射。静态 host 没有 recorder，RHI capture capability unavailable 已保在 D108-preview.log；不冒称有 GPU tape。
- HTML 首包和一次同条件重载实际失败：plugin-startup-failed -> app-execution-deadline-exceeded，phase=handshake，timeoutMs=30000。失败 HTML/回执在 ../history/D108-30s-startup-failure/。查公开 DevKit/App 契约后仅设置 package.json#forgeax.startupTimeoutMs=120000；逐帧时限保持。原生 Chrome 窗口检查发现目标标签处于后台，切至前台后最终包成功出图；同文件重载/再次进入成功，W 真实位移、鼠标锁定及 193/193 碰撞 HUD 已观察。两个条件同时改变，未作单变量根因归因；不以延长期限冒称所有启动风险消除。
- 最终 HTML SHA087fcee9…，player manifest 2c721c91…；原生视觉图审基于相同灯光源、旧启动预算的 dist manifest6d38afa4…，新配置 dist 为a89b21ba…。官方 preparePlayerDist 重组 pack/bundles，不能等同这些文件指纹。本机 HTTP 验证，file://、跨机及整体美术/光学未在本轮验收。


## D109 material-source and import contract (2026-11-09, in progress)

Actual ORM was flattened to [255,38,10] for walls, coated steel and bare metal; tile grout G>.62 disappeared. Actual Blender5.2.3 rebuilt39 material families and1K maps. First candidate built but Engine startup failed: D051 table missing RTABLE_E1. Evidence: ../evidence/D109-after-chairs/run.json and warmup-0.png. Old .meta subAssets/sourceOverrides pin mesh identity and slot defaults; GLB-only same-name clones are insufficient.13 shared meshes have conflict-free target mappings. Repairing original mesh material refs, official asset import registration, and stale author slot overrides; no SDK change, no suppressed check. First failure retained. Final runtime status belongs to project PROGRESS D109.


D109 material integration resolution (2026-11-09): same-name mesh cloning was removed. Original node/mesh identity and material-lane partitions are preserved. New DCC image names are unique in the integrated GLB. R5 uncovered a formal reimport sourceIndex fallback collision: new CUSTOMER material/images reused old STAIR/STEEL GUIDs. All existing sourceKey GUIDs were restored from the R4 author baseline; only four new identities received fresh UUIDs, selected mesh materialSlots were regenerated through formal asset import, and global GUID uniqueness plus every old key/GUID were checked. No SDK source changes. Final runtime/HTML evidence is D109-receipt.json; preserve failed artifacts and do not infer rendering success solely from package success.

D109 final surface diagnosis: pure diffuse-only and normal dielectric polished counter were compared under fixed lighting/exposure. Roughness .6 spread the broad bright reflection; final DCC ORM ~.18 preserves localized physical reflection over dark solid base. OFF is diagnostic only. Diagnostic helper is archived, removed from production. An ECS query-row snapshot error and an unpublished static material clone error were retained; use row value snapshots and assets.copy/update of a cooked material for this diagnostic. Final four-view/HTML scope and remaining backbar overexposure/low-poly/full nested optics limitations are recorded in D109-receipt.json.

D110 (2026-11-09): user reports lost material/light interaction after D109. Source audit confirms tile roughness .37/.386 to .505/.494, weakened micro-normals, plus retained legacy front dry>=.58 clamp vs SSR .52 cutoff. Correcting author materials and runtime dry/SSR policy together. Preserve true rough grout, local wet-film footprint, dark bar, original lights/exposure/layout. No SDK changes; actual GPU angular/SSR evidence pending.

D110 actual closure: formal DCC export validated 17 scoped changes/23 unchanged with source keys preserved; runtime dry glazed roughness and SSR cutoff aligned. Eight same-build native hardware compositor captures passed startup/console/page checks; view-angle and main-band-OFF evidence supports restored tile/table response. Independent limited review passed. Final packaged HTML startup/walk/look/reload observed separately. No SDK changes. Do not claim all metal/temporal SSR/nested optics complete; preserve backbar overexposure/stage white beams/low-poly limitations.

D111 2026-11-09: user requested more realistic tile textures and less plain wall material. D110 glaze/light response is frozen. Scope only 4 tile +2 wall PBR texture sets; no SDK/light/geometry/control changes. Initial project-check attempt could not write default operations history (EPERM); retained evidence/D111-project-check-history-permission.json and retried with project-owned FORGEAX_HISTORY_DIR. A helper first used workspace-relative paths while its working directory was 019; FileNotFoundError occurred before mutation, corrected relative paths. Texture previews are author images, not engine proof.

D111 R1 actual Engine review: tile refinement and glaze/grout retained, but W01 wall surface remained plain in dark room views and read as regular rectangular repaint blocks in bright sidewall. Retained all six R1 images/raw manifest6a19eaf22f6f008390d58d71af988d0023db48dfa15fa39c0109d8f99459d1ac and source/HTML. R2 changes wall material only, 4m texture period via KHR_texture_transform(.5), approximately7% exposed cement, no lighting/emission changes; 38 non-wall materials exact. Actual R2 Engine/HTML still pending; channel preview not acceptance.

D111 R2 W01 remained open: isolated pale spots at uniform density read as decorative wallpaper/leopard pattern. R2 actual five-view evidence/report retained. R3 now uses official Poly Haven blue_plaster_weathered PBR, original files/MD5/SHA verified in artwork/D111-tile-wall/references/polyhaven, CC0/Amal Kumar per official page. Only whole-image linear dark-blue calibration; matching source ARM/GL normal, no procedural spots; original physical2m and identityUV. Non-wall38 exact. Actual Engine/HTML visual still pending.

D111 R3 closure: formal material import/GUID and original geometry preservation confirmed. Four same-build actual native hardware views and independent finite review completed; packaged HTML startup/walk/look/reload observed separately. No SDK/light/scene geometry changes. Retain R1/R2 W01 evidence; do not claim all optics/photoreal acceptance.

D112 2026-11-09: recorder-enabled live start (hardware/headless) returned live-start-timeout; actual status/observe repeatedly changed starting/reloading revision with bridgeConnected=false/backend unknown and no App logs. Protected author assets/hashes remained exact to D111; no game source edits occurred during start. Preserved D112-rhi-*.json and stopped this own diagnostic owner. No tape or GPU-binding proof obtained; do not claim RHI inspection passed. Continue supported static native differential/author contract investigation; not an SDK fix. Read API/WGSL also corrected stale wet-floor comment: independent roughnessTexture overrides packed ORM rather than multiplying; normalTexture prevents stock bump path.

D112 implementation candidate: fine tile texture maps preserved in nativeUV0 by producer-authored base-only Standard Surface (Forward/Deferred/ShadowCaster), macroUV1 only contains original spatial wetness and film gradients. Runtime copies cooked source handles and updates declared macro data; no shader artifacts fabricated, no SDK changes. Wall source KHR specularFactor .35, original photo maps exact; front 8 true ceiling Rect radiance candidate1500→825 with unchanged mounting/color and other24 lights/exposure. Independent-roughness maps do not multiply packed ORM; old comment was incorrect. TSX CLI smoke hit IPC listen EPERM; successful node --import tsx smoke retained6 producer definitions/3 standard passes. Actual GPU/cook/runtime still pending.

D112 formal package first failed with game-build-failed: AssetGuid.derive rejected uppercase sourceKey material/native-floor-d112/M_FLOOR_TILE. Corrected only new author keys to lowercase hyphen slugs, both producer records and plugin config share the same key function. Preserved D112-package-source-key-failure.*; no original asset GUIDs changed.

D112 formal shader cooker then rejected WGSL local name macro (reserved keyword). Renamed only author identifier to wetField; preserved D112-package-wgsl-reserved-failure.*. This is an author-source correction, not an SDK/cooker workaround.


## D121 scoped advertising-material integration (2026-11-10)

Actual first runtime failed with asset-budget-exceeded after adding60MiB decoded paper normal/ORM data. Kept author maps; derived six512-square data maps (renormalized normals), reducing added decoded RGBA bytes to6MiB, while keeping2K artwork color textures. Formal import/check/build succeeded; no SDK or budget change. Evidence: ../artwork/D121-raster-materials/inputs/engine-budget-error.txt and history/r3-budget-failure.

After dist rebuild, running preview returned an obsolete16MiB texture body for the same GUID while disk held1MiB, causing asset-dependency-failed. Confirmed actual HTTP/disk length+SHA mismatch, retained live-asset-byte-check.json, stopped only confirmed preview process and restarted official project preview on the same64096 port. Same live resource now matches disk exactly (live-asset-byte-check-fixed.json); actual four Engine views and193/193 ready observed. Static host has no rhi.capture; no tape claimed. Browser pointer-lock request generated app-pointer-lock-failed warnings; keyboard movement/turning observed, locked relative mouse input not newly verified. Same-page reload subsequently restored actual rendering and193/193 readiness; R/WASD/arrow turning were observed again (D121-Engine-reload-input.png and final-near.png). This does not prove locked mouse input or full collision regression. Independent image review confirms the new modern ads are visible; subtle wear and some pale rectangles remain unverified, including some pale blocks already visible in D115 baseline images.


## D122 actual carpet authoring and runtime repairs (2026-11-10)

Blender source retained old packed images after filepath/reload, so first DCC/export still showed old double-outline art. Corrected the author script to explicitly load the3 new image datablocks, assign stable names and pack. GLB embedded image RGB pixels now match author PNGs exactly (image-payload-check.json). New ribbon UV projected into XY became degenerate on one cross plane; switched to physical width/arc-length UV, verified referenced normals/tangents finite, unit and orthogonal. Failed candidates retained.

R4 real browser startup failed asset-budget-exceeded despite successful import/build and unchanged36MiB texture budget: the197144 added fibre triangles consumed additional runtime mesh capture bytes. Independent DCC review also found sparse dark whiskers. R5 removes that addition, retains original finite fibres/soft hems and subtle upper nap relief plus new cloth maps. Referenced mesh attribute bytes are exactly original18335730 and triangles421284. R5 subsequently started successfully,193/193 ready; actual detail/bar/soft-boundary/source1.64m images were viewed and independently reviewed. Reload and keyboard walking/turning were observed again. Dense short-pile appearance improved; very close curled fibre texture remains coarse/flat (C122-05/P2). Static preview provides no new dev verify or RHI tape, so this is limited visual/interaction evidence.

Rebuilding dist while an old preview was running again produced dependency failure. Actual live carpet mesh body1075607bytes did not match new1562951bytes, SHA mismatch. Restarted confirmed old preview on the same64096 port after build; current body exact. Early page load before preview ready returned a browser data-URL connection-error page, whose controls were blocked by URL policy; no security protection changed or bypassed. New normal localhost tab opened after actual HTTP ready. That R4 page then exposed the budget error above; it is not a D122 pass.

### 2026-11-16 · ForgeAX 0.5.0 浏览器帧截止时间

UGit D122 的场景升级到 0.5.0 后，本机 Chrome 的首次预览在后续帧出现 `app-system-update-failed`，底层报告 `phase: frame`、`timeoutMs: 2000`，自动缓存重试同样失败。复现使用 D176 第一次正式构建，浏览器记录见项目本地 `.local-workdata/d176-native-components/browser-receipt.json`。项目通过公开的 `package.json#forgeax.frameTimeoutMs` 将预算设为 20000 毫秒。这个设置用于容纳原生管线准备时间。

D176 交互复测中，SSR 关掉以后，MSAA 与体积雾同时启用会触发 `resource-resolution-failed`，错误指向单采样场景深度要求。项目在面板里为这组互斥条件提供提示，并阻止提交冲突配置。浏览器记录见 `browser-retry-receipt.json`。

ForgeAX 0.5.0 的实时辐照场在本场景的 16 路矩形面光源存在时返回 `ray-reference-invalid: analytic area lights are not admitted`。面板提供批量关闭面光源的测试操作。恢复任一面光源时先退出实时 GI 和光追反射。异步准备失败时自动恢复常规渲染路径。

关闭矩形面光源后，辐照场实际返回 `retained mesh has no admitted distance field; rebuild its producer`。另用原生精确查询路径测试，降低内部像素至 230400 后仍返回 `ray-reference-limit: instance limit exceeded`。两条路径都提交了零个 GI 帧。浏览器回执见项目本地 `.local-workdata/d176-native-components/native-gi-areas-off.json` 与 `native-gi-exact-lane-720p.json`。

2026-11-23 · D189 封闭梯间候选。产物构建首次因 ForgeaX 默认操作历史路径不可写而失败，按 CLI 提示将 FORGEAX_HISTORY_DIR 指向本工程的 .forgeax/local-operations 后重试成功。直接执行无路径限定的 Vitest 会纳入 art-source 内的历史归档测试副本。工程资产套件通过 assets 路径执行，共 20 个文件、71 项测试。
封闭模型新增命名节点后，构建成功仍可能加载旧模型目录。首个浏览器候选在启动时失败。正式重导入暴露两个目录一致性问题：8 个已退役网格仍留有材质槽覆盖，9 个新网格继承了旧的同索引 GUID，导致重复。移除这 8 条已失效覆盖，给全部 10 个新网格以原场景 GUID 和源键生成独立且可重复的 UUID，原有源键和对应 GUID 均核对保留。ForgeaX asset verify 通过。封闭模型证据在项目 evidence/D189-phase2-ring/enclosed-stairs。
首次新版整包已生成，但预览在文件写完前启动，导致着色器读取长度不匹配。等待 CLI 完整成功回执后重测，确认实际的下一处阻断来自旧的 58 节点断言。根据导出清单修正为 60，加入离线一致性检查，区分构建中的读取故障与场景节点断言。

## 2026-11-24 四包厢街口预览启动故障

用户从聊天里的 club-arrival 进入时，ForgeaX 0.5.0 在第 9 帧报告底色纹理 1435 缺少 GPU 视图。自动恢复后，吧台气泡写入顶点区间时发生 Array buffer allocation failed，Update 系统终止。原预览使用 Python SimpleHTTP，字节范围请求会取得整个资源包。同一台 Mac 冷启动成功的一次加载过程也曾显示累计 4599 MB；故障在所有标签页都能重现的说法没有得到验证。

改用 ForgeaX project preview 服务，保留跨源隔离并启用分段响应。同一份旧发行包在普通桌面 Chrome 冷启动时观测到 1520 个 HTTP 206，资源包响应合计 727485579 字节。游戏侧远离吧台时停止写气泡网格；若近处写入因内存分配失败，保留注册表最后成功提交的网格，并只暂停这一处装饰。三个针对性测试覆盖分配失败、预算不足以及其它网格错误的正常上报。该处曾出现的 GPU 纹理错误记录为首次故障现场；仅凭句柄无法独立确定首次失败的全部原因。

已在原地址用普通桌面 Chrome 实测启动、移动、远近切换与刷新重进，207/207 碰撞就绪，远处气泡更新数稳定，近处恢复增长，全程无浏览器异常。两次加载的范围请求全部获得 206。77 个美术资源包的哈希与上个版本一致。

2026-11-24 · ForgeaX 0.5.0 的 glTF 导入器在一个文件包含多个已命名 skin 时会报告 `ambiguous-source-key: skeleton`。本次四个 Blender skin 的名称各不相同，包索引生成器对 skeleton 和 skin 条目均仅传入 sourceIndex。项目在导出时将独立关节合并为一个 glTF 关节表，分别重映射四张表皮的索引和逆绑定矩阵，四个可编辑的 Blender 骨架各自保留。原生导入成功并保留了已有的 676 个子资源标识。


## D189 四段环廊的原生导入和发布复验

Blender 新版导出 498 个网格。首个测试包仍按旧值 494 校验环廊，引擎在插件启动时中断。当前工程由同一导出流程写出预期数量，场景继续逐项检查原生资源，正式包在聊天预览和独立 Chrome 均进入后廊。重导入包含新增纹理的 GLB 时，项目对照 source key 处理了由位置对应引起的重复身份，旧有 670 个 GUID 验证稳定，新增 12 个有独立标识。该操作处理本项目的导入数据。

另有一次从已经加载全馆的标签页跳到展柜机位超时，独立窗口一次报告 `asset-dependency-failed`。0.5.0 的 `asset-graph` 在包装子依赖失败时只保留父子 GUID，页面诊断未包含底层失败的原因。运行报告和发行校验位于项目证据目录 `D189-phase2-ring/暖光环廊`。

## D189 · 2026-11-25 · 预览资源的 HTTP 分段读取

ForgeaX 0.5.0 的 `readStoredArtifact` 曾仅按响应体长度区分单项与整包。真实失败请求的范围为 `bytes=191552325-191630485`。响应头声明 78,161 字节，Chromium 读到 0 字节。旧版拿空数组计算整包 SHA-256，最终只向界面暴露 `plugin-startup-failed` 和两级依赖 GUID。另实测预览中的 Vite 静态文件处理会把 `bytes=0-0` 解释为全文件、把 `bytes=-16` 解释为前 17 字节。

本工程的构建适配器在 SDK 资源读取边界核对实际长度和 Content-Range。单项响应无效时发起无 Range、跳过 HTTP 缓存的整包请求，沿用 SDK 的完整性校验和原生提取逻辑。本机预览将普通范围请求交给 SDK 已校验的内存资源服务。升级 SDK 时构建钩子会检查原函数形状，回归入口如下。

```sh
node --test scripts/bundle-window.test.mjs scripts/subsurface-capture-plugin.test.mjs
node scripts/verify-bundle-startup.mjs http://127.0.0.1:64811
node scripts/verify-bundle-startup.mjs http://127.0.0.1:64811 --empty-range
```

实机复验要求同一文档出现游戏帧、加载层关闭、碰撞体 219/219 就绪。故障注入还要求针对同一资源观察到后续整包请求，场景自行进入。现场及发布证据存于项目证据目录 `D189-phase2-ring/启动分段读取修复`。

## 环廊换灯具后的启动材质引用（2026-11-25）

重新导入环廊时已移除旧顶灯的内凹琥珀透镜；原生启动代码仍尝试加载其 GUID。资源编译和发行文件完整性校验均能通过，但实际 Chrome 冷启动时出现 asset-not-found，场景插件无法激活。新的玻璃肩部、扩散面及透镜光心在模型内自带各自的 HDR 发光强度。现仅对继续使用的两种旧灯材做现场亮度标定。

重新导入后运行 `node --test scripts/phase2-ring-materials.test.mjs`，能在启动 Chrome 前发现运行时显式引用了已退役材质。浏览器冷启动仍须独立检查碰撞就绪和实际出帧。

### D189 环廊整体资源与正式入口

完整精度的开发版在默认 4 GiB 内容池上触发过 asset-budget-exceeded。后续在保存 Blender 高模后对 34 套相同的灯盘复用 14 个部件网格，对植物的发行几何作边界约束简化。源文件、叶片轮廓和墙身 2K 颜色、法线及粗糙度通道均保留。桌面项目使用 ForgeaX 官方 DevKit 构建根配置 6 GiB 资源上限。该值是按需载入的预算，和实际常驻占用含义不同。基础加载器仍对异常空响应重试。在正门入口运行本工程的 scripts/verify-bundle-startup.mjs，通过 URL 的 view 参数可单独校验玩家使用的实际入口。发行记录见项目证据中的《制作与验证》。

## 2026-11-25 · ForgeaX 0.5.1 升级与首帧 `spot-shadow-0` 残余 ShadowCaster 管线缺失

将工程从 `@forgeax/engine@0.5.0` 升级至 `0.5.1` 后，记录到四项引擎行为变化与问题：
1. **首帧 `spot-shadow-0` 崩溃（引擎渲染器缺陷）**：插件启动链、资源载入与 256 盏集群灯光均无报错通过，但进入首帧 `renderer.draw()` 时 `spot-shadow-0` 抛出 `RhiError rhi-not-available: expected: CPU ShadowCaster pipeline forgeax::default-shadow-caster`。核查 `@forgeax/engine-render/dist/chunk-LTDAUZDQ.mjs` 可见：`authoredShadowRequiresPreparation`（第 91839 行）显式对 `forgeax::default-shadow-caster` 跳过可见网格预热，而绘制期 `resolveShadowMaterialPipeline`（第 91586 行）却仍对 `SHADOW_CASTER_SHADER_ID` 传入 `"validated"`（仅查缓存、拒绝按需创建），导致任何回落到 CPU 阴影路径的标准 PBR 子网格必返 `null`。工程经用户确认后新增最小 fail-closed 构建适配器 `scripts/shadow-caster-051-plugin.mjs`（附 `scripts/shadow-caster-051-plugin.test.mjs`），将第 91586 行改为 `preparation ? "validated" : "immediate"`（复用已验证模块优先，仅缓存未命中时即时编译），等待引擎后续版本修复。
2. **封包网格默认交错存储**：`0.5.1` 解码封包网格默认带 `attributeStorage: 'interleaved'`，此时 `mesh.attributes.*` 为零长度布局占位，且 `AssetRegistry.create` 严格校验 `attributeStorage` 与 `attributes` 互斥。工程通过 `assets/pdr-mesh-channels.ts`（封装 `copyMeshAttribute` / `meshAttributeChannels`）统一按需解包并在展开网格时剥离 `attributeStorage`。
3. **运行期未烘焙特化拦截**：`0.5.1` 的 `prepareMaterialProgramProjection` 对带非空 `staticSwitches` 或自定义 `surfaceModule` 的未发布材质直接抛出 `material-specialization-not-cooked`。工程已将 `pdr-glass-guards.ts` 改为 `assets.load` 读取 pack 预烘焙材质，将 `pdr-forgeax-brand-lighting.ts` 改为 `assets.copy` + `assets.update`。
4. **冷构建与 `dev start`**：`0.5.1` 对本工程 430 MB 高精环廊封包执行 `dev start` 时在 `assets/pdr-newlayout.pack.ts` 阶段报 `produce-failed: Invalid string length`；同时 `engine-import` 中 `productBufferLayout()` 局部 `WeakSet` 导致大包构建阶段单次封包耗时约 21–35 分钟。

## 2026-11-26 · ForgeaX 0.5.1 首帧 90% GC 活锁与 `taa-resolve` 模板跳过预热

升级 `@forgeax/engine@0.5.1` 后，高精完整发行包 `dist-sapphire-hq-v1`（288 产物 / 592 MiB）虽构建成功且 1320/1320 资产无报错加载，但在真实 Chrome WebGPU 下卡死在 `90% · Waiting for the first frame`。运行期探针定位出两处串联的 `0.5.1` 引擎渲染器缺陷：
1. **`makeShaderDeviceAdapter` 弱引用导致 V8 新生代 GC 无限重编译活锁**：`@forgeax/engine-render/src/assembly/material-shader-policy.ts:155–171, 255–264`（`dist/chunk-LTDAUZDQ.mjs`）的 `moduleCache` 仅以 `WeakRef<ShaderModule>` 存储异步编译完成的着色器模块，无任何强引用。首帧 `executeCaptureFrame`（8 个 `ReflectionProbe` 共 48 个采集面）以 `validated` 异步模式请求 25 个着色器模块（其中 24 个为 `module-sha256:...#CLIPPING_PLANES=false+LOD_DITHER=false`）；微任务解析返回后尚未被下一帧取出绑定到 `RenderPipeline`，即在大场景内存压力下被 V8 新生代 GC 回收。实测运行探针观察到 `uniq=25 / fail=0 / epoch=0`，但 `starts` 飙升至 `313`、`hits` 死锁于 `441`、`derefDead=2756`、`FinalizationRegistry` 回调计数 `fin` 精准按 24 的整数倍增长（`48 → 72 → 120 → 168 → 192 → 240 → 264`）。
2. **`forgeax.taa-resolve` 模板行跳过启动预热导致 `ANTIALIAS_TAA` 首帧崩掉**：`@forgeax/engine-render/src/assembly/webgpu-ready.ts:765–772`（`dist/construct-renderer.mjs`）以 `!isShaderTemplateManifestRow(entries.taaResolve)` 跳过预热；但 `0.5.1` 的 `shaders/manifest.json` 已将 `forgeax_view::taa_resolve` 改为 shader-template 行（含延迟 `get wgsl()`，`program-template-manifest.ts:103`）。解开问题 1 后，首帧第 79 秒在 `taa-secondary-reactivity-rows`（`typed-render-graph-primitives.ts:1379–1391`）中 `getPostProcessPipeline('forgeax.taa-resolve', ...)` 返回 `null`，直接抛出 `RhiError: TAA reactivity rows pipeline is ready before frame encoding` 终止应用并触发 `?forgeax-startup-retry=1` 循环。

经用户授权，工程新增最小 fail-closed 构建期适配器 `scripts/render-051-stability-plugin.mjs`（附 `scripts/render-051-stability-plugin.test.mjs`），在 `makeShaderDeviceAdapter` 内维护随适配器同生命周期（源码变更 / `invalidateModule` / `dispose` 同步释放）的强引用 `strongCache`，并移除 `prewarmTemporal(entries.taaResolve, ...)` 上的模板行误判以保留完整 `ANTIALIAS_TAA`，等待上游引擎修复后移除。同时记录资产侧优化待办：`D189-Phase2-Ring.glb`（430 MB，175 张未压缩 PNG 占 262.7 MB、25 处冗余 `KHR_materials_clearcoat`、109 个不透明双面材质）与 8 个首帧 `ReflectionProbe` 将在后续轮次单独立项减重。

## 2026-11-26 · ForgeaX 0.5.1 运行期帧率跌至 1.0 FPS 根因（`RenderReadLease` 每帧泄漏与 `copyRangeBytes` 逐顶点 GC 风暴）

在真实 Chrome 158 WebGPU（`1600×900`，`?view=walk-inner-door`）下对 `0.5.0`（`dist-sapphire-amber-media`，`14.26 FPS`）与 `0.5.1`（`dist-sapphire-hq-v2`，`0.5–1.0 FPS`）执行 CDP Worker CPU/堆剖析，定位出两处串联的 `0.5.1` 运行期性能缺陷：
1. **`engine-worker-runtime.ts:1368` 直接绘制路径每帧新建并泄漏 `RenderReadLease`**：当 `FORGEAX_EXECUTION_WORKERS = { render: false }` 运行时，`drawFrame()` 每帧都调用 `activeRenderer.attach(activeRealm.world)` 且从未释放旧租约。这不仅导致 `attachedLeases` 持续泄漏，还导致 `scene-composition.ts:304`（`sameCompositionInputs` 检查 `entry.readLease === lease`）每帧恒为 `false`，进而每帧触发 `reconcileComposition() -> invalidate()`：清零 `materialSnapshotCaches`、重绑全部 2,055 个可渲染项、失效全部 1,204 个网格，并对全部 345 个材质每帧重复执行 `captureMaterialSnapshot()`（`structuredClone` + 递归 `Object.freeze`），单帧耗时飙至 `954–2,418 ms`。
2. **`engine-assets-runtime/src/internal/asset-records.ts:320`（`copyRangeBytes`）在交错顶点范围写入内循环中逐顶点分配 `subarray()`**：写入交错属性范围（如吧台气泡网格 142,608 顶点的 `position`）时，每顶点调用 `write.bytes.subarray(source, source + rowBytes)`，单次 `writeRange` 分配 142,608 个临时 `Uint8Array` 包装对象并伴随外存 `ArrayBuffer` 抖动，导致 V8 在稳态渲染（`graphGeneration` 稳定后）仍把 `62.4%`（`5,286.8 ms / 8.47 s`）帧时间消耗在 Full Mark-Sweep GC（每次暂停 ~258 ms）。

工程经用户批准在 `scripts/render-051-stability-plugin.mjs`（附 `scripts/render-051-stability-plugin.test.mjs` 18/18 单测）中追加两项 fail-closed 修复：按 `(activeRenderer, activeRealm.world)` 复用单个 `RenderReadLease` 并在目标切换或 `disposeRealm` 时显式释放；将 `copyRangeBytes` 替换为零分配的 `Uint32Array`/字节跨步复制。同时在场景侧完成体积雾 3D 网格减载（`32×22×48 -> 20×14×28` 交替单区更新）、环廊/湿地面探针分辨率调至 `64`、吧台气泡近距激活收紧至 `6 m`、鸡尾酒液面 4 属性合并单次 `writeRange`，并接入动态平衡系统（原生 `DynamicResolution + TAA`、室内分区灯光调度、原生 GPU-Driven `MeshAsset.lods` 多级 LOD）。

## 2026-11-26 · V8 `8.59 GB` 外部内存悬崖（未压缩贴图默认 `'none'`）与 `DynamicResolution` 图重建定位及 `v5` 验证

在 `dist-sapphire-hq-v3`（`5.86 FPS`，`p50 = 160.5 ms`）与 `dist-sapphire-hq-v4`（`3.1–4.0 FPS`）上进一步执行 Chrome `--js-flags=--trace-gc-nvp` 与 WebGPU 资源计数，定位出两项决定性瓶颈：
1. **未压缩 RGBA8 贴图触碰 V8 `8.59 GB` 硬上限引发永久全量 GC 抖动**：`@forgeax/engine-image/src/image-importer.ts:602` 当前将未声明 `compressionMode` 的 `.glb.meta.json` 默认回退为 `'none'`。本工程 11 个核心 GLB（共 488 张贴图，含 235 张 `2048×2048`）均未声明该字段，导致运行时同时常驻约 `6.3 GB` CPU 未压缩像素与 `4.77 GB` WebGPU `rgba8unorm` 纹理显存，使 V8 `global_consumed_size` 升至 **`12.934 GB`**（甚至 `0.5.0` 基线也高达 `11.37 GB`），远超 V8 `8.5899 GB (8 GiB)` 硬上限，触发持续 `external memory pressure / external finalize`（5 秒内执行 55–59 次 58 ms 级 Full Mark-Compact GC，占稳态帧耗时 70.6%）。
2. **`DynamicResolution` 在 `0.5.1` 下每步进一次触发 Render Graph 重建**：`v4` 默认开启 `dynamicResolution: true` 后，切换镜头时因分辨率缩放步进每帧引发 `graphGeneration + 1`，导致帧率反降。

工程已为上述 11 个 `.glb.meta.json`（全部保持原 GUID，无 `content:` 身份变更）显式启用引擎原生 `"compressionMode": "uastc", "mipmap": true`（离线烘焙全级 mip，桌面 WebGPU 硬解为 `bc7-rgba-unorm / bc7-rgba-unorm-srgb`），同时将 `dynamicResolution` 默认改回关闭（仍保留面板手动开关）并在 `pdr-dynamic-lod.ts` 排除吧台酒杯/英雄近景网格。使用 `NODE_OPTIONS="--max-old-space-size=16384"` 构建的发行包 **`dist-sapphire-hq-v5`**（240 产物 / 646 MiB）已上线 `http://localhost:64815/`，在真实有头 Chrome 158 WebGPU（`1600×900`）下实测：
- 冷启动首帧时间由 `89.1 s`（`v2`）/ `79.55 s`（`v3`）降至 **`36.37 s`**（提速 `2.45×`）；探针预热由 `~75 s` 降至 **`21 s`**；
- GPU 纹理常驻显存由 **`4,766.7 MB`** 降至 **`1,658.1 MB`**（`-65.2%`，实测均为 `bc7-rgba-unorm`）；
- V8 `global_consumed_size` 峰值由 **`12.934 GB`** 降至 **`7.356 GB`**（低于 `8.59 GB` 悬崖），稳态 15 秒内全量 GC 由 `~170 次` 降至 **`2 次`**（零 `external memory pressure`）；
- 稳态实机帧率：`walk-inner-door` **`14.57 FPS`**（`p50 = 68.3 ms`，`p95 = 70.5 ms`，超越 `0.5.0` 基线 `14.26 FPS`，较 `v2` 提升 `15×–29×`）；`cam-1` 主厅 **`14.41 FPS`**；`cam-4` 赌场舞台 **`14.90 FPS`**；`cam-9` 吧台近景 **`11.93 FPS`**；全程浏览器错误 **`0`**。


### D189 主厅重建 · 资源打包内存与导入重命名

2026-11-26，本地 ForgeaX 0.5.1 在主厅候选 UASTC 烘焙后，使用默认约 4 GiB V8 堆构建时触发 heap out of memory。复验使用更大的构建进程堆额度，运行时设置维持项目原值。重复的灯架格栅与吧台瓶具保留在 Blender 源，导出时按安装区及材质合批。项目使用可写的构建历史目录。

Blender glTF 导出两个未命名的采样器时，正式导入报告 ambiguous-source-key。按现有工程本地导出方法为触控台的 CLAMP 采样器赋唯一名称。重新导入改名网格后，移除 sidecar 中已无源对象的 material-slot override，并保留已经分配的场景与采样器 GUID。最后恢复 UASTC 与全级 mip 策略。

精简主厅在完成 UASTC 烘焙后，CPU 剖析显示耗时集中于 `engine-shader-compiler` 的 `createMaterialPackVariantCompiler.reuse`。该阶段反序列化并通过 `freezeSnapshot` 递归复制已缓存材质变体，过程中没有逐项日志。构建只改项目素材与场景组装，保留原生编译。

## 2026-11-26 · 原主厅局部调色与二楼窗外漏光

ForgeaX 0.5.1 在本工程的 WebGPU 路径上要求相机三维调色纹理使用 `rgba16float`。采用 8 位纹理的发行包虽然构建成功，实机首帧仍失败。改为 32³、每通道半精度浮点数据后，舞台与赌场两个机位均可读取已驻留的纹理和已提交的相机状态。以后验证区域调色时应检查首帧和跨区混合。

原场景二楼外廊地面的四枚白斑随包厢镜球投射灯旋转。固定相机分别关闭包厢和舞台的投射灯，可定位至包厢灯组。保留包厢内光效时，锥束在落地处的边缘必须留在隔墙内。可用一整组不同相位的外廊画面检查边界。

### R8 替换同 GUID 的模型后，发行打包提示旧 sourceKey 无效

0.5.1 的资源导入成功后，四份 GLB 元文件仍带有 34 条已删除源部件的 sourceOverrides。正式构建在校验清单时报告 pack-malformed-meta / unknown-source-key。逐一对照重新导入的 subAssets，只移除已不存在的键，保留仍有效的材质与几何覆盖。建议导入器在替换模型并移除部件时提示或清理这些孤立覆盖。

## R8 主厅在静止相机下反复分配材质绑定声明（2026-11-27）

ForgeaX 0.5.1、Chrome WebGPU、Apple M5 Pro，1440×810 窗口。在前厅固定机位上，独立引擎 Worker 的 12.74 秒分配采样显示，准备提交时重复合并已发布的材质绑定声明。只替换这个函数的本地 A/B 中，复用同一 shader family 和 primary publication 的合并结果后，该函数的临时分配从 24.36 降至 0.04 MiB/s。HUD 中位 3→4 FPS，Worker 整体垃圾回收占比仍约 75%。项目构建适配保留新发布对象触发重算的逻辑，包含重新发布和缺失声明的回归用例。上游可用同一机位核对批次索引的临时 Set/Map 分配，长期内存归属还需独立测量。[实测对照与采样条件](../../../../../../Cyberpunk/evidence/D189-phase2-ring/2026-11-27-R8稳定性与帧率/基线实测与内存归因.md)


## 2026-12-01 · R8 移动锯齿复现、0.5.1/0.6.0 升级与帧率瓶颈实测

- **升级至 `@forgeax/engine@0.6.0` 实测核验**：
  - 0.6.0 已原生修复 0.5.1 的 `drawFrame` 租约泄漏（`activeRealm.sourceLease`）、`copyRangeBytes` 逐顶点分配（`copyAssetRows`）、`taa-resolve` 模板预热、`ReflectionProbe` 票据逐行刷新、`runPublishSensorOverlaps` 空传感器快路径、并内置 `retainedFrameGraphPolicy` 与 `ScenePassDeclarations`。
  - 0.6.0 `AmbientOcclusion` 升级为 UE 多级屏幕空间遮蔽接口（移除 `algorithm`/`thickness`/`resolutionScale` 等旧字段），`ScreenSpaceReflection` 移除 `waterTemporal`；`FrameDispatch` 移除 `consumedBindings`/`workBindings` 改为 `visitWorkBindings`；`bin` 改为 `binProjected`；`prewarmStandardScenePrograms` 更名为 `prepareStandardSceneSources`；`createMaterialPackVariantCompiler` 的 `freezeSnapshot` 更名为 `freezeDecodedVariant`。以上均已在项目层对齐并通过 `tsc --noEmit`、70 项 Vitest、21 项宿主单测与 `asset verify`。
  - `chunk-A3NCRYH2.mjs` 中 `makeShaderDeviceAdapter` 仍以 `WeakRef` 缓存着色器模块，运动模糊 `integrateLongColor` / `uncoveredColor` 仍将静止背景置零；项目适配器保留了强引用表与静止背景颜色修复。
- **性能与画质实测（`dist-r8-060-candidate-20261201`，SHA-256 `dd38ecb7...`，Chrome 158 WebGPU 1920×1080 SMAA）**：
  - 轮盘/舞台/遮挡零重建改造与平面反射舞池门控使主厅与前后轮盘均达成 `uniqueGraphGenerations = 1`；环廊实走帧率 `2.98 -> 3.32 FPS`（P95 `408.7 -> 375.76 ms`）。
  - 主厅（`3.58 FPS`，P50 `317.31 ms` / P95 `340.00 ms`）与后轮盘（`3.76 FPS`，P50 `239.24 ms` / P95 `332.20 ms`）尚未达到持续 `10 FPS`：GPU 队列延迟仅 `86.9–87.1 ms`，其余 `152–230 ms/帧` 仍在 0.6.0 Worker 主线程 JS/GC，需后续进一步抓取 0.6.0 Worker CPU 火焰图定位。
  - 证据：`Cyberpunk/evidence/D189-phase2-ring/2026-12-01-R8移动锯齿与十帧优化/实机验收报告.md`。


## 2026-12-03 · `Materials.standard` 自定义 `surfaceModule` 透射参数过滤与 WGSL 保留字 `active` 校验差异

1. **`standardCustom` 参数过滤行为**：在 `@forgeax/engine@0.6.0`（`@forgeax/engine-render/dist/chunk-A3NCRYH2.mjs:1155`）中，`Materials.standard({ surfaceModule, parameters, values })` 调用 `deriveStandardLayerPlan(opts.parameters.filter(p => p.optional !== true), ...)`，且默认未设置 `colorSpace: 'linear'`。当从 `Materials.standard({ transmission: 1, ... })` 参考材质直接复用 `reference.parameters` 时，因 `transmission`/`ior`/`thickness`/`attenuationColor` 默认 `optional: true` 而被过滤，且仍会生成 `deferred` 通道。项目层在 `assets/pdr-step4-bar-waterfall.ts` 显式传入 `colorSpace: 'linear'`、将已赋值物理参数标为 `optional: false` 并仅保留 `forward` 通道，现状态已闭环。
2. **构建期着色器校验与 Chrome Dawn 保留字差异**：WGSL 规范保留字 `active`（如 `let active = ...`）可通过 `forgeax project build` 构建期编译，但在 Chrome WebGPU（Dawn）运行期 `RenderSystem.extractSource` 报 `ShaderError: error: name 'active' is a reserved keyword`。已在 `assets/pdr-bar-outer-glazing.wgsl` 改名为 `dropAlive` 并对全项目自定义 WGSL 对照 W3C 保留字表完成扫描；建议构建期着色器编译器同步拦截全部 WGSL 保留字。
3. **自定义 `.wgsl` 原地修改的 DDC 缓存键命中**：仅修改 `.wgsl` 文件内容而不改变 `#define_import_path`（如保持 `cyberpunk_pdr::bar_protective_glass_v2` 不变）时，`project build` 的材质变体 DDC 键未包含外部 `#define_import_path` 源文本哈希，会直接复用旧着色器产物。更新自定义 `surfaceModule` 内容时须同步递增 `#define_import_path` 版本号（如 `_v2 -> _v3`）以确保重新编译。
4. **Apple Metal WebGPU 下 `pow(negative, 2.0)` 产生 `NaN` 并经 Bloom/DoF 放大为白色散景斑**：在 WGSL 规范（16.6 `pow`）及 Dawn → Metal `metal::powr(x, y)` 编译路径中，当底数 `x < 0`（含偶次幂 `pow((yWS - waterlineY) / w, 2.0)` 或 `sin`/`cos` 快速近似下溢 `-1e-7` 时的 `pow(0.5 + 0.5 * sin(...), 1.8)`）时返回 IEEE `NaN`，后处理 Bloom/DoF/镜头炫光阶段会将单像素 `NaN` 扩散为六边形亮白散景斑与中心镜像鬼影。项目层在 `pdr-bar-outer-glazing.wgsl`、`pdr-mimetic-water-curtain.wgsl`、`pdr-mimetic-plunge-pool.wgsl`、`pdr-bar-caustics.wgsl` 中已全部改为显式平方 `sq(x) = x * x` 与 `safe_pow(x, p) = pow(max(x, 1e-6), p)`。
5. **插件启动期 `apply()` 首帧前 `GlobalTransform` 未传播与 `world.query` 游标视图复用**：`assets.instantiate()` 同轮尚未执行首帧 `TransformPropagate` 前，新建实体的 `GlobalTransform.world` 尚未写入世界矩阵，启动期几何裁剪应直接读取源网格局部顶点与 `Transform`；同时 `world.query()` 迭代中的 `row.get(Transform)` 返回复用游标视图，跨轮保存静止位姿时须在回调内即时拷贝 `pos`/`quat`/`scale` 数组。

## 2026-12-04 · 楼梯扶手几何收口、高精植物/包厢重建与室内声景自然步频（v30–v35）

1. **加载界面静音门控（`v35`）**：场景插件 `apply()` 在首帧反射探针与着色器预热（`80% · Waiting for the first frame`）前已完成挂载，若循环音源默认 `playing: true` 会在加载海报界面提前出声。现已在 `pdr-club-audio.ts` 默认锁死 `master` 总线静音并将全部循环音源置为 `playing: false, volume: 0`，由前端 `pdr-navigation-hud.ts` 通过 `MutationObserver` 监听 `#forgeax-loading[aria-hidden="true"]` 并在碰撞体就绪后联动解锁，确保加载界面零音乐/零音效抢跑。
2. **单声道 FLAC 转码 `WAVE_FORMAT_EXTENSIBLE` 兼容提醒**：macOS `afconvert -f WAVE -d LEI16` 解码单声道 `.flac` 时默认写入 `wFormatTag = 65534`，Python 标准库 `wave` 模块无法直读；离线声学质检脚本统一显式传 `-c 2` 解码为双声道 PCM16 临时文件读取，正式导入引擎的 `.flac` 资产与 GUID 不受影响。
3. **离线单文件 HTML（`single-html`）资源束字节范围与同线程纹理转码**：工程启用 `bundle-window-plugin.mjs`（按 HTTP `Range: bytes=start-end` 读取 `.bin` 资源束切片）及 UASTC 压缩纹理；导出单文件离线 HTML 时保持 `206 Partial Content` 字节范围响应、原生 SIMD `Uint8Array.fromBase64` 即时释放 DOM 节点与引擎内置同线程 `textureDerivations`（`inline` 执行器），确保 `file://` 断网冷启动零外部请求与稳定内存占用。
4. **验证状态**：`tsc --noEmit`（0 错误）、`vitest run assets`（44 文件 / 130 项单测全绿）、256/256 物理碰撞体与一至二楼楼梯实走、室内黑砖/地毯/玻璃舞池脚步声自然步频（`walk = 0.88 m` 约 95 BPM）及加载界面全程静音均已在 Chrome WebGPU 实机验证。


## 2026-12-05 · 大厅深烟黑曜石微镜面天池 SSR 光学平面与反射探针包络校准（v36）

1. **`forge.json#assetRoots` 显式根清单约束**：项目启用显式 `forge.json#assetRoots` 时，仅执行 `forgeax asset import --path assets/<name>.glb` 生成 `.meta.json` 尚不足以将派生产物写入 `pack-index.json`，若在 `.pack.ts` 的 `outputs` 中引用其场景或采样器 GUID，构建期将报 `pack-output-reference-missing`。新增外部 `.glb` 资产时须同步将其 `.meta.json` 加入 `forge.json#assetRoots`。
2. **大尺度仰视镜面天花板的 SSR 法线平整度与探针盒投影上界**：在 `Y = 7.78 m` 的 `12 m × 15 m` 仰视深烟镜面上叠加周期性浮法玻璃微波纹法线贴图时，掠射角 SSR 步进穿过 `thickness = 0.10 m` 的二楼金属栏杆深度缓冲会产生波浪状伪折弯；同时若主厅 `ReflectionProbe` 的 `position.y + halfExtents.y < 7.78 m`，镜面回退采样将落入盒投影边界外。现已将 `MAT_OBSIDIAN_MIRROR` 校准为几何光学纯平面法线 `(0, -1, 0)`、深烟黑曜石线性反射率 `(0.108, 0.100, 0.106)` 与 `roughness = 0.092`，并将前厅与舞池两枚 `ReflectionProbe` 纵向覆盖扩展至 `Y ∈ [-0.60, +8.30] m`，彻底消除栏杆倒影折弯并获得沉稳真实的暗镜倒影。
3. **验证状态**：`tsc --noEmit`（0 错误）、`vitest run assets`（45 文件 / 132 项单测全绿）、`dist-r8-060-obsidian-ceiling-v36-20261205` 构建及 Chrome WebGPU 5 机位 1080p 实机截图、256/256 碰撞体实走与页面重载均已验证通过。

## 2026-12-06 · 全馆三区回廊与连桥天花板全贯通收口（v37）

1. **三区天花板断缝成因与工程收口**：
   - **主厅连桥上方**：原 R8 `ARCH_ROOF_SLAB` 在 `Z = -19.80 m` 存在横向分界灯槽且 `L07` 仅在西半侧发光，`v36` 亦在该区间留有 `6.00 m` 平顶间隔。现通过 `UNIFIED_HALL_MIRROR_CUTOUT`（`X ∈ [-6.10, +6.10], Z ∈ [-36.65, -2.35], Y ∈ [7.30, 7.62]`）与两侧沟槽裁剪将南北镜池合并为单座 `34.30 m` 连续黑曜石镜面天池，并将 `L07` 居中对称平衡为连桥上方暖金面光（`[0, 7.42, -20.50]`），保持 32 原生灯清单不变。
   - **一二楼两侧看台与卡座回廊**：后置 `finalizeContinuity()` 在 `installUpperGalleryFitout` 之后隐藏分段的 `Gallery grazer valance`/`diffuser`、消隐 `WB018_ROOF_LIGHT_BANDS_COOL` 的四段断续发光槽，由 `S9_2F_GALLERY_CONTINUOUS_COVE`（`23.59 m`）与 `S9_1F_GALLERY_CONTINUOUS_SOFFIT`（`23.67 m`，贴合 `Y = 3.40 m` 横梁底面下沿 `1 mm`）实现无间断连续灯轨。
   - **一楼外圈四面环廊**：精确剔除 `P2R_VIP_BATCH_[WEFR]_*` 中 `Y ∈ [2.920, 2.986] m` 的 8 条断头/越界旧灯槽（共 `39,600` 面，100% 保留竖向玄武岩浮雕洗墙槽），挂载闭合流形 `S9_RING_CORRIDOR_CONTINUOUS_COVES`（正门门头四道 `45°` 折角绕梁 + 四角 `45°` 斜接闭合 + 四角八角顶灯），并在 `pdr-dynamic-lod.ts` 排除 `S9_` 与 `P2R_VIP_BATCH_` 以防细长灯槽被网格聚类简化截断。
2. **验证状态**：`tsc --noEmit`（0 错误）、`vitest run assets`（45 文件 / 133 项单测全绿）、`dist-r8-060-continuous-ceiling-v37-20261206`（SHA-256 `fd9ca733...`）Chrome WebGPU 8 机位 1080p 截图、256/256 碰撞体实走与页面重载均已核验通过，零报错。

## 2026-12-06 · 一楼外圈环廊四角天花色块断层清除与 45° 贴墙切角收口（v38）

1. **色块差异根因与一体顶板替换**：原 `D189-Phase2-Ring.glb` 的 `P2R_VIP_F_SOFFIT`、`W_SATIN_SOFFIT`、`E_SATIN_SOFFIT`、`R_SATIN_SOFFIT` 共用带单侧指数衰减光斑（`spill = exp(-u*2.7)*(...)`）的 `VIP smoked satin soffit` 自发光贴图，且前后廊与东西侧廊 UV 轴向相差 `90°`，导致在 `Z = +0.300 m` 与 `Z = -44.300 m` 转角接缝处出现明显黄褐与深灰跳变色块。现已在 `finalizeContinuity()` 中隐藏上述 4 块旧顶板（保留上方 `P2R_RING_CEILING` 实体碰撞层），由 `PDR-Step9-Obsidian-Ceiling.glb` 中的单张共享顶点一体顶板 `S9_RING_CONTINUOUS_SOFFIT`（`Y = 2.982 m`，各向同性微肌理，全顶点法线 `(0, -1, 0)`）无缝接管；同时将内圈灯槽四个阳角改为 `100 mm` 均匀退距的 `45°` 贴墙切角闭合环，移除突兀的横向压条与转角八角盘。
2. **验证状态**：`tsc --noEmit`（0 错误）、`vitest` 单测通过、`dist-r8-060-seamless-ring-ceiling-v38-20261206`（SHA-256 `2dc85a1e...`）Chrome WebGPU 四角近景截图、256/256 碰撞实走与页面重载（`6/6` 连续高模恢复）全部通过，零报错。

## 2026-12-06 · 外环回廊天花板方案 3（v39→v41）

1. **范围**：`PDR-Step9-Obsidian-Ceiling.glb` 新增 `S9_RING_CONTINUOUS_SOFFIT`（人字拼板）、`S9_RING_CORRIDOR_CONTINUOUS_COVES`、`S9_RING_SPINE_MIRROR_DECK`、`S9_RING_OPTICAL_SPINE_AND_INLAYS`；运行时增加 4 条朝上 RectAreaLight。
2. **实拍发现并修复**：转角金色折线跨翼交叉（改为按 45° 斜接线分翼裁切 + 单组三线斜接）；人字拼读成冷色平板（加深拼缝、调暖、降金属度）；中轴镜面映出反向标牌（改缎面烟熏玻璃）。
3. **构建注意**：glTF 导出提示 "More than one shader node tex image used for a texture"，不影响导出，采样器沿用首个贴图设置。完整构建约 6.5 分钟，98% 时间在 `forgeax:pack buildStart`。
4. **验证**：`tsc` 通过；`vitest run assets` 133/133；`dist-r8-060-ring-scheme3-ceiling-v41-20261206`（SHA-256 `cf31bf09…e806`）Chrome WebGPU 七机位 0 报错，碰撞 256/256，行走与重载正常。美术状态：待独立审查。

## 2026-12-06 · 外围回廊墙面方案 B 高模 UV 法线时机与 glTF 默认材质槽覆写（v46→v47）

1. **Blender `bmesh.faces.new` 法线初始值与三平面 UV 投影**：在 `art-source/pdr-step10-ring-walls/build_ring_walls.py` 中，`f = bm.faces.new(verts)` 创建面后其 `f.normal` 在调用 `f.normal_update()` 前恒为 `(0, 0, 0)`；若直接用 `abs(n.z) >= abs(n.x)` 判定主投影轴，竖直墙面会被误判为水平面并投影至 `(X, Z)`，导致 `v46` 石材贴图沿高度方向一维拉伸。在 `faces.new` 后立即调用 `f.normal_update()` 并重导出后，实测竖墙 `|dV/dY| = 0.404`（对应 `2.40 m` 贴图跨度），斜向暖金石脉恢复自然比例。
2. **glTF 实例化实体的空 `MeshRenderer.materials` 覆写约定**：在 `@forgeax/engine@0.6.0` 中，glTF 场景实例化出的标准网格实体若未在场景侧声明实例级材质覆盖，其 `MeshRenderer.materials` 为长度 `0` 的空数组 `[]`（渲染器回退读取 `mesh.materialSlots[*].defaultMaterialGuid`）。运行时插件替换此类实体材质时不能仅对 `r.materials` 做 `.map()`，须按 `Math.max(r.materials.length, mesh?.materialSlots?.length ?? 1, 1)` 构造槽位数组写入 `MeshRenderer.materials`；已在 `assets/pdr-step10-ring-walls.ts` 修复并补充回归单测。
3. **验证状态**：`PDR-Step10-Ring-Walls.glb`（`23,480` 三角面，`max |n·t| = 5.96e-8`，两个 glTF 采样器显式命名避免 `ambiguous-source-key`）通过 `forgeax asset import` 与 `asset verify`；`tsc --noEmit` 0 错误；`vitest run assets` 46 文件 / 137 项单测全绿；`dist-r8-060-ring-wall-schemeB-v47-20261206`（SHA-256 `e15fee0a…dd65`）Chrome WebGPU 十机位 0 报错，碰撞 256/256，西廊实走与页面重载正常。美术状态：待独立审查。

## 2026-12-07 · 跨四翼环状网格 AABB 中心误绑主厅反射探针及增量 PMREM 延迟显现（v48）

1. **环状合并网格在 `selectReflectionProbe` 下的探针串色机制**：`@forgeax/engine-render@0.6.0` 为每个 `MeshRenderer` 实体分配单一 `ReflectionProbe` 时，采用实体世界包围盒中心 `centerOf(entity)` 对各活动探针包络盒做包含测试。当外圈四翼回廊天花（`S9_RING_*`）、石墙与金框（`S10_RING_*`）及 VIP 门套（`S6_SUITE_PORTAL_ARCHITRAVES`）合并为横跨 `X ∈ [-18.4, +18.4], Z ∈ [-47.7, +3.7]` 的整环单网格时，其 3D AABB 中心落在环心主厅 `[0, ~1.2..2.98, -22.0]`，完全脱离四翼走廊探针并命中主厅 `PDR/wet-floor-deep-hall-reflection-fallback`，导致朝向 `-Z` 的走廊反射向量采样到舞台深红色 `天工引擎` LED 牌与红色舞台灯。项目层已通过 `assets/pdr-ring-wing-partition.ts` 在运行期沿四角 `45°` 斜接线按翼拆分紧凑视觉子实体、扩展四翼 `galleryProbes` 半轴至东西 `[2.12, 1.65, 22.60]` / 前后 `[17.85, 1.65, 1.88]`，并用 `pdr-ring-wing-partition.test.ts` 对正式 GLB 做 100% 探针命中回归门禁。
2. **增量 `ReflectionProbe` PMREM 预过滤的收敛窗口**：引擎通过 `commitProbeFilterStep` 跨多帧渐进完成反射探针立方体贴图预过滤，在当前场景负载下全部探针从冷启动回退 `Skylight` 切换至真实立方体贴图约需 `12–16 s`；此前 `2 s` 快速自动化截图均抓在 `Skylight` 回退期而漏检了探针串色。后续涉及反射探针或金属/半镜面材质的实机视觉门禁，须在进场后额外等待 `>= 20 s` 再抓取稳态画面。
3. **长条 `RectAreaLight` 的球形 `range` 截断注意**：`RectAreaLight.range` 在分簇与 LTC 着色中以光源中心球半径判定衰减边界；将 `44.5 m` 长的走廊洗顶灯条设为单中心 `range = 1.65 m` 会把能量截断在中心 `±1.65 m` 局部亮斑内。现已拆分为 28 段 `5.1–5.5 m` 短灯条（`range = piece * 0.5 + 0.95, intensity = 0.36`）。
4. **验证状态**：`tsc --noEmit` 0 错误；`vitest run assets` 47 文件 / 140 项单测全绿；`dist-r8-060-ring-wall-schemeB-v48-20261207`（SHA-256 `1237f2ab…56d4`）经 Chrome WebGPU 静置 `22 s` 稳态八机位实拍、东廊实走与页面重载验证零红光串色、零过曝亮斑、零报错，碰撞体 `256/256` 就绪。美术状态：待独立审查。

## 2026-12-07 · Windows WebGPU 核显自适应分档、双向隔墙遮挡与 HTTP 206 流式启动器（v49）

1. **Windows 双显卡笔记本核显路由与自适应分档**：Chromium 在 Windows 上忽略 `requestAdapter({ powerPreference: 'high-performance' })`，常将 WebGPU 绑定到 Intel UHD/Iris 或 AMD APU 核显。项目新增 `assets/pdr-windows-platform.ts` 与 `scripts/native-display-plugin.mjs` 启动前探针：在 Windows 核显/软件适配器上自动启用 `balanced`（`1280×720`）采样、`qualityLimits.textureMipSkip = 1` 及 `fogProfiles.low` / 精简 SSR 步数，并在画质面板显示实际显卡型号与 Windows 图形设置切换独显说明；Windows 独显维持 `1920×1080` 高画质不变。同时将 `package.json` 的 `startupTimeoutMs` / `frameTimeoutMs` 放宽至 `240000 / 60000 ms` 以兼容首次冷编译 DirectX 12 PSO 与 48 面反射探针捕获。
2. **双向隔墙遮挡与动态植物视距门控**：扩展 `assets/pdr-hall-occlusion.ts` 覆盖舞台后实墙与一楼东西走廊跨墙遮挡（主厅实测隐藏 `94/211` 外环高模，东廊隐藏 `31/211` 对侧高模，全部采用零 `RenderGraph` 重建的 `scale: [0,0,0]` 并排除物理碰撞体）；`assets/pdr-botanical-motion.ts` 增加 `16.5 m` 视距与隔墙门控（主厅活动变形网格由 `10` 降至 `2`）。
3. **零安装 Windows PowerShell HTTP 206 流式启动器**：新增 `play-windows.bat` 与 `scripts/serve-portable-windows.ps1`，利用 Windows 内置 `.NET HttpListener` 支持 `.bin` 资源束 `206 Partial Content` 按需流式切片与多核并行 BC7 纹理转码。
4. **验证状态**：`tsc --noEmit` 0 错误；`vitest run assets` 48 文件 / 145 项单测全绿；`dist-r8-060-windows-opt-v49-20261207`（SHA-256 `dd91754d…703a`）实机验证通过。美术状态：待独立审查。

## 2026-12-07 · 全屏半透明双页酒吧欢迎与操作指南 UI（v51）

1. **范围与性能约束**：在既有 `pdr-navigation.ui.html` / `pdr-navigation.ui.css`（保持稳定 GUID `01cf39db-5c41-4350-ba15-165fa6f1705e`）新增全屏半透明双页引导（第 1 页「欢迎来到『残影 AFTERIMAGE』酒吧」、向右翻页至第 2 页「酒吧漫游与功能按键指南」）与右上角「操作指南 · ?」常驻按钮，不引入 `backdrop-filter` 以免增加 Windows 端全屏模糊通道负担；保持 `canvas#app` 焦点使 `WASD` 按下时即刻自动收起并同步移动。
2. **验证状态**：`tsc --noEmit` 0 错误；`vitest run assets` 49 文件 / 149 项单测全绿；`dist-r8-060-welcome-guide-v51-20261207`（SHA-256 `c4180df4…0231`）与单文件离线 HTML（SHA-256 `c7dcf551…20ab`）Chrome WebGPU 实机验证 0 报错。美术状态：待独立审查。

### 2026-12-14 · v61 方向 C · DevKit 全馆验证

ForgeaX 0.6.0、Node 22.17.0、pnpm 12.15.0。在隔离的 afterlife-v61-final 以 node scripts/forgeax-native.mjs dev verify --json 期望获得运行修订。沙盒首次启动发现服务报 EPERM。本机重试进入启动阶段，在 assets/pdr-newlayout.pack.ts 的 produce 阶段报告 Invalid string length，尚未提供可验证的实时修订。类似限制曾在 0.5.1 记录。证据见 Cyberpunk/evidence/D189-phase2-ring/2026-12-14-v61-门头导视与回廊收口/dev-failure.log。开发会话问题仍开放。施工令指定的 project build、project preview 和实机 Worker 路径单独记录，不将其结果写成 dev verify 通过。
