import { fileURLToPath } from 'node:url';

const helper = fileURLToPath(new URL('./bundle-window.mjs', import.meta.url));
const owner = '/@forgeax/engine-assets-runtime/dist/index.mjs';
const signature = 'async function readStoredArtifact(request, fetcher, url, range, init, entry = false, observe) {';
const finalChecks = `  if (!read.ok || range === void 0) return read;
  if (entry && read.value.byteLength === range.length) return read;`;

// Adapt the stock 0.5.0 reader at the byte-transport boundary, before the
// bundle cache sees a result. The SDK still verifies every complete bundle
// and decodes and verifies each entry with its original descriptor.
export function bundleWindowPlugin() {
  return {
    name: 'afterlife-verified-bundle-windows', enforce: 'pre',
    transform(source, id) {
      if (!id.split('?')[0].replaceAll('\\', '/').endsWith(owner)) return null;
      const first = source.indexOf(signature);
      const end = source.indexOf('\nasync function readArtifact(', first);
      const body = source.slice(first, end);
      const rangeOptions = '{ ...init, headers: { range: `bytes=${range.offset}-${range.offset + range.length - 1}` } }';
      const observe = '      observe?.({';
      if (first < 0 || end < first || ![finalChecks, rangeOptions, observe].every(s => body.includes(s))) {
        this.error('ForgeaX bundle transport changed. Review the response and integrity checks before building.');
      }
      const adapted = body.replace(signature, signature+'\n  let responseKind;')
        .replace(rangeOptions, rangeOptions.replace('...init,', '...init, cache: "no-store",'))
        .replace(observe, `      if (range !== void 0) {
        responseKind = bundleResponseKind(response, bytes.byteLength, range, entry);
        if (!entry && responseKind === 'incomplete') throw new TypeError('Incomplete whole bundle response: '+url);
      }\n`+observe)
        .replace(finalChecks, `  if (!read.ok || range === void 0 || responseKind === 'entry') return read;
  if (entry && responseKind === 'incomplete') {
    return readStoredArtifact(request, fetcher, url, range, { ...init, cache: 'no-store' }, false, observe);
  }`);
      const imported = 'import { bundleResponseKind } from '+JSON.stringify(helper)+';\n';
      return { code: imported+source.slice(0,first)+adapted+source.slice(end), map: null };
    },
  };
}
