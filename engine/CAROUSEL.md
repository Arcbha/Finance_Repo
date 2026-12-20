# Carousels — spec and copy rules

**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). References, rules and libraries point a direction to grow in, never a fence: learn the grammar, then make something the references never showed, in the right direction (the editor's taste, the story, the house rules). What to send the library: `studio/LIBRARY.md`.

**No sound in carousels** (editor 2026-11-29: "dont put sound in carousals we will do manually from insta"): never a `music` key, never a track or the source reel's sound; the editor adds music in Instagram. Video slides carry a SILENT audio track only (Instagram's share importer rejects soundless video). Gate "No sound".

`python3 engine/carousel.py <slug>` renders `studio/carousels/<slug>/carousel.json` into 4:5 slides (1080×1350):
`out/NN.png` (stills) and `out/NN.mp4` (video slides), `contact.jpg`, `audit.txt`, `caption.txt`, and the RM Inbox
preview (Studio tab → Carousels, with a Share / Save button for the full-size files). Exit 1 = an audit gate failed.

## carousel.json
```json
{
  "story": "<news/inbox slug — the source guard reads its meta.json>",
  "title": "<working title>",
  "_no_theme": "no `theme` from 2026-11-30 (editor: away from the noir/earthy tags) — the colorist's color.json tokens drive every engine-drawn part; gate \"Theme tag retired\"",
  "facts": "<where the two-source facts live, e.g. studio/reels/<slug>/notes.md>",
  "slides": [ … 3–10 slides … ],
  "caption": "<the Instagram post caption — see § Caption>"
}
```
Text fields take the script emphasis marks: `*accent*`, `*^gain*`, `*_loss*` (one per line).
Every slide also declares `"motif"`: the main SHAPE of its picture, one word from `engine/motif.py` MOTIFS (studio/VISUAL-MATRIX.md §3, editor 2026-11-30).

| type | fields | use |
|---|---|---|
| `cover` | `title` (≤ 9 words), `kicker`, `sub`, optional `figure` + `figureLabel` + `cite` | slide 1, always. The hook: stakes in the viewer's money. |
| `cover` + `clip` | as `cover`, plus `clip` {`src`, `frame`, `y`}: **a still of the companion reel's finished poster** (the default, E-041), or {`src`, `from`, `to`, `y`}: a video cover, allowed only when its FIRST frame is already the finished poster. Copy is burnt into the shot (the fields still feed the audit) | the slide 1 signature shot. Instagram's grid shows slide 1's first frame and can't be changed after posting (audit "Grid thumbnail"). Chrome is overlaid; `"swipe": false` when the shot carries its own action pill. |
| `cover` + `poster` | as `cover`, plus `poster`: a `studio/posters/<slug>` poster built by the **poster-artist** in carousel-cover mode (`engine/poster.py`, editor 2026-11-24). The poster carries its own `coverTest` (inherited) and passes its own audit (grid crop, chrome zones, cover budget); its photo credits stay in poster.json, never in the caption (editor 2026-12-13). Copy fields still feed the audit | slide 1 as poster art: the default cover when no companion reel frame is stronger. Gate "Poster cover". |
| `figure` | `value`, `label`, `note`, `kicker`, `tone` pos/neg, **`cite`** | one hero number and what it means |
| `chart` | `series` {`file`, `key`, `label`} (a prices.json) or {`points`, `label`}, `from`, `to`, `title`, `kicker` | the % is **computed** from the first and last point (never typed); tone follows the sign |
| `steps` | `title`, `items` [2–4 × {`text`, `value`, **`cite`** when `value` is a figure}] | a worked example, a process, a list |
| `compare` | `title`, `left` / `right` {`label`, `value`, `note`, `tone`, **`cite`**}, `vs` | before/after, A vs B |
| `statement` | `text`, `note`, `kicker` | one sentence that turns the story |
| `photo` | `image` (repo path, ≥ 1000 px short side), `title`, `note`, `kicker`, `credit` | a real asset, duotone with a scrim |
| `clip` | `src` (studio reel slug, repo .mp4, or a repo .png/.jpg still with `"frame": 0`), `from`, `to` (2–60 s), `y` (0 top … 1 bottom of a 9:16 source), `title`, optional `copy` [strings burnt into the shot, for the audit] | a video slide cut from a reel, cropped to 4:5, chrome burnt in |
| `end` | `line`, `cta`, **`follow`** (`"own"` from 2026-11-30: head + sub written from THIS story, `engine/follow.py check`; before: a studio/follow/lines.json id) | last slide, always: **the solo follow slide** (from 2026-11-27 also a follow call on slide 3, § Slide 3 below) (editor 2026-11-25, studio/follow/README.md: one reason to follow The Rupee Magazine, no figures; the receipt is the slide before it). Brand only, no third-party marks. Gate "Follow slide". |

