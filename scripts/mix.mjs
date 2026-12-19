#!/usr/bin/env node
// MIX: vo-full.mp3 + SFX cue sheet + ambient bed → audio/master.wav (48 kHz stereo, peak −1 dBFS)
//
//   npm run mix -- <slug>
//
// Rules (audio-and-sfx.md / audio-render-master-wav.md):
//  • voice is ONE continuous take, loudness-normalised as a whole to −16 LUFS (no seams, no per-clip gain)
//  • SFX ducked −7 dB under every voice span with 120 ms ramps
//  • continuous brown-noise room bed at ≈ −31 dBFS RMS under the whole reel (costs no credits)
//  • 0.5 s tail pad, peak ceiling −1 dBFS (attenuate only — levels above are the targets)
// The cue sheet (sfx.json + timings.json) is the source of truth — never edit master.wav by hand.
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { die, hasFfmpeg, readJSON, reelConfig, reelDir, resolveAt, volumeStats, writeJSON } from './lib.mjs';

const DUCK_DB = -7;
const DUCK_FADE = 0.12;
const BED_DB = -31; // target RMS of the bed
const PEAK_DB = -1;

const [slug] = process.argv.slice(2);
const dir = reelDir(slug);
if (!hasFfmpeg()) die('FFmpeg not found on PATH — install it (see README → Setup)');
const audioDir = path.join(dir, 'audio');
const timings = readJSON(path.join(dir, 'timings.json'), null);
if (!timings) die('timings.json missing — run npm run vo first');
if (timings.source !== 'elevenlabs') die('timings.json is an ESTIMATE — generate the real take (npm run vo) before mixing');
const voice = path.join(audioDir, 'vo-full.mp3');
if (!fs.existsSync(voice)) die('audio/vo-full.mp3 missing — run npm run vo');

const cues = readJSON(path.join(dir, 'sfx.json'), []);
const manifest = readJSON(path.join(audioDir, 'sfx-manifest.json'), {});
const sfx = cues
  .map((c) => ({ ...c, atSec: resolveAt(c.at, timings), file: manifest[c.id]?.file }))
  .filter((c) => {
    if (!c.file || !fs.existsSync(path.join(audioDir, c.file))) {
      console.log(`⚠ ${c.id}: no audio file yet — run npm run sfx -- ${slug}`);
      return false;
    }
    return true;
  });

const DUR = +(timings.duration + 0.5).toFixed(3);

// Voice spans (merge words with gaps < 0.35 s) → ducking envelope for the SFX bus.
const spans = [];
for (const w of timings.words) {
  const last = spans[spans.length - 1];
  if (last && w.start - last[1] < 0.35) last[1] = w.end;
  else spans.push([w.start, w.end]);
}
const d = Math.pow(10, DUCK_DB / 20).toFixed(4);
const f = DUCK_FADE;
const wExpr = spans
  .map(([s, e]) => `min(clip((t-${(s - f).toFixed(3)})/${f},0,1),clip((${(e + f).toFixed(3)}-t)/${f},0,1))`)
  .reduce((acc, x) => (acc ? `max(${acc},${x})` : x), '');
const duckExpr = spans.length ? `1-(1-${d})*${wExpr}` : '1';

const inputs = ['-i', voice];
sfx.forEach((c) => inputs.push('-i', path.join(audioDir, c.file)));
inputs.push('-f', 'lavfi', '-i', `anoisesrc=d=${DUR}:c=brown:r=48000:a=0.9:seed=7`);
const bedIdx = sfx.length + 1;

const voMs = Math.round(timings.voiceOffset * 1000);
const g = [];
g.push(`[0:a]loudnorm=I=-16:TP=-2:LRA=11,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,adelay=${voMs}:all=1[vo]`);
sfx.forEach((c, i) => {
  const ms = Math.max(0, Math.round(c.atSec * 1000));
  g.push(`[${i + 1}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume=${c.gain ?? -10}dB,adelay=${ms}:all=1[s${i}]`);
});
if (sfx.length) {
  g.push(`${sfx.map((_, i) => `[s${i}]`).join('')}amix=inputs=${sfx.length}:normalize=0:duration=longest,volume='${duckExpr}':eval=frame[sfx]`);
}
g.push(`[${bedIdx}:a]highpass=f=30,lowpass=f=160,aformat=sample_fmts=fltp:channel_layouts=stereo,volume=${BED_DB + 22}dB[bed]`);
const busses = ['[vo]', sfx.length ? '[sfx]' : null, '[bed]'].filter(Boolean);
g.push(`${busses.join('')}amix=inputs=${busses.length}:normalize=0:duration=longest,apad=whole_dur=${DUR},atrim=0:${DUR}[mix]`);

const pre = path.join(audioDir, '_premaster.wav');
const filterFile = path.join(audioDir, '_mix.filter');
fs.writeFileSync(filterFile, g.join(';\n'));
console.log(`→ mixing voice + ${sfx.length} SFX + bed, ${DUR}s`);
execFileSync('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', ...inputs, '-filter_complex_script', filterFile, '-map', '[mix]', '-c:a', 'pcm_f32le', '-ar', '48000', pre]);

const peak = volumeStats(pre).max;
if (!Number.isFinite(peak)) die('Could not measure peak');
// Ceiling, not normalisation: only turn DOWN if the mix peaks above −1 dBFS, so the voice
// stays at −16 LUFS and the bed at −31 dBFS (boosting to −1 would lift both ~4–6 dB).
const gain = +Math.min(0, PEAK_DB - peak).toFixed(2);
const master = path.join(audioDir, 'master.wav');
execFileSync('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', '-i', pre, '-af', `volume=${gain}dB,alimiter=limit=0.891:level=false`, '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '2', master]);
fs.rmSync(pre);

const cfgFile = path.join(dir, 'reel.json');
const cfg = reelConfig(dir);
cfg.master = 'audio/master.wav';
writeJSON(cfgFile, cfg);
writeJSON(path.join(audioDir, 'mix-report.json'), {
  renderedAt: new Date().toISOString(),
  scriptHash: timings.scriptHash,
  duration: DUR,
  voice: { file: 'vo-full.mp3', singleTake: true, at: timings.voiceOffset, loudnormI: -16 },
  duckDb: DUCK_DB,
  bedDb: BED_DB,
  prePeakDb: peak,
  appliedGainDb: gain,
  peakDb: PEAK_DB,
  sfx: sfx.map((c) => ({ id: c.id, family: c.family, file: c.file, at: c.atSec, gain: c.gain ?? -10 })),
});
console.log(`✓ audio/master.wav — ${DUR}s, peak ${(peak + gain).toFixed(1)} dBFS (ceiling ${PEAK_DB}). reel.json now points at it.`);
