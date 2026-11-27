// D189 phase-2 perimeter ring verification.
// Real Chrome + WebGPU against the isolated `dist-d189-phase2-ring` preview.
// Serves two jobs: four key-position photographs and four circulation tests
// driven by the engine's own native Rapier3D character controller.
//
// Usage:
//   PDR_BASE=http://localhost:64780/ PDR_OUT=<abs dir> node browser-verify.mjs
import {mkdir, writeFile} from 'node:fs/promises';
import {resolve, dirname} from 'node:path';
import {fileURLToPath} from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const PW = '/Users/arkliang/Documents/ChatGPT/chatGPT工作文件夹/UGit_Upload/forgeax-cedar-forest/.local-workdata/d189-phase2-ring/Cyberpunk-PDR-2026-11-02/Engine_Workspace/afterlife-engine/node_modules/.pnpm/playwright@1.63.0/node_modules/playwright/index.mjs';
const {chromium} = await import(PW);

const base = process.env.PDR_BASE ?? 'http://localhost:64780/';
const out = resolve(process.env.PDR_OUT ?? resolve(HERE, 'captures'));
const width = Number(process.env.PDR_WIDTH ?? 1440);
const height = Number(process.env.PDR_HEIGHT ?? 810);
const warmMs = Number(process.env.PDR_WARM_MS ?? 18000);
const skipPoses = process.env.PDR_SKIP_POSES === '1';
const walkFilter = process.env.PDR_WALK_FILTER ?? '';
await mkdir(out, {recursive: true});

const args = [
  '--force-color-profile=srgb', '--force-device-scale-factor=1',
  '--enable-unsafe-webgpu', '--ignore-gpu-blocklist',
  '--disable-gpu-driver-bug-workarounds', '--disable-dawn-features=tiered_adapter_limits',
  '--no-first-run', '--no-default-browser-check',
];
if (process.env.PDR_SOFTWARE === '1') args.push('--enable-features=Vulkan', '--use-vulkan=swiftshader', '--use-angle=swiftshader', '--use-webgpu-adapter=swiftshader');

const browser = await chromium.launch({
  executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: process.env.PDR_HEADFUL !== '1', args,
});

const report = {
  base, width, height, chrome: browser.version(), startedAt: new Date().toISOString(),
  baseline: null, poses: [], walks: [], errors: [],
};
const shadowFind = () => {
  const find = root => {
    const hit = root.querySelector('#pdr-render-diagnostics');
    if (hit) return hit.textContent ?? '';
    for (const el of root.querySelectorAll('*')) {
      if (el.shadowRoot) { const nested = find(el.shadowRoot); if (nested) return nested; }
    }
    return '';
  };
  return find(document);
};

const context = await browser.newContext({viewport: {width, height}, deviceScaleFactor: 1, ignoreHTTPSErrors: true});
const page = await context.newPage();
page.on('console', msg => { if (msg.type() === 'error') report.errors.push('console: ' + msg.text()); });
page.on('pageerror', err => report.errors.push('pageerror: ' + (err?.message ?? String(err))));
page.on('requestfailed', req => report.errors.push('requestfailed: ' + req.url() + ' ' + (req.failure()?.errorText ?? '')));