Every slide gets the top bar with the wordmark only and the footer (Swipe → on the cover). **Editor overrides (2026-11-25):** a post may carry `"editorOverrides": {"noMeme": "<editor quote>", "ctaOnLast": "<editor quote>", "sameFont": "<editor quote>"}` when the editor decides against a house default for that post (APL Apollo: "Remove the meme", "Have the last slide as Follow Rupee mechanics…"). The audit then wants 0 memes / the `cta` on the last slide, for that post only; the quote is the record.

**No slide counter (n/N) and no progress line** (editor 2026-11-18); carousel.json `"chrome": {"count": true, "spine": true}` brings them back for a post that needs them.

**The visual matrix:** `studio/VISUAL-MATRIX.md` (golden): every slide is a slot (signature · wild · meme · data · explainer · proof · signature-return), counts per post and the mapping onto the script rulebook; audit "Slot mix". Slide type `meme` renders a format from `studio/memes/` (`format`, `captions`, `under`, `next`).

## Visual rotation inside a post (editor 2026-11-17, FIRM: audit "Look rotation" + "Wild slide")
- **Never copy-paste one visual style down the post.** Each slide declares a `look` in carousel.json (e.g. `3d-crystal-macro`,
  `syrup-chart-light`, `crt-phosphor`, `manual-isometric`, `meme`, `circuit-board`). **Neighbouring slides never share a look,
  nor the same visual asset as their main subject.** Swipe = pattern interruption: change at least two of ground (dark ↔ light),
  medium (3D / chart / print / screen / photo), and scale.
- **One WILD slide per post** (`"wild": true`): a crazy, never-seen visual style, a fusion inspired by the editor's style
  references (e.g. CRT dot-matrix × pink phosphor), never one reused. Its `look` is registered in
  `studio/carousels/wild-looks.json` on first render and **no other post may use it again**. Put it where attention dips (slide 3).
- **What stays constant is the type system and the one colour thread** (below). The visuals rotate; the voice and typography don't. A thread is a colour or an idea, never a repeated shape: the cover's sun/coin/disc is not every slide's ornament (editor 2026-11-30, VISUAL-MATRIX §3).
- **Memes are the editor's** (editor 2026-11-26: "remove the rule of meme, I will add those manually"): agents never add a meme slide. The `meme` slide type stays for the editor's own: in its
  native format and font, with the story's words; the meme's own format beats our type system on that slide only.

## Type system (house typography for carousels)
| Role | Face | Size (1080 × 1350) | Line height · tracking | Use |
|---|---|---|---|---|
| Hero | the post's headline face (one per post from studio/type/roster.json; e.g. Clash Display 600), figures included when it has ₹ | 132–300 px | 1.0 · 0 | the ONE figure or stake of the slide; lands whole, never counts |
| Heading | the post's headline face | 88 px (76–96) | 1.0 (lines step ≈ 102–106 px) · 0 | the slide's sentence, ≤ 3 words a line, broken on meaning (subject \| verb \| figure \| stake) |
| Subtitle / body | **Satoshi** 600–800 (fixed, editor 2026-11-17) | 44–48 px | 1.15 · 0 | the explaining sentence, word by word on video slides |
| Tag / kicker / chip | Satoshi 600–700, sentence case (a tag with ₹ uses the headline face) | 24–28 px | 1.2 · 0 | section label, dates, sources of the eye (₹ closes), chips |
| Style face (wild slide only) | e.g. JetBrains Mono 500 | tag size | — | HUD / screen labels inside the wild look, never a sentence |
- **The font library** (editor 2026-11-17): 33 faces in `studio/type/roster.json` (roles: headline = the rotating art face, body, data, style, devanagari; feel/fit tags; `rupee` = has ₹), files in `engine/runtime/fonts/lib/` via `python3 engine/fonts.py fetch`, loaded by the engine page and carousel.py through `engine/runtime/fonts/library.css`. One-sheet specimen: `studio/type/specimen.jpg`. **A face without ₹ never sets a figure** (Inter, Satoshi, Switzer and others lack it): figures use the data face (Archivo has ₹).
- **Pairing logic:** ONE fixed body voice (Satoshi: geometric-humanist, warm, legible small) so every post sounds like us, plus ONE
  rotating headline face chosen for the story's mood (the art). The headline face sets the numbers when it has ₹; Satoshi never sets
  a figure. carousel.json `fonts` {head, body} applies the pair to the chrome and still slides too. Two families, four sizes (T29 type ladder, ratio ≈ 5.5 : 2.2 : 1). Never a third family
  except the wild slide's style face, and never mono for a sentence.
