// node render.cjs <dir> <out.png> <width> <y1> <y2>
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [dir, out, width, y1, y2] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve(dir, 'poster.html'));
  await p.waitForLoadState('networkidle');
  const r = await p.evaluate(c => window.fit(c), { width: +width, y1: +y1, y2: +y2 });
  console.log(JSON.stringify(r));
  await p.screenshot({ path: out, type: 'png' });
  await b.close();
})();
