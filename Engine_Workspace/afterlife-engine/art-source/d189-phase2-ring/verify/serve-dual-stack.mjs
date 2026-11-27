// Serve the built dist on BOTH 127.0.0.1 and [::1].
// ForgeAX `project preview` binds IPv6 loopback only, which some embedded
// preview panels cannot reach. This host is static-only, no engine changes.
import {createServer} from 'node:http';
import {createReadStream, statSync} from 'node:fs';
import {resolve, extname, join, normalize, sep} from 'node:path';

const ROOT = resolve(process.argv[2] ?? '../dist-d189-phase2-ring');
const PORT = Number(process.argv[3] ?? 64782);
const TYPES = {
  '.html': 'text/html; charset=utf-8', '.htm': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8',
  '.wasm': 'application/wasm', '.bin': 'application/octet-stream',
  '.ktx2': 'application/octet-stream', '.basis': 'application/octet-stream',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.webp': 'image/webp', '.svg': 'image/svg+xml', '.gif': 'image/gif',
  '.txt': 'text/plain; charset=utf-8', '.map': 'application/json; charset=utf-8',
  '.woff': 'font/woff', '.woff2': 'font/woff2',
};

const handler = (req, res) => {
  let pathname;
  try { pathname = decodeURIComponent(new URL(req.url, 'http://localhost').pathname); }
  catch { res.writeHead(400).end('bad url'); return; }
  if (pathname === '/') pathname = '/index.html';
  const rel = normalize(pathname).replace(/^([/\\])+/, '');
  const file = join(ROOT, rel);
  if (!file.startsWith(ROOT + sep) && file !== ROOT) { res.writeHead(403).end('forbidden'); return; }
  let st;
  try { st = statSync(file); } catch { res.writeHead(404).end('not found'); return; }
  if (!st.isFile()) { res.writeHead(404).end('not found'); return; }
  const type = TYPES[extname(file).toLowerCase()] ?? 'application/octet-stream';
  const range = req.headers.range;
  const base = {'Content-Type': type, 'Accept-Ranges': 'bytes',
    'Cache-Control': 'no-cache', 'Access-Control-Allow-Origin': '*'};
  if (range) {
    const m = /^bytes=(\d*)-(\d*)$/.exec(range.trim());
    if (m) {
      const start = m[1] ? Number(m[1]) : 0;
      const end = m[2] ? Math.min(Number(m[2]), st.size - 1) : st.size - 1;
      if (start <= end && start < st.size) {
        res.writeHead(206, {...base, 'Content-Range': `bytes ${start}-${end}/${st.size}`,
          'Content-Length': end - start + 1});
        createReadStream(file, {start, end}).pipe(res);
        return;
      }
    }
  }
  res.writeHead(200, {...base, 'Content-Length': st.size});
  if (req.method === 'HEAD') { res.end(); return; }
  createReadStream(file).pipe(res);
};

// Two independent server instances: one Node server can only listen once.
const v4 = createServer(handler);
const v6 = createServer(handler);
for (const s of [v4, v6]) s.on('error', e => { console.error('SERVER ERROR', e.message); process.exitCode = 1; });
v4.listen(PORT, '127.0.0.1', () => console.log(`IPv4 READY http://127.0.0.1:${PORT}/ serving ${ROOT}`));
v6.listen(PORT, '::1', () => console.log(`IPv6 READY http://[::1]:${PORT}/ serving ${ROOT}`));
