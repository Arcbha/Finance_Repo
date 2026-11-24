#!/usr/bin/env node
// "Audit before publish" — the machine-checkable half of design-system/guidelines/audit-before-publish.md.
//   npm run audit -- <slug>
// Every gate prints the OBSERVED value. A gate that can't be verified is a FAIL.
// Visual/listening checks are done by the @auditor agent (vision model) and the human;
// they write reels/<slug>/qa/audit-visual.md, which this script merges if it is newer than the render.
import fs from 'node:fs';
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { REELS, ROOT, parseScript, readJSON, readNarration, reelDir, resolveAt, stripEmphasis, writeJSON } from './lib.mjs';

const [slug] = process.argv.slice(2);
const dir = reelDir(slug);
const P = (f) => path.join(dir, f);
const exists = (f) => fs.existsSync(P(f));
const read = (f) => (exists(f) ? fs.readFileSync(P(f), 'utf8') : '');
const mtime = (f) => (fs.existsSync(f) ? fs.statSync(f).mtimeMs : 0);

const gates = [];
const gate = (id, name) => {
  const g = { id, name, items: [] };
  gates.push(g);
  return {
    ok: (msg) => g.items.push({ ok: true, msg }),
    fail: (msg) => g.items.push({ ok: false, msg }),
    check: (cond, okMsg, failMsg) => g.items.push(cond ? { ok: true, msg: okMsg } : { ok: false, msg: failMsg ?? okMsg }),
  };
};

const cfg = readJSON(P('reel.json'), {});

// ── G0 Colour provenance — IRON GATE (editor 2026-11-24, E-043): the colorist chose every colour, or the editor gave the palette
{
  const g = gate('G0', 'Colour provenance');
  const r = spawnSync('python3', [path.join(ROOT, 'engine/color_gate.py'), dir], { encoding: 'utf8' });
  const out = (r.stdout || r.stderr || 'color gate did not run').trim();
  r.status === 0 ? g.ok(out) : g.fail(out.replace(/\n\s*/g, ' · '));
}
const timings = readJSON(P('timings.json'), null);
const cues = readJSON(P('captions.json'), null);
const reelSrc = read('Reel.tsx');
const storyboard = read('storyboard.md');
const notes = read('notes.md');
const mp4 = path.join(ROOT, 'out', `${slug}.mp4`);
const qa = readJSON(P('qa/qa.json'), null);
const mix = readJSON(P('audio/mix-report.json'), null);
const prices = readJSON(P('prices.json'), null);
let narration;
let parsed;
try {
  narration = readNarration(dir);
  parsed = parseScript(narration.raw);
} catch {
  /* reported below */
}

