// Open the built preview in a real, visible Chrome with WebGPU enabled and
// place the first-person character directly inside the phase-2 front ring,
// so the corridor is visible without having to find the entrance.
const PW = '/Users/arkliang/Documents/ChatGPT/chatGPT工作文件夹/UGit_Upload/forgeax-cedar-forest/.local-workdata/d189-phase2-ring/Cyberpunk-PDR-2026-11-02/Engine_Workspace/afterlife-engine/node_modules/.pnpm/playwright@1.63.0/node_modules/playwright/index.mjs';
const {chromium} = await import(PW);
const url = process.env.PDR_URL ?? 'http://127.0.0.1:64782/';
const spot = JSON.parse(process.env.PDR_SPOT ?? '[0, 1.64, 2.0]');
const yaw = Number(process.env.PDR_YAW ?? (-Math.PI / 2));

const browser = await chromium.launch({
  executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: false,
  args: ['--force-color-profile=srgb', '--force-device-scale-factor=1',
    '--enable-unsafe-webgpu', '--ignore-gpu-blocklist',
    '--disable-gpu-driver-bug-workarounds', '--disable-dawn-features=tiered_adapter_limits',
    '--no-first-run', '--no-default-browser-check'],
});
const context = await browser.newContext({viewport: {width: 1440, height: 810}});
await context.addInitScript(() => {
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
const page = await context.newPage();
await page.goto(url, {waitUntil: 'domcontentloaded', timeout: 90000});
await page.waitForFunction(() => {
  const l = document.querySelector('#forgeax-loading'), f = document.querySelector('#forgeax-fps');
  return l && l.getAttribute('aria-hidden') === 'true' && f && f.textContent && f.textContent !== 'FPS --';
}, null, {timeout: 150000, polling: 500});
await page.waitForTimeout(16000);
const placed = await page.evaluate(async ({spot, yaw}) => {
  const d = await window.__pdrGetFacade();
  if (!d) return {ok: false, reason: 'no calibration facade'};
  try { const r = await d.resetPhysical(spot, yaw); return {ok: true, result: r}; }
  catch (e) { return {ok: false, reason: String(e?.message ?? e)}; }
}, {spot, yaw});
console.log('HEADFUL OPENED ' + url + ' PLACED ' + JSON.stringify(placed));
await new Promise(() => {});