await page.addInitScript(() => {
  window.__pdrFrames = 0;
  window.addEventListener('forgeax:frame-completed', () => { window.__pdrFrames++; }, {capture: true});
  window.__pdrNav = null;
  window.__pdrPort = null;
  window.__pdrCallId = 0;
  window.__pdrPending = new Map();
  const original = EventTarget.prototype.addEventListener;
  EventTarget.prototype.addEventListener = function (type, listener, options) {
    if (type === 'message' && typeof listener === 'function') {
      if (this !== window && typeof this.postMessage === 'function') window.__pdrPort = this;
      return original.call(this, type, function (ev) {
        try {
          const d = ev?.data;
          if (d?.kind === 'status') window.__pdrNav = d;
          if (d?.channel === 'cyberpunk/d189-calibration/v1' && d.kind === 'result') {
            const p = window.__pdrPending.get(d.id);
            if (p) {
              window.__pdrPending.delete(d.id);
              d.error ? p.reject(new Error(d.error)) : p.resolve(d.result);
            }
          }
        } catch { /* ignore */ }
        return listener.call(this, ev);
      }, options);
    }
    return original.call(this, type, listener, options);
  };
  window.__pdrCall = (method, args) => new Promise((resolve, reject) => {
    const port = window.__pdrPort;
    if (!port) return reject(new Error('no HUD message port'));
    const id = ++window.__pdrCallId;
    window.__pdrPending.set(id, {resolve, reject});
    port.postMessage({channel: 'cyberpunk/d189-calibration/v1', kind: 'call', id, method, args: args ?? []});
    setTimeout(() => {
      if (window.__pdrPending.has(id)) {
        window.__pdrPending.delete(id);
        reject(new Error('calibration call timeout: ' + method));
      }
    }, 10000);
  });
  window.__pdrGetFacade = async () => {
    const ins = window.__forgeaxGameInspection;
    if (ins && typeof ins.read === 'function') {
      try { const v = await ins.read('cyberpunk.d189.calibration'); if (v) return v; } catch { /* fall through */ }
    }
    if (window.__pdrD189Calibration) return window.__pdrD189Calibration;
    if (window.__pdrPort) return new Proxy({}, {
      get: (_t, prop) => prop === 'then' ? undefined : (...args) => window.__pdrCall(prop, args),
    });
    return null;
  };
});

// Engine coordinates are (x, y, z) with z = -depth.  y is EYE height: ground
// 1.64, +3.65 deck 5.29.  yaw=0 faces -z, right=+1 is +x, forward=-1 is +z.
const DEFAULT_POSES = [
  {name: '01_前段环廊东向分流', eye: [-3.0, 1.72, 2.05], target: [16.6, 1.5, 2.05]},
  {name: '02_前段环廊西向分流', eye: [3.0, 1.72, 2.05], target: [-16.6, 1.5, 2.05]},
  {name: '03_西侧原梯口平层门洞', eye: [-9.5, 1.70, -15.2], target: [-19.6, 1.8, -13.2]},
  {name: '04_西侧封闭外梯与落台', eye: [-19.4, 1.68, -10.15], target: [-19.4, 4.0, -16.8]},
  {name: '05_东侧原梯口平层门洞', eye: [9.5, 1.70, -15.2], target: [19.6, 1.8, -13.2]},
  {name: '06_横桥互通与看台', eye: [0, 5.29, -21.2], target: [-12.8, 4.2, -24.0]},
  {name: '07_舞台背后环廊', eye: [0, 1.72, -46.0], target: [-16.5, 1.5, -46.0]},
  {name: '08_独立外入口门框', eye: [-5.0, 1.75, 1.40], target: [1.2, 1.6, 3.55]},
  {name: '09_大厅深处直望敞开大门与环廊', eye: [0, 1.70, -6.2], target: [0, 1.55, 3.4]},
  {name: '10_独立外入口门斗', eye: [0, 1.72, 2.0], target: [0, 1.62, 7.20]},
  {name: '11_西侧楼梯内墙和梯脚', eye: [-19.65, 4.25, -16.75], target: [-17.9, 1.25, -11.7]},
  {name: '12_东侧楼梯内墙和梯脚', eye: [19.65, 4.25, -16.75], target: [17.9, 1.25, -11.7]},
  {name: '13_西侧二楼接驳口', eye: [-16.0, 5.29, -21.2], target: [0, 4.0, -21.2]},
  {name: '14_东侧二楼接驳口', eye: [16.0, 5.29, -21.2], target: [0, 4.0, -21.2]},
  {name: '15_西侧落台接驳及封顶', eye: [-19.95, 5.15, -20.4], target: [-13.9, 5.6, -21.3]},
  {name: '16_东侧落台接驳及封顶', eye: [19.95, 5.15, -20.4], target: [13.9, 5.6, -21.3]},
  {name: '17_大厅回看西侧完整墙面', eye: [-9.0, 1.70, -15.0], target: [-14.1, 3.0, -15.0]},
  {name: '18_旧大厅舞台正面', eye: [0, 1.72, -30.4], target: [0, 2.95, -43]},
  {name: '19_东侧封闭外梯与落台', eye: [19.4, 1.68, -10.15], target: [19.4, 4.0, -16.8]},
  {name: '20_西侧环廊通向梯脚', eye: [-16.55, 1.70, -13.9], target: [-17.9, 1.55, -11.0]},
  {name: '21_东侧环廊通向梯脚', eye: [16.55, 1.70, -13.9], target: [17.9, 1.55, -11.0]},
];
const POSES = process.env.PDR_POSES_JSON ? JSON.parse(process.env.PDR_POSES_JSON) : DEFAULT_POSES;

