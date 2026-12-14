import { readdir, writeFile, mkdir } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { createHash } from 'node:crypto';

const { waitForSceneCollision } = await import(resolve('scripts/wait-scene-collision.mjs'));
const dir = resolve('node_modules/.pnpm');
const pkg = (await readdir(dir)).find(name => name.startsWith('playwright-core@'));
const { chromium } = createRequire(import.meta.url)(resolve(dir, pkg, 'node_modules/playwright-core'));

const [port, label, outDir] = process.argv.slice(2);
const out = resolve(outDir);
await mkdir(out, { recursive: true });

const BENCH_VIEWS = [
  ['00-hall', [0, 1.64, -9.5], [0, 3.25, -32]],
  ['01-node', [0.74, 2.81, -18.8], [0, 3.4, -19.86]],
  ['03-front', [-9.45, 1.42, -24.7], [-12.56, 0.68, -24.65]],
  ['04-stool', [8.31, 1.19, -8.34], [9.2422, 0.48, -8.8]],
];

const SNAPSHOT_VIEWS = [
  ['00-hall', [0, 1.64, -9.5], [0, 3.25, -32]],
  ['01-node', [0.74, 2.81, -18.8], [0, 3.4, -19.86]],
  ['02-foot', [-3.24, 1.11, -39.86], [-4.34, 0.89, -42.68]],
  ['03-open', [-15.42, 1.64, -6], [-18.22, 1.64, -6]],
  ['bar', [9.73, 1.4, -8.04], [10.48, 1.13, -7.86]],
  ['booth', [-11.38, 1.2, -24.26], [-12.56, 0.72, -24.65]],
  ['room-W04', [-27.19, 0.95, -3.244], [-25.95, 0.48, -4.0]],
  ['dj', [0.42, 2.38, -40.48], [0, 1.54, -41.7]],
  ['VIP_E1', [11.22, 4.953, -31.74], [12.3, 4.613, -31.74]],
  ['07-corner', [-16.52, 1.64, -46.61], [-14.409, 1.3, -44.405]],
  ['08-vitrine', [15.55, 1.64, -31.75], [17.55, 1.62, -33.83]],
  ['09-entry', [0, 1.64, 2.7], [0, 0.04, 0.13]],
];

const browser = await chromium.launch({
  channel: 'chrome',
  headless: false,
  args: ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist'],
});
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
const report = { label, errors: [], views: {}, heapSamples: [], gpuPasses: null, extraScreenshots: [] };
page.on('pageerror', err => report.errors.push(err.message));
page.on('console', msg => { if (msg.type() === 'error') report.errors.push(msg.text()); });

