// Locate the mesh sitting in front of the west level portal and inspect any
// runtime globals that expose the ECS world / visibility state.
import {writeFile} from 'node:fs/promises';
import {resolve, dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url));
const PW = '/Users/arkliang/Documents/ChatGPT/chatGPT工作文件夹/UGit_Upload/forgeax-cedar-forest/.local-workdata/d189-phase2-ring/Cyberpunk-PDR-2026-11-02/Engine_Workspace/afterlife-engine/node_modules/.pnpm/playwright@1.63.0/node_modules/playwright/index.mjs';
const {chromium} = await import(PW);
const base = process.env.PDR_BASE ?? 'http://localhost:64780/';
const browser = await chromium.launch({
  executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true,
  args: ['--force-color-profile=srgb', '--enable-unsafe-webgpu', '--ignore-gpu-blocklist',
    '--disable-gpu-driver-bug-workarounds', '--disable-dawn-features=tiered_adapter_limits',
    '--no-first-run', '--no-default-browser-check'],
});
const context = await browser.newContext({viewport: {width: 1280, height: 720}});
const page = await context.newPage();
await page.addInitScript(() => {
  window.__pdrPort = null; window.__pdrCallId = 0; window.__pdrPending = new Map();
  const original = EventTarget.prototype.addEventListener;
  EventTarget.prototype.addEventListener = function (type, listener, options) {
    if (type === 'message' && typeof listener === 'function') {
      if (this !== window && typeof this.postMessage === 'function') window.__pdrPort = this;
      return original.call(this, type, function (ev) {
        try {
          const d = ev?.data;
          if (d?.channel === 'cyberpunk/d189-calibration/v1' && d.kind === 'result') {
            const p = window.__pdrPending.get(d.id);
            if (p) { window.__pdrPending.delete(d.id); d.error ? p.reject(new Error(d.error)) : p.resolve(d.result); }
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
    setTimeout(() => { if (window.__pdrPending.has(id)) { window.__pdrPending.delete(id); reject(new Error('timeout ' + method)); } }, 10000);
  });
  window.__pdrGetFacade = async () => {
    const ins = window.__forgeaxGameInspection;
    if (ins && typeof ins.read === 'function') {
      try { const v = await ins.read('cyberpunk.d189.calibration'); if (v) return v; } catch { /* fall through */ }
    }
    if (window.__pdrD189Calibration) return window.__pdrD189Calibration;
    if (window.__pdrPort) return new Proxy({}, {get: (_t, p) => p === 'then' ? undefined : (...a) => window.__pdrCall(p, a)});
    return null;
  };
});
const result = {};
try {
  await page.goto(base, {waitUntil: 'domcontentloaded', timeout: 90000});
  await page.waitForFunction(() => {
    const l = document.querySelector('#forgeax-loading'), f = document.querySelector('#forgeax-fps');
    return l && l.getAttribute('aria-hidden') === 'true' && f && f.textContent && f.textContent !== 'FPS --';
  }, null, {timeout: 150000, polling: 500});
  await page.waitForTimeout(14000);
  result.globals = await page.evaluate(() => Object.keys(window).filter(k => /forgeax|world|ecs|inspection/i.test(k)).slice(0, 60));
  result.bounds = await page.evaluate(async () => {
    const d = await window.__pdrGetFacade();
    const all = await d.readAllBounds();
    const hit = (b, lo, hi) => {
      const min = b.min, max = b.max;
      if (!min || !max) return false;
      return min[0] <= hi[0] && max[0] >= lo[0] && min[1] <= hi[1] && max[1] >= lo[1] && min[2] <= hi[2] && max[2] >= lo[2];
    };
    const rows = Array.isArray(all) ? all : (all?.rows ?? Object.values(all));
    return rows.filter(r => hit(r, [-22, -1, -23], [-8, 7, -9]))
      .map(r => ({name: r.name, min: r.min, max: r.max, status: r.status, entity: r.entity}));
  });
  result.portalBlockers = await page.evaluate(async () => {
    const d = await window.__pdrGetFacade();
    const all = await d.readAllBounds();
    const rows = Array.isArray(all) ? all : (all?.rows ?? Object.values(all));
    const boxes = [
      {side: 'W', lo: [-14.6, -0.1, -16.7], hi: [-13.9, 2.9, -13.7]},
      {side: 'E', lo: [13.9, -0.1, -16.7], hi: [14.6, 2.9, -13.7]},
    ];
    const overlap = (b, lo, hi) => b.min && b.max &&
      b.min[0] <= hi[0] && b.max[0] >= lo[0] && b.min[1] <= hi[1] && b.max[1] >= lo[1] &&
      b.min[2] <= hi[2] && b.max[2] >= lo[2];
    return boxes.flatMap(box => rows.filter(r => overlap(r, box.lo, box.hi))
      .map(r => ({side: box.side, name: r.name, entity: r.entity,
        min: r.min?.map(v => Number(v.toFixed(2))), max: r.max?.map(v => Number(v.toFixed(2)))})));
  });
  result.upperBlockers = await page.evaluate(async () => {
    const d = await window.__pdrGetFacade();
    const all = await d.readAllBounds();
    const rows = Array.isArray(all) ? all : (all?.rows ?? Object.values(all));
    const boxes = [
      {side: 'W_UPPER', lo: [-14.65, 3.25, -22.50], hi: [-13.85, 6.50, -19.90]},
      {side: 'E_UPPER', lo: [13.85, 3.25, -22.50], hi: [14.65, 6.50, -19.90]},
      {side: 'W_STAIR_VIEW', lo: [-21.30, 0.00, -18.00], hi: [-13.80, 6.50, -11.40]},
      {side: 'E_STAIR_VIEW', lo: [13.80, 0.00, -18.00], hi: [21.30, 6.50, -11.40]},
    ];
    const overlap = (b, lo, hi) => b.min && b.max &&
      b.min[0] <= hi[0] && b.max[0] >= lo[0] && b.min[1] <= hi[1] && b.max[1] >= lo[1] &&
      b.min[2] <= hi[2] && b.max[2] >= lo[2];
    return boxes.flatMap(box => rows.filter(r => overlap(r, box.lo, box.hi))
      .map(r => ({side: box.side, name: r.name, entity: r.entity, status: r.status,
        min: r.min?.map(v => Number(v.toFixed(2))), max: r.max?.map(v => Number(v.toFixed(2)))})));
  });
  result.stairNames = await page.evaluate(async () => {
    const d = await window.__pdrGetFacade();
    const all = await d.readAllBounds();
    const rows = Array.isArray(all) ? all : (all?.rows ?? Object.values(all));
    return rows.filter(r => /STAIR|STEP|PERF|COATED/i.test(r.name ?? '')).map(r => r.name);
  });
} catch (e) {
  result.failure = e?.message ?? String(e);
} finally {
  await writeFile(resolve(HERE, 'captures', 'probe-scene.json'), JSON.stringify(result, null, 2));
  await context.close(); await browser.close();
}
console.log(JSON.stringify(result, null, 2).slice(0, 12000));