// ── G1 Captions ──────────────────────────────────────────────────────────
{
  const g = gate('G1', 'Captions');
  g.check(/<CaptionTrack[\s\S]*?cues=\{captions\}/.test(reelSrc) && !/<CaptionTrack[^>]*\bmissing\b/.test(reelSrc), 'CaptionTrack mounted with captions.json', 'CaptionTrack not mounted with cues={captions} (or marked missing)');
  if (!cues || !parsed) g.fail('captions.json or script missing');
  else {
    g.check(cues.length === parsed.clauses.length, `${cues.length} cues = ${parsed.clauses.length} clauses in script.md`, `${cues.length} cues ≠ ${parsed.clauses.length} clauses — re-run npm run vo`);
    const short = cues.filter((c) => c.out - c.in < 0.9);
    g.check(!short.length, 'every cue ≥ 0.9s', `${short.length} cue(s) under 0.9s: ${short.map((c) => `"${stripEmphasis(c.text).slice(0, 24)}"`).join(', ')}`);
    const long = cues.filter((c) => stripEmphasis(c.text).length > 48);
    g.check(!long.length, 'every cue ≤ 2 lines (≤48 chars)', `${long.length} cue(s) over 2 lines`);
    const multi = cues.filter((c) => (c.text.match(/\*[^*]+\*/g) || []).length > 1);
    g.check(!multi.length, 'max one emphasis per cue', `${multi.length} cue(s) with 2+ emphases`);
    g.check(timings && narration && timings.scriptHash === narration.hash, 'captions built from the current script', 'script.md changed after captions were built — npm run vo');
  }
  {
    // Contrast of caption fill + accent against the resolved plate (burned-in-captions.md floors).
    const BASE = { white: '#fdfdfc', paper: '#f7f6f3', grey: '#e8e8e5', black: '#040405', ink: '#111113', navy: '#0a1330' };
    const plate = reelSrc.match(/<CaptionTrack[^>]*plate=["'](\w+)["']/)?.[1] ?? 'none';
    const hexRgb = (h) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16));
    const lum = ([r, gg, b]) => [r, gg, b].map((c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; }).reduce((a, c, k) => a + c * [0.2126, 0.7152, 0.0722][k], 0);
    const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + 0.05) / (y + 0.05); };
    const base = hexRgb(BASE[cfg.canvas] ?? '#111113');
    const alpha = plate === 'light' ? 0.78 : plate === 'dark' ? 0.42 : 0;
    const bg = base.map((c) => Math.round(c * (1 - alpha)));
    if (/^#[0-9a-f]{6}$/i.test(cfg.accent ?? '')) {
      const rw = ratio([255, 255, 255], bg);
      const ra = ratio(hexRgb(cfg.accent), bg);
      g.check(rw >= 4.5, `caption fill ${rw.toFixed(1)}:1 on ${plate} plate / ${cfg.canvas}`, `white captions only ${rw.toFixed(1)}:1 on ${cfg.canvas} with plate="${plate}" — use plate="light" on light canvases`);
      g.check(ra >= 3, `caption accent ${cfg.accent} ${ra.toFixed(1)}:1`, `caption accent ${cfg.accent} only ${ra.toFixed(1)}:1 on the plate — needs ≥3:1 (use a lighter tint)`);
    }
  }
  g.check(/accentColor="#[0-9a-fA-F]{6}"|accentColor=\{cfg\.accent\}/.test(reelSrc) && /^#[0-9a-f]{6}$/i.test(cfg.accent ?? ''), `accent literal ${cfg.accent}`, 'accentColor must be a literal hex (reel.json accent)');
}

// ── G2 Motion continuity ─────────────────────────────────────────────────
{
  const g = gate('G2', 'Motion continuity');
  if (!timings) g.fail('timings.json missing');
  else {
    const missingBeats = timings.beats.filter((b) => !new RegExp(`<Beat\\s+id=["']${b.id}["']`).test(reelSrc));
    g.check(!missingBeats.length, `all ${timings.beats.length} beats mounted as <Beat> (durations = measured VO)`, `beats not mounted: ${missingBeats.map((b) => b.id).join(', ')}`);
    const rows = storyboard.split('\n').filter((l) => /^\|\s*\d+\s*\|/.test(l)).map((l) => l.split('|').map((c) => c.trim()));
    g.check(rows.length >= timings.beats.length, `storyboard has ${rows.length} frame rows`, `storyboard has ${rows.length} rows for ${timings.beats.length} beats`);
    const bad = rows.filter((r) => !r[6] || /^(static|hold|—|-|none|n\/a)$/i.test(r[6]));
    g.check(rows.length && !bad.length, 'Motion column filled on every row', `Motion column empty/static on rows: ${bad.map((r) => r[1]).join(', ')}`);
    const breathers = rows.map((r) => Number((r[7] || '').match(/([\d.]+)\s*s/)?.[1] ?? NaN));
    const over = breathers.filter((b) => b > 1.5);
    g.check(rows.length && !over.length && breathers.every((b) => Number.isFinite(b)), `longest breather ${Math.max(...breathers.filter(Number.isFinite), 0)}s (≤1.5s)`, over.length ? `breather over 1.5s on ${over.length} row(s)` : 'Breather column must state seconds on every row');
  }
  if (!qa) g.fail('no QA pack from the render — npm run render + npm run qa');
  else g.check(!qa.freezes.length, 'render has no fully frozen stretch (ambient always moving)', `render frozen at ${qa.freezes.map((f) => `${f.start.toFixed(1)}s for ${f.dur.toFixed(1)}s`).join(', ')}`);
}

