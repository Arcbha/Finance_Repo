#!/usr/bin/env node
// SFX: reels/<slug>/sfx.json → ElevenLabs sound effects → audio/sfx-NN-<family>.mp3
//
//   npm run sfx -- <slug>            generate cues that are new or changed (cached by prompt+length)
//   npm run sfx -- <slug> --only s03 regenerate one cue
//   npm run sfx -- <slug> --check    validate the cue sheet only, no API calls
//
// sfx.json entry:
//   { "id": "s01", "family": "riser|whoosh|machine|designed", "prompt": "...",
//     "duration": 1.6, "at": "price+0.4", "gain": -10 }
// "at" accepts: seconds | "<beat>+s" | "<beat>.end-s" | "clause:N+s" | "word:₹3,600-s"
import fs from 'node:fs';
import path from 'node:path';
import { die, loadEnv, readJSON, reelDir, resolveAt, sha1, writeJSON } from './lib.mjs';

loadEnv();
const [slug, ...flags] = process.argv.slice(2);
const dir = reelDir(slug);
const only = flags.includes('--only') ? flags[flags.indexOf('--only') + 1] : null;
const checkOnly = flags.includes('--check');

const cues = readJSON(path.join(dir, 'sfx.json'), null);
if (!Array.isArray(cues) || !cues.length) die('sfx.json is empty — write the cue sheet first (one cue per beat accent).');
const timings = readJSON(path.join(dir, 'timings.json'), null);
if (!timings) die('timings.json missing — run  npm run vo -- ' + slug);

// ── Rules from audio-and-sfx.md ──
const FAMILIES = ['riser', 'whoosh', 'machine', 'designed'];
const problems = [];
const seenPrompts = new Set();
const resolved = cues.map((c, i) => {
  if (!FAMILIES.includes(c.family)) problems.push(`${c.id}: family must be one of ${FAMILIES.join('/')}`);
  const key = c.prompt.trim().toLowerCase();
  if (seenPrompts.has(key)) problems.push(`${c.id}: same prompt used twice — no cue twice in one reel`);
  seenPrompts.add(key);
  if (c.duration < 0.5 || c.duration > 30) problems.push(`${c.id}: duration must be 0.5–30s`);
  const at = resolveAt(c.at, timings);
  return { ...c, n: i + 1, atSec: at };
});
for (const f of FAMILIES) if (!resolved.some((c) => c.family === f)) problems.push(`no "${f}" cue — all four families are required`);
// no cue on a voice seam: clause starts are the seams of the single take's phrasing
for (const c of resolved) {
  const near = timings.clauses.find((k) => Math.abs(k.start - c.atSec) < 0.08);
  if (near) problems.push(`${c.id} lands ${Math.round(Math.abs(near.start - c.atSec) * 1000)}ms from clause ${near.index} start — offset 80–150ms`);
}
const sorted = [...resolved].sort((a, b) => a.atSec - b.atSec);
for (let i = 1; i < sorted.length; i++) {
  if (sorted[i].atSec - sorted[i - 1].atSec < 0.1) problems.push(`${sorted[i - 1].id} and ${sorted[i].id} land within 0.1s — one accent per beat`);
}
if (problems.length) {
  console.log('Cue sheet problems:\n  • ' + problems.join('\n  • '));
  if (checkOnly) process.exit(1);
  console.log('\n(generating anyway — fix these before the audit)\n');
} else console.log(`✓ ${cues.length} cues, all four families, no repeats, no seam collisions`);
if (checkOnly) process.exit(0);

const key = process.env.ELEVENLABS_API_KEY;
if (!key) die('ELEVENLABS_API_KEY missing — add it to .env');
const audioDir = path.join(dir, 'audio');
fs.mkdirSync(audioDir, { recursive: true });
const manifestFile = path.join(audioDir, 'sfx-manifest.json');
const manifest = readJSON(manifestFile, {});

for (const c of resolved) {
  const file = `sfx-${String(c.n).padStart(2, '0')}-${c.family}.mp3`;
  const sig = sha1(`${c.prompt}|${c.duration}|${c.promptInfluence ?? 0.45}`);
  const exists = fs.existsSync(path.join(audioDir, file));
  if (exists && manifest[c.id]?.sig === sig && only !== c.id) {
    console.log(`= ${c.id} ${file} (cached)`);
    manifest[c.id].file = file;
    continue;
  }
  if (only && only !== c.id) continue;
  console.log(`→ ${c.id} ${c.family} ${c.duration}s  "${c.prompt.slice(0, 60)}"`);
  const res = await fetch('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128', {
    method: 'POST',
    headers: { 'xi-api-key': key, 'content-type': 'application/json' },
    body: JSON.stringify({ text: c.prompt, duration_seconds: c.duration, prompt_influence: c.promptInfluence ?? 0.45, model_id: 'eleven_text_to_sound_v2' }),
  });
  if (!res.ok) die(`ElevenLabs SFX ${res.status}: ${(await res.text()).slice(0, 300)}`);
  fs.writeFileSync(path.join(audioDir, file), Buffer.from(await res.arrayBuffer()));
  manifest[c.id] = { file, sig, family: c.family };
}
writeJSON(manifestFile, manifest);
console.log('\n✓ SFX ready. Next: npm run mix -- ' + slug);