- **Margins:** 72 px left/right (Instagram's 3:4 grid crop takes 34 px a side, plus breathing room). Top chrome bar at y 58;
  content box y 150–1180; spine y 1218; footer y 1256–1296. No text below 1180 or above 150 except the chrome.
- **Alignment:** set by the slide's `layout` (below): one alignment axis per slide (flush-left, flush-right or centred — centred only for `centered-poster` / `statement`), every text block snapping to it. *(Until 2026-11-30 every slide was one flush-left column: the editor rotated the layout — "Rotate the layout too, keep only the type fixed".)*
- **Colour of type:** cream on dark grounds / molasses ink on light; ONE accent word per slide in the thread colour (amber = sugar);
  a second accent only where the story gives it a meaning (pink = lactic acid on the CRT slide).
- **Layout grid (editor 2026-11-17: "placing, alignment, spacing very nooby" — FIRM):**
  - ONE edge per slide: every line's *ink* starts on the slide's alignment axis — x 72 for flush-left layouts — (big numerals are optically aligned: measure the glyph's left bearing and
    shift, never eyeball a different `left`). The right edge is x 1008; nothing (icons, end-point markers) pokes past it.
  - Vertical rhythm on an 8 px scale (positions shown for `stack-top-left`; other layouts start their block where the layout puts it): kicker top 150 · heading top 214 · heading lines step 102 · a hero sits tight under its
    heading (hero line-height .82–.9, gap 8–16 px) · related items 12–24 px apart · groups 40–64 px apart · nothing below 1180.
  - Labels attach to what they label: dates and closes sit on the chart's axis row under its two ends; a legend row above the chart
    replaces floating chips; a tag never floats in empty space.
  - Multi-line sentences use balanced breaks (`text-wrap: balance`, a narrower box ≤ 820 px): no orphan word on the last line.
  - The same element sits in the same place on every slide (kicker, heading, subtitle line), so a swipe never jumps.
- **No letter-spacing, no ALL CAPS (editor 2026-11-18: "it's AI slop looking" — FIRM, audit "Type case"):** every piece of
  type keeps its face's own spacing (`letter-spacing` 0 / normal: no tracked-out kickers, no tightened headlines) and is set in
  sentence case ("How sugar becomes plastic", "Not allowed", "₹6,300 Cr"). Never `text-transform: uppercase`, never a
  `toUpperCase()`, never a caps word typed into copy. Allowed in capitals: real acronyms and tickers as they are written
  (NSE, BALRAMCHIN, PLA, FY26), and the meme's lettering, which is always capitals (editor 2026-11-18). Emphasis comes from weight, size and
  colour, never from caps or spacing.
- **Text gradients: at least 4 colour stops** (5 is better) so the ramp is smooth; never a 2–3 stop gradient on type. Keep ≥ 3:1
  contrast at the lightest stop.
- **Pacing (video slides, 4.5–6 s):** kicker at 0–0.35 s · heading lines staggered 0.4–0.8 s · the hero lands whole on its beat
  with a 0.3 s blur-to-sharp · one impact per slide · subtitles word by word (≈ 0.085 s/word) · end on a ≥ 1.0–1.5 s still read.
  Text enters from the left (−40 px → 0), never travels upward into place, never exits mid-slide. Stills: 3–4.5 s of reading.

**End hold (editor 2026-11-18, audit "End hold"):** Instagram loops every video slide and the most information arrives at the end, so each
video slide ends on its finished last frame held still (`hold`, default 3 s; the end card 4 s; ≥ 2.5 s) before the loop restarts. Build the
shot so the last frame is the complete picture (every label, figure and line on screen), and so it reads alone.

## Layout rotates, type stays (editor 2026-11-30: "Rotate the layout too, keep only the type fixed", E-078)
- **Fixed:** the type system — faces (headline face rotation, Satoshi body), the type ladder, weights, tracking, colour tiers, the 8 px
  rhythm, margins ≥ 72, labels attached to what they label, balanced breaks, the chrome (wordmark, footer, follow format).
- **Rotates:** the composition. Every slide declares `"layout"` from `engine/carousel.py` LAYOUTS: stack-top-left · stack-bottom ·
  centered-poster · statement · split-vertical · split-horizontal · numeral-bleed · full-bleed-caption · magazine-columns ·
  cards-grid · frame-in-frame · diagonal · timeline-rail · quote-portrait · annotated-object · inset-zoom · corner-stack · map-callouts.
- Gate **"Layout rotation"**: ≤ 2 slides per layout, neighbours never share one, the cover's layout ≠ the last post's cover layout.
- **The engine fills the builder fields** (GPT plan P1, 2026-12-20): `python3 engine/slide_fields.py <slug>` sets every EMPTY `layout`, `medium`, `palette` (the colorist's per-slide plan) and `chromeColors` (only approved hexes) so both gates pass; the coordinator merge and the creative director run it themselves. No model stage plans these fields; set one by hand only to override.
  Gap consistency (gate "Spacing") is now kept within each layout, not across different layouts. Gate "Composition echo"
  (engine/sameness.py) measures whether the slides still look like a recent post's, with no words involved.

## Away from noir/earth, no repeated round design (editor 2026-11-30, FIRM, E-076)
"we decided to get away with this noir earthy tags … also that round round design coming in slides we keep repeating, how do we stop it and bring fresh angles". Gates (posts from 2026-11-30; `GRANDFATHERED_1130` in engine/carousel.py):
- **"Theme tag retired"** — no `theme` in carousel.json; engine-drawn parts take color.json's tokens (`post_theme`).
- **"No earth / noir"** (floor, editor 2026-12-01: "remove Earthy Noir bullshit from everywhere"): no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black, graphite, charcoal) on any slide. Posts before 2026-12-01 keep the old budget.
- **"Colour plan followed"** — every slide's `palette` = the colorist's color.json `slides` plan (ΔE ≤ 10); a change goes back to the colorist.
- **"Motif declared" · "Motif repeat" · "Round shapes"** — engine/motif.py: every slide's `motif`; no motif on > 2 slides; the cover's motif not one of the last 2 covers'; ≤ 1 round slide (sun/coin/ring/dial/disc/arc — declared, or measured in the slide's page), 0 when each of the last 2 posts had one. Ledger `studio/carousels/motifs.json`. Fresh angles: studio/VISUAL-MATRIX.md §4b.
- **"Artwork 60/40"** — every post records `coverTest.artwork {offered, chose, why, taste}`; ≥ 60 % of the last 10 posts take an editor picture, the rest name the taste they drew on (COVER-PLAYBOOK §7e, editor 2026-11-30).
- **"No SVG illustration"** (floor, editor 2026-12-01, E-086) — posts made from 2026-12-01: no `code-illustration`/`isometric` slide, and the code behind each non-chart slide draws ≤ 24 SVG shapes and ≤ 40 2D-canvas calls (3D/shader canvases excepted); pictures are pixels.
- **"Medium mix"** — every slide's `medium`; ≥ 3 media per post, none on > 4 slides (one medium — all hand-drawn SVG — was a root cause of repetition, E-077).
- **"Fresh build"** — this post's slide pages overlap no recent post's by > 0.40 in structure (engine/sameness.py): build from scratch.
- **"Sameness review"** — the freshness agent's PASS: no visual element seen in ≥ 2 of the last 5 posts (open vocabulary, `studio/carousels/sameness.json`). The round-shape gate stays as one measured backstop; new repeats are learned by the agent, not by new detectors.