try {
  await page.goto(`http://localhost:${port}/?tutorial=off`, { waitUntil: 'domcontentloaded' });
  const { worker, collision } = await waitForSceneCollision(page, 180000);
  await page.waitForFunction(
    () => document.querySelector('#forgeax-loading')?.getAttribute('aria-hidden') === 'true',
    undefined,
    { timeout: 120000 },
  );
  await page.waitForTimeout(2200);
  await page.click('canvas#app');
  report.collision = collision;

  const res = await page.request.get(`http://localhost:${port}/forgeax-dist.json`);
  report.manifest = createHash('sha256').update(await res.body()).digest('hex');

  // Warmup
  await page.waitForTimeout(6000);

  // Measure 4 benchmark views (6s HUD samples each for quick, repeatable comparison + per-pass stats on 00-hall)
  for (const [name, eye, target] of BENCH_VIEWS) {
    await worker.evaluate(([e, t]) => globalThis.__pdrD189Calibration.inspectAsset(e, t), [eye, target]);
    await page.waitForTimeout(2500);
    const stat = await page.evaluate(async () => {
      const list = [];
      for (let i = 0; i < 6; i++) {
        await new Promise(r => setTimeout(r, 1000));
        list.push({
          hud: document.querySelector('#forgeax-fps')?.textContent ?? '',
          gap: document.querySelector('#forgeax-frame-gap')?.textContent ?? '',
        });
      }
      return list;
    });
    const samples = stat.map(s => Number((s.hud.match(/[0-9]+(?:\.[0-9]+)?/) || [0])[0]));
    const mean = samples.reduce((a, b) => a + b, 0) / samples.length;
    const occ = await worker.evaluate(() => globalThis.__pdrD189Calibration.readHallOcclusion());
    report.views[name] = { mean: Number(mean.toFixed(2)), samples, occ, gap: stat[0].gap };
    console.log(`[${label}] ${name}: mean=${mean.toFixed(2)} FPS | samples=${samples.join(',')} | occ=${occ.hidden}/${occ.candidates} finish=${occ.finishHidden}/${occ.finishCount}`);
  }

  // Per-pass WebGPU count breakdown & frame intervals on 00-hall (3.2s window)
  await worker.evaluate(([e, t]) => globalThis.__pdrD189Calibration.inspectAsset(e, t), [BENCH_VIEWS[0][1], BENCH_VIEWS[0][2]]);
  await page.waitForTimeout(1500);
  report.gpuPasses = await worker.evaluate(async () => {
    const enc = GPUCommandEncoder.prototype, pass = GPURenderPassEncoder.prototype, begin = enc.beginRenderPass;
    const ctx = GPUCanvasContext.prototype, getTex = ctx.getCurrentTexture;
    const passes = {}, old = {}, groups = new WeakMap(), frameTimes = [];
    let lastTex, submits = 0;
    ctx.getCurrentTexture = function (...args) {
      const v = getTex.apply(this, args);
      if (v.width === 1920 && v !== lastTex) { lastTex = v; frameTimes.push(performance.now()); }
      return v;
    };
    enc.beginRenderPass = function (...args) {
      const v = begin.apply(this, args);
      const desc = args[0];
      const lbl = desc.label || desc.depthStencilAttachment?.view?.label || desc.colorAttachments?.[0]?.view?.label || 'unnamed';
      const row = passes[lbl] ??= { passes: 0, draws: 0, drawIndexedIndirect: 0, drawIndexed: 0, draw: 0, setPipeline: 0, setBindGroup: 0 };
      groups.set(v, row);
      row.passes++;
      return v;
    };
    const q = GPUQueue.prototype, submit = q.submit;
    q.submit = function (...args) { submits++; return submit.apply(this, args); };
    for (const k of ['drawIndexedIndirect', 'drawIndirect', 'drawIndexed', 'draw', 'setPipeline', 'setBindGroup']) {
      old[k] = pass[k];
      pass[k] = function (...args) {
        const row = groups.get(this);
        if (row) {
          row[k] = (row[k] || 0) + 1;
          if (k.startsWith('draw')) row.draws++;
        }
        return old[k].apply(this, args);
      };
    }
    try { await new Promise(r => setTimeout(r, 3200)); }
    finally {
      ctx.getCurrentTexture = getTex;
      enc.beginRenderPass = begin;
      q.submit = submit;
      for (const k in old) pass[k] = old[k];
    }
    const intervals = frameTimes.slice(1).map((x, i) => Number((x - frameTimes[i]).toFixed(1)));
    return { frames: intervals.length, intervals, submits, passes };
  });
  report.cameraState = await worker.evaluate(() => ({
    camera: globalThis.__pdrD189Calibration.readCamera(),
    aa: globalThis.__pdrD189Calibration.readAntialias(),
  }));

  // CDP Worker heap check
  try {
    const s = await page.context().newCDPSession(page);
    const { targetInfos } = await s.send('Target.getTargets');
    const target = targetInfos.find(t => t.type === 'worker' && t.url === worker.url()) || targetInfos.find(t => t.type === 'worker');
    if (target) {
      const { sessionId } = await s.send('Target.attachToTarget', { targetId: target.targetId, flatten: false });
      let seq = 0;
      const rpc = (method, params = {}) => new Promise((res, rej) => {
        const id = ++seq;
        const onMsg = msg => {
          if (msg.sessionId !== sessionId) return;
          const m = JSON.parse(msg.message);
          if (m.id !== id) return;
          s.off('Target.receivedMessageFromTarget', onMsg);
          clearTimeout(timer);
          m.error ? rej(Error(m.error.message)) : res(m.result);
        };
        const timer = setTimeout(() => rej(Error('CDP timeout')), 10000);
        s.on('Target.receivedMessageFromTarget', onMsg);
        s.send('Target.sendMessageToTarget', { sessionId, message: JSON.stringify({ id, method, params }) }).catch(rej);
      });
      for (let i = 0; i < 4; i++) {
        report.heapSamples.push(await rpc('Runtime.getHeapUsage'));
        await page.waitForTimeout(400);
      }
      report.backingStoragePeakGB = Number((Math.max(...report.heapSamples.map(x => x.backingStorageSize)) / 1e9).toFixed(4));
      console.log(`[${label}] Worker backingStoragePeakGB=${report.backingStoragePeakGB}`);
    }
  } catch (e) {
    report.cdpError = String(e);
  }

  // Capture reference screenshots (matching 1.40m/1.64m LUT check quickly)
  for (const [name, eye, target] of SNAPSHOT_VIEWS) {
    await worker.evaluate(([e, t]) => globalThis.__pdrD189Calibration.inspectAsset(e, t), [eye, target]);
    await page.waitForTimeout(1800);
    await page.screenshot({ path: resolve(out, `${name}.png`) });
    report.extraScreenshots.push(name);
  }
} finally {
  await writeFile(resolve(out, 'probe.json'), JSON.stringify(report, null, 2));
  await browser.close();
}