// ── G3 Audio smoothness ──────────────────────────────────────────────────
{
  const g = gate('G3', 'Audio');
  g.check(timings?.source === 'elevenlabs', 'VO is a real ElevenLabs take', `VO timings are "${timings?.source ?? 'missing'}" — run npm run vo`);
  g.check(exists('audio/vo-full.mp3') && mix?.voice?.singleTake, 'voice = one continuous take, no seams', 'single-take voice missing from the mix');
  if (parsed) {
    const b = parsed.breaks;
    const dup = b.some((x, i) => i && x === b[i - 1]);
    g.check(!dup && b.every((x) => x <= 1.2) && new Set(b).size > 1, `${b.length} breaks, varied (${[...new Set(b)].join('/')}s), none > 1.2s`, 'break tags: identical neighbours, > 1.2s, or no variety');
  }
  if (!mix) g.fail('no mix-report — npm run mix');
  else {
    g.check(mix.scriptHash === timings?.scriptHash, 'master mixed from the current VO', 'master.wav is from an older VO — npm run mix');
    g.check(mix.duckDb <= -6 && mix.duckDb >= -9, `SFX ducked ${mix.duckDb} dB under voice`, `duck ${mix.duckDb} dB outside 6–9`);
    g.check(mix.bedDb >= -34 && mix.bedDb <= -28, `ambient bed at ${mix.bedDb} dBFS under the whole reel`, 'bed level outside −34…−28 dBFS');
    const fams = new Set(mix.sfx.map((s) => s.family));
    g.check(['riser', 'whoosh', 'machine', 'designed'].every((f) => fams.has(f)), `all four SFX families (${mix.sfx.length} cues)`, `families present: ${[...fams].join(', ') || 'none'}`);
    const sfxSheet = readJSON(P('sfx.json'), []);
    const prompts = sfxSheet.map((c) => c.prompt.trim().toLowerCase());
    g.check(new Set(prompts).size === prompts.length, 'no cue used twice', 'duplicate SFX prompt');
    if (timings) {
      const onSeam = sfxSheet.map((c) => ({ id: c.id, t: resolveAt(c.at, timings) })).filter((c) => timings.clauses.some((k) => Math.abs(k.start - c.t) < 0.08));
      g.check(!onSeam.length, 'no SFX lands on a clause start (80ms+ offset)', `on a clause start: ${onSeam.map((c) => c.id).join(', ')}`);
    }
    const masterT = mtime(P('audio/master.wav'));
    g.check(masterT >= mtime(P('sfx.json')) && masterT >= mtime(P('timings.json')), 'master.wav newer than cue sheet + timings', 'cue sheet or timings changed after the mix — npm run mix');
  }
  if (qa) {
    g.check(qa.hasAudio, `render carries audio (${qa.audioSampleRate} Hz)`, 'render has NO audio track — mix, then re-render');
    if (qa.audio?.tail) g.check(qa.audio.tail.mean > -55, `bed audible in the end-card tail (${qa.audio.tail.mean} dB mean)`, `tail is silent (${qa.audio.tail.mean} dB) — bed missing`);
  }
}

