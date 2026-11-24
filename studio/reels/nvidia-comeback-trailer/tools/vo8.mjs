#!/usr/bin/env node
// v8 voice: script.md ## Narration → ONE continuous ElevenLabs take (house voice, scripts/lib.mjs) + word timestamps.
//   node tools/vo8.mjs            → audio/vo-full.mp3 · audio/vo-alignment.json · audio/vo-words.json   (spends ElevenLabs credits)
//   node tools/vo8.mjs --dry      → parse + print what would be sent, no API call
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { VOICE, loadEnv, parseScript, wordsFromAlignment } from '../../../../scripts/lib.mjs';
loadEnv();
const dir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const md = fs.readFileSync(path.join(dir, 'script.md'), 'utf8');
const raw = md.split(/^## Narration\s*$/m)[1];
if (!raw) throw new Error('script.md has no ## Narration');
const parsed = parseScript(raw);
console.log(`${parsed.clauses.length} clauses · ${parsed.ttsText.split(/\s+/).length} tokens · ${parsed.ttsText.length} chars`);
if (process.argv.includes('--dry')) { console.log(parsed.ttsText); parsed.clauses.forEach(c => console.log(`  [${c.beat}] ${c.text}`)); process.exit(0); }
const key = process.env.ELEVENLABS_API_KEY; if (!key) throw new Error('ELEVENLABS_API_KEY missing');
const tts = (fmt) => fetch(`https://api.elevenlabs.io/v1/text-to-speech/${VOICE.voiceId}/with-timestamps?output_format=${fmt}`, {
  method: 'POST', headers: { 'xi-api-key': key, 'content-type': 'application/json' },
  body: JSON.stringify({ text: parsed.ttsText, model_id: VOICE.modelId, voice_settings: VOICE.settings }) });
let res = await tts('mp3_44100_192'); let body = res.ok ? '' : await res.text();
if (!res.ok && /output_format/.test(body)) { res = await tts('mp3_44100_128'); body = res.ok ? '' : await res.text(); }
if (!res.ok) { console.error(`ElevenLabs ${res.status}: ${body.slice(0, 400)}`); process.exit(1); }
const data = await res.json();
fs.mkdirSync(path.join(dir, 'audio'), { recursive: true });
fs.writeFileSync(path.join(dir, 'audio/vo-full.mp3'), Buffer.from(data.audio_base64, 'base64'));
fs.writeFileSync(path.join(dir, 'audio/vo-alignment.json'), JSON.stringify(data.alignment));
const { words, misses } = wordsFromAlignment(parsed.clauses, data.alignment);
fs.writeFileSync(path.join(dir, 'audio/vo-words.json'), JSON.stringify({ clauses: parsed.clauses, words }, null, 1));
console.log(`✓ vo-full.mp3 · ${words.length} words · ${misses} missed · voice ends ${words[words.length - 1].end.toFixed(2)} s`);
