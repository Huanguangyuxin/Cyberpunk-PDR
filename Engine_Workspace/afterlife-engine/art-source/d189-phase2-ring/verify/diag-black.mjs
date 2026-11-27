// Diagnose a black preview: compare a WebGPU-enabled Chrome against a plain
// Chrome with no GPU flags, and record HUD / fatal / adapter state.
import {writeFile} from 'node:fs/promises';
import {resolve, dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url));
const PW = '/Users/arkliang/Documents/ChatGPT/chatGPT工作文件夹/UGit_Upload/forgeax-cedar-forest/.local-workdata/d189-phase2-ring/Cyberpunk-PDR-2026-11-02/Engine_Workspace/afterlife-engine/node_modules/.pnpm/playwright@1.63.0/node_modules/playwright/index.mjs';
const {chromium} = await import(PW);
const base = process.env.PDR_BASE ?? 'http://localhost:64780/';
const plain = process.env.PDR_PLAIN === '1';
const args = ['--force-color-profile=srgb', '--force-device-scale-factor=1',
  '--no-first-run', '--no-default-browser-check'];
if (!plain) args.push('--enable-unsafe-webgpu', '--ignore-gpu-blocklist',
  '--disable-gpu-driver-bug-workarounds', '--disable-dawn-features=tiered_adapter_limits');
const browser = await chromium.launch({
  executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: true, args,
});
const context = await browser.newContext({viewport: {width: 1280, height: 720}});
const page = await context.newPage();
const errors = [];
page.on('console', m => { if (m.type() === 'error') errors.push('console: ' + m.text()); });
page.on('pageerror', e => errors.push('pageerror: ' + (e?.message ?? String(e))));
page.on('requestfailed', r => errors.push('requestfailed: ' + r.url() + ' ' + (r.failure()?.errorText ?? '')));
const out = {base, plain, args, chrome: browser.version(), errors};
try {
  await page.goto(base, {waitUntil: 'domcontentloaded', timeout: 90000});
  out.gpu = await page.evaluate(async () => {
    const has = typeof navigator !== 'undefined' && 'gpu' in navigator;
    let adapter = null, reason = null;
    if (has) {
      try { const a = await navigator.gpu.requestAdapter(); adapter = a ? 'ok' : 'null'; }
      catch (e) { reason = String(e?.message ?? e); }
    }
    return {navigatorGpu: has, adapter, reason};
  });
  try {
    await page.waitForFunction(() => {
      const l = document.querySelector('#forgeax-loading'), f = document.querySelector('#forgeax-fps');
      return l && l.getAttribute('aria-hidden') === 'true' && f && f.textContent && f.textContent !== 'FPS --';
    }, null, {timeout: 120000, polling: 500});
    out.ready = true;
  } catch (e) { out.ready = false; out.readyError = e?.message ?? String(e); }
  await page.waitForTimeout(16000);
  out.state = await page.evaluate(() => {
    const loading = document.querySelector('#forgeax-loading');
    const fps = document.querySelector('#forgeax-fps');
    const fatal = document.querySelector('#forgeax-fatal');
    const canvas = document.querySelector('canvas');
    return {
      loadingHidden: loading?.getAttribute('aria-hidden') ?? null,
      fps: fps?.textContent ?? null,
      fatalVisible: fatal ? getComputedStyle(fatal).display !== 'none' : false,
      fatalText: fatal ? (fatal.textContent ?? '').slice(0, 500) : null,
      canvas: canvas ? {w: canvas.width, h: canvas.height} : null,
      title: document.title,
    };
  });
  const shot = resolve(HERE, 'captures-final', plain ? 'DIAG_plain.jpg' : 'DIAG_webgpu.jpg');
  await page.screenshot({path: shot, type: 'jpeg', quality: 90});
  out.shot = shot;
  // Average luminance of the screenshot tells us whether it is truly black.
  const buf = await page.screenshot({type: 'png'});
  out.pngBytes = buf.length;
} catch (e) {
  out.failure = e?.message ?? String(e);
} finally {
  await writeFile(resolve(HERE, 'captures-final', plain ? 'diag-plain.json' : 'diag-webgpu.json'), JSON.stringify(out, null, 2));
  await context.close(); await browser.close();
}
console.log(JSON.stringify(out, null, 2));
