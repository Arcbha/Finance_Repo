# Studio state — read this first in a new chat

Living handoff. `/handoff` rewrites it at the end of every working session; keep it ≤ 80 lines. Rules and taste live in
`studio/PLAYBOOK.md` (P = policy, T = editor's taste verdicts), the visual vocabulary in `studio/novelty.json`.

## How we work (standing decisions)
- **Visuals first.** Story → script (auto-checked, no approval) → visual preview on free estimated timings → audit + critic (2 loops) → editor watches. Voice (`/reel <slug> voice`, paid — ask once) and SFX come only after the editor signs off the visuals.
- **Merge yourself.** Every finished step: PR from the `claude/` branch → merge into `main` via GitHub MCP, no waiting (RM Inbox and the inbox Action read `main`).
- **Opus is the creative director** (director agent); references are the craft framework, not templates. Every reel adds ≥ 1 never-seen device (P13), ≥ 35% runtime in its own shots, ≤ 2 stale stock cards (P14), B-roll ≥ 25% (T2), subtitles + low phrase camera (T3/T4), no text glitches (T7).
- **Licences are never a reason to reject an image** (P12). Wikimedia 429s this machine — use press pages / Flickr via `assets.py --photo-url`.
- **Credits:** never run `npm run vo` without `--estimate` or anything paid without asking once.
- Reply style: crisp, plain English, the editor reads on a phone.

## Reels
| slug | stage | audit / critic | notes |
|---|---|---|---|
| cxmt-memory-shock | golden-matching baseline (voiced) | PASS | SSIM 0.9935 — never change; regression test for the launch theme |
| cxmt-broll | visual v2 (voiced timings) | PASS / ESCALATE→fixed | 29% B-roll, headline faces |
| jio-ipo (+ subtitle/camera/mix) | visual previews | mixed | early experiments; superseded by jio-ipo-netflix |
| jio-ipo-netflix | visual preview pass 2 | motion 4.17 (only fail) | lot-tile idea, 27% B-roll |
| spacex-earnings | **visual final, editor: "much better"** | PASS / PASS | 60% own shots, 8 new devices. Known glitch 9.9–10.1 s (T7) — fix on the voice pass. Next: `/reel spacex-earnings voice` when the editor says so |
| eternal-q2 | **visual final** (estimated timings) | PASS / PASS (loop 2) | reel as a delivery order (paper theme); 6 new devices, 48% own shots, 27% B-roll, gap 1.44 s. Next: editor's verdict, then `/reel eternal-q2 voice` |
| bajaj-ireda-jfs-q2 | **visual final** (estimated timings) | PASS / PASS (loop 2 + fixes) | lenders as plants, warm soil on noir; T8 born here (plain-fact narration). Fixes ran on a Sonnet builder (3 runs, 0.63M weighted) — step-0 trial. 5.0M weighted total. Minor: end-card lime = spacex. Next: editor's verdict |

## Tokens and model plan
- `python3 engine/tokens.py` → `studio/TOKENS.md` (per reel / agent / area / model). Run at the end of every reel.
- `studio/ROADMAP-models.md`: areas Visuals → Script → VO → SFX, one at a time: Opus sets the bar → write the system → shadow run with a cheaper model → hand over. Step 0 (one reel per chat, split director, digest brief, critic scores) starts with the next reel.

## Open items
- Phone token: needs Finance_Repo in Repository access (Contents RW, Actions R) — editor to fix on github.com.
- Engine: style-audit figure check doesn't cover reel-local shots yet (critic checks by eye).
- Small: GoNoGo grey dash / faint strike; 'events' captions give small words their own dot.
- Engine: FieldFigure step change shows the new label over the old value for ~0.2 s (eternal-q2 12.75 s) — swap label + value in one move.
- Eternal assets: Dhindsa photo 1200×900 (< P4); handover photo used twice — swap in a ≥1200 px dark-store interior when found.
- Anchors: `word:x#n` counts from the previous anchor, not the shot start (compile error otherwise).

## Where things are
Engine `engine/` (runtime/, compile.py, render.py, style_audit.py, preview.py, assets.py, MOTION-KIT.md, shots.json, themes.json) ·
agents `.claude/agents/` · commands `.claude/commands/` (/reel /critique /rate /study /consolidate /handoff) ·
references `references/` · stories `news/inbox/<slug>` · reels `studio/reels/<slug>` · phone previews `studio/previews/` (RM Inbox → Studio).
