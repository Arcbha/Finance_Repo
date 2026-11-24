// node render.cjs stills 1,3.2          → renders/stills/t<sec>.jpg
// node render.cjs frames [outDir] [from,to]  → <outDir>/NNNN.jpg — deterministic: every frame = R(t)
// Motion blur: inside window.FAST each frame averages SUB sub-frames across a 180° shutter (half a frame, centred).
(async () => {
const { chromium } = require('playwright');
const { mkdirSync, writeFileSync } = require('fs');
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '../../..');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.jpg': 'image/jpeg', '.png': 'image/png', '.svg': 'image/svg+xml', '.ttf': 'font/ttf', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end() } r.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r) });
await new Promise(ok => srv.listen(0, '127.0.0.1', ok));
const BASE = `http://127.0.0.1:${srv.address().port}/studio/reels/nvidia-comeback-trailer/`;
const dir = __dirname, mode = process.argv[2] || 'frames', FPS = 30, DUR = 49.219, SUB = 8, SHUTTER = 0.5;
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
pg.on('pageerror', e => console.error('pageerror:', e.message));
pg.on('console', m => { if (m.type() === 'error') console.error('console:', m.text()) });
await pg.goto(BASE + 'index.html');
await pg.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
const FAST = await pg.evaluate(() => window.FAST || []);
const stage = await pg.$('#stage');
// a blank page that averages sub-frames on a canvas
const acc = await b.newPage({ viewport: { width: 1080, height: 1920 } });
await acc.setContent('<canvas id=c width=1080 height=1920></canvas>');
async function shot(t, blur) {
  if (!blur) { await pg.evaluate(t => R(t), t); return stage.screenshot({ type: 'jpeg', quality: 94 }) }
  await acc.evaluate(() => { const g = document.getElementById('c').getContext('2d'); g.globalAlpha = 1; g.clearRect(0, 0, 1080, 1920) });
  for (let i = 0; i < SUB; i++) {
    const ts = t + ((i + 0.5) / SUB - 0.5) * SHUTTER / FPS;
    await pg.evaluate(t => R(t), Math.max(0, ts));
    const png = (await stage.screenshot({ type: 'png' })).toString('base64');
    await acc.evaluate(async ([d, i]) => { const im = new Image(); im.src = 'data:image/png;base64,' + d; await im.decode();
      const g = document.getElementById('c').getContext('2d'); g.globalAlpha = 1 / (i + 1); g.drawImage(im, 0, 0) }, [png, i]);
  }
  const url = await acc.evaluate(() => document.getElementById('c').toDataURL('image/jpeg', 0.94));
  return Buffer.from(url.split(',')[1], 'base64');
}
const isFast = t => FAST.some(([a, z]) => t >= a && t <= z);
if (mode === 'stills') {
  mkdirSync(dir + '/renders/stills', { recursive: true });
  for (const s of process.argv[3].split(',')) writeFileSync(`${dir}/renders/stills/t${s}.jpg`, await shot(+s, isFast(+s) && process.argv[4] !== 'noblur'));
} else {
  const out = process.argv[3] || dir + '/build/frames';
  const [a, z] = (process.argv[4] || `0,${FPS * DUR}`).split(',').map(Number);
  mkdirSync(out, { recursive: true });
  for (let f = a; f < z; f++) writeFileSync(`${out}/${String(f).padStart(4, '0')}.jpg`, await shot(f / FPS, isFast(f / FPS)));
}
await b.close(); srv.close();
})();
