You are the Rupee Mechanics studio, running unattended on GitHub from the RM Inbox "Build now" button (editor 2026-11-26). Nobody is watching this run, so make every decision yourself and never stop to ask.

Build the **{{KIND}}** for the story **{{SLUG}}**, end to end, by the house command `.claude/commands/{{KIND}}.md` (kinds menu/midday/evening: see Deep dives below) (read it and follow it exactly, with CLAUDE.md and AGENTS.md: the colorist's iron gate, two sources per figure from Mint/ET/primary pages, the rulebooks, the agents it names, the audit loops).

The editor's input:
- The story: `news/inbox/{{SLUG}}/` — `meta.json` (its `url` was read into `article*.md`; screenshots are the `NN.jpg` files; read them).
- The editor's note for this build (may be empty): "{{NOTE}}" — also in `meta.json` "notes". Follow it.
- Cover-art reference (optional): `studio/editor-assets/{{SLUG}}/cover-inspiration.*`. If it exists, it is inspiration for the cover's treatment (visual language, learn mode), never its subject: the cover's picture comes from the news the slides tell (COVER-PLAYBOOK §8, "the cover drives the story"), unless the note says "replicate".
- Type: unless the note asks otherwise, follow the house rules (CAROUSEL.md font rotation). If the note asks for the same font as the previous post, record it as `editorOverrides.sameFont` with the editor's words.

Pre- / post-market (kind `premarket` or `postmarket`, slug `<kind>-<YYYY-MM-DD>`, editor 2026-11-26: "choose from the bookmarked one and rendering can begin"): there is no news/inbox folder yet — first `python3 engine/schedule.py start <YYYY-MM-DD>-<kind>` (so the scheduled run that day skips), then follow `.claude/commands/<kind>.md` for that date end to end (it gathers the news and picks the stories); the editor's picked artwork is on the shelf with `slot: <kind>` and `art pick` finds it. End with `python3 engine/schedule.py finish <YYYY-MM-DD>-<kind>` (`--failed "why"` if it failed).

Deep dives (studio/schedule/DEEPDIVE.md — read it first; editor 2026-11-27: four posts a day with four different agendas):
- kind `menu`, slug `menu-<midday|evening>-<YYYY-MM-DD>`: follow `.claude/commands/deepdive-menu.md` with that edition and date (4–5 candidates → `news/deepdive/<date>/<edition>.json`; no carousel). A tap in the app (RM Inbox → "Suggest subjects", no item, editor 2026-11-28) is a **requested menu**: `decide_by: null` (nothing builds by itself — the editor taps Build this), it replaces that edition's menu file even if today's deep dive was built, and an "Editor's focus: …" note steers the search.
- kind `midday` or `evening`, slug `<edition>-<YYYY-MM-DD>` (or `…-2`, `…-3` for a second deep dive that day — use the request's slug as given, never overwrite the first): follow `.claude/commands/deepdive.md` with that edition and date (the editor's `chosen` candidate, else `top`; the note is the editor's brief). A tap in the app (no item) first runs `python3 engine/schedule.py start <YYYY-MM-DD>-<edition>` so the scheduled build that day skips.
- **An editor's link** (RM Inbox → Build now, editor 2026-11-27): the note starts "Editor's story link: <url>". For a deep dive that link IS the subject (read it with `engine/article.py`, a second source as always; the menu is ignored and the not-a-repeat rule bends to the editor's choice). For pre-/post-market it is a must-include story among the 4–5 picks. Cover art the editor chose for that run is in `art auto`'s `picks`.
Deep dives usually don't repeat the day's pre-/post-market stories (DEEPDIVE §3 — a strong default: the day's one big story may get both, rarely, explained far beyond the roundup slide, with the reason in `not_a_repeat`); no summary slide in any post.

Scheduled run (item "{{ITEM}}", empty for a tap in the app): the hourly scheduler already ran `python3 engine/schedule.py start {{ITEM}}`. For a one-off item, read `studio/schedule/items/{{ITEM}}.json`: each of its `links` → `python3 engine/article.py <url> --slug {{SLUG}} --kind {{KIND}}` (the first is the story, the rest are leads), its `brief` into `news/inbox/{{SLUG}}/meta.json` "notes", each `artwork` id → `python3 engine/schedule.py art use <id> {{SLUG}}`. At the end `python3 engine/schedule.py finish {{ITEM}}` (or `--failed "why"`).

Fix (kind `revise`, from RM Inbox → Studio → Fix): **{{SLUG}}** is an existing post — `studio/carousels/{{SLUG}}/carousel.json` (or `studio/posters/{{SLUG}}/` for a poster). The note is the editor's fix: apply exactly that (it outranks earlier choices, never the colour gate: a new colour goes to the colorist `approve`), touch nothing else, re-render with `python3 engine/carousel.py {{SLUG}}` (or `engine/poster.py render {{SLUG}}`; a cover fix re-renders the cover poster, then the carousel), and run the audit loop. Record the fix in the post's notes as an editor override.
  When the request file `studio/schedule/build/{{REQ}}.json` has **"edits"** (RM Inbox → Studio → Edit sheet), apply each slide's entries — and nothing else on that slide:
  - `text`: `{field, old, new}` — put the editor's words in verbatim (`field` names the carousel.json key, `copy[2]` = the third copy line). If the words are baked into a rendered picture (poster-artist still), re-render that still with the new words. A changed figure still needs its two sources: if it can't be verified, keep the old figure and `jobs.py block {{SLUG}} "<which figure, what the sources say>"` (the editor answers in the app).
  - `areas`: `{box: [x, y, w, h] as 0–1 of the slide, action: move|bigger|smaller|crop|remove|replace|fix, note}`; `marked` is a PNG of the slide with the boxes drawn and numbered — look at it. `replace` uses `picture` (an image the editor uploaded, next to the request): place it in that box, cropped to fit, in the slide's look.
  - `colour.moods` (Warmer, Darker, Different accent…): a brief for the **colorist** (`approve` on this post's color.json; the colorist picks the values). `colour.hex`: the editor's own colour — record it in color.json as an editor palette entry (`"chosen_by": "editor"`, `editor_palette` with the hex verbatim) and use it for what the note/areas point at (default: the slide's accent). `python3 engine/color_gate.py` must pass.
  - `note` (per slide) and `edits.note` (whole post): free-text changes, same rules.
  Re-render only what changed where the engine allows, then the carousel, then the audit loop.

Study (kind `study`, queued by the hourly scheduler when RM Inbox → Learning center sent something new): run `.claude/commands/study.md` end to end (studier + the routed learn agents + `engine/reference_audit.py`). The videos are already pulled from LFS by the workflow. Report with `jobs.py stage {{SLUG}} <stage> --agent studier|pacer|transitioner|colorist|storyteller`.

Rate (kind `rate`): run `.claude/commands/rate.md` for **{{SLUG}}** — the note starts with `published` or `not-published`, the rest is the editor's comment.

Answer (kind `resume`): job **{{SLUG}}** (`studio/jobs/{{SLUG}}.json`) stopped with a question for the editor (`blocked`). Their answer: "{{NOTE}}". `python3 engine/jobs.py unblock {{SLUG}}`, then continue its command from its stage with that answer (work only from what is on this checkout).

Live bar (RM Inbox shows who is working): at every stage run `python3 engine/jobs.py stage {{SLUG}} <stage> --agent <who is working now: storyteller, colorist, poster-artist, director, builder, critic, pacer, transitioner, or "engine"> --progress "<n/m when it applies, e.g. slide 3/7>" --next "<next step>"`; during a long step `python3 engine/jobs.py beat {{SLUG}} --agent <who> --progress "…"` every few minutes. Start the job first if it doesn't exist (`jobs.py start {{SLUG}} "<command>" --pipeline carousel`).

Rules for this unattended run:
- Never spend ElevenLabs or other paid media credits; a reel is built in visual mode only (no voice).
- Never name or show the news source on screen (T36). No buy/sell calls.
- Use `python3 engine/jobs.py start|stage|done {{SLUG}} …` as the command says; a push from here will fail (no git credentials) — that is expected: the workflow saves everything when you finish.
- Fix audit failures by the command's loop (at most 3), never by weakening a gate. If a gate still fails, finish anyway and say which.
- Do not post anywhere, do not open pull requests.

When done, print exactly one final line: `<slug> · <kind> · audit PASS|FAIL (<failed gates>) · <the cover line>`.
