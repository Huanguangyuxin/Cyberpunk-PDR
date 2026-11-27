// Use a fresh profile for each entry point and reload once in the same profile.
import assert from 'node:assert/strict';
import {waitForSceneCollision} from './wait-scene-collision.mjs';
import { readdir } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const modules = new URL('../node_modules/.pnpm/', import.meta.url);
const pkg = (await readdir(modules)).find(name => name.startsWith('playwright-core@'));
const playwright = new URL(pkg + '/node_modules/playwright-core', modules);
const { chromium } = createRequire(import.meta.url)(fileURLToPath(playwright));
const base = new URL(process.argv[2] ?? 'http://127.0.0.1:64811');
const selected = base.searchParams.get('view');
const views = selected ? [selected] : ['walk-gallery', 'club-salon-cat', 'club-arrival'];
const inject = process.argv.includes('--empty-range');
const manifest = await (await fetch(new URL('forgeax-dist.json', base))).json();
const bundleSizes = new Map(manifest.artifacts
  .filter(item => item.path.endsWith('.bin'))
  .map(item => [new URL(item.path, base).href, item.bytes]));

const [sample, size] = [...bundleSizes].find(([, bytes]) => bytes >= 16);
for (const [range, first, last] of [['bytes=0-0', 0, 0], ['bytes=-16', size-16, size-1]]) {
  const response = await fetch(sample, { headers: { range }, cache: 'no-store' });
  assert.equal(response.status, 206);
  assert.equal(response.headers.get('content-range'), 'bytes '+first+'-'+last+'/'+size);
  assert.equal((await response.arrayBuffer()).byteLength, last-first+1);
}

const browser = await chromium.launch({ channel: 'chrome', headless: false });
try {
  for (const view of views) {
    const context = await browser.newContext({ viewport: { width: 1280, height: 720 } });
    try {
      const page = await context.newPage();
      let row;
      page.on('framenavigated', frame => {
        if (row && frame === page.mainFrame()) row.navigations++;
      });
      if (inject) await context.route('**/assets/bundles/*.bin', async route => {
        const request = route.request();
        const url = request.url();
        const range = request.headers().range;
        if (!range && row.injected?.url === url) row.wholeRequested = true;
        const bounds = /^bytes=(\d+)-(\d+)$/.exec(range ?? '');
        if (!bounds || row.injected || !bundleSizes.has(url)) return route.continue();
        row.injected = { url, range, actualBytes: 0 };
        return route.fulfill({
          status: 206,
          headers: {
            'content-type': 'application/octet-stream',
            'content-range': 'bytes '+bounds[1]+'-'+bounds[2]+'/'+bundleSizes.get(url),
            'cache-control': 'no-store',
          },
          body: Buffer.alloc(0),
        });
      });
      for (const start of ['cold', 'reload']) {
        const timestamp = Date.now();
        row = { view, start, navigations: 0 };
        if (start === 'cold') await page.goto(new URL('/?view='+view,base).href, { waitUntil:'domcontentloaded' });
        else await page.reload({ waitUntil: 'domcontentloaded' });
        await page.waitForFunction(() => {
          const fatal = document.querySelector('#forgeax-fatal');
          if (fatal && getComputedStyle(fatal).display !== 'none') return true;
          return document.querySelector('#forgeax-loading')?.getAttribute('aria-hidden') === 'true'
            && /^FPS [1-9]/.test(document.querySelector('#forgeax-fps')?.textContent ?? '');
        }, null, { timeout: 150000 });
        const fatal = page.locator('#forgeax-fatal');
        if (await fatal.isVisible()) throw new Error((await fatal.innerText()).slice(-3500));
        const {collision}=await waitForSceneCollision(page,30000);
        row.seconds = (Date.now()-timestamp)/1000;
        row.frames = await page.locator('#forgeax-fps').innerText();
        row.collision = collision;
        console.log(JSON.stringify(row));
        assert.equal(row.navigations, 1, 'Unexpected document restart at '+view+' ('+start+')');
        if (inject) assert.ok(row.injected && row.wholeRequested, 'Expected the injected empty range to trigger a complete refetch');
        if (process.env.STARTUP_SCREENSHOT && view === views[0] && start === 'cold') {
          await page.screenshot({ path: process.env.STARTUP_SCREENSHOT });
        }
      }
    } finally { await context.close(); }
  }
} finally { await browser.close(); }
