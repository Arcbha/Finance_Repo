# Studio state — read this first in a new chat

**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.

Living handoff. `/handoff` rewrites it at the end of every working session; keep it ≤ 80 lines. Rules and taste live in
`studio/PLAYBOOK.md` (P = policy, T = editor's taste verdicts, "Firm — craft floor" = T27–T36), the visual vocabulary in `studio/novelty.json`.

## How we work (standing decisions)
- **Cinematic trailers have a bar** (editor 2026-11-24, Nvidia v8: "This is the level we wanted to achieve"): start every trailer from `studio/TRAILER-PLAYBOOK.md` (PLAYBOOK T52–T58; exemplar `studio/exemplars/nvidia-comeback-trailer-v8.md`). Full spoken sentences = subtitles; words at reading speed; metaphorical larger-than-life B-roll by the **broll-artist** (`studio/BROLL.md`); colour journey by the colorist; brand follow screen; score in code.
- **Last slide = solo follow slide** (editor 2026-11-25: "follow ruppe mehcnaics as the last solo slide"): every new carousel ends on `end` + `follow` (a line from `studio/follow/lines.json`, 24 lines: market updates, foresights, big days, by story type, trust; a line rests 8 posts, `engine/follow.py suggest|record`); the receipt moves to second-last. Audit "Follow slide"; posts before the rule exempt. Rule: `studio/follow/README.md`.
- **Colour is the colorist's — iron gate** (editor 2026-11-24): unless the editor gives a palette, every colour goes through the colorist (`/color <slug|dir>`); `engine/color_gate.py` blocks render, carousel, poster, audit and encode (E-043).
- **Voice without an API key:** the ElevenLabs connector (house voice id, Multilingual v2) + `atempo=1.09`; transcribe every take before use (E-045). Paid: ask once — the editor said "Add voice over from ElevenLabs now" for v8 (2 takes, 1,676 credits).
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
- **Posters** (2026-11-24): single-image poster art by the **poster-artist** (`.claude/agents/poster-artist.md`): `/poster <slug> [replicate]` → `studio/posters/<slug>/` (poster.json + poster.html + assets) → `python3 engine/poster.py render <slug>` (recipes `engine/poster_recipes/`, audit, `studio/posters/registry.json`, RM Inbox → Studio → Carousels). Learning loop: `studio/POSTERS.md` (learner-owned, P-rules with evidence), one new move per learn-mode poster, `engine/poster.py check|curve|rate`; `/rate <poster>` feeds it. **Every carousel cover is a poster-artist poster** (slide 1 `{"type": "cover", "poster": "<slug>-cover"}`, gate "Poster cover"). Brief intake: `news/inbox/<slug>/meta.json` with `"kind": "poster"` (RM Inbox form not built yet: needs the rm-inbox repo). Exemplar #1: `nvidia-real-doomsday` (replicate).
- **Carousels** (2026-11-09; spec `engine/CAROUSEL.md`): `/carousel <slug>` → `carousel.json` → `engine/carousel.py` (4:5 stills + video slides cut from a companion motion reel `studio/reels/<slug>-motion` with `companionOf`, end holds, music) → audit (rulebook · slot mix · look rotation · wild · type case · music licence · end hold · contrast · cites) → RM Inbox → Studio → Carousels.
- **Pacing + transitions agents** (2026-11-09, editor: "pacing and transitions are the most important"): **pacer** and **transitioner** judge every loop beside the critic and must PASS before a reel is ready to publish. Measured by `engine/pacing_check.py` / `engine/transition_check.py`; they learn from reels shared with the tags **pacing** / **transitions** (then /study). First reading of us-stocks-3-risks v2: pacing FAIL — 32 % of seconds dead-still and energy contrast 28 (stop-start) vs references 0–17 % and 8.5–10; transitions: 13 % linear moves, shorter moves (median 0.30 s) than golden (0.43) and Sol (0.82).
- **Reference motion:** reanimate (MIT) vendored at `.claude/skills/reanimate/` (STUDIO.md; `npm run motion:setup` once per machine). The studier writes `references/cards/<id>/motion/spec.md`; reels declare borrowed beats in `shotlist.motionRef`; the audit runs `engine/motion_check.py`.
- **Motion toolkit upgrade** (2026-11-15, editor's "20 GitHub repos" post via RM Inbox): engine libraries three.js (+ bloom, depth of field, grain), GSAP (all plugins, paused timelines) and Lottie — opt-in with `shotlist.libs`, deterministic (same t → same pixels), worked example `engine/examples/libs/`; `E.spring/springEase`, `E.rng`, `E.emitter`. Skills: motion-design (LottieFiles) and anatomy (machine-as-explanation, setpiece-director). Tools: `engine/rhythm.py` (librosa beats + WhisperX/faster-whisper words → pacer learns beat/word sync from references), `engine/sfx_library.py` (Openverse SFX, any licence, no credits); Remotion's official skills committed in `.claude/skills/remotion-best-practices`. Skipped: Blender MCP (needs desktop Blender), react-three-rapier/react-postprocessing (React-only; three's own passes cover post), Tweakpane (live sliders; no use in headless renders), Manim (LaTeX/Cairo stack; our charts already cover it), anatomy-reveal (page refuses fetches). No reel uses the libraries yet — first chance: the next set piece.
- **Content rules from the Balrampur carousel (editor 2026-11-17/18, PLAYBOOK T49–T51 + P16):** every script follows the golden rulebook (`studio/SCRIPT-RULEBOOK.md`, Kallaway: hook · lock-in · bodies · rehooks before 25 s · one CTA) — "make ordinary market news extraordinary". Every post is slot-planned by `studio/VISUAL-MATRIX.md` (1 signature · 1 never-reused wild look · 1 meme · data · explainer) — "break pattern, not repeat boring ppt". **No letter-spacing, no ALL CAPS** ("AI slop looking") except acronyms/tickers and meme text, which is always capitals. Layout grid, ≥ 4-stop gradients, no slide counter/progress line/tags, plain words with named units, no slop endings, video slides end on a hold, open-licensed music so posts can be boosted.
- **Libraries (2026-11-17/18):** fonts `studio/type/roster.json` (33 faces, `engine/fonts.py`; Satoshi body + one creative headline face per post, ₹ check) · memes `studio/memes/` (`engine/meme.py suggest|record`, a format rests 6 posts; 10 formats, only ek-taraf-aloo-sona has a template — editor adds images) · music `studio/music/` (`engine/music.py`, CC0/BY only; kosmorider-night) · film styles `studio/film-styles/` (99 Lemo-Opuscar, `engine/film_style.py`, a style rests 12 reels).
- **RM Inbox:** carousels share in two taps (tap 1 prepares, tap 2 opens Instagram's share sheet + copies the caption). Library = newest first, filters (type, not studied, tags with counts). Ingest stamps `added` on every reference.
- **Scripts:** house skill `.claude/skills/reel-script/SKILL.md`; every verdict in `studio/script-lab.md`. Specs: `studio/{HOOKS,NETFLIX,CAMERA}.md`, `engine/MOTION-KIT.md`.
- **Credits:** never `npm run vo` without `--estimate`; nothing paid without asking once.
- Reply style: crisp, plain English, the editor reads on a phone.

## The audit now gates (style_audit.py, targets in studio/audit-targets.json)
Asset count · Kinetic energy · Kinetic coverage · Eased motion · Type ladder · Subtitle rhythm · Explain before B-roll · Motion vs reference · Source never shown · On-screen words · One number, one place — on top of the older checks (safe zone at camera scale, hook, gaps, text holds, cinema, look differs, B-roll share).

## Reels
| slug | stage | audit / critic | notes · next |
|---|---|---|---|
| **nvidia-comeback-trailer** | **v8 voiced, 49 s — THE BAR** (editor: "This is the level we wanted to achieve") | all pacing/transition gates + colour gate PASS | standalone HTML trailer (`index.html`, tools/*8.*); next: editor's listen test, then publish; v7 kept as v7.html |
| **balrampur-chini-pla-plant (carousel)** | **v5 POSTED 2026-11-17**; v5.1 (sentence case + music) built | PASS (all gates) | 6 slides, source `balrampur-carousel-motion`; next: `python3 engine/meme.py record balrampur-chini-pla-plant ek-taraf-aloo-sona` + `film_style.py record` once the editor calls it accepted |
| us-stocks-3-risks (carousel) | 8 slides | PASS (old gates) | pre-matrix; never rated |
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
- **broll-artist trained** (2026-11-24, first learn pass: 3 trailer refs + nvidia v8 → studio/BROLL.md 16 rules, 41 reference metaphors measured). Next: `pick` + `fetch` on the next cinematic reel; `learn` again after every rated trailer.
- PLAYBOOK is 159 lines (cap 150) after T52–T58 — next `/consolidate` merges lines.
- Trailer tools live in the exemplar folder (`studio/reels/nvidia-comeback-trailer/tools/`); promote them to `engine/` when a second trailer needs them.
- Old reels fail the new gates (craft floor, T36) — expected; fix each when it is next rebuilt, not now.
- Engine: subtitle splitter still splits after a verb ("but your gain comes / home in rupees") — needs grammar, not word lists.
- Engine requests from the studier in `studio/requests.md`: WordMontage, StepDive, PhraseBuild, BadgeTick, WordBurstExit (Sol reference beats as library shots).
- Old carousel (us-stocks-3-risks) and all reels predate P16: they still have caps/tracked labels — the Type case gate will flag them at the next rebuild.
- Meme library needs template images for 9 formats (editor drops them in `studio/memes/<id>/template.*`).
- Error log E-020–E-025 record this week's mistakes with their checks (design-system/guidelines/error-log.md).

## Where things are
Engine `engine/` (compile.py, render.py, style_audit.py, script_check.py, source_guard.py, motion_check.py, assets.py, tokens.py, runtime/) ·
agents `.claude/agents/` · skills `.claude/skills/` (reel-script, reanimate, motion-design, anatomy; remotion via npm run skills:remotion) · engine libs `engine/runtime/vendor` (libs.js) · stories `news/inbox/<slug>` · reels `studio/reels/<slug>` ·
references `references/cards/<id>` (+ `motion/spec.md`) · previews `studio/previews/` (RM Inbox → Studio).
Script rulebook (golden, editor 2026-11-17) `studio/SCRIPT-RULEBOOK.md` — every script carries its `## Structure` map; script_check + carousel audit gate it. Balrampur carousel: `studio/carousels/balrampur-chini-pla-plant/` (storyboard FINAL v5.1, notes.md facts + `## Structure`, out/01–06) — the worked example for every future post.
Film styles `studio/film-styles/STYLES.md` — 99 Lemo-Opuscar code-made styles (from ref ig-Df2MObBNaak, 2026-11-17); one reel section may be built in one, learned not copied. Chosen by the film-style skill (`engine/film_style.py suggest/pick/check`); rotation: style rests 12 reels, category 3 (trail `studio/ledger/film-style.json`).