## Rotation memory: palettes + fonts (editor 2026-11-18, FIRM: audit "Palette rotation" + "Font rotation", E-037)
- Every slide declares `"palette": {"ground": "#hex", "accent": "#hex"}`. No slide repeats a ground (ΔE < 25) + accent (ΔE < 20) pair from the last 5 posts
  (`studio/carousels/palettes.json`, written when a post passes) or the last 5 reels (`color.json`); neighbours' grounds differ. An editor palette reference wins.
- `fonts.head` rests 6 posts (`studio/type/used.json`), is not in the last 5 reels' shots, and changes family (serif / sans / condensed) from the last post:
  two heavy grotesques in a row read as "the same font". The body (Satoshi) is the editor's fixed voice (roster `fixed.body`) until the editor says otherwise.
- `"supersample": 2` in carousel.json: overlays and the companion reel (`shotlist.json "scale": 2`) are drawn at 2× and scaled down with Lanczos to 1080×1350:
  same Instagram size, ultra-detailed edges, type and texture (editor 2026-11-18: "same resolution, ultra HD detailed quality").
- A `clip` with `"frame": t` is a designed still (the companion reel's lossless still at t, chrome laid over).

## Type ladder + depth (editor 2026-11-18, FIRM: audit "Type ladder", "Depth (not flat)", E-039)
- **Four sizes, everywhere, measured inside the video slides too:** tag 28 (wordmark, kickers, labels, UI text) · body 44 (every
  sentence, table cells, values under a chart) · heading 96 · ONE hero size ≥ 118 per slide (the art). Nothing else. The same element
  sits at the same size on every slide ("The Rupee Magazine", the kicker, the heading, the content), so the post reads as one system.
- **Depth:** every slide is a lit world, not a flat canvas with cards: ≤ 55 % of the frame one flat colour and cinema ≥ 1.6 (the reels'
  measure, studio/NETFLIX.md). Real light (3D, photo, a lit set), a gradient or a bokeh field behind, shadows, depth of field.
- Burnt-in copy counts toward words per slide (≤ 38; ≤ 50 on explainer, data, proof, signature-follow (slide 3), signature-return and BODY slides, where full sentences need room — editor 2026-11-28: "too much text"; bespoke stills are counted from copy[]). Whitespace is part of the design: aim well under the cap.

## Copy rules (the reel rules, adapted for reading)
- **Golden rulebook first** (`studio/SCRIPT-RULEBOOK.md` §8): one component per slide (cover = hook, slide 2 = lock-in, body 1, rehook as the last line of the slide before body 2, body 2, closing (no CTA line on the second-last slide since 2026-12-01; the solo follow slide is the ask) — no summary slide, editor 2026-11-27: "what we are doing of putting one slide of summary towards end is not required"). carousel.json carries a `structure` map {component: slide number(s)}, and the carousel's notes.md carries the `## Structure` map (§9).
- **Slide 1 stops the thumb**: the viewer's money in ≤ 9 words (T15 stakes-first, T26 arresting frame). Never a topic label.
- **One idea per slide**, ≤ 38 words a slide, headings ≤ 12 words. Each slide ends on a reason to swipe: the next slide answers it (BUT / THEREFORE between slides, never "and then").
- **Plain Indian English** (T31): clauses ≤ 10 words, no slop list (engine/script_check.py), numbers over adjectives, talk to "you".
- **One hero figure per slide, and a figure lives in one place** (V10). Every figure carries `cite` → a notes.md row with two sources; hypotheticals are framed as an example.
- **The last line loops to the cover** (V11) and the CTA grows from it (save / send to a friend). No buy/sell call.
- **Say what happened, never what didn't** (editor 2026-11-25, T59, E-048): every heading, sub-heading, rehook and closer is an active, specific, creative statement of what DID happen ("The AI scare paid India." not "India didn't change today."). Audit "Say what happened".
- **Never name or show the news source** (T36) — not on a slide, not in the caption.
- Mix: 6–8 slides is the sweet spot. Use a `clip` when a reel already shows the moment moving (the round trip, a chart drawing); put it mid-carousel, never as slide 1.

## Format learned from references
From `ig-DfWHoQrDbSZ` (8 slides, 4:5: 6 video slides + 2 stills, "how to remove the AI-ness from motion graphics"; card `references/cards/ig-DfWHoQrDbSZ`):
- **One headline, then one proof panel, on every slide.** The headline sits top-left in 2–3 heavy lines; exactly one word is the accent colour (the turn: *replace*, *mine*, *after effects*). Below it, a single proof — a chart, a code diff, a terminal, a side-by-side. Our `figure` / `chart` / `compare` / `steps` follow this; never two proofs on one slide.
- **Before vs after is the spine.** Slide 1 shows both sides at once (theirs vs ours); later slides isolate each side, then show the change that makes the difference, then the after again. For a money story: the naive read vs the real number (dollar gain vs rupee gain).
- **Video slides carry the proof, stills carry the explanation.** The moving slides show the thing working (a chart building, a counter, a result landing); the stills hold the rule the viewer should save (the diff, the list). Mix ≈ 3:1 video:still when a reel already exists to cut from (`clip` slides), and put the "rules" slide as a still so it can be read and screenshotted.
- **The rules slide is a list a viewer can copy** — short imperative lines (≤ 7 words each), 4–6 of them. This is the save-worthy slide; put it two-thirds of the way through.
- **The last slide is the ask in one line** (accent word on the action) over the finished result, not a logo wall. Ours: the end card's `line` + `cta`, with the payoff still visible.

From `ig-DfKaOBqjUr4` (14 slides, 4:5, "Selected design skills, Part 2"; card `references/cards/ig-DfKaOBqjUr4`; learn_for auto, tags: carousel, hook):
- **A catalogue uses one frozen template**: title 56 px + grey subline top-centre, one framed proof mid, one link/source pill bottom-left, "swipe" bottom-right. Only the proof and title change, so the swipe reads as a flip-book; the cover is the only slide that breaks the grid.
- **Cover = giant 3-line heavy sans centred over a graded photo**, small script kicker above and "Part 2" below, micro-labels in the corners.
- **One colour spike inside a dark run** (slide 12 saturated orange among near-black slides), then a quiet 90%-empty close: ask in one line, then a quote slide. Use the spike for the offer/turn, once.

From `ig-DfTr86vkwrr` (8 slides, 1:1, lesson carousel; card `references/cards/ig-DfTr86vkwrr`; learn_for auto):
- **Fixed three-part grid**: title / two-line lesson / before-after pair, repeated on slides 2-7; the cover is a cutout on white with one coloured block as focal point.
- **Grey-to-black weight step in the title** (line 1 dark, line 2 mid-grey, same size) and a closing recap row with one CTA pill.

## Slide 3 nudge + date label (editor 2026-11-27)

Editor 2026-11-27: "always mention the date (28 November) · Open / Close … in 3rd slide, follow us here placement — audit that in Instagram unfollowed pages will have a follow button there … don't show such a bold highlight again, Follow Rupee Mechanics for … maybe just a nice subtle footer; as it's the 3rd slide we don't want too much CTA, just nudge once."
- **Slide 3 is a nudge, not a CTA:** "Follow The Rupee Magazine …" is a **subtle footer** — tag size (≤ 48 px), the bottom quarter, the colorist's contrasting footer accent (`slides.3.follow`), no box, no pill, no bold block.
- **No arrow on slide 3 (editor 2026-11-28, on evening-2026-11-28: "stop showing arrow in 3rd slide now onwards, esp this long"):** no drawn arrow, pointer, ruler or line toward Instagram's Follow button — the accent follow line alone. Gate "No follow arrow" (`followArrow`, `followArrowTip`, `followPointer` must be absent); posts made before keep theirs (`ARROW_ERA`).
- **Slide 3's art brings back the cover's character (editor 2026-11-28, COVER-PLAYBOOK §9):** the cover's character or signature object returns on slide 3 in a different pose, angle or action that acts out this slide's point — never a generic texture. `coverEcho {element, cover, s3, context}`; gate "Follow on slide 3".
- **Arrow placement (retired 2026-11-28; posts in `ARROW_ERA` only):** Instagram shows **Follow** beside the page name in the header right above the post, for viewers who don't follow us. Slide 3 declares `followArrowTip: [x, y]` (0–1 of the slide) and the arrow ends at the top edge (y ≤ 0.10), x 0.25–0.60. Gate "Follow arrow placement".
- **Date label (pre/post-market):** the cover shows `<D Month> · Open` (pre-market) or `<D Month> · Close` (post-market), e.g. "28 November · Open". Gate "Date label" reads the cover render (OCR). Its place is fixed (editor 2026-12-14): the first line of the text column at 136 px, never in the 0–124 px header band (gate "Header band", studio/SLIDE-GRAMMAR.md §1).
- Gates: "Follow accent" now also wants the footer size and place.
- **Never the same follow form twice in a row (editor 2026-11-27: "this dotted star going upwards was also repeated design from previous post"):**
  slide 3 declares `followPointer` (what in this post's world points to Instagram's Follow, and how) and `followCarrier` (the object the
  "Follow The Rupee Magazine" line sits on or in — a tag, a stamp, a ticket stub; never a plain sentence footer, V-01). Neither they nor
  `followStyle` may echo the last 8 posts (`studio/follow/pointers.json`, gate "Follow on slide 3"). The four-point star + dotted trail
  (27 Nov post-market and evening) is now spent.
- **Header contrast on pixels:** gate "Header contrast (pixels)" measures the wordmark, count and footer against the rendered pixels
  around them (10th percentile ≥ 3:1). Over a picture, set the slide's `chromeColors` (colorist-approved) so the wordmark reads.

## Slide grammar (editor 2026-12-14, FIRM, E-101) — `studio/SLIDE-GRAMMAR.md`
One structure, decided once by the planner, filled by the builders. Per slide in carousel.json: `heading`, `dek` (1–2 sentences a child could repeat, ≤ 26 words), `block` ∈ rows · numbered · bullets · para with its items (`rows` [{name, value, change}], `items` [{value, text}], `bullets` ["**lead** clause"], `copy` ≤ 2 sentences), `picture` {subject, kind, why}, optional `kicker` and `foot`. Bespoke pages link `engine/runtime/grammar.css` (header band 0–124 px for the wordmark alone, text zone from 136 px, fixed gaps, separate text and picture zones; colours only as `--g-*` from color.json). Post-market slide 6 = numbered, slide 7 = bullets (permanent). The end card draws the editor's logo. Gates (posts from 2026-12-15): Header band · Headline + dek · Paragraphs · Body block · Text on clear ground · Picture sandwich · Script words only · One picture, one slide · Picture plan · Close format · Brand logo — `python3 engine/grammar.py <slug>`.

## Spacing (editor 2026-11-27) — the spacer agent
Every slide's text blocks keep the house spacing scale (`.claude/agents/spacer.md`, measured by `engine/spacing.py` in each slide's own page): no overlaps; kicker/date → heading 28 px, heading → figure 32, figure → caption 12, caption → body 24, heading → body 32, body → section label 32, list items 16; the same pair keeps the same gap on every slide of the same layout (±16 px; layouts rotate — editor 2026-11-30). Gate "Spacing". **Sharing:** RM Inbox sends every still to Instagram as an exact 1080×1350 JPEG.

