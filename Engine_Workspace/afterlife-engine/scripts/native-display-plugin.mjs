import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';

const samplingModule = fileURLToPath(new URL('../assets/pdr-native-resolution.ts', import.meta.url));
const windowsModule = fileURLToPath(new URL('../assets/pdr-windows-platform.ts', import.meta.url));
const sizeAnchor = 'const ratio = drawingBufferPixelRatio(pixelRatio, intrinsic, Math.min(cssWidth, cssHeight));';

// The stock DevKit assembles both the main and worker browser hosts in this module.
export function nativeDisplayPlugin() {
  return {
    name: 'afterlife-native-display',
    enforce: 'pre',
    transformIndexHtml: {
      order: 'post',
      handler(html) {
        const content = '<div id="forgeax-loading-content">';
        if (!html.includes(content)) return html;
        const cover = readFileSync(new URL('../art-source/presentation/afterimage-cover.jpg', import.meta.url)).toString('base64');
        const poster = `<img id="afterimage-cover" alt="AFTERIMAGE · 天工引擎" src="data:image/jpeg;base64,${cover}" />`;
        const style = `<style>
          #afterimage-cover { position:absolute; inset:0; width:100%; height:100%; object-fit:contain; pointer-events:none }
          #forgeax-loading-title { width:1px; height:1px; overflow:hidden; clip-path:inset(50%) }
          #forgeax-loading-progress-content { left:auto; right:clamp(12px,2vw,32px); bottom:clamp(12px,2vh,24px); width:min(29rem,43%); padding:8px 12px; gap:5px; background:rgb(7 9 13 / 85%); border-radius:4px }
          #forgeax-loading-row { grid-template-columns:minmax(0,1fr) }
          #forgeax-loading-brand { display:none }
          #forgeax-loading-status, #forgeax-loading-meta { color:#f4e4cf }
          #afterimage-win-tip { display:none; font:11px/1.45 system-ui,-apple-system,sans-serif; color:#d8c3a0; opacity:.88 }
          html[data-afterimage-os="windows"] #afterimage-win-tip { display:block }
          @media (max-aspect-ratio:1/1) { #forgeax-loading-progress-content { left:12px; right:12px; width:auto } }
          @media (max-width:700px) and (min-aspect-ratio:1/1) { #forgeax-loading-detail { display:none } #forgeax-loading-summary { flex-wrap:wrap; gap:0 6px } }
        </style>`;
        const winBanner = `<script>
          (() => {
            const ua = navigator.userAgent || '';
            const pf = navigator.platform || '';
            if (/\\bWindows\\b/i.test(ua) || /^Win/i.test(pf)) {
              document.documentElement.dataset.afterimageOs = 'windows';
              const box = document.getElementById('forgeax-loading-progress-content');
              if (box && !document.getElementById('afterimage-win-tip')) {
                const tip = document.createElement('div');
                tip.id = 'afterimage-win-tip';
                tip.textContent = 'Windows 首次编译 DirectX 12 着色器约需 30–60 秒（二次打开命中驱动缓存加速），请保持此标签页在前台';
                box.appendChild(tip);
              }
            }
          })();
        </script>`;
        const playerFocus = `<script>
          if (!new URLSearchParams(location.search).get('view')) {
            globalThis.__forgeaxStartup?.onEntered(() => {
              const canvas = document.querySelector('canvas#app');
              if (canvas && document.activeElement === document.body) {
                canvas.tabIndex = 0;
                canvas.focus({preventScroll:true});
              }
            });
          }
        </script>`;
        return html.replace('<html lang="en">', '<html lang="zh-CN">')
          .replace(content, content + poster).replace('</head>', style + '</head>')
          .replace('</body>', winBanner + playerFocus + '</body>');
      },
    },
    transform(source, id) {
      // Engine 0.5.1/0.6.0 uses this same measurement for worker resizes and first presentation.
      // Apply only to the game's CSS-sized canvas. Respect device recovery and per-surface limits.
      if (id.includes('/engine-app/dist/') && source.includes('function measurement(canvas, pixelRatio, display)')) {
        if (!source.includes(sizeAnchor)) this.error('ForgeAX canvas measurement changed before building.');
        const adjusted = sizeAnchor.replace('drawingBufferPixelRatio', "canvas.id === 'app' && !intrinsic && typeof window !== 'undefined' ? scenePixelRatio(cssWidth, cssHeight, window.devicePixelRatio) : drawingBufferPixelRatio");
        return {code: 'import { scenePixelRatio } from ' + JSON.stringify(samplingModule) + ';\n' + source.replace(sizeAnchor, adjusted), map:null};
      }
      if (!id.split('?')[0].replaceAll('\\', '/').endsWith('/main.ts') ||
          !source.includes('virtual:forgeax/bundler') || !source.includes('createApp(')) return null;
      const ratio = 'Math.max(.01, window.devicePixelRatio || 1)';
      const resize = 'const resizeCanvas = () => syncCanvasDrawingBuffer(canvas);';
      if (!source.includes(resize)) {
        this.error('ForgeAX browser host changed; resizeCanvas not found before building.');
      }
      // ForgeaX 0.5.1+ uses the configuration domain (`presentation.canvasPixelRatio`) and forbids competing flat options.
      const configAnchor = /const configuration = withEngineSettings\([^\n]+\{\s*\n/;
      if (configAnchor.test(source)) {
        const preProbe = `import { resolveWindowsStartupProfile } from ${JSON.stringify(windowsModule)};
const __afterimageBootProfile = await (async () => {
  let adapterInfo = null;
  let maxBufferSize;
  try {
    if (typeof navigator !== 'undefined' && navigator.gpu?.requestAdapter) {
      const adapter = await Promise.race([
        navigator.gpu.requestAdapter({ powerPreference: 'high-performance' }),
        new Promise(resolve => setTimeout(() => resolve(null), 600)),
      ]);
      if (adapter) {
        adapterInfo = adapter.info ?? null;
        maxBufferSize = adapter.limits?.maxBufferSize;
      }
    }
  } catch {}
  const profile = resolveWindowsStartupProfile({
    userAgent: typeof navigator !== 'undefined' ? navigator.userAgent : '',
    platform: typeof navigator !== 'undefined' ? navigator.platform : '',
    search: typeof window !== 'undefined' ? window.location.search : '',
    adapterInfo,
    maxBufferSize,
  });
  globalThis.__afterimageAutoSampling = profile.samplingMode;
  globalThis.__afterimageBootProfile = profile;
  return profile;
})();
`;
        let transformed = source
          .replace(
            configAnchor,
            m =>
              preProbe +
              m +
              '  presentation: { canvasPixelRatio: ' + ratio + ' },\n',
          )
          .replace(
            "...(query.has('forgeax-texture-mip-skip') ? { qualityLimits: { textureMipSkip } } : {}),",
            "...(query.has('forgeax-texture-mip-skip') ? { qualityLimits: { textureMipSkip } } : __afterimageBootProfile.textureMipSkip > 0 ? { qualityLimits: { textureMipSkip: __afterimageBootProfile.textureMipSkip } } : {}),",
          )
          .replace(resize, 'const resizeCanvas = () => syncCanvasDrawingBuffer(canvas, undefined, ' + ratio + ');');
        return {
          code: transformed,
          map: null,
        };
      }
      const mount = /createApp\(\s*canvas,\s*workerExecution\s*\?\s*\{/;
      const main = /:\s*\{\s*uiRoot: document\.querySelector\('#game-ui'\)/;
      if (!mount.test(source) || !main.test(source)) {
        this.error('ForgeAX browser host changed; check both createApp options before building.');
      }
      // Live getter keeps worker resize measurements current when the window changes screen.
      const option = 'get canvasPixelRatio() { return '+ratio+'; },';
      return { code: source.replace(mount, m => m+option)
        .replace(main, m => m.replace('{','{'+option))
        .replace(resize, 'const resizeCanvas = () => syncCanvasDrawingBuffer(canvas, undefined, '+ratio+');'), map: null };
    },
  };
}