// Each walk is a sequence of native diagnostic intents on ONE continuous
// trajectory.  right/forward are resolved by the engine's horizontalIntent()
// with yaw=0, so a turn needs no teleport and the route stays continuous.
const DEFAULT_WALKS = [
  {name: 'E_出生点穿敞开大门进入前段环廊', reset: [0, 1.64, -1.1], steps: [
    {label: '后退穿过敞开的 AFTERIMAGE 内门', right: 0, forward: -1, ticks: 90},
    {label: '进入前段环廊后向西分流', right: -1, forward: 0, ticks: 120},
  ]},
  {name: 'A_外入口西向分流', reset: [0, 1.64, 2.0], steps: [
    {label: '南段向西至西南角', right: -1, forward: 0, ticks: 340},
  ]},
  {name: 'A_外入口东向分流', reset: [0, 1.64, 2.0], steps: [
    {label: '南段向东至东南角', right: 1, forward: 0, ticks: 340},
  ]},
  {name: 'B_四面环廊连续一整圈', reset: [0, 1.64, 2.0], steps: [
    {label: '南段向西', right: -1, forward: 0, ticks: 340},
    {label: '西段向北', right: 0, forward: 1, ticks: 1030},
    {label: '北段向东', right: 1, forward: 0, ticks: 690},
    {label: '东段向南', right: 0, forward: -1, ticks: 1030},
    {label: '南段回中心', right: -1, forward: 0, ticks: 340},
  ]},
  {name: 'C_西侧原梯口进外梯上看台', reset: [-10.0, 1.64, -15.2], steps: [
    {label: '穿西侧平层门洞进环廊', right: -1, forward: 0, ticks: 140},
    {label: '沿环廊向正门方向转弯', right: 0, forward: -1, ticks: 86},
    {label: '转入外侧楼梯凹位', right: -1, forward: 0, ticks: 65},
    {label: '沿22级踏步上行', right: 0, forward: 1, ticks: 160},
    {label: '经落台走向接驳门洞', right: 0, forward: 1, ticks: 90},
    {label: '短接桥进入西侧看台', right: 1, forward: 0, ticks: 160},
  ]},
  {name: 'C_东侧原梯口进外梯上看台', reset: [10.0, 1.64, -15.2], steps: [
    {label: '穿东侧平层门洞进环廊', right: 1, forward: 0, ticks: 140},
    {label: '沿环廊向正门方向转弯', right: 0, forward: -1, ticks: 86},
    {label: '转入外侧楼梯凹位', right: 1, forward: 0, ticks: 65},
    {label: '沿22级踏步上行', right: 0, forward: 1, ticks: 160},
    {label: '经落台走向接驳门洞', right: 0, forward: 1, ticks: 90},
    {label: '短接桥进入东侧看台', right: -1, forward: 0, ticks: 160},
  ]},
  {name: 'D_横桥东西互通', reset: [0, 5.29, -21.2], steps: [
    {label: '横桥向东看台', right: 1, forward: 0, ticks: 175},
    {label: '横桥折返向西看台', right: -1, forward: 0, ticks: 350},
  ]},
];