## One size: 1080×1350, portrait 4:5 (editor 2026-11-27)

Editor 2026-11-27: "all the images will be of same size portrait wise, which is the cover art one, 4:5, the longer portrait one, so that it remains consistent."
Every slide — cover, stills, video slides, poster-artist stills, editor art, photos — is exactly **1080×1350** (4:5), the cover's size. Make art at 4:5 from the start (posters `size: [1080, 1350]`); a 4:5 render at another pixel size (2× supersample) is scaled down by `size_fix` after rendering; anything not 4:5 fails gate **"Slide size"** and is remade at 4:5, never cropped blind. Posters: gate "Size 4:5".

## The 2026-11-29 gates (editor's review of evening-2026-11-29, E-066) — new posts from postDate 2026-11-29
- **Full company names** — every company by its full listed name on every slide, the cover and the caption ("Kalyan Jewellers",
  never "Kalyan"); list them in `practical.companies` (a stock post must).
- **Cover ticker** — a `lens: "stock"` cover shows `NSE: <SYMBOL>` small and quiet (≤ 44 px, `data-t="kicker"` on a poster cover).
- **Two real sources** — every notes.md `F` row a slide cites has two named sources (outlet / URL) in its two source columns;
  "via search", "consistent with", "logic of", "same family", "inferred" are not sources. A one-time item names WHAT it was.
