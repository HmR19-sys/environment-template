// Renders scene.html frame by frame with Playwright's Chromium.
//
//   node render.mjs                         # full render: ../frames/frame_0001.png ... at 24 fps, 1080x1920
//   node render.mjs --scale 0.444           # preview size (480x854)
//   node render.mjs --at 3.4,16.7 --out ../renders/stills   # single stills (PNG named by time)
//   node render.mjs --from 20 --to 30       # a slice (frame numbers stay global)
//   node render.mjs --workers 4             # parallel pages
import { createRequire } from 'node:module';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const { chromium } = createRequire(import.meta.url)('playwright');   // resolves via NODE_PATH too
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const FPS = Number(arg('fps', 24));
const SCALE = Number(arg('scale', 1));
const WORKERS = Number(arg('workers', 4));
const AT = arg('at', null);
const OUT = path.resolve(HERE, arg('out', AT ? '../renders/stills' : '../frames'));

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.mp3': 'audio/mpeg' };
const server = http.createServer((req, res) => {
  const p = path.join(HERE, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(HERE) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': MIME[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const URL = `http://127.0.0.1:${server.address().port}/scene.html`;

const browser = await chromium.launch();
async function openPage() {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: SCALE });
  page.on('pageerror', e => { console.error('page error:', e.message); process.exitCode = 1; });
  await page.goto(URL);
  await page.waitForFunction(() => window.__ready === true, null, { timeout: 60000 });
  return page;
}

fs.mkdirSync(OUT, { recursive: true });
const first = await openPage();
const END = await first.evaluate(() => window.__end);

let jobs;
if (AT) {
  jobs = AT.split(',').map(Number).map(t => ({ t, file: path.join(OUT, `t${t.toFixed(2).padStart(6, '0')}.png`) }));
} else {
  const from = Number(arg('from', 0)), to = Math.min(Number(arg('to', END)), END);
  const n0 = Math.round(from * FPS), n1 = Math.ceil(to * FPS);
  jobs = [];
  for (let n = n0; n < n1; n++) jobs.push({ t: n / FPS, file: path.join(OUT, `frame_${String(n + 1).padStart(4, '0')}.png`) });
}

const pages = [first];
for (let i = 1; i < Math.min(WORKERS, jobs.length); i++) pages.push(await openPage());
let next = 0, done = 0;
const t0 = Date.now();
await Promise.all(pages.map(async page => {
  while (next < jobs.length) {
    const job = jobs[next++];
    await page.evaluate(t => window.__seek(t), job.t);
    await page.screenshot({ path: job.file, type: 'png' });
    if (++done % 120 === 0) console.log(`${done}/${jobs.length} frames, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  }
}));
console.log(`wrote ${jobs.length} ${AT ? 'stills' : 'frames'} to ${OUT} (end ${END.toFixed(2)} s) in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
await browser.close();
server.close();
