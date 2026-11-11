# Studio state — read this first in a new chat

**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.

Living handoff. `/handoff` rewrites it at the end of every working session; keep it ≤ 80 lines. Rules and taste live in
`studio/PLAYBOOK.md` (P = policy, T = editor's taste verdicts, "Firm — craft floor" = T27–T36), the visual vocabulary in `studio/novelty.json`.

## How we work (standing decisions)
- **Visuals first, no VO/SFX** until the editor asks: story → stakes script (auto-checked) → visual preview on free estimated timings → audit + critic (2 loops) → editor watches. Voice (`/reel <slug> voice`, paid — ask once) only after sign-off.
- **Merge yourself.** Every finished step: PR from the working branch → merge into `main` via GitHub MCP, no waiting.
- **Agents:** storyteller (Phase A script, two-source data) → director (Phase B visuals, reel-local shots) → render/audit → critic ×2 → learner on every editor verdict. Claude Code applies mechanical fixes itself (layout, anchors, photos, engine) — cheaper and better than a resumed 200k-context director.
- **Never name or show the news source** (editor 2026-11-01: "Never mention Mint or whatever source I give you") → T36; script_check + audit "Source never shown" (`engine/source_guard.py`). Proof crops come from primary documents (F23).
- **The craft floor is Firm (editor 2026-10-31, confirmed 11-01 "Yes it's better, incorporate these rules so that mistake doesn't happen again"):**
  - T31 script voice — "script English written the AI way with a lot of slop" → plain Indian English, clauses ≤ 10 words; script_check bans the slop list.
  - T32 eased motion — "slides do not follow any easy in-out patterns, very childish edit" → ≤ 3 single-frame pops reel-wide; copy a reference's timing, never its hard swaps.
  - T33 subtitle rhythm — "sometimes 4 words together, sometimes one" → compile default under camera v2: even 2–5-word lines, 2–3-word reveals, never ending on a function word.
  - T34 kinetic end-to-end — "rather using portion kinetic we are still making videos the older way" → ≥ 60 % of runtime in kinetic beats.
  - T35 explain first, then B-roll — "graphics more explanatory, once explained then do B-roll" → `props.explain` beats uncovered; B-roll floor 8 % for explainer reels.
  - T27–T30 (editor 2026-10-30, Sol launch reference): asset count, kinetic beat + repeatable asset, 4-step type ladder with subtitle hand-off, reference motion measured with reanimate.
  - Earlier: T23 ≤ 6 on-screen words, T24 no scale notes, T25 visuals + subtitles explain, T26 arresting frame 0, V10 one number one place, V11 loop closes.
- **References = reels, images or carousels** (2026-11-09): RM Inbox → “Or upload files” (any mix, swipe order) or a post link → `references/inbox/<id>.mp4` (reel) or `references/inbox/<id>/NN.jpg|mp4` (image/carousel) → ingest card with a per-slide table → /study. Instagram links mostly hit the login wall from GitHub's servers — upload the slides.
- **Carousels** (2026-11-09): `/carousel <slug>` — facts reused from the reel's notes.md (or storyteller facts-only), Claude Code writes `studio/carousels/<slug>/carousel.json`, `engine/carousel.py` renders 4:5 slides + video slides cut from a reel, audits (14 gates) and previews in RM Inbox → Studio → Carousels (Share / Save). First one: us-stocks-3-risks (8 slides, PASS) — waiting for the editor's verdict.
- **Pacing + transitions agents** (2026-11-09, editor: "pacing and transitions are the most important"): **pacer** and **transitioner** judge every loop beside the critic and must PASS before a reel is ready to publish. Measured by `engine/pacing_check.py` / `engine/transition_check.py`; they learn from reels shared with the tags **pacing** / **transitions** (then /study). First reading of us-stocks-3-risks v2: pacing FAIL — 32 % of seconds dead-still and energy contrast 28 (stop-start) vs references 0–17 % and 8.5–10; transitions: 13 % linear moves, shorter moves (median 0.30 s) than golden (0.43) and Sol (0.82).
- **Reference motion:** reanimate (MIT) vendored at `.claude/skills/reanimate/` (STUDIO.md; `npm run motion:setup` once per machine). The studier writes `references/cards/<id>/motion/spec.md`; reels declare borrowed beats in `shotlist.motionRef`; the audit runs `engine/motion_check.py`.
- **Scripts:** house skill `.claude/skills/reel-script/SKILL.md`; every verdict in `studio/script-lab.md`. Specs: `studio/{HOOKS,NETFLIX,CAMERA}.md`, `engine/MOTION-KIT.md`.
- **Credits:** never `npm run vo` without `--estimate`; nothing paid without asking once.
- Reply style: crisp, plain English, the editor reads on a phone.

## The audit now gates (style_audit.py, targets in studio/audit-targets.json)
Asset count · Kinetic energy · Kinetic coverage · Eased motion · Type ladder · Subtitle rhythm · Explain before B-roll · Motion vs reference · Source never shown · On-screen words · One number, one place — on top of the older checks (safe zone at camera scale, hook, gaps, text holds, cinema, look differs, B-roll share).

## Current continuation · 2026-11-10
- Recovered Claude work from `origin/claude/practical-mccarthy-tp5p5a` at `b4ba130` into the existing `work` checkout; source was ahead of main. No environment publication.
- Anthropic section 1: script/palette inherited; original DataOwnership shot built for 0–10.11 s, with one bounded critic correction applied. Compile, learning wiring and out-of-order image determinism PASS. Latest graded-still novelty FAIL 0.550 versus Vitrine (0.55 gate); hook/ledger also fail collective-particle versus travelling-light classification. Current stills and audit files preserved. At the editor's explicit request, rendered the current section despite unresolved novelty findings: `studio/reels/anthropic-ipo-trillion/renders/anthropic-ipo-trillion-0-10.11s.mp4` (303 frames, 10.10s, 1080×1920, 30fps, silent H.264). Phone copy: `studio/previews/anthropic-ipo-trillion.mp4`. Pacing, transition and voice/SFX checks remain unrun; not accepted or production-ready.
- Audit fixes: 13 regression tests pass (`/workspace/finance-venv/bin/python -m unittest discover -s engine -p 'test_*.py'`). Reference coverage 35/35 after LFS hydration. Script check passes. Review: `studio/taste-system-review-2026-11-10.md`.
- Runtime: activate `/workspace/finance-venv/bin/activate`; `export STUDIO_CHROME=/usr/bin/chromium`. Keep the existing checkout. Resume from current files, not screenshots of earlier conversations.

## Reels
| slug | stage | audit / critic | notes · next |
|---|---|---|---|
| **us-stocks-3-risks** | **v2 visual preview, editor: "better"** | PASS / v2 loop 2 ESC → fixed | Sol-based language (keynote stage, ₹ coin, explainers); source removed (T36); next: voice when asked |
| alphabet-q3-cash-burn | v4 kinetic visual (rated) | PASS / PASS | pipes swap + left subtitles **not re-rendered** (editor); still names Mint in props + montage 0.40 s vs ref 0.53 → fix at next rebuild |
| fed-fomc-2027-schedule | visual, rated not-published | FAIL (motion 1.95, holds) / ESC | led to V10–V12; source shown; re-plan only if the editor asks |
| cxmt-memory-shock | golden baseline (voiced) | PASS | never change (v1 camera; v2 engine changes are gated) |
| polymarket-india · ai-credit-spreads | visual finals | PASS / PASS | pre-craft-floor; ai-credit shows Bloomberg (T36) → fix before voice |
| crude-oil-sensex-nifty · varmora-granito-q2 | script v2, visuals stale | v1 PASS | next: Phase B on v2 under the craft floor |
| spacex · eternal · bajaj · vodafone | older visual finals | old PASS | pre-T9; bajaj names livemint in props (T36) |

## Cost (list price, studio/TOKENS.md)
fed $11.6 · alphabet ≈ $49 (4 versions) · us-stocks ≈ $40 (2 versions + fixes). Director ≈ 60–80 % of every reel. Fresh tight-brief directors for fix rounds; Claude Code does mechanical fixes.

## Open items
- Old reels fail the new gates (craft floor, T36) — expected; fix each when it is next rebuilt, not now.
- Engine: subtitle splitter still splits after a verb ("but your gain comes / home in rupees") — needs grammar, not word lists.
- Engine requests from the studier in `studio/requests.md`: WordMontage, StepDive, PhraseBuild, BadgeTick, WordBurstExit (Sol reference beats as library shots).
- Phone token (RM Inbox 403): editor edits the `rm-inbox` token → add Arcbha/Finance_Repo; Contents RW, Actions R. Not confirmed.
- Error log E-020–E-025 record this week's mistakes with their checks (design-system/guidelines/error-log.md).

## Where things are
Engine `engine/` (compile.py, render.py, style_audit.py, script_check.py, source_guard.py, motion_check.py, assets.py, tokens.py, runtime/) ·
agents `.claude/agents/` · skills `.claude/skills/` (reel-script, reanimate) · stories `news/inbox/<slug>` · reels `studio/reels/<slug>` ·
references `references/cards/<id>` (+ `motion/spec.md`) · previews `studio/previews/` (RM Inbox → Studio).

## Studio app sync
The Anthropic phone preview, poster and index entry were pushed to main at `c967e2a` and verified through a fresh Git fetch. The working branch retains source/audit changes separately. Refresh the Studio tab to load the new index; visual acceptance remains unresolved.

Latest section-video audit: transitions PASS; pacing FAIL (1.43s gap, 28% median repetition); colour FAIL (contrast 22.0, accent 0.4%); video novelty FAIL 0.619 vs Vitrine. Full-resolution artifact and hash recorded in reel audit/section-summary.json. Preview availability is not creative acceptance.

## Latest Anthropic motion revision
Ownership membrane replaces the particle field; revised video and source sync to main in this session. Colour, transitions, hook, creative ledger, provenance and frame determinism PASS; pacing FAIL1.67s gap/28% repetition; video novelty FAIL0.616. Critic2 sampled sequence review FIX. No audio/SFX or editorial acceptance. Canonical current evidence: studio/reels/anthropic-ipo-trillion/audit/section-summary.json. Prior audit numbers above are historical.
