import { readdir, writeFile, mkdir } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';

const { waitForSceneCollision } = await import(resolve('scripts/wait-scene-collision.mjs'));
const dir = resolve('node_modules/.pnpm');
const pkg = (await readdir(dir)).find(name => name.startsWith('playwright-core@'));
const { chromium } = createRequire(import.meta.url)(resolve(dir, pkg, 'node_modules/playwright-core'));

const [port, outDir] = process.argv.slice(2);
const out = resolve(outDir);
await mkdir(out, { recursive: true });

const browser = await chromium.launch({
  channel: 'chrome',
  headless: false,
  args: ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist'],
});
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
const report = { errors: [], walk: [], doors: {}, reloadCollision: null };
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
  await page.waitForTimeout(2000);
  await page.click('canvas#app');
  report.initialCollision = collision;

  // 1. 4-route 1.25s walk check
  await worker.evaluate(() => globalThis.__pdrD189Calibration.resetPhysical([0, 1.64, -14], 0));
  await page.waitForTimeout(1500);
  for (const [name, eye] of [
    ['west', [-10.14, 1.64, -23.57]],
    ['east', [10.14, 1.64, -23.57]],
    ['bar', [8.23, 1.64, -6.13]],
    ['stage', [0, 1.64, -31.47]],
  ]) {
    await worker.evaluate(p => globalThis.__pdrD189Calibration.resetPhysical(p, 0), eye);
    await page.waitForTimeout(800);
    const nav0 = await worker.evaluate(() => globalThis.__pdrD189Calibration.readNavigation().physical);
    await page.keyboard.down('w');
    await page.waitForTimeout(1250);
    await page.keyboard.up('w');
    await page.waitForTimeout(400);
    const nav1 = await worker.evaluate(() => globalThis.__pdrD189Calibration.readNavigation().physical);
    const dz = Number((nav0.position[2] - nav1.position[2]).toFixed(3));
    const blocked = nav1.blockedTicks - nav0.blockedTicks;
    report.walk.push({ name, dz, blocked });
    console.log(`[walk] ${name}: dz=${dz} m, blocked=${blocked}`);
  }

  // 2. VIP sliding door open/close verification (stand near W04 at x=-15.42, z=-6.0)
  await worker.evaluate(() => globalThis.__pdrD189Calibration.resetPhysical([-15.42, 1.64, -6.0], Math.PI / 2));
  await page.waitForTimeout(1800);
  report.doors.nearW04 = await worker.evaluate(() => {
    const c = globalThis.__pdrD189Calibration;
    return c.readStep6ArchitecturalProps().suiteDoorUpgrade ?? c.readPhase2().suiteDoors ?? null;
  });
  await worker.evaluate(() => globalThis.__pdrD189Calibration.resetPhysical([0, 1.64, -9.5], 0));
  await page.waitForTimeout(1800);
  report.doors.farHall = await worker.evaluate(() => {
    const c = globalThis.__pdrD189Calibration;
    return c.readStep6ArchitecturalProps().suiteDoorUpgrade ?? null;
  });

  // 3. Reload test
  await page.reload({ waitUntil: 'domcontentloaded' });
  const reloaded = await waitForSceneCollision(page, 180000);
  await page.waitForFunction(
    () => document.querySelector('#forgeax-loading')?.getAttribute('aria-hidden') === 'true',
    undefined,
    { timeout: 120000 },
  );
  report.reloadCollision = reloaded.collision;
  console.log(`[reload] collision=${JSON.stringify(report.reloadCollision)}, errors=${report.errors.length}`);
} finally {
  await writeFile(resolve(out, 'interactions.json'), JSON.stringify(report, null, 2));
  await browser.close();
}