- **Jargon explained** — a trade word from `studio/glossary.json` is explained in the sentence that first uses it (`:`, is, means,
  so, a bracket), or phrased plainly ("loans are in gold"). Add new words to the glossary the first time a reader could stumble.
- **Art on every slide** — every slide after the cover declares `art` (the drawn world behind the copy) and shows it; a
  plain-colour ground with text and bars only is out ("too boring", "plain colour").
- **Done means done** — `jobs.py done <slug>` refuses a carousel until audit.txt is PASS and desk.md's last `## Final` verdict is
  PASS (`--force --note "why"` only when the loop limits are spent).

## Story shapes — deep dives (editor 2026-11-29, studio/SHAPES.md) — posts dated from 2026-11-30
carousel.json adds: `shape`, `shapeWhy`, `insight` {line, slide ≤ 3}, `dinnerNumber` {text, slide, cite}, `rupeeMaths` {text, slide},
`screenshot` {slide, why}, `ctaKind`; every slide after the cover `artFact`; body slides `kind`, `heading`, `openLine` (the next slide
`pays`), data slides `chartArea`; one slide `photo`. Slide 1 loops (`engine/poster.py loop`, SHAPES §5). Gates: Shape · Slide kinds ·
No scaffold labels · Open lines · Insight + money · Art carries facts · Body ≤ 25 words · Headline + CTA rest · Screenshot + loop.

