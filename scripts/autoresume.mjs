#!/usr/bin/env node
// Auto-resume watchdog for the codespace / your own computer (editor, 2026-11-25: "whenever tokens get finished,
// after the time limit the agents automatically start working again and resume where they left").
//
//   npm run autoresume                      Claude Code: runs /resume; on a usage limit waits until the reset time it
//                                           prints (or AUTORESUME_WAIT_MIN, default 30) and runs /resume again, until
//                                           engine/jobs.py says NONE (nothing open) or only blocked jobs remain
//   npm run autoresume -- --agent opencode  the same with OpenCode (`opencode run /resume`). OpenRouter credits don't
//                                           refill with time: it keeps retrying every wait until you top up.
//   options: --max <n> restarts (default 12) · --wait <min> fallback wait · --once (one attempt, no loop)
//
// Leave it running in a terminal tab (or `nohup npm run autoresume > autoresume.log 2>&1 &`). Log: studio/jobs/autoresume.log
// Cloud sessions use the "RM auto-resume" scheduled task instead (studio/jobs/README.md).
import { spawn, spawnSync } from 'node:child_process';
import { appendFileSync, mkdirSync } from 'node:fs';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(`--${k}`); return i >= 0 ? args[i + 1] : d; };
const agent = opt('agent', 'claude');
const maxRuns = Number(opt('max', 12));
const waitMin = Number(opt('wait', process.env.AUTORESUME_WAIT_MIN || 30));
const once = args.includes('--once');
const LOG = 'studio/jobs/autoresume.log';
mkdirSync('studio/jobs', { recursive: true });
const log = (m) => { const l = `[${new Date().toISOString()}] ${m}`; console.log(l); appendFileSync(LOG, l + '\n'); };

const CMD = {
  claude: ['claude', ['-p', '/resume', '--permission-mode', process.env.AUTORESUME_PERMISSION || 'acceptEdits']],
  opencode: ['opencode', ['run', '/resume']],
}[agent];
if (!CMD) { console.error(`unknown --agent ${agent} (claude | opencode)`); process.exit(2); }

function nextJob() {
  const r = spawnSync('python3', ['engine/jobs.py', 'next'], { encoding: 'utf8' });
  return (r.stdout || '').trim();
}

// "Claude AI usage limit reached|1764079200" · "5-hour limit reached ∙ resets 3pm" · "resets at 3:30 PM (Asia/Kolkata)"
// · OpenRouter "402 … insufficient credits" · "429 rate limit … retry after 120"
const LIMIT = /usage limit|limit reached|limit will reset|resets? (at )?\d|rate.?limit|too many requests|\b429\b|\b402\b|insufficient (credits|balance)|out of credits|quota/i;
function resetDelayMs(text) {
  const epoch = text.match(/limit reached\|(\d{10})/i);
  if (epoch) return Math.max(0, Number(epoch[1]) * 1000 - Date.now());
  const after = text.match(/retry.after[^\d]{0,5}(\d+)/i);
  if (after) return Number(after[1]) * 1000;
  const clock = text.match(/resets?\s+(?:at\s+)?(\d{1,2})(?::(\d{2}))?\s*(am|pm)?/i);
  if (clock) {
    let h = Number(clock[1]) % 12; const m = Number(clock[2] || 0);
    if (!clock[3] && Number(clock[1]) >= 12) h = Number(clock[1]);       // 24-hour clock
    if (clock[3] && clock[3].toLowerCase() === 'pm') h += 12;
    const t = new Date(); t.setHours(h, m, 0, 0);                         // local time of this machine
    if (t.getTime() <= Date.now()) t.setDate(t.getDate() + 1);
    return t.getTime() - Date.now();
  }
  return null;
}

function run() {
  return new Promise((resolve) => {
    let out = '';
    const p = spawn(CMD[0], CMD[1], { stdio: ['ignore', 'pipe', 'pipe'] });
    p.stdout.on('data', (d) => { out += d; process.stdout.write(d); });
    p.stderr.on('data', (d) => { out += d; process.stderr.write(d); });
    p.on('error', (e) => resolve({ code: 127, out: String(e) }));
    p.on('close', (code) => resolve({ code, out }));
  });
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

for (let i = 1; i <= maxRuns; i++) {
  const n = nextJob();
  if (!n.startsWith('RESUME')) { log(`nothing to resume: ${n || 'NONE'}`); process.exit(0); }
  log(`run ${i}/${maxRuns} (${agent}): ${n}`);
  const { code, out } = await run();
  if (code === 127) { log(`✗ ${CMD[0]} is not installed or not on PATH`); process.exit(1); }
  const tail = out.slice(-4000);
  if (LIMIT.test(tail)) {
    const d = resetDelayMs(tail);
    const ms = (d ?? waitMin * 60_000) + 120_000;                        // +2 min margin after the reset
    log(`usage limit hit — waiting ${Math.round(ms / 60000)} min (${d == null ? 'fallback wait' : 'until the stated reset'}), then resuming`);
    if (once) process.exit(3);
    await sleep(ms);
    continue;
  }
  if (once) process.exit(code ?? 0);
  if (code !== 0) { log(`run ended with exit ${code} (not a limit) — waiting ${waitMin} min before one more try`); await sleep(waitMin * 60_000); }
}
log(`stopped after ${maxRuns} runs — check studio/jobs/ and the log`);
