// node render.cjs stills 1,3.2 | frames [outDir] [from,to]  — deterministic: every frame = R(t)
(async()=>{
const { chromium } = require('playwright');
const { mkdirSync } = require('fs');

const dir = __dirname;
const mode = process.argv[2] || 'frames';
const FPS = 30, DUR = 15;
const b = await chromium.launch();
const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
await pg.goto('file://' + dir + '/index.html');
await pg.evaluate(() => window.READY);
const stage = await pg.$('#stage');
if (mode === 'stills') {
  mkdirSync(dir + '/renders/stills', { recursive: true });
  for (const s of process.argv[3].split(',')) {
    await pg.evaluate(t => R(t), +s);
    await stage.screenshot({ path: `${dir}/renders/stills/t${s}.jpg`, type: 'jpeg', quality: 88 });
  }
} else {
  const out = process.argv[3] || dir + '/build/frames';
  const [a, z] = (process.argv[4] || `0,${FPS * DUR}`).split(',').map(Number);
  mkdirSync(out, { recursive: true });
  for (let f = a; f < z; f++) {
    await pg.evaluate(t => R(t), f / FPS);
    await stage.screenshot({ path: `${out}/${String(f).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 94 });
  }
}
await b.close();
})();