## Audit (audit.txt)
Slide count 3–10 (≥ 5 from 2026-11-27) · slide size 1080×1350 (4:5) · opens on a cover · closes on the solo follow slide · follow on slide 3 · follow visible (OCR) · palette rotation · font rotation · cover test (studio/COVER-PLAYBOOK.md) · cover drives the story (§8: news · shows · literal/metaphor/mix · why; inspiration logged) · carousel framework (receipt second-last, solo follow last) · cover headline ≤ 9 words · words per slide (bespoke stills counted from copy[]) · whitespace (≤ 10 body lines, ≤ 60 % of the height text) · audit read every slide · claims as sourced (no unsourced cause on a price move, forecasts attributed) · practical (macro → named companies) · one hero
per slide · text fits its box · safe area (72 px sides) · text contrast (WCAG AA, large ≥ 3:1) · every figure cited ·
one number, one place · source never shown · end card clean · photo resolution.

## Slide 3: the second signature + the follow call (editor 2026-11-26 / 27)

Editor 2026-11-27: "now onwards will have 2 signature art: one on the cover, and the next one the 3rd slide with follow us coming there as well, with an arrow towards where the follow button is when the page is unfollowed; the 3rd slide art comes in the background in a way the regular text is visible and it complements it".

Every new carousel has **two signature artworks**: the cover (slide 1, `signature`) and **slide 3 (`signature-follow`)** — an original artwork made for this post by the poster-artist that complements the cover and sits **behind** the slide's own story text (slide 3 still carries its BODY/rehook copy). Give the text open space, a scrim or a plate (`textOn`) so it reads at full contrast (audit "Text contrast"); the art supports the words, never fights them. On the same slide, **inside the slide's own text, in the post's contrasting accent** (Editor 2026-11-27: "Follow Rupee Mechanics should come on 3rd as part of other text in a contrasting accent, then an individual slide should also be coming at the end. That's the rules." — the accent token from the colorist's color.json, never the body colour): **"Follow The Rupee Magazine"** with the post's own follow line (from 2026-11-30 written from this story, never an echo of the last 15 posts or of studio/follow/lines.json, which is inspiration only — `engine/follow.py check`) and an **arrow pointing up toward the top-left**, where Instagram shows *Follow* next to the page name for people who don't follow us yet (`followArrow`: `up-left`, or `up` / `up-right` if the layout needs it). The arrow is part of the art (drawn, not an emoji), in the post's palette (colorist). **The post still ends on the solo follow slide** (Editor 2026-11-27, on trump-tariff-exporters: "the last slide is not of follow rupee mechanics one, why that. Make one rule around it so it doesn't get missed."): closing second-last (no CTA line, editor 2026-12-01) (no summary/receipt slide from 2026-11-27), solo `end` + `follow` last — the follow call appears twice, on slide 3 and last (two different lines of the post's own; the gate fails them if they repeat each other).

