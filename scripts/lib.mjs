// Shared helpers for the Rupee Mechanics pipeline scripts. No dependencies beyond Node 22 + FFmpeg.
import { createHash } from 'node:crypto';
import { execFileSync, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const REELS = path.join(ROOT, 'reels');
export const FPS = 30;

/* House voice — design-system/guidelines/audio-and-sfx.md. Change only deliberately. */
export const VOICE = {
  voiceId: process.env.RM_VOICE_ID || '15CVCzDByBinCIoCblXo', // Lucan Rook — Energetic Male
  modelId: 'eleven_multilingual_v2',
  settings: { speed: 1.09, stability: 0.35, similarity_boost: 0.2, style: 0.34, use_speaker_boost: true },
};

export function loadEnv() {
  const f = path.join(ROOT, '.env');
  if (!fs.existsSync(f)) return;
  for (const line of fs.readFileSync(f, 'utf8').split(/\r?\n/)) {
    const m = line.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*)\s*$/);
    if (m && !process.env[m[1]]) process.env[m[1]] = m[2].replace(/^["']|["']$/g, '');
  }
}

export function die(msg) {
  console.error(`\n✗ ${msg}\n`);
  process.exit(1);
}

export function reelDir(slug) {
  if (!slug) die('Pass the reel slug, e.g.  npm run vo -- hdfc-ceo');
  // --studio: the HTML-engine studio keeps its reels in studio/reels/<slug> (same script.md / timings.json contract)
  if (process.argv.includes('--studio')) {
    const s = path.join(ROOT, 'studio', 'reels', slug);
    if (!fs.existsSync(s)) die(`No studio reel folder studio/reels/${slug}`);
    return s;
  }
  const d = path.join(REELS, slug);
  if (!fs.existsSync(d)) die(`No reel folder reels/${slug} — create it with  npm run new -- ${slug}`);
  return d;
}

export const readJSON = (f, fallback) => (fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')) : fallback);
export const writeJSON = (f, v) => fs.writeFileSync(f, JSON.stringify(v, null, 2) + '\n');
export const sha1 = (s) => createHash('sha1').update(s).digest('hex').slice(0, 12);

export function reelConfig(dir) {
  return readJSON(path.join(dir, 'reel.json'), {});
}

/* ── Script parsing ─────────────────────────────────────────────────────────
   script.md → "## Narration" section:
     [beat-id]
     Sentence one. <break time="0.6s" /> Sentence *two* with ₹3,600 Cr.
   Clause = text between break tags / sentence ends. Caption emphasis: *x* *^x* *_x*. */

const BREAK_RE = /<break\s+time="([\d.]+)s"\s*\/>/g;
const MAX_CUE_CHARS = 48; // ≈ 2 lines of Inter 800 58px in 820px

export function readNarration(dir) {
  const f = path.join(dir, 'script.md');
  if (!fs.existsSync(f)) die(`Missing ${path.relative(ROOT, f)}`);
  const md = fs.readFileSync(f, 'utf8');
  const lines = md.split(/\r?\n/);
  const start = lines.findIndex((l) => /^##\s+Narration\s*$/i.test(l));
  if (start < 0) die('script.md has no "## Narration" section');
  let end = lines.findIndex((l, i) => i > start && /^##\s/.test(l));
  if (end < 0) end = lines.length;
  const raw = lines.slice(start + 1, end).join('\n').replace(/<!--[\s\S]*?-->/g, '').trim();
  const locked = /^Status:\s*locked/im.test(md);
  return { raw, locked, hash: sha1(raw) };
}

export const stripEmphasis = (s) => s.replace(/\*[\^_]?([^*]+)\*/g, '$1');
/* Pronunciation alias: {₹3,600 Cr|3,600 crore rupees} → captions show the left, the voice says the right. */
const ALIAS_RE = /\{([^|{}]+)\|([^{}]+)\}/g;
export const displayText = (s) => s.replace(ALIAS_RE, '$1');
export const spokenText = (s) => stripEmphasis(s.replace(ALIAS_RE, '$2'));
const insideGroup = (text, i) => {
  const before = text.slice(0, i);
  return (before.match(/\*/g) || []).length % 2 === 1 || (before.match(/\{/g) || []).length > (before.match(/\}/g) || []).length;
};
export const visibleLen = (s) => stripEmphasis(displayText(s)).length;

function splitLong(text) {
  if (visibleLen(text) <= MAX_CUE_CHARS) return [text];
  // split at the ", " / " — " / " – " nearest the middle, never inside *emphasis*
  const mid = text.length / 2;
  let best = -1;
  const re = /(, | — | – | - |; |: )/g;
  let mm;
  while ((mm = re.exec(text)) !== null) {
    if (insideGroup(text, mm.index)) continue;
    if (best < 0 || Math.abs(mm.index - mid) < Math.abs(best - mid)) best = mm.index + mm[0].length - 1;
  }
  if (best < 0) {
    // fall back to the space nearest the middle
    const sp = [...text.matchAll(/ /g)].map((x) => x.index).filter((i) => !insideGroup(text, i));
    if (!sp.length) return [text];
    best = sp.reduce((a, b) => (Math.abs(b - mid) < Math.abs(a - mid) ? b : a));
  }
  return [...splitLong(text.slice(0, best).trim()), ...splitLong(text.slice(best).trim())];
}

export function parseScript(raw) {
  const beats = [];
  const breaks = [];
  let cur = null;
  for (const line of raw.split(/\r?\n/)) {
    const b = line.match(/^\s*\[([a-z0-9-]+)\]\s*(.*)$/i);
    if (b) {
      cur = { id: b[1].toLowerCase(), text: b[2] || '' };
      beats.push(cur);
    } else if (line.trim() && cur) {
      cur.text += ' ' + line.trim();
    } else if (line.trim() && !cur) {
      die('Narration text before the first [beat] marker');
    }
  }
  if (!beats.length) die('No [beat] markers in the Narration section');

  const clauses = [];
  for (const beat of beats) {
    beat.text = beat.text.replace(/\s+/g, ' ').trim();
    // tokens: text and breaks, in order
    const parts = beat.text.split(BREAK_RE); // [text, time, text, time, ...]
    for (let i = 0; i < parts.length; i += 2) {
      const seg = parts[i].trim();
      if (i + 1 < parts.length) breaks.push(Number(parts[i + 1]));
      if (!seg) continue;
      // sentence ends inside a segment also make clauses
      const sentences = seg.split(/(?<=[.?!])\s+(?=[A-Z₹"'(*{0-9])/);
      for (const s of sentences) for (const c of splitLong(s.trim())) if (c) clauses.push({ beat: beat.id, text: displayText(c), spoken: spokenText(c) });
    }
  }
  clauses.forEach((c, i) => (c.index = i));
  const ttsText = beats
    .map((b) => spokenText(b.text))
    .join(' ')
    .replace(/\s+/g, ' ')
    .trim();
  return { beats, clauses, breaks, ttsText };
}

/* ── Timings ──────────────────────────────────────────────────────────────── */

const norm = (s) => s.toLowerCase().normalize('NFKD').replace(/[^\p{L}\p{N}]/gu, '');

/** Map spoken words to times from ElevenLabs character alignment. */
export function wordsFromAlignment(clauses, alignment) {
  const chars = alignment.characters;
  const st = alignment.character_start_times_seconds;
  const en = alignment.character_end_times_seconds;
  const joined = chars.join('');
  const words = [];
  let cursor = 0;
  let misses = 0;
  for (const c of clauses) {
    for (const w of c.spoken.split(/\s+/).filter(Boolean)) {
      let idx = joined.indexOf(w, cursor);
      if (idx < 0 || idx - cursor > 120) {
        // fuzzy: compare normalised forms on a sliding window
        const target = norm(w);
        idx = -1;
        if (target) {
          for (let k = cursor; k < Math.min(joined.length, cursor + 160); k++) {
            if (norm(joined.slice(k, k + w.length + 4)).startsWith(target)) {
              idx = k;
              break;
            }
          }
        }
      }
      if (idx < 0) {
        misses++;
        const prev = words[words.length - 1];
        const t = prev ? prev.end + 0.05 : 0;
        words.push({ text: w, start: t, end: t + 0.25, clause: c.index, estimated: true });
        continue;
      }
      const endIdx = Math.min(chars.length - 1, idx + w.length - 1);
      words.push({ text: w, start: st[idx], end: en[endIdx], clause: c.index });
      cursor = idx + w.length;
    }
  }
  return { words, misses };
}

/** No-API estimate (for storyboarding before credits are spent). Marked source:"estimate". */
export function wordsFromEstimate(raw, clauses) {
  const wps = 2.9; // Lucan Rook at speed 1.09 ≈ 2.9 words/sec
  const flat = [];
  for (const c of clauses) for (const w of c.spoken.split(/\s+/).filter(Boolean)) flat.push({ w, clause: c.index });
  // Walk the narration in spoken order; breaks add their own time before the next word.
  const segs = spokenText(raw.replace(/^\s*\[[a-z0-9-]+\]/gim, ' ')).split(BREAK_RE);
  const pauseBefore = new Array(flat.length).fill(0);
  let k = 0;
  segs.forEach((seg, i) => {
    if (i % 2 === 1) {
      if (k < flat.length) pauseBefore[k] += Number(seg);
    } else {
      k += seg.split(/\s+/).filter(Boolean).length;
    }
  });
  const words = [];
  let t = 0;
  flat.forEach(({ w, clause }, i) => {
    t += pauseBefore[i];
    if (i > 0 && /[.?!]$/.test(flat[i - 1].w) && !pauseBefore[i]) t += 0.22;
    const letters = w.replace(/[^\p{L}\p{N}]/gu, '').length || 1;
    const d = Math.max(0.18, letters / 5.2 / wps + 0.06) + (/[,;:—]$/.test(w) ? 0.12 : 0);
    words.push({ text: w, start: +t.toFixed(3), end: +(t + d * 0.88).toFixed(3), clause });
    t += d;
  });
  return words;
}

export function buildTimings({ parsed, words, cfg, hash, source }) {
  const off = cfg.voiceOffset ?? 0.35;
  const endTail = cfg.endTail ?? 2.2;
  const W = words.map((w) => ({ ...w, start: +(w.start + off).toFixed(3), end: +(w.end + off).toFixed(3) }));
  const clauses = parsed.clauses.map((c) => {
    const ws = W.filter((w) => w.clause === c.index);
    return { index: c.index, beat: c.beat, text: c.text, start: ws[0]?.start ?? 0, end: ws[ws.length - 1]?.end ?? 0 };
  });
  const voiceEnd = Math.max(...W.map((w) => w.end));
  const spokenBeats = parsed.beats.map((b) => b.id);
  const hasEnd = spokenBeats.includes('end');
  const beats = spokenBeats.map((id) => {
    const cs = clauses.filter((c) => c.beat === id);
    return { id, start: cs.length ? cs[0].start : 0 };
  });
  beats[0].start = 0;
  for (let i = 1; i < beats.length; i++) beats[i].start = +Math.max(beats[i - 1].start + 0.5, beats[i].start - 0.12).toFixed(3);
  let duration;
  if (hasEnd) {
    duration = +(voiceEnd + endTail).toFixed(3);
  } else {
    beats.push({ id: 'end', start: +(voiceEnd + 0.5).toFixed(3) });
    duration = +(voiceEnd + 0.5 + endTail).toFixed(3);
  }
  for (let i = 0; i < beats.length; i++) beats[i].end = i + 1 < beats.length ? beats[i + 1].start : duration;

  // caption cues: hard cuts following the clauses
  const cues = clauses.map((c, i) => {
    const next = clauses[i + 1];
    let out = next ? next.start : c.end + 0.6;
    if (next && next.start - c.end > 1.0) out = c.end + 0.5;
    if (out - c.start < 0.9) out = next ? Math.max(out, Math.min(c.start + 0.9, next.start)) : c.start + 0.9;
    return { in: +c.start.toFixed(3), out: +out.toFixed(3), text: c.text };
  });

  return {
    timings: { source, scriptHash: hash, voiceOffset: off, voiceEnd: +voiceEnd.toFixed(3), duration, beats, clauses, words: W },
    cues,
  };
}

/* ── Remotion helpers ─────────────────────────────────────────────────────── */

export function syncFonts(dir) {
  const src = path.join(ROOT, 'design-system/assets/fonts');
  const dst = path.join(dir, '_ds/fonts');
  fs.mkdirSync(dst, { recursive: true });
  for (const f of fs.readdirSync(src)) {
    const a = path.join(src, f);
    const b = path.join(dst, f);
    if (!fs.existsSync(b) || fs.statSync(b).size !== fs.statSync(a).size) fs.copyFileSync(a, b);
  }
}

export function setActiveReel(slug) {
  const f = path.join(ROOT, 'src/active-reel.ts');
  fs.writeFileSync(
    f,
    `// GENERATED by scripts (studio / render). Points Remotion at one reel.\nexport { Reel, reel } from '../reels/${slug}/Reel';\n`,
  );
}

export function run(cmd, args, opts = {}) {
  const r = spawnSync(cmd, args, { stdio: 'inherit', shell: process.platform === 'win32', cwd: ROOT, ...opts });
  if (r.status !== 0) die(`${cmd} ${args.join(' ')} failed`);
}

export function ffprobeDuration(file) {
  const out = execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', file]).toString().trim();
  return Number(out);
}

/** Mean / max volume in dBFS (ffmpeg volumedetect). Optional start/duration window. */
export function volumeStats(file, start = null, dur = null) {
  const args = ['-hide_banner', '-nostats'];
  if (start !== null) args.push('-ss', String(start));
  if (dur !== null) args.push('-t', String(dur));
  args.push('-i', file, '-af', 'volumedetect', '-f', 'null', '-');
  const r = spawnSync('ffmpeg', args, { encoding: 'utf8' });
  const g = (k) => Number((r.stderr.match(new RegExp(`${k}:\\s*(-?[\\d.]+|-inf)`)) || [])[1]);
  return { mean: g('mean_volume'), max: g('max_volume') };
}

export function hasFfmpeg() {
  try {
    execFileSync('ffmpeg', ['-version'], { stdio: 'ignore' });
    return true;
  } catch {
    return false;
  }
}

/* Resolve an SFX/cue time expression against timings.json:
   12.4 | "price+0.4" | "price.end-0.3" | "clause:5+0.1" | "word:₹3,600-0.05" */
export function resolveAt(at, timings) {
  if (typeof at === 'number') return at;
  const m = String(at).match(/^(.+?)(?:([+-])([\d.]+))?$/);
  if (!m) die(`Bad "at": ${at}`);
  const [, ref, sign, amt] = m;
  const delta = sign ? (sign === '+' ? 1 : -1) * Number(amt) : 0;
  let base;
  if (ref.startsWith('clause:')) {
    const c = timings.clauses[Number(ref.slice(7))];
    if (!c) die(`No clause ${ref}`);
    base = c.start;
  } else if (ref.startsWith('word:')) {
    const n = norm(ref.slice(5));
    const w = timings.words.find((x) => norm(x.text).includes(n));
    if (!w) die(`No word matching ${ref}`);
    base = w.start;
  } else {
    const [id, edge] = ref.split('.');
    const b = timings.beats.find((x) => x.id === id);
    if (!b) die(`No beat "${id}" (beats: ${timings.beats.map((x) => x.id).join(', ')})`);
    base = edge === 'end' ? b.end : b.start;
  }
  return +(base + delta).toFixed(3);
}
