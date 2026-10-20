# Studio state — read this first in a new chat

Living handoff. `/handoff` rewrites it at the end of every working session; keep it ≤ 80 lines. Rules and taste live in
`studio/PLAYBOOK.md` (P = policy, T = editor's taste verdicts), the visual vocabulary in `studio/novelty.json`.

## How we work (standing decisions)
- **Visuals first.** Story → script (auto-checked, no approval) → visual preview on free estimated timings → audit + critic (2 loops) → editor watches. Voice (`/reel <slug> voice`, paid — ask once) and SFX come only after the editor signs off the visuals. Current reels: visuals only, no VO/SFX.
- **Merge yourself.** Every finished step: PR from the `claude/` branch → merge into `main` via GitHub MCP, no waiting (RM Inbox and the inbox Action read `main`).
- **Opus is the creative director**; references are the framework, not templates. Every reel: ≥ 1 never-seen device (P13), ≥ 35% runtime in its own shots, ≤ 2 stale stock cards (P14), B-roll ≥ 25% (T2), subtitles + low phrase camera (T3/T4), no text glitches (T7), **never explain the visual metaphor — the visuals talk** (T8, new 2026-10-20).
- **Licences are never a reason to reject an image** (P12). Wikimedia 429s this machine — use press pages / Flickr via `assets.py --photo-url`.
- **Credits:** never run `npm run vo` without `--estimate` or anything paid without asking once.
- **Cost:** one reel per chat (this file is the memory). Token + $ ledger per reel/agent/model: `python3 engine/tokens.py` → `studio/TOKENS.md`. Model plan P15 / `studio/ROADMAP-models.md`.
- Editor's bar (2026-10-20): "We are going in the right direction… maintain this level of originality."
- Reply style: crisp, plain English, the editor reads on a phone.

## Reels
| slug | stage | audit / critic | notes · next |
|---|---|---|---|
| cxmt-memory-shock | golden baseline (voiced) | PASS | SSIM 0.9935 — never change; launch-theme regression test |
| cxmt-broll | visual v2 | PASS | 29% B-roll, headline faces |
| jio-ipo (+variants) | visual previews | mixed | superseded by jio-ipo-netflix (motion 4.17 only fail) |
| spacex-earnings | **visual final** — editor: "much better" | PASS / PASS | glitch 9.9–10.1 s (T7) fix on voice pass · next: `/reel spacex-earnings voice` when asked |
| eternal-q2 | **visual final** | PASS / PASS | reel as a delivery order, paper · editor: "right direction" · next: voice when asked |
| bajaj-ireda-jfs-q2 | **visual final** | PASS / PASS | lenders as plants (root = loans, fruit = profit — never said aloud, T8), warm soil on noir · $13.4 · next: editor's verdict, voice when asked |

## Cost so far (list price, studio/TOKENS.md)
SpaceX $13.6 · Eternal $12.0 · Bajaj $13.4 (Opus director first build $7–9, main chat $2–5, critic ~$1, Sonnet builder $0.42/fix round).

## Next — step 0 of the model plan (start with the next reel, in a fresh chat)
1. New story → `/reel <slug>`. Director (Opus) does Phase A + idea + shotlist + own shots, compiles once and STOPS (target ≤ 50 turns).
2. Builder (`model: sonnet`) runs stills → final → style-audit loop and mechanical fixes.
3. Critic (`model: opus`) twice; taste fixes back to the director only if it's an idea problem, else the Sonnet builder. Photo choices: Opus or critic-verified (Sonnet picked a wrong-subject photo once).
4. End: `python3 engine/tokens.py`, compare $ with the table above. Target ≈ $6–7 per visual reel at the same critic verdict.
5. Still to build for step 0: `studio/BRIEF.md` (one-page digest of PLAYBOOK + novelty + MOTION-KIT so the director stops reading three long files), and a 1–10 score per category in critic.md.

## Open items
- Phone token (RM Inbox 403): editor edits the `rm-inbox` fine-grained token on github.com → Repository access: add Arcbha/Finance_Repo; Contents RW, Actions R → Update. Not yet confirmed done.
- Engine: style-audit figure check doesn't cover reel-local shots (critic checks by eye).
- Engine: FieldFigure step change shows the new label over the old value ~0.2 s — swap in one move.
- Minor: GoNoGo grey dash; 'events' captions dot on small words; bajaj end-card lime = spacex; bajaj Dussehra photo idle ~1.5 s; eternal Dhindsa photo 1200×900, handover photo used twice.
- Anchors: `word:x#n` counts from the previous anchor, not the shot start.

## Where things are
Engine `engine/` (runtime/, compile.py, render.py, style_audit.py, preview.py, assets.py, tokens.py, MOTION-KIT.md, shots.json, themes.json) ·
agents `.claude/agents/` · commands `.claude/commands/` (/reel /critique /rate /study /consolidate /handoff) ·
references `references/` · stories `news/inbox/<slug>` · reels `studio/reels/<slug>` · phone previews `studio/previews/` (RM Inbox → Studio).
