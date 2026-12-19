#!/usr/bin/env node
// VO: script.md → ONE continuous ElevenLabs take + word timestamps → timings.json + captions.json
//
//   npm run vo -- <slug>              generate the real take (spends ElevenLabs credits)
//   npm run vo -- <slug> --estimate   no API call: estimated timings for storyboarding
//   npm run vo -- <slug> --force      regenerate even if the script hasn't changed
//
// One take for the whole script (never per line — E-006). The master uses this
// single take directly, so there are no voice seams at all. Captions and beat
// timings come from the same timestamps, so they can't drift from the voice.
import fs from 'node:fs';
import path from 'node:path';
import {
  VOICE, buildTimings, die, loadEnv, parseScript, readJSON, readNarration, reelConfig, reelDir, wordsFromAlignment, wordsFromEstimate, writeJSON, ffprobeDuration, hasFfmpeg,
} from './lib.mjs';

loadEnv();
const [slug, ...flags] = process.argv.slice(2);
const dir = reelDir(slug);
const estimate = flags.includes('--estimate');
const force = flags.includes('--force');
const cfg = reelConfig(dir);
const { raw, locked, hash } = readNarration(dir);
const parsed = parseScript(raw);

// Break-tag rules (audio-and-sfx.md): vary, never two identical in a row, none > 1.2s.
const warn = [];
parsed.breaks.forEach((b, i) => {
  if (b > 1.2) warn.push(`break #${i + 1} is ${b}s (> 1.2s max)`);
  if (i > 0 && b === parsed.breaks[i - 1]) warn.push(`breaks #${i} and #${i + 1} are both ${b}s — vary them`);
});
const longCues = parsed.clauses.filter((c) => c.text.replace(/\*[\^_]?([^*]+)\*/g, '$1').length > 48);
if (longCues.length) warn.push(`${longCues.length} clause(s) could not be split under 2 caption lines`);

const audioDir = path.join(dir, 'audio');
fs.mkdirSync(audioDir, { recursive: true });
const tFile = path.join(dir, 'timings.json');
const prev = readJSON(tFile, null);

let words;
let source;
if (estimate) {
  words = wordsFromEstimate(raw, parsed.clauses);
  source = 'estimate';
} else {
  if (!locked) die('script.md is not locked. Set "Status: locked" at the top once the words are final, then run VO.');
  if (prev && prev.source === 'elevenlabs' && prev.scriptHash === hash && !force && fs.existsSync(path.join(audioDir, 'vo-full.mp3'))) {
    console.log('✓ VO already matches the locked script (no credits spent). Use --force to re-take.');
    process.exit(0);
  }
  const key = process.env.ELEVENLABS_API_KEY;
  if (!key) die('ELEVENLABS_API_KEY missing — add it to .env (see .env.example)');
  // 192kbps needs the Creator tier; lower tiers get a 403 (not billed) → retry once at 128kbps (E-019).
  const tts = (fmt) =>
    fetch(`https://api.elevenlabs.io/v1/text-to-speech/${VOICE.voiceId}/with-timestamps?output_format=${fmt}`, {
      method: 'POST',
      headers: { 'xi-api-key': key, 'content-type': 'application/json' },
      body: JSON.stringify({ text: parsed.ttsText, model_id: VOICE.modelId, voice_settings: VOICE.settings }),
    });
  console.log(`→ ElevenLabs: one take, ${parsed.ttsText.length} chars, voice ${VOICE.voiceId} (${VOICE.modelId})`);
  let res = await tts('mp3_44100_192');
  let body = res.ok ? '' : await res.text();
  if (!res.ok && /output_format/.test(body)) {
    console.log('  (plan doesn\'t allow 192kbps — using 128kbps)');
    res = await tts('mp3_44100_128');
    body = res.ok ? '' : await res.text();
  }
  if (!res.ok) {
    if (/voice_not_found|not found/i.test(body)) die(`Voice ${VOICE.voiceId} not in your account. In ElevenLabs → Voice Library, add "Lucan Rook – Energetic Male" to My Voices, then retry.`);
    die(`ElevenLabs ${res.status}: ${body.slice(0, 400)}`);
  }
  const data = await res.json();
  fs.writeFileSync(path.join(audioDir, 'vo-full.mp3'), Buffer.from(data.audio_base64, 'base64'));
  writeJSON(path.join(audioDir, 'vo-alignment.json'), data.alignment);
  const r = wordsFromAlignment(parsed.clauses, data.alignment);
  words = r.words;
  if (r.misses) warn.push(`${r.misses} word(s) not found in the alignment — timings estimated for those`);
  source = 'elevenlabs';
}

const { timings, cues } = buildTimings({ parsed, words, cfg, hash, source });
if (source === 'elevenlabs' && hasFfmpeg()) {
  const real = ffprobeDuration(path.join(audioDir, 'vo-full.mp3'));
  timings.voiceFileDuration = +real.toFixed(3);
}
writeJSON(tFile, timings);
writeJSON(path.join(dir, 'captions.json'), cues);

// Anything downstream is now stale if the script changed since the last take.
if (prev && prev.scriptHash !== hash) {
  console.log('\n⚠ Script changed since the last VO → storyboard rows and the animation for changed beats must be re-derived NOW (pipeline-order.md).');
}

console.log(`\n${source === 'estimate' ? 'ESTIMATED' : 'MEASURED'} timings — ${timings.duration.toFixed(2)}s total (voice ends ${timings.voiceEnd.toFixed(2)}s)\n`);
console.log('beat'.padEnd(14) + 'in'.padStart(7) + 'dur'.padStart(7) + '  first words');
for (const b of timings.beats) {
  const c = timings.clauses.find((x) => x.beat === b.id);
  console.log(b.id.padEnd(14) + b.start.toFixed(2).padStart(7) + (b.end - b.start).toFixed(2).padStart(7) + '  ' + (c ? c.text.slice(0, 44) : '(end card)'));
}
console.log(`\n${cues.length} caption cues → captions.json · ${parsed.breaks.length} breaks`);
if (warn.length) console.log('\n⚠ ' + warn.join('\n⚠ '));
if (source === 'estimate') console.log('\nEstimate only — the audit fails until the real take exists (npm run vo -- ' + slug + ').');
