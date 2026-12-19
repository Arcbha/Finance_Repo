#!/usr/bin/env node
// QA pack from the RENDERED file (the file that publishes — never the preview):
//   npm run qa -- <slug>
// Writes reels/<slug>/qa/:
//   contact.jpg          1 frame per second, tiled — the whole reel at a glance
//   beat-<id>.jpg        last settled frame of each beat (540×960) — for the vision auditor
//   motion-<id>.jpg      a strip of frames every 0.4s through each beat — is something moving?
//   qa.json              probe, freeze windows, audio levels
import { execFileSync, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { ROOT, die, hasFfmpeg, readJSON, reelDir, volumeStats, writeJSON } from './lib.mjs';

const [slug] = process.argv.slice(2);
const dir = reelDir(slug);
if (!hasFfmpeg()) die('FFmpeg not found');
const mp4 = path.join(ROOT, 'out', `${slug}.mp4`);
if (!fs.existsSync(mp4)) die(`out/${slug}.mp4 not found — npm run render -- ${slug}`);
const timings = readJSON(path.join(dir, 'timings.json'), null);
const qaDir = path.join(dir, 'qa');
fs.rmSync(qaDir, { recursive: true, force: true });
fs.mkdirSync(qaDir, { recursive: true });

const ff = (args) => execFileSync('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', ...args]);

// Probe
const probe = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-show_streams', '-show_format', '-of', 'json', mp4]).toString());
const v = probe.streams.find((s) => s.codec_type === 'video');
const a = probe.streams.find((s) => s.codec_type === 'audio');
const duration = Number(probe.format.duration);

// Contact sheet: 1 fps, 6 columns
const cols = 6;
const rows = Math.ceil(duration / cols);
ff(['-i', mp4, '-vf', `fps=1,scale=216:384,tile=${cols}x${rows}:padding=6:color=0x222222`, '-frames:v', '1', path.join(qaDir, 'contact.jpg')]);

// Per-beat stills + motion strips
const beats = timings?.beats ?? [];
for (const b of beats) {
  const settle = Math.max(b.start, b.end - 0.25);
  ff(['-ss', settle.toFixed(2), '-i', mp4, '-frames:v', '1', '-vf', 'scale=540:960', path.join(qaDir, `beat-${b.id}.jpg`)]);
  const len = Math.max(0.4, b.end - b.start);
  const n = Math.min(12, Math.max(2, Math.floor(len / 0.4)));
  ff(['-ss', b.start.toFixed(2), '-t', len.toFixed(2), '-i', mp4, '-vf', `fps=${(n / len).toFixed(4)},scale=162:288,tile=${n}x1:padding=4:color=0x222222`, '-frames:v', '1', path.join(qaDir, `motion-${b.id}.jpg`)]);
}

// Full freezes (nothing at all moving, not even grain/drift) — always a defect.
const fr = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', mp4, '-vf', 'freezedetect=n=-70dB:d=0.3', '-map', '0:v', '-f', 'null', '-'], { encoding: 'utf8' });
const freezes = [...fr.stderr.matchAll(/freeze_start:\s*([\d.]+)[\s\S]*?freeze_duration:\s*([\d.]+)/g)].map((m) => ({ start: +m[1], dur: +m[2] }));

// Audio: overall + bed check in the end-card tail (no voice there)
let audio = null;
if (a) {
  const overall = volumeStats(mp4);
  const tail = timings ? volumeStats(mp4, Math.max(0, timings.voiceEnd + 0.8), 0.8) : null;
  audio = { overall, tail };
}

const qa = {
  file: path.relative(ROOT, mp4),
  renderedAt: fs.statSync(mp4).mtime.toISOString(),
  width: v?.width,
  height: v?.height,
  fps: v?.r_frame_rate,
  duration,
  hasAudio: !!a,
  audioSampleRate: a ? Number(a.sample_rate) : null,
  freezes,
  audio,
  beats: beats.map((b) => b.id),
};
writeJSON(path.join(qaDir, 'qa.json'), qa);
console.log(`✓ QA pack in reels/${slug}/qa — ${v?.width}×${v?.height}, ${duration.toFixed(2)}s, audio ${a ? 'yes' : 'NO'}, full freezes: ${freezes.length}`);
console.log(`Next: npm run audit -- ${slug}   (then /audit in OpenCode for the visual gates)`);
