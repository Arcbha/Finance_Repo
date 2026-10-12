#!/usr/bin/env node
// Studio (live preview with timeline scrubber) and render, one reel at a time.
//   npm run studio -- <slug>
//   npm run render -- <slug>            → out/<slug>.mp4 (with master.wav if mixed)
//   npm run still  -- <slug> <seconds>  → out/<slug>-<s>s.png  (cheap single-frame check; safe-zone overflow outlined red)
// Each reel folder is Remotion's public dir, so staticFile('assets/x.png') resolves inside it.
import fs from 'node:fs';
import path from 'node:path';
import { FPS, ROOT, reelDir, run, setActiveReel, syncFonts } from './lib.mjs';

const [mode, slug, arg] = process.argv.slice(2);
const dir = reelDir(slug);
syncFonts(dir);
setActiveReel(slug);
const pub = `--public-dir=${path.relative(ROOT, dir)}`;
fs.mkdirSync(path.join(ROOT, 'out'), { recursive: true });
const extra = process.env.REMOTION_BROWSER ? [`--browser-executable=${process.env.REMOTION_BROWSER}`] : [];

if (mode === 'studio') {
  run('npx', ['remotion', 'studio', 'src/index.ts', pub]);
} else if (mode === 'render') {
  run('npx', ['remotion', 'render', 'src/index.ts', 'Reel', `out/${slug}.mp4`, pub, '--codec=h264', '--crf=16', '--image-format=jpeg', '--jpeg-quality=92', ...extra]);
  console.log(`\n✓ out/${slug}.mp4 — next: npm run qa -- ${slug}`);
} else if (mode === 'still') {
  const s = Number(arg ?? 0);
  run('npx', ['remotion', 'still', 'src/index.ts', 'Reel', `out/${slug}-${s}s.png`, pub, `--frame=${Math.round(s * FPS)}`, '--props={"guides":true}', ...extra]);
} else {
  console.log('usage: node scripts/remotion.mjs studio|render|still <slug> [seconds]');
  process.exit(1);
}
