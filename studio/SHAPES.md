# Story shapes: one notch above (editor, 2026-11-29)

Editor 2026-11-29: "Ideate how we can up our game in carousels now. We have achieved already a lot but we need to take it one
notch above … pattern, content, format, content quality, visuals … make one level more interesting and engrossing." Then: "Rest we
can start" (performance-data loop parked until the account is bigger).

**Why:** review of the last six posts (Kalyan, CPI, banks' cash, 27 Nov post-market, tariffs, gold). Every post had the same
skeleton (cover → six slides of kicker · heading · number · two lines · corner prop → save-this → follow). Each slide was
polished; the post read as a deck. The best two (tariff puppet strings, flood-to-drought banks) were the ones whose art
carried the story across slides. The ceiling is the template, not the craft.

**The library expands the horizon; it never limits creativity.** A shape is a spine, not a layout: two posts in the same shape
must still look nothing alike.

**In the app:** RM Inbox → More → Carousels shows this page, each shape's status (ready / resting / later) from `studio/shapes.json` + `studio/ledger/shapes.json` (written by engine/carousel.py on every PASS render of a post with a `shape`), and the always-on checks.

## How the layers mix
1. **Always on** (§1, §2, §4, §6): every deep dive, no choosing.
2. **The shape** (§3): ONE per post, picked from the story, rests 3 deep dives.
3. **Slide kinds** (§3): inside the shape, every body slide is a different kind from its neighbours.
Story → shape → kinds → the always-on gates check the result. The visual matrix (signature · signature-follow · wild · data ·
explainer · proof), the cover playbook, slide-3 follow and the solo follow slide all stay as they are.

Scope now: **deep dives** (midday/evening), from posts dated 2026-11-30 (`studio/shapes.json` `from`). Roundups (pre/post-market)
keep their 8-slide format; their shapes (scoreboard, map, day-panorama, bulls-bears) switch on after the deep-dive pilots.

## 1. Swipe tension (pattern)
- **No outline labels.** "The twist", "The evidence", "What happened", "What to watch", "Why it matters": the reader sees the outline
  instead of feeling the story. A kicker, if any, is a date, a place, a name, never the outline. Gate "No scaffold labels".
- **Open lines.** Every slide before the CTA ends on a line only the next swipe answers (`openLine` on the slide, `pays` on the next:
  one clause on how it answers). A question, a cliffhanger number, a "but", a name not yet explained. Gate "Open lines".

## 2. Depth (content)
- **Insight first.** The non-obvious point leads: on the cover or by slide 3, never #2 of a list on slide 4 (Kalyan: "its loans are
  in gold" was the post's best idea and sat at 22 px). `insight` {line, slide ≤ 3}.
- **One dinner-table number.** The single fact a reader repeats tonight. `dinnerNumber` {text, slide, cite}; it is on screen.
- **Rupee maths.** The story turned into a reader's rupees once ("₹1 lakh in May → ₹1.86 lakh", "₹40 lakh loan: EMI +₹1,240").
  Illustrative maths says so ("for example"); never advice. `rupeeMaths` {text with ₹, slide}.
- Where it fits: one line of history ("last time …"), the second-order winner, the counter-view on its own slide.
Gate "Insight + money". The desk-editor judges whether the insight is really the non-obvious one.

## 3. Shapes and slide kinds (format)
| Shape | Spine | Best for |
|---|---|---|
| `case-file` | a puzzle on the cover → one clue per slide → the reveal by slide 6 | something that looks wrong or odd |
| `your-money` | one reader's ₹1 lakh / EMI / FD carried through every slide | rates, gold, tax, IPOs |
| `panorama` | one continuous scene scrolling across slides (edges flow into the next) | timelines, cycles, cause-and-effect chains |
| `versus` | a duel on every slide: two companies, two paths, bulls vs bears | rivals, split results, debates |
| `zoom` | the cover shows the whole chart; each slide zooms into one event | a move with a few turning points |
carousel.json: `"shape"`, `"shapeWhy"` (one line). A shape rests 3 deep dives (gate "Shape").

**Slide kinds** (`kind` on every body slide, slides 2 … CTA): `number` (one full-bleed figure) · `chart` · `sentence` (one line,
nothing else) · `quote` (an attributed voice) · `photo` · `data-art` (the data drawn as the story's own object) · `character` ·
`quiz` / `answer` (the next swipe reveals) · `versus` · `map` · `steps` · `document` (a real filing, typeset). Neighbours never share a
kind; ≥ 4 kinds a post (gate "Slide kinds"). Kind is what the slide IS; `look` (VISUAL-MATRIX) is how it looks.

## 4. Art carries a fact (visuals)
- No decorative corner props (a ring, a lamp, skyline bars). Every slide's drawing encodes one fact of that slide: rates as a water
  level, margins as a shrinking gold bar, tariffs as strings. `artFact` on every slide after the cover.
- Data art and charts fill ≥ half the slide (`chartArea` ≥ 0.5 on chart / data-art / versus / map slides; `number` is exempt).
- ≥ 1 real photo a post (`photo`: the repo image of the real person, place or product; source URL in notes.md).
- The cover's character may return on more slides than slide 3 when the shape wants it (panorama, versus).
Gate "Art carries facts". The poster-artist and the desk-editor check by eye that the drawing really says the fact.
- **The editor's artwork shelf is always looked at** (editor 2026-11-29): `schedule.py art auto` → the poster-artist chooses a bookmark by fit or none; carousel.json `artShelf` {bookmark | "none", why}. Gate "Artwork shelf". Skipping the shelf and drawing our own is fine (editor 2026-11-29: "Skipping artwork and doing their own is fine. Till it draws something which is visually appealing and has context") — the own art must be visually appealing AND carry the story's context.

## 5. The cover loop (motion)

**Real motion in the objects, never parallax** (editor 2026-12-08, E-090, V-07: "We don't want parallax or something. We want some
actual motion in the objects"). The picture comes from Seedream; the motion comes from **Seedance** (`engine/seedance.py`):
`poster.py loop` renders the cover twice — finished, and with every word hidden (the plate, `loop-plate.png`) — sends the plate to
Seedance as the first frame with the camera locked, and lays the poster's type back over every frame, so the loop opens and ends
on the finished poster and text never warps. **Model: Seedance 1.0 Pro Fast** (editor 2026-12-08: "switch to Pro Fast"), one take
a post, ≈ $0.09 (720p, 4 s). Seedance's frame is 3:4, so the 4:5 plate is sent padded to 3:4 (`loop-plate-sd.png`; a bare 4:5
plate was centre-cropped and every frame came back ≈ 8 % zoomed, E-091) and every frame is registered back onto the cover. Pro Fast is the only model for now (editor 2026-12-08: "Lets
just go with 1.0 flash for now and see what happens"): no other Seedance model is called. An unchanged plate + action is reused,
never paid twice.

- **The brief** (poster.json `motion`, written by the poster-artist with the cover): `action` = one or two physical verbs of the
  objects already in the picture, in a sentence — the engine idles and the body shudders, a thin wisp of smoke curls from the
  exhaust, one glint crosses the windscreen; the man types and the screen light flickers on his face; the two halves of the bell
  swing in, strike, ring and rebound apart in opposite directions. `still` = what must not move (the ground, the canopy, the sky).
  Tie it to the story. `engine` = `seedance` (default) or `code`.
- **One seamless unit, back to back** (editor 2026-12-08, E-091: "it abruptly ends on 4 secs without coming on the initial pose
  and from 4-8 secs is weird cutting animation … if we are able to perfectly we can just loop first 4 second again"): `poster.py
  loop` cuts the take into ONE unit whose last frame flows into frame 0 — `motion.loop` `cycle` (default: cut where the repeating
  action comes back to its opening, last 0.32 s dissolved into it) or `pingpong` (an oscillation, forward and back on an eased
  clock). Slide 1 plays that unit back to back to ≈ 8 s (`carousel.py`), never a frozen hold. So the action must REPEAT: two full
  cycles in 4 s, each ending in the picture's exact pose — a sway, a bob, a flicker, a swirl, steam rising, liquid lapping; never a
  one-off event (a single splash) that cannot loop.
- **Moves the whole loop** (E-091, the Scotch: "the animation of water splashing is too less … else it will appear as stationary
  image"): the hero object moves continuously across a real area — the liquid swirls and laps in the glass, not just a lantern
  flame. Gate: motion in ≥ 80 % of frames.
- **Type is furniture, never animated** (E-091, the lady: "some black boxes are being animated which is hovering up and down …
  black boxes for texts should be stationary in a way that it does not overlap with animation areas"): words AND every box, chip,
  tag or plate that carries words are hidden from the plate and laid back still; place them over still ground, off the moving
  object (gate: ≤ 15 % of the motion under the type).
- **Never:** parallax or layers drifting at different speeds, a crop or strip of the picture sliding, a moving ground or
  background, a zoom/push-in (2026-12-04), a rectangle that opens as a window, text moving.
- **Free movement first for soft things** (Archit 2026-12-23, `engine/soft_motion.py`, phase 18_free_motion, test posts until one passes
  the review): when the action names cloth, a balloon or a tree that sways where it stands, the loop bends the cover's own pixels, for
  nothing. No piece is cut or slid; hard things beside it stay still. A road barrier's striped
  bar lifts a few degrees on its post the same way (E-574). Same gates, same review; a refusal buys a Seedance take.
- **Code fallback** (`engine: "code"`, only when Seedance is unavailable or mangles the picture): `window.coverLoop(t)` may move ONLY
  parts generated as their own alpha PNGs (`motion.parts`) over a clean plate without them (`motion.plate`), or add light (a glare
  sweep, smoke, sparks). `poster.py loop` refuses it otherwise.
- **Gates** (`poster.py loop`, posters from 2026-12-08): frame 0 = poster.png · Seedance take matches the plate · visible on a phone
  (≥ 6 % peak, ≥ 2.5 % mean — a floor, not the aim) · seamless loop (seam ≤ 2.5× a frame step) · moves the whole loop (≥ 80 % of
  frames) · type clear of the motion (≤ 15 %) · not a push-in · no cut-out window · nothing slides as one piece · progression (a
  `pingpong` oscillation may mirror).
  Then look at `loop-strip.jpg` at phone size and write `motion.review` = "pass: <what moves>" only if the named action reads with
  no hole, no half-object left behind, no torn strip and no moving ground. Carousel gates "Cover moves", "Cover motion honest",
  "Cover motion reviewed", "Cover loops seamlessly".

**Every carousel's cover moves from 2026-12-01** (editor: "the initial slides needs to have motion, probably a good visible motion").
**Shot once, last** (audit 2026-12-01): every cover fix and gate (Depth is measured on the still by `poster.py render`) happens on the still while slide 1 has no `clip`; only after the audit, freshness and desk-editor PASS run `python3 engine/poster.py loop <slug>-cover` → `studio/posters/<slug>-cover/loop.mp4`. Slide 1:
`{"type": "cover", "poster": "<slug>-cover", "clip": {"src": "studio/posters/<slug>-cover/loop.mp4"}, …}` — no `hold`, no `to`:
carousel.py plays the seamless unit back to back to ≈ 8 s (E-091).
The grid thumbnail is still the finished poster (gate "Grid thumbnail"). Roundups keep still covers (07:00 runs are unattended).

## 6. Memorable, not only correct (quality)
- **Body ≤ 25 words** under the heading; labels drawn into the art (`labels`) and the CTA button don't count (gate "Body ≤ 25 words"). Labels have their own cap: ≤ 30 words and ≤ 12 lines a slide; tables and charts (kinds chart, data-art, versus, map) ≤ 45 words and ≤ 24 cells. Labels are captions: the full-sentence check skips them.
- **Screenshot test:** one slide is built to be forwarded alone on WhatsApp (stands without the post: the claim, the number, our
  wordmark). `screenshot` {slide, why}; the desk-editor names it in its final.
- **Headline rest list** (`studio/shapes.json` `headlineRest`): count-list headlines ("Three simple reasons.", "Watch three things.")
  rest 3 posts. **No CTA line** (editor 2026-12-01: "remove the tag that we put in second last slide —
  Come back or see it in this month type… that's irrelevant"): slide 7 has no `cta` and the post no `ctaKind`; the solo follow slide is the ask. Gate "Headline + CTA rest".

## 7. Pilots and tuning
Pilot 1: `evening-2026-11-29-2` (case-file, SEBI's pre-IPO exchange). Then your-money and panorama. After each pilot the editor's
verdict goes into §8 and the gates are tuned; the last two shapes open after three pilots.

## 8. Verdicts and tuning log
**Pilot 1 — evening-2026-11-29-2 (case-file, SEBI's pre-IPO exchange), 2026-11-29.** Engine audit PASS; desk-editor 3 fixes
(applied). **Editor's verdict (2026-11-29): not ready** — "Why build the market means what?", short forms on the cover, slide 2 assumes the reader knows the story (when was NSE listing?), no list of IPOs' GMP vs listing price, slide 5 lacks context, slide 7's graphics carry little context: "the whole storyboard is written in a manner the viewer already knows the story". → SCRIPT-RULEBOOK §13 (cold reader), COVER-PLAYBOOK §1b (plain words), labels counted separately (≤ 30 words, ≤ 12 lines), regulation lens confirmed. v2 rebuilds the post. Next pilots: wait (editor). What the build taught (to tune after the editor's look):
- Claim verbs must match the source's strength: "hid" (cover) and "traded" (slide 2) overstated an advisory and unlisted quotes →
  "wants GMP gone", "quoted near ₹2,000". A case-file's puzzle tempts drama; the desk catches it, the storyteller should too.
- The insight was only implied on slide 2 (desk): the gate checks the slide number, not that the line is said. Next: the insight's
  words (or their gist) must be on screen by slide 3.
- Data art fights the whitespace and words gates → editor 2026-11-29: "keep counting separate": labels drawn in the art have their own cap (≤ 30 words, ≤ 12 lines a slide), body text keeps its own.
- Regulation stories have no P&L effect to name: the "Practical" gate (macro/sector) didn't fit, so the post used lens
  `regulation` with the reader's rupee maths as its practical side. Confirm or add a regulation clause to SCRIPT-RULEBOOK §11.
- The artwork shelf step was skipped in the run (editor caught it) → gate "Artwork shelf". The poster-artist looked at 50
  bookmarks and took none (one focal point would split).
- Engine: spacing.py counted print on drawn objects (a typeset advisory page) as layout → now skipped, as poster.py's measure does.
