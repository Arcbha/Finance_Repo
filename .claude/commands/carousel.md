---
description: Studio carousel — a 4:5 Instagram carousel (still slides + optional video slides cut from a reel) from news/inbox/<slug> or an existing studio reel's facts. Renders, audits, previews in RM Inbox.
argument-hint: <slug> [notes]
---
**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.

Carousel **$1**. Spec and copy rules: `engine/CAROUSEL.md` (read it once). Folder: `studio/carousels/$1/`. Never spends credits.

0. **Colour — iron gate (AGENTS.md):** run the **colorist** ("choose studio/carousels/$1") before writing carousel.json. Every slide colour comes from its `color.json`. `engine/carousel.py` refuses to render without it (E-043).
1. **Facts — reuse before research.**
   - `studio/reels/$1/notes.md` has a "Facts used" table → use it (and `studio/reels/$1/prices.json` for charts, `studio/reels/$1/assets/` for photos and logos). No new research.
   - Otherwise `news/inbox/$1/` must exist (else say so in one line and stop). Run the **storyteller** agent with this brief: "Carousel facts for $1 — no script. Write `studio/carousels/$1/notes.md`: the facts table (two sources each, as in Phase A), `prices.json` for any chart (NSE + Yahoo checks), the lens, the stake in one line and the last line. Fetch photos/logos with `engine/assets.py $1` if the story needs them." Then use that notes.md.
2. **Slot plan (studio/VISUAL-MATRIX.md §4):** write the slot table (slide · component · slot · look · source · idea) into the storyboard: `python3 engine/film_style.py suggest $1 --carousel` (explainers), `python3 engine/meme.py suggest $1` (one meme, every post), the wild from `studio/editor-assets/$1/` (else propose two fusions from the reference library), three signature concepts. Every slide in carousel.json carries `slot`, `component`, `look`, `source`.
3. **Cover = the poster-artist's slide (editor 2026-11-24).** Run the **poster-artist** agent: "cover $1" with the carousel's
   facts (notes.md), the claim and the slot plan. It builds `studio/posters/$1-cover/` in carousel-cover mode (COVER-PLAYBOOK, chrome zones,
   grid crop, cover budget, its own coverTest) until `python3 engine/poster.py render $1-cover` passes. Slide 1 in carousel.json is then
   `{"type": "cover", "poster": "$1-cover", "title": "<the claim>", "slot": "signature", "look": "<its lead recipe>", …}`: the carousel
   inherits the poster's coverTest and adds its photo credit to the caption (gate "Poster cover"). A clip-frame cover from a companion
   reel (below) stays available when the reel's poster frame is the stronger cover.
   **Cover test (studio/COVER-PLAYBOOK.md, editor 2026-11-18):** before building, the storyboard carries a `## Cover test` block: the claim (≤ 10 words, a tension word), one focal point, claim type size (≥ 120 px), contrast (≥ 7), the gap it leaves, the poster style it learns from (the 50-styles reference), and the 3-second test scored 5/5. Mirror it in carousel.json `coverTest`. Framework: slide 2 is the densest payoff, the second-last slide carries `cta`, the last slide is the receipt (`receipt: true`). The render audit re-checks all of it ("Cover test", "Carousel framework"). A cover that fails one rule is fixed before slide 2 is touched. Slide 1 is a **still** of the finished poster (`clip.frame`, COVER-PLAYBOOK §7): the grid thumbnail is slide 1's first frame and can't be changed once posted; cover text ≥ 72 px from the left/right edges (the 3:4 grid crop takes 34 px a side; under 54 px fails).
4. **Structure:** the `## Structure` map from `studio/SCRIPT-RULEBOOK.md` (§8 carousel mapping, §9 map) in `studio/carousels/$1/notes.md`. Then **write `studio/carousels/$1/carousel.json` yourself** (cheap — no director): 6–8 slides by the copy rules, `story` = the news slug, every figure with `cite`, the chart % left to the engine. If `$2` gives notes, follow them. A `clip` slide only when `studio/reels/$1` has a render or preview that shows the moment moving.
5. **Render + audit:** `python3 engine/carousel.py $1`. Look at `studio/carousels/$1/contact.jpg`, then at full size any slide that looks crowded.
   - ✗ gates or something you can see is off (crowding, an orphan word, a weak cover) → fix the JSON, re-run. At most 3 loops; if a gate still fails, report it — never weaken a gate.
   - `python3 engine/script_check.py` rules apply to the copy by eye: no slop list, clauses ≤ 10 words.
6. **Report** (phone-readable, nothing else): the cover line, the slide list (one line each: type · the words), the audit verdict, and "RM Inbox → Studio → Carousels → Share / Save". Then `npm run save -- "carousel: $1"`, PR from the working branch and merge it into `main` yourself (standing instruction) so the Studio tab shows it.
