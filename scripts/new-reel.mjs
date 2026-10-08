#!/usr/bin/env node
// Scaffold a reel folder and print the rotation history the director must respect.
//   npm run new -- <slug>
import fs from 'node:fs';
import path from 'node:path';
import { REELS, die, readJSON, syncFonts, writeJSON } from './lib.mjs';

const [slug] = process.argv.slice(2);
if (!slug || !/^[a-z0-9]+(-[a-z0-9]+)*$/.test(slug)) die('Usage: npm run new -- <slug>   (lowercase-with-dashes, e.g. hdfc-ceo-exit)');
const dir = path.join(REELS, slug);
if (fs.existsSync(dir)) die(`reels/${slug} already exists`);

fs.cpSync(path.join(REELS, '_template'), dir, { recursive: true });
fs.mkdirSync(path.join(dir, 'assets'), { recursive: true });
fs.mkdirSync(path.join(dir, 'audio'), { recursive: true });
const cfg = readJSON(path.join(dir, 'reel.json'), {});
cfg.slug = slug;
cfg.created = new Date().toISOString().slice(0, 10);
writeJSON(path.join(dir, 'reel.json'), cfg);
for (const f of ['script.md', 'storyboard.md', 'notes.md']) {
  const p = path.join(dir, f);
  fs.writeFileSync(p, fs.readFileSync(p, 'utf8').replaceAll('<slug>', slug));
}
syncFonts(dir);

// Rotation history (canvas-backgrounds.md, PRODUCTION rules)
const history = fs
  .readdirSync(REELS)
  .filter((d) => !d.startsWith('_') && d !== slug && fs.existsSync(path.join(REELS, d, 'reel.json')))
  .map((d) => readJSON(path.join(REELS, d, 'reel.json'), {}))
  .filter((c) => c.created && !c.demo)
  .sort((a, b) => (a.created < b.created ? 1 : -1))
  .slice(0, 5);

console.log(`✓ reels/${slug} created\n`);
if (!history.length) console.log('No previous reels — any canvas/pattern is fine.');
else {
  console.log('Last reels (newest first) — pick a canvas/pattern/side/ticker-y that breaks the pattern:');
  console.log('slug'.padEnd(26) + 'canvas'.padEnd(8) + 'pattern'.padEnd(11) + 'side'.padEnd(7) + 'tickerY');
  for (const h of history) console.log(String(h.slug).padEnd(26) + String(h.canvas).padEnd(8) + String(h.pattern).padEnd(11) + String(h.side).padEnd(7) + h.tickerY);
  const sides = history.slice(0, 2).map((h) => h.side);
  if (sides.length === 2 && sides[0] === sides[1]) console.log(`\n→ Last two reels were ${sides[0]}: this one must be ${sides[0] === 'light' ? 'dark' : 'light'}.`);
}
console.log(`\nNext: put the news screenshot(s) + feature image in reels/${slug}/assets/ and run /script in OpenCode.`);