for (const [side, label] of [[-1, '西'], [1, '东']]) {
  DEFAULT_WALKS.push({
    name: 'F_' + label + '侧看台走外梯回大厅', reset: [side * 12, 5.29, -21.2], steps: [
      {label: '短接桥进入外梯落台', right: side, forward: 0, ticks: 160},
      {label: '沿外梯下行到首层', right: 0, forward: -1, ticks: 219},
      {label: '从梯脚回到环廊', right: -side, forward: 0, ticks: 65},
      {label: '沿环廊转向原梯口', right: 0, forward: 1, ticks: 89},
      {label: '通过原梯口平层门洞回到大厅', right: -side, forward: 0, ticks: 140},
    ],
  }, {
    name: 'G_' + label + '梯内墙阻行', reset: [side * 19.50, 3.80, -15.10], steps: [
      {label: '向环廊侧横移直到内墙', right: -side, forward: 0, ticks: 72},
    ],
  }, {
    name: 'H_' + label + '二楼接驳侧墙阻行', reset: [side * 16.0, 5.29, -21.2], steps: [
      {label: '横穿连接带直到侧墙', right: 0, forward: 1, ticks: 65},
    ],
  });
}
const WALKS = process.env.PDR_WALKS_JSON ? JSON.parse(process.env.PDR_WALKS_JSON) : DEFAULT_WALKS;

const readNav = () => page.evaluate(async () => {
  const d = await window.__pdrGetFacade();
  const n = await d.readNavigation();
  return {ticks: n.physical.ticks, position: n.physical.position,
    feetY: n.physical.feetY, grounded: n.physical.grounded,
    blockedTicks: n.physical.blockedTicks, traceLength: n.physical.trace.length,
    backend: n.physical.backend, surface: n.physical.surface,
    camera: n.camera, freeMove: n.freeMove, keyboardAllowed: n.keyboardAllowed};
});

const waitForScene = async () => {
  const result = await page.waitForFunction(() => {
    const fatal = document.querySelector('#forgeax-fatal');
    const error = fatal?.innerText?.trim();
    if (error && getComputedStyle(fatal).display !== 'none') return {error};
    const loading = document.querySelector('#forgeax-loading');
    const fps = document.querySelector('#forgeax-fps');
    return loading?.getAttribute('aria-hidden') === 'true' && fps?.textContent && fps.textContent !== 'FPS --'
      ? {ready: true} : false;
  }, null, {timeout: 150000, polling: 500});
  const state = await result.jsonValue();
  if (state.error) throw new Error(state.error);
};