```json
{"type": "clip", "slot": "signature-follow", "component": "BODY 1", "src": "studio/posters/<slug>-s3/poster.png",
 "art": "the bull's shadow stretched across the trading floor, behind the text", "textOn": "scrim",
 "follow": "own",
 "copy": ["<the slide's story lines>", "Follow The Rupee Magazine for the next round of these talks."]}
```
**Dynamic follow lines (editor 2026-11-30: "Follow XX for such foresights in advance. This is being repeated, we need to change it to more dynamic"):** `python3 engine/follow.py suggest <slug>` (library as inspiration + the recent lines to avoid) → write slide 3's line and the last slide's head + sub from this story → `python3 engine/follow.py check <slug>` → after the post `follow.py record <slug>`. Brand from 2026-11-30: The Rupee Magazine (`engine/brand.json`; earlier posts keep Rupee Mechanics, never re-rendered).
Gates: "Follow on slide 3" (engine/carousel.py `follow3_problems`: slot, the post's own follow line (no echo), "Follow The Rupee Magazine", no arrow from 2026-11-28, `textOn`, `art`, not the receipt/meme/wild, ≥ 5 slides) · "Follow slide" (the solo last slide, closing second-last (no CTA line, editor 2026-12-01)) · **"Follow accent"** — the follow words on slide 3, read off the render, must be clearly a different ink from the body text and ≥ 3:1 on their ground · **"Follow Visible"** — OCR (tesseract) reads "Follow The Rupee Magazine" off the rendered slide 3 and last slide; carousel.json saying so is not enough. No OCR installed → the gate fails (`apt-get install -y tesseract-ocr && pip install pytesseract`). Posts made before 2026-11-27 are exempt (`FOLLOW3_GRANDFATHERED`).

## Daily News

RM Inbox → Add → News → Make a → Daily News carousel writes an ordered `newsSlides` array to the story's
`news/inbox/<slug>/meta.json`. Submit one to seven stories. Each story has `headline`, `content` and `visual`
(`infographic` or `background`). The article URL and screenshots can provide source material. Keep headline and body
short enough for the house word limits. Check sourced claims as usual.

Slide 1 uses the cover options workflow. The Opus call produces slide 1, the shared palette and a reusable art direction
(`studio/carousels/<slug>/cover-strategy.md`). Sol owns the selected cover finish and all slides after it, including artwork and
revisions. After the pick use its medium, palette and visual treatment to create one new visual per story. For an infographic,
render the information as artwork tied to the story's sourced facts. For a background, create a new subject or composition in
the cover's visual language. Save each raster visual under `studio/carousels/<slug>/assets/`, at least 1,000 px on its short side.

In `carousel.json`, follow slide 1 with exactly one `{"type":"news","image":"studio/carousels/<slug>/assets/02.png","visual":"background"}`
per entry, in order. Include the usual slide metadata (`art`, `source`, `medium`, `layout`, `look`, `motif`, `palette`, and
citations for claims). The engine takes headline and body from the submitted entries. Its review checks the post's palette,
visual freshness, type, sourcing and readability. The Daily News story format replaces the standard slot mix, slide 3 footer,
and final follow card. The last slide carries the last news story.

## Caption (editor 2026-12-13: "remove the source context images etc. Just good nice caption first sentence intriguing the viewer")
- **First sentence = the hook**, ≤ 125 characters (what shows before Instagram's "more"): the tension or the number, talking to you,
  never a label ("SAIL offer for sale: …") or a summary of the slides. Then the story in 2–4 plain short paragraphs, the save/share
  nudge, and the one-line disclaimer ("For education, not advice.").
- **Never in the caption:** news sources, image/artwork/photo credits, licence notes, file paths, links, production notes. Credits stay
  in poster.json / notes.md. `engine/caption.py` strips such lines when caption.txt is written; gate "Caption" (posts from 2026-12-13)
  fails a weak hook. `python3 engine/caption.py check studio/carousels/<slug>/carousel.json`.
