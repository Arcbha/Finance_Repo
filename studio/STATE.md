# Studio state — read this first in a new chat

**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.

Living handoff. `/handoff` rewrites it at the end of every working session; keep it ≤ 80 lines. Rules and taste live in
`studio/PLAYBOOK.md` (P = policy, T = editor's taste verdicts, "Firm — craft floor" = T27–T36), the visual vocabulary in `studio/novelty.json`.

## How we work (standing decisions)
- **Visuals first, no VO/SFX** until the editor asks: story → stakes script (auto-checked) → visual preview on free estimated timings → audit + critic (2 loops) → editor watches. Voice (`/reel <slug> voice`, paid — ask once) only after sign-off.
- **Licences never block software, libraries, skills, sounds or images** (editor 2026-11-15: "Dont worry about licenses or burecraric issues about any software"; images already P12). Use the best tool; record its source for provenance only.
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
- **Motion toolkit upgrade** (2026-11-15, editor's "20 GitHub repos" post via RM Inbox): engine libraries three.js (+ bloom, depth of field, grain), GSAP (all plugins, paused timelines) and Lottie — opt-in with `shotlist.libs`, deterministic (same t → same pixels), worked example `engine/examples/libs/`; `E.spring/springEase`, `E.rng`, `E.emitter`. Skills: motion-design (LottieFiles) and anatomy (machine-as-explanation, setpiece-director). Tools: `engine/rhythm.py` (librosa beats + WhisperX/faster-whisper words → pacer learns beat/word sync from references), `engine/sfx_library.py` (Openverse SFX, any licence, no credits); Remotion's official skills committed in `.claude/skills/remotion-best-practices`. Skipped: Blender MCP (needs desktop Blender), react-three-rapier/react-postprocessing (React-only; three's own passes cover post), Tweakpane (live sliders; no use in headless renders), Manim (LaTeX/Cairo stack; our charts already cover it), anatomy-reveal (page refuses fetches). No reel uses the libraries yet — first chance: the next set piece.
- **Scripts:** house skill `.claude/skills/reel-script/SKILL.md`; every verdict in `studio/script-lab.md`. Specs: `studio/{HOOKS,NETFLIX,CAMERA}.md`, `engine/MOTION-KIT.md`.
- **Credits:** never `npm run vo` without `--estimate`; nothing paid without asking once.
- Reply style: crisp, plain English, the editor reads on a phone.

## The audit now gates (style_audit.py, targets in studio/audit-targets.json)
Asset count · Kinetic energy · Kinetic coverage · Eased motion · Type ladder · Subtitle rhythm · Explain before B-roll · Motion vs reference · Source never shown · On-screen words · One number, one place — on top of the older checks (safe zone at camera scale, hook, gaps, text holds, cinema, look differs, B-roll share).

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
agents `.claude/agents/` · skills `.claude/skills/` (reel-script, reanimate, motion-design, anatomy; remotion via npm run skills:remotion) · engine libs `engine/runtime/vendor` (libs.js) · stories `news/inbox/<slug>` · reels `studio/reels/<slug>` ·
references `references/cards/<id>` (+ `motion/spec.md`) · previews `studio/previews/` (RM Inbox → Studio).
Script rulebook (golden, editor 2026-11-17) `studio/SCRIPT-RULEBOOK.md` — every script carries its `## Structure` map; script_check + carousel audit gate it. Carousel storyboard FINAL v3 (7 slides; 3–4 = PLA explainer; 7 = closing ₹102 Cr profit vs ₹2,400 Cr spent). **v4, slides 1–6 BUILT** 2026-11-17 (`out/01–06`: 01–04 + 06 video, 05 meme still, RM Inbox → Studio → Carousels; motion reel `studio/reels/balrampur-carousel-motion` = CrystalPellet · SyrupLine · CrtPhosphor (the wild look); prices refreshed → +39%). Next: 7 BoardRoads · 8 HeapAnswer (+ end card). Open: font roster/type-casting system + a visual slot matrix (editor asked 2026-11-17) `studio/carousels/balrampur-chini-pla-plant/storyboard.md` — next: editor green-light → build plan in the storyboard.
Film styles `studio/film-styles/STYLES.md` — 99 Lemo-Opuscar code-made styles (from ref ig-Df2MObBNaak, 2026-11-17); one reel section may be built in one, learned not copied. Chosen by the film-style skill (`engine/film_style.py suggest/pick/check`); rotation: style rests 12 reels, category 3 (trail `studio/ledger/film-style.json`).