// ── G4 Data provenance ───────────────────────────────────────────────────
{
  const g = gate('G4', 'Data provenance');
  if (cfg.demo) g.fail('reel.json demo:true — DEMO DATA, not publishable');
  if (!/<PriceLine/.test(reelSrc)) g.fail('no price-action beat (<PriceLine>) — mandatory for a listed company');
  if (!prices) g.fail('prices.json missing — price data must live there with both source reads');
  else {
    const checks = prices.checks ?? [];
    g.check(checks.length >= 2, `${checks.length} dated closes double-read`, 'need ≥2 dated closes read off NSE AND Yahoo in prices.json.checks');
    const disagree = checks.filter((c) => !(c.nse > 0 && c.yahoo > 0) || Math.abs(c.nse - c.yahoo) / c.nse > 0.001);
    g.check(checks.length && !disagree.length, 'NSE and Yahoo agree on every checked close (≤0.1%)', `sources missing/disagree on ${disagree.map((c) => c.date).join(', ')} — do not ship the number`);
    const pts = prices.points ?? [];
    const mismatch = checks.filter((c) => {
      const p = pts.find((x) => x.date === c.date);
      return !p || Math.abs(p.close - c.nse) > 1e-6;
    });
    g.check(!mismatch.length, 'plotted closes equal the checked NSE closes', `plotted ≠ checked on ${mismatch.map((c) => c.date).join(', ')}`);
    const split = pts.find((p) => p.date === prices.splitDate);
    g.check(!!split && checks.some((c) => c.date === prices.splitDate) && checks.some((c) => c.date === pts[0]?.date), 'window endpoints (first + split) are both double-checked', 'window endpoints not both in checks');
    g.check(typeof prices.corporateActions === 'string' && prices.corporateActions.length > 1, `corporate actions: ${prices.corporateActions}`, 'prices.corporateActions not recorded');
    g.check(!!prices.lastTrade && typeof prices.traded === 'boolean', `last trade ${prices.lastTrade} → ${prices.traded ? 'solid' : 'dashed ?'}`, 'lastTrade / traded not recorded');
    g.check(!!prices.readAt, `sources read ${prices.readAt}`, 'prices.readAt missing');
  }
  const dc = notes.split(/^## /m).find((s) => s.startsWith('Data cross-check')) ?? '';
  g.check(dc && !/<[a-z]/i.test(dc), 'notes.md cross-check section filled', 'notes.md "Data cross-check" still has <placeholders>');
}

// ── G5 Text contrast ─────────────────────────────────────────────────────
{
  const g = gate('G5', 'Text contrast');
  const hex = [...reelSrc.matchAll(/\b(color|fill)\s*[:=]\s*\{?\s*['"](#[0-9a-f]{3,8}|rgba?\()/gi)];
  g.check(!hex.length, 'no hand-picked text colours in Reel.tsx (tiers only)', `${hex.length} literal colour(s) in Reel.tsx — use tier props / var(--text-*)`);
  // E-016: an accent tier identical to body text makes every accent emphasis invisible.
  const css = fs.readFileSync(path.join(ROOT, 'design-system/tokens/contrast.css'), 'utf8');
  const scope = css.match(new RegExp(`\\[data-canvas="${cfg.canvas}"\\]\\s*\\{([^}]*)\\}`))?.[1] ?? '';
  const tok = (n) => scope.match(new RegExp(`--text-${n}:\\s*(#[0-9a-f]{3,8})`, 'i'))?.[1]?.toLowerCase();
  const acc = tok('accent');
  g.check(!!acc && acc !== tok('primary') && acc !== tok('hero'), `--text-accent ${acc} distinct from primary/hero on ${cfg.canvas}`, `--text-accent on ${cfg.canvas} is ${acc ?? 'missing'} — same as body text, accents invisible`);
  g.check(!/--green-500|--red-500/.test(reelSrc) || !['white', 'paper', 'grey'].includes(cfg.canvas), 'direction colours are canvas-tuned', 'raw --green-500/--red-500 on a light canvas');
}

// ── G6 Render safety (Remotion) ──────────────────────────────────────────
{
  const g = gate('G6', 'Render safety');
  const banned = [
    [/@keyframes|animation\s*:|animationName|transition\s*:/, 'CSS animation/transition (wall-clock, desyncs the render)'],
    [/Math\.random\(/, 'Math.random() (use remotion random(seed))'],
    [/Date\.now\(|new Date\(/, 'clock time in a scene'],
    [/<img\s|<video\s|<audio\s/, 'raw <img>/<video>/<audio> (use Img / OffthreadVideo / Audio)'],
    [/\bfont\s*:/, 'font shorthand (longhands only)'],
    [/https?:\/\//, 'remote URL (hotlink) — copy assets into assets/'],
  ];
  const hits = banned.filter(([re]) => re.test(reelSrc)).map(([, m]) => m);
  g.check(!hits.length, 'no CSS animation, randomness, clocks, raw media tags, font shorthand or hotlinks', hits.join('; '));
  const mp4T = mtime(mp4);
  const newest = Math.max(...['Reel.tsx', 'timings.json', 'captions.json', 'reel.json', 'prices.json', 'audio/master.wav'].map((f) => mtime(P(f))));
  g.check(mp4T && mp4T >= newest, 'out/<slug>.mp4 rendered after the last change', 'render is older than the latest change — npm run render');
  g.check(qa && mtime(P('qa/qa.json')) >= mp4T, 'QA pack made from this render', 'QA pack stale — npm run qa');
}

// ── G7 Visual assets ─────────────────────────────────────────────────────
{
  const g = gate('G7', 'Visual assets');
  const files = exists('assets') ? fs.readdirSync(P('assets')).filter((f) => /\.(png|jpe?g|webp|svg|avif)$/i.test(f)) : [];
  const used = files.filter((f) => reelSrc.includes(`assets/${f}`));
  g.check(used.length >= 2, `${used.length} real assets used (${used.join(', ')})`, `only ${used.length} asset(s) used — minimum two`);
  const unsourced = used.filter((f) => !notes.includes(f));
  g.check(!unsourced.length, 'every used asset listed in notes.md with its source', `not in notes.md: ${unsourced.join(', ')}`);
  const rawPhotos = [...reelSrc.matchAll(/<(?:Img|LogoPlate)[^>]*src=["'][^"']*assets\/[^"']+\.(?:jpe?g|webp)["']/g)];
  g.check(!rawPhotos.length, 'photographs go through DuotoneImage', `${rawPhotos.length} photo(s) shown without duotone`);
}

// ── G8 Background & format variety ───────────────────────────────────────
{
  const g = gate('G8', 'Variety');
  const need = ['canvas', 'pattern', 'side', 'tickerY'];
  const missing = need.filter((k) => cfg[k] === undefined || cfg[k] === null || cfg[k] === '');
  g.check(!missing.length, `${cfg.canvas} / ${cfg.pattern} / ${cfg.side} / ticker y ${cfg.tickerY}`, `reel.json missing ${missing.join(', ')}`);
  const lightCanvases = ['white', 'paper', 'grey'];
  g.check((cfg.side === 'light') === lightCanvases.includes(cfg.canvas), 'side matches canvas', `side "${cfg.side}" doesn't match canvas "${cfg.canvas}"`);
  const prev = fs
    .readdirSync(REELS)
    .filter((d) => !d.startsWith('_') && d !== slug)
    .map((d) => readJSON(path.join(REELS, d, 'reel.json'), null))
    .filter((c) => c && c.created && !c.demo && c.created <= (cfg.created ?? '9999'))
    .sort((a, b) => (a.created < b.created ? 1 : -1));
  const last2 = prev.slice(0, 2);
  const last5 = prev.slice(0, 4);
  g.check(!last2.some((p) => p.canvas === cfg.canvas), 'canvas differs from the previous two reels', `canvas ${cfg.canvas} used in the last two reels`);
  g.check(!prev.slice(0, 5).some((p) => p.canvas === cfg.canvas && p.pattern === cfg.pattern), 'canvas+pattern pair new within five', 'same canvas+pattern pair within the last five');
  if (last2.length === 2) g.check(!(last2[0].side === cfg.side && last2[1].side === cfg.side), 'not a third consecutive reel on the same side', `third ${cfg.side} reel in a row`);
  if (last5.length === 4) {
    const sides = [cfg.side, ...last5.map((p) => p.side)];
    const l = sides.filter((s) => s === 'light').length;
    g.check(l >= 2 && sides.length - l >= 2, `light/dark balance over five: ${l} light, ${sides.length - l} dark`, `light/dark balance over five broken (${l} light)`);
  }
  g.check(!last2.some((p) => p.tickerY === cfg.tickerY), 'ticker y differs from the previous two reels', `ticker y ${cfg.tickerY} reused`);
  const pxs = Number(reelSrc.match(/pxPerSec=\{?(\d+)/)?.[1] ?? 70);
  g.check(/<TickerTape/.test(reelSrc) && pxs >= 45 && pxs <= 110, `ticker mounted, ${pxs}px/s right→left`, 'ticker missing or speed outside 45–110');
  g.check(!!cfg.backgroundMove && cfg.backgroundMove.length > 3, `new background move: ${cfg.backgroundMove}`, 'reel.json backgroundMove empty — every reel needs one move the last didn\'t have');
}

// ── G9 Frame & safe zone ─────────────────────────────────────────────────
{
  const g = gate('G9', 'Frame');
  if (!qa) g.fail('no QA pack');
  else g.check(qa.width === 1080 && qa.height === 1920, `${qa.width}×${qa.height}`, `${qa.width}×${qa.height} (must be 1080×1920)`);
  g.check(/<EndCard/.test(reelSrc), 'EndCard mounted (wordmark, no third-party marks)', 'no <EndCard>');
}

// ── G10 Pipeline integrity ───────────────────────────────────────────────
{
  const g = gate('G10', 'Pipeline');
  g.check(narration?.locked, 'script.md locked', 'script.md not locked');
  g.check(timings && narration && timings.scriptHash === narration.hash, 'VO matches the current script', 'script.md changed after the VO — re-run npm run vo, then re-derive storyboard rows + animation for the changed beats (E-005)');
  const sbHash = storyboard.match(/Timings:\s*([0-9a-f]{12})/)?.[1];
  g.check(timings && sbHash === timings.scriptHash, 'storyboard derived from the current VO', `storyboard is for ${sbHash ?? 'unknown'} but VO is ${timings?.scriptHash ?? 'missing'} — re-derive the storyboard rows`);
  const placeholders = (notes.match(/<[a-z][^>\n]{0,40}>/gi) || []).filter((x) => !x.startsWith('<break'));
  g.check(!placeholders.length, 'notes.md complete', `notes.md has ${placeholders.length} unfilled placeholder(s), e.g. ${placeholders[0]}`);
}

// ── Visual / listening gates from the auditor agent ─────────────────────
const visualFile = P('qa/audit-visual.md');
const visualFresh = fs.existsSync(visualFile) && mtime(visualFile) >= mtime(mp4) && mtime(mp4) > 0;
{
  const g = gate('GV', 'Visual + listening (auditor agent / you)');
  if (!visualFresh) g.fail('not verified — run /audit in OpenCode (vision check of qa/*.jpg + your listen test)');
  else {
    const lines = fs.readFileSync(visualFile, 'utf8').split('\n').filter((l) => /^[✓✗]/.test(l.trim()));
    if (!lines.length) g.fail('audit-visual.md has no ✓/✗ lines');
    for (const l of lines) (l.trim().startsWith('✓') ? g.ok : g.fail)(l.trim().slice(1).trim());
  }
}

// ── Report ───────────────────────────────────────────────────────────────
const out = [];
let blockers = [];
for (const g of gates) {
  for (const it of g.items) out.push(`${it.ok ? '✓' : '✗'} ${g.id.padEnd(4)} ${g.name} — ${it.msg}`);
  if (g.items.some((i) => !i.ok)) blockers.push(g.id);
}
const verdict = blockers.length ? `NOT READY — ${blockers.length} blocker(s): ${blockers.join(', ')}` : 'READY TO PUBLISH';
out.push('', verdict);
const report = out.join('\n');
console.log(report);
fs.mkdirSync(P('qa'), { recursive: true });
fs.writeFileSync(P('qa/audit.txt'), report + '\n');
writeJSON(P('qa/audit.json'), { at: new Date().toISOString(), verdict, blockers });
process.exit(blockers.length ? 1 : 0);