try {
  console.log('OPEN ' + base);
  await page.goto(base, {waitUntil: 'domcontentloaded', timeout: 90000});
  await waitForScene();
  report.fpsAtReady = await page.locator('#forgeax-fps').textContent();
  console.log('READY fps=' + report.fpsAtReady);
  await page.waitForTimeout(warmMs);

  report.baseline = await page.evaluate(async () => {
    const d = await window.__pdrGetFacade();
    if (!d) return {ok: false, reason: 'no calibration facade'};
    const col = await d.readCollision();
    const p2 = await d.readPhase2();
    const nav = await d.readNavigation();
    return {ok: true,
      collision: {ready: col.ready, expected: col.expected, pending: col.pending,
        admitted: col.admitted, excludedCount: col.excluded.length,
        phase2Pending: col.pendingNames.filter(n => n.startsWith('PDR/')).length,
        entranceExcluded: col.excluded.filter(n => /ENTRANCE|ARCH_WALL_SOUTH/i.test(n)),
        entranceRoster: col.roster.filter(x => /ENTRANCE|ARCH_WALL_SOUTH/i.test(x.name ?? ''))},
      phase2: {sceneNodes: p2.sceneNodes, renamed: p2.renamed,
        hiddenOriginalStairs: p2.hiddenOriginalStairs, hallWallBound: p2.hallWallBound,
        wallSlot: p2.wallSlot, solidNames: p2.solidNames.length,
        retiredColliders: p2.retiredColliders, portalCut: p2.portalCut,
        upperCut: p2.upperCut,
        entranceDoor: p2.entranceDoor,
        portalJambs: p2.portalJambs,
        upperJambs: p2.upperJambs, streetVestibule: p2.streetVestibule,
        vestibuleColliders: p2.vestibuleColliders,
        wallBounds: p2.wallBounds, ringBounds: p2.ringBounds},
      navigation: {mode: nav.mode, camera: nav.camera, freeMove: nav.freeMove,
        eyeHeightM: nav.eyeHeightM, position: nav.physical.position,
        grounded: nav.physical.grounded, backend: nav.physical.backend},
    };
  });
  console.log('BASELINE ' + JSON.stringify(report.baseline?.collision ?? report.baseline));

  // ---- D189 phase 2: the AFTERIMAGE inner door must read OPEN by default,
  //      and the F-equivalent facade call must really swing both leaves. ----
  const doorShot = async (file) => {
    await page.evaluate(async () => {
      const d = await window.__pdrGetFacade();
      await d.inspectAsset([0, 1.64, -2.6], [0, 1.55, 3.4]);
    });
    await page.waitForTimeout(900);
    await page.screenshot({path: resolve(out, file), type: 'jpeg', quality: 92});
  };
  report.entranceDoor = await page.evaluate(async () => {
    const d = await window.__pdrGetFacade();
    if (!d) return {ok: false, reason: 'no calibration facade'};
    return {ok: true, initial: await d.readEntranceDoor()};
  });
  await doorShot('D0_正门默认敞开.jpg');
  if (report.entranceDoor.ok) {
    report.entranceDoor.closeRequest = await page.evaluate(async () => {
      const d = await window.__pdrGetFacade();
      return await d.setEntranceDoor(false);
    });
    await page.waitForTimeout(1400);
    report.entranceDoor.closed = await page.evaluate(async () => {
      const d = await window.__pdrGetFacade();
      return await d.readEntranceDoor();
    });
    await doorShot('D1_正门关闭对照.jpg');
    report.entranceDoor.openRequest = await page.evaluate(async () => {
      const d = await window.__pdrGetFacade();
      return await d.setEntranceDoor(true);
    });
    await page.waitForTimeout(1400);
    report.entranceDoor.reopened = await page.evaluate(async () => {
      const d = await window.__pdrGetFacade();
      return await d.readEntranceDoor();
    });
  }
  console.log('DOOR ' + JSON.stringify(report.entranceDoor));

  // ---- Real keyboard path: F must swing the AFTERIMAGE inner door, and G
  //      must still own the former free-move debug toggle (no input collision).
  //      The facade round-trip above only proves the state machine; this proves
  //      canvas focus -> InputSnapshot -> edge detection -> setEntranceDoor. ----
  report.keyboardF = {ok: false};
  try {
    const fp = await page.evaluate(async () => {
      const d = await window.__pdrGetFacade();
      if (!d) return {ok: false, reason: 'no calibration facade'};
      return {ok: true, camera: await d.enterFirstPerson(), nav: await d.readNavigation()};
    });
    // A real pointerdown on the canvas is what flips keyboardAllowed=true.
    await page.mouse.click(Math.round(width / 2), Math.round(height / 2));
    await page.waitForTimeout(350);
    const before = await page.evaluate(async () => {
      const d = await window.__pdrGetFacade();
      return {door: await d.readEntranceDoor(), nav: await d.readNavigation()};
    });
    // Hold each key across several engine frames; a bare press() can fall
    // between two InputSnapshot samples and be missed entirely.
    const press = async code => {
      await page.keyboard.down(code);
      await page.waitForTimeout(280);
      await page.keyboard.up(code);
      await page.waitForTimeout(280);
    };
    const readDoor = () => page.evaluate(async () => (await window.__pdrGetFacade()).readEntranceDoor());
    const readNav = () => page.evaluate(async () => (await window.__pdrGetFacade()).readNavigation());
    await press('f');
    const afterFirstF = await readDoor();
    await press('f');
    const afterSecondF = await readDoor();
    await press('g');
    const afterG = await readNav();
    await press('g');
    const afterGRestore = await readNav();
    const hudDoorText = await page.evaluate(() => {
      for (const el of document.querySelectorAll('*')) {
        const node = el.shadowRoot?.querySelector('[data-ui-part="door"]');
        if (node) return node.textContent ?? '';
      }
      return '';
    });
    report.keyboardF = {
      ok: true, camera: fp.camera, keyboardAllowed: before.nav.keyboardAllowed,
      freeMoveBefore: before.nav.freeMove,
      before: before.door, afterFirstF, afterSecondF,
      freeMoveAfterG: afterG.freeMove, freeMoveAfterGRestore: afterGRestore.freeMove,
      hudDoorText,
      fClosed: before.door.target === true && afterFirstF.target === false,
      fReopened: afterSecondF.target === true,
      gTogglesFreeMove: afterG.freeMove === false && afterGRestore.freeMove === true,
      hudShowsF: hudDoorText.includes('F') && !hudDoorText.includes('按 E'),
    };
    console.log('KEYF ' + JSON.stringify(report.keyboardF));

    const resetAt = async (eye) => {
      await page.evaluate(async (position) => (await window.__pdrGetFacade()).resetPhysical(position, 0), eye);
      await page.waitForTimeout(350);
    };
    await resetAt([0, 1.64, -8]);
    const farBefore = await readDoor();
    await press('f');
    const farAfter = await readDoor();
    await page.evaluate(async () => (await window.__pdrGetFacade()).setEntranceDoor(true));
    await page.waitForTimeout(950);
    await resetAt([0, 1.64, 0.15]);
    const thresholdBefore = await readDoor();
    await press('f');
    const thresholdAfter = await readDoor();
    report.doorInteractionScope = {
      farBefore: farBefore.target, farAfter: farAfter.target,
      thresholdBefore: thresholdBefore.target, thresholdAfter: thresholdAfter.target,
      openingInitiallyBlocks: report.entranceDoor.openRequest?.blocking === true,
      reopeningEventuallyPasses: report.entranceDoor.reopened?.blocking === false,
    };
    console.log('DOOR SCOPE ' + JSON.stringify(report.doorInteractionScope));
    await resetAt([0, 1.64, -1.1]);

    // Restore the default open doorway before taking the photographs below.
    await page.evaluate(async () => (await window.__pdrGetFacade()).setEntranceDoor(true));
    await page.waitForTimeout(1400);
  } catch (err) {
    report.keyboardF.error = String(err);
    report.errors.push('keyboardF: ' + String(err));
    console.log('KEYF FAIL ' + String(err));
  }

  // ---- Paired control test: a CLOSED door must stop the native capsule and
  //      an OPEN door must let it through. Identical spawn, identical 90-tick
  //      backward intent; only the door state differs. ----
  report.doorBarrier = {ok: false};
  const walkThroughDoor = async (label, open, file) => {
    await page.evaluate(async ({open}) => {
      const d = await window.__pdrGetFacade();
      await d.setEntranceDoor(open);
    }, {open});
    await page.waitForTimeout(1400); // let the 0.7 s swing fully settle
    await page.evaluate(async () => {
      const d = await window.__pdrGetFacade();
      await d.resetPhysical([0, 1.64, -1.1], 0);
    });
    await page.waitForTimeout(700);
    const before = await readNav();
    await page.evaluate(async () => {
      const d = await window.__pdrGetFacade();
      await d.testPhysical(0, -1, 90, false, true);
    });
    const deadline = Date.now() + 30000;
    let after = await readNav();
    while (Date.now() < deadline && after.ticks - before.ticks < 92) {
      await page.waitForTimeout(400);
      after = await readNav();
    }
    // The walk was measured with yaw=0 (facing the stage). Turn the capsule in
    // place toward +z for the evidence shot, so the photo actually shows the
    // closed leaves in the face / the open passage beyond, not the stage.
    // capsule centre -> eye: add eyeHeight(1.64) - centreAboveFeet(0.89).
    await page.evaluate(async ({p}) => {
      const d = await window.__pdrGetFacade();
      await d.resetPhysical([p[0], p[1] + 0.75, p[2]], Math.PI);
    }, {p: after.position});
    await page.waitForTimeout(600);
    const shot = resolve(out, file);
    await page.screenshot({path: shot, type: 'jpeg', quality: 92});
    return {label, open, before: before.position, after: after.position,
      feetY: after.feetY, blockedTicks: after.blockedTicks, file: shot};
  };
  try {
    const closed = await walkThroughDoor('关门阻行', false, 'D2_关门阻行第一人称.jpg');
    const opened = await walkThroughDoor('开门放行', true, 'D3_开门放行第一人称.jpg');
    report.doorBarrier = {
      ok: true, closed, opened,
      closedStopped: closed.after[2] < 0.0,
      openedPassed: opened.after[2] > 1.0,
      separation: Number((opened.after[2] - closed.after[2]).toFixed(2)),
    };
    console.log('BARRIER ' + JSON.stringify(report.doorBarrier));
    // Restore the default open doorway for the photographs and walks below.
    await page.evaluate(async () => (await window.__pdrGetFacade()).setEntranceDoor(true));
    await page.waitForTimeout(1400);
  } catch (err) {
    report.doorBarrier.error = String(err);
    report.errors.push('doorBarrier: ' + String(err));
    console.log('BARRIER FAIL ' + String(err));
  }

  // ---- Four key-position photographs (plus three supporting angles) ----
  for (const p of (skipPoses ? [] : POSES)) {
    const rec = {name: p.name, eye: p.eye, target: p.target};
    rec.pose = await page.evaluate(async ({eye, target}) => {
      const d = await window.__pdrGetFacade();
      return await d.inspectAsset(eye, target);
    }, {eye: p.eye, target: p.target});
    await page.waitForTimeout(1500);
    rec.file = resolve(out, p.name + '.jpg');
    await page.screenshot({path: rec.file, type: 'jpeg', quality: 92});
    rec.fps = await page.locator('#forgeax-fps').textContent();
    report.poses.push(rec);
    console.log('SHOT ' + rec.file);
  }

  // ---- Native circulation tests ----
  for (const w of WALKS.filter(x => !walkFilter || x.name.includes(walkFilter))) {
    const rec = {name: w.name, reset: w.reset, steps: []};
    try {
      await page.evaluate(async ({start}) => {
        const d = await window.__pdrGetFacade();
        await d.resetPhysical(start, 0);
      }, {start: w.reset});
      await page.waitForTimeout(700);
      rec.start = await readNav();
      for (const s of w.steps) {
        const ticksBefore = (await readNav()).ticks;
        await page.evaluate(async ({right, forward, ticks}) => {
          const d = await window.__pdrGetFacade();
          await d.testPhysical(right, forward, ticks, false, true);
        }, {right: s.right, forward: s.forward, ticks: s.ticks});
        // A diagnostic intent consumes exactly `ticks` fixed steps; poll the
        // engine's own tick counter so each leg is measured, not guessed.
        const deadline = Date.now() + Math.max(30000, s.ticks * 90);
        let nav = await readNav();
        while (Date.now() < deadline && nav.ticks - ticksBefore < s.ticks + 2) {
          await page.waitForTimeout(400);
          nav = await readNav();
        }
        const trace = await page.evaluate(async () => {
          const d = await window.__pdrGetFacade();
          const n = await d.readNavigation();
          const t = n.physical.trace;
          return t.filter((_, i) => i % Math.max(1, Math.floor(t.length / 8)) === 0)
            .map(x => ({tick: x.tick, p: x.p, feetY: x.feetY, grounded: x.grounded,
              blocked: Math.hypot(x.actual[0], x.actual[2]) < Math.hypot(x.desired[0], x.desired[2]) * .3}));
        });
        const step = {label: s.label, right: s.right, forward: s.forward, ticks: s.ticks,
          elapsedTicks: nav.ticks - ticksBefore, position: nav.position,
          feetY: nav.feetY, grounded: nav.grounded,
          blockedTicks: nav.blockedTicks, traceLength: nav.traceLength, sample: trace};
        rec.steps.push(step);
        console.log('WALK ' + w.name + ' / ' + s.label + ' -> ' +
          JSON.stringify(step.position.map(v => Number(v.toFixed(2)))) +
          ' feetY=' + Number(step.feetY.toFixed(2)) + ' blocked=' + step.blockedTicks);
      }
      rec.end = await readNav();
    } catch (e) {
      rec.failure = e?.message ?? String(e);
      console.log('WALK FAIL ' + w.name + ': ' + rec.failure);
    }
    report.walks.push(rec);
    await writeFile(resolve(out, 'verify-report.json'), JSON.stringify(report, null, 2));
  }

  report.hudCollision = await page.evaluate(() => {
    const find = root => {
      const hit = root.querySelector('[data-ui-part="collision"]');
      if (hit) return hit.textContent ?? '';
      for (const el of root.querySelectorAll('*')) {
        if (el.shadowRoot) { const nested = find(el.shadowRoot); if (nested) return nested; }
      }
      return '';
    };
    return find(document);
  });
  report.navStatus = await page.evaluate(() => {
    const s = window.__pdrNav;
    return s ? {collisionReady: s.collisionReady, admitted: s.admitted, total: s.total,
      firstPerson: s.firstPerson, freeMove: s.freeMove, grounded: s.grounded,
      position: s.position} : null;
  });
  report.fps = await page.locator('#forgeax-fps').textContent();
  report.frames = await page.evaluate(() => window.__pdrFrames ?? 0);
  report.fatal = await page.evaluate(() => {
    const el = document.querySelector('#forgeax-fatal');
    return el && getComputedStyle(el).display !== 'none' ? (el.textContent ?? '').slice(0, 400) : null;
  });
  report.renderReadout = (await page.evaluate(shadowFind)).slice(0, 2000);
  if (process.env.PDR_RELOAD_CHECK === '1') {
    await page.reload({waitUntil: 'domcontentloaded', timeout: 90000});
    await waitForScene();
    await page.waitForFunction(() => window.__pdrNav?.collisionReady === true, null, {timeout: 120000});
    await page.mouse.click(Math.round(width / 2), Math.round(height / 2));
    await page.waitForFunction(() => window.__pdrNav?.keyboardAllowed === true, null, {timeout: 10000});
    const before = await readNav();
    await page.keyboard.down('s');
    try {
      await page.waitForFunction((z) => window.__pdrNav?.position?.[2] > z + 0.30,
        before.position[2], {timeout: 5000});
    } finally {
      await page.keyboard.up('s');
    }
    const after = await readNav();
    report.reload = {before: before.position, after: after.position,
      moved: after.position[2] > before.position[2] + 0.30,
      keyboardAllowed: before.keyboardAllowed,
      collisionReady: await page.evaluate(() => window.__pdrNav?.collisionReady)};
    console.log('RELOAD ' + JSON.stringify(report.reload));
  }
} catch (e) {
  report.failure = e?.message ?? String(e);
  console.log('FAIL: ' + report.failure);
  try { await page.screenshot({path: resolve(out, 'FAILED.png')}); } catch { /* ignore */ }
} finally {
  report.finishedAt = new Date().toISOString();
  await writeFile(resolve(out, 'verify-report.json'), JSON.stringify(report, null, 2));
  await context.close();
  await browser.close();
}
console.log('DONE ' + resolve(out, 'verify-report.json'));
