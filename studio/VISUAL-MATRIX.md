# Visual matrix: golden (editor, 2026-11-17)

**The visual twin of the script rulebook** (`studio/SCRIPT-RULEBOOK.md`). The rulebook decides *what each slide says*; this
matrix decides *what each slide is*: which kind of visual, who makes it, and how it rotates so no post looks like the last.
Every carousel (and every reel's sections) is planned against it **before anything is built**, and `engine/carousel.py`
gates it (audit "Slot mix"). Type and colour stay constant (engine/CAROUSEL.md → Type system); slots rotate.

**Story shapes (editor 2026-11-29): `studio/SHAPES.md`.** A deep dive first picks its shape (case-file · your-money · panorama · versus · zoom) and gives every body slide a `kind` (number, chart, sentence, quote, photo, data-art …); the slots below still apply on top. Art carries a fact; the cover loops.

## 1. The slots
| Slot | What it is | Who makes it | Per post | Rotation memory |
|---|---|---|---|---|
| `signature` | A bespoke Claude creation for THIS story, built from its own material: the money shot (sugar crystal → plastic pellet). Story-specific, never a library piece. | Claude (director / reel-local shot) | **exactly 1**, the cover | `studio/novelty.json`: a move never repeats |
| `signature-follow` | **The second signature art (editor 2026-11-27):** an original artwork for this post behind slide 3's own story text, complementing the cover, with "Follow The Rupee Magazine" and an arrow toward Instagram's Follow button (engine/CAROUSEL.md § Slide 3). | poster-artist | **exactly 1, slide 3** | `studio/follow` rotation |
| `signature-return` | The signature comes back, changed, to close the loop (the heap, half lit). | Claude | 0–1, the last slide | — |
| `wild` | The editor's unique visual asset or style reference, fused into a look never seen (CRT dot-matrix × pink phosphor). Crazy, unique to this post. | from the editor (`studio/editor-assets/<post>/`) or proposed by Claude from the reference library when none is given; built by Claude | **exactly 1**, where attention dips (≈ slide 3) | `studio/carousels/wild-looks.json`: a look is used once, ever |
| `meme` | Pop culture in its native format and font, with our story's words. Everything allowed. | **added by the editor by hand** (editor 2026-11-26: "remove the rule of meme, I will add those manually"); agents never add or suggest one | **0 by default**; at most 1 when the editor adds it | `studio/memes/used.json`: a format rests 6 posts |
| `data` | The numbers as an infographic in a NEW material each post (grains, syrup, crates…): price, results, size of the bet. | Claude | **≥ 1** (the price slide is mandatory for a listed company) | the data medium is logged in carousel.json `source` (`data:<medium>`); a medium rests 3 posts |
| `explainer` | An animation from the Claude style library (Lemo-Opuscar: instruction manual, circuit board…) that teaches the mechanism. | the film-style skill (`engine/film_style.py`) | **1–2**, different styles and categories, **or 0 when the wild slide carries the lesson** (its `component` is a BODY) | `studio/ledger/film-style.json`: a style rests 12, a category 3 |
| `proof` | A real document or real-world asset, typeset by us (a tender sheet, a filing table, a product): evidence, not decoration. | Claude, from the two-source facts | 0–2 | — |

## 2. Default mapping onto the rulebook
| Rulebook component | Default slot | Allowed instead |
|---|---|---|
| HOOK (cover) | `signature` | — |
| LOCK-IN | `data` (the price) | `proof` |
| BODY 1 | `wild` (insight) + `explainer` (proof) | `data`, `proof` |
| REHOOK 1 | the last line of BODY 1's slide | — |
| BODY 2 | `proof` (insight) + `explainer` (proof) | `data`, `wild` |
| REHOOK 2 | the last line of BODY 2's slide | — |
| CLOSING + CTA | `signature-return` | `data` |
The balrampur-chini-pla-plant carousel (storyboard v5) is the worked example: signature · data · proof · wild (the lesson) · meme · signature-return (end card) — its meme was from before the 2026-11-26 rule; memes are now added by the editor by hand.

**Cover (slide 1 `signature`) also passes `studio/COVER-PLAYBOOK.md`** (editor 2026-11-18): one focal point, huge claim type, contrast ≥ 7; its poster grammar is learned from the 50-design-styles reference (ig-DTuwsd6DuuV), never copied.

## 3. Mix rules (audit "Slot mix")
- Every slide declares `slot`, the rulebook `component` it carries, `look` and `source` in carousel.json.
  `source` examples: `claude:CrystalPellet` · `editor-ref:<card id or file>` · `meme:<format id>` · `film-style:<slug>` · `data:<medium>` · `proof:<what>`.
- Counts: exactly 1 `signature` (slide 1), exactly 1 `signature-follow` (slide 3, posts from 2026-11-27), exactly 1 `wild` (and it is the slide with `"wild": true`), no `meme` from an agent
  (the editor adds one by hand when they want it, 2026-11-26), ≥ 1 `data`, 1–2 `explainer` with different film styles.
- Neighbours never share a `look` (audit "Look rotation"); every swipe changes at least two of ground, medium and scale.
- **Every slide declares `layout`** (editor 2026-11-30: "Rotate the layout too, keep only the type fixed", E-078): one of engine/carousel.py LAYOUTS (stack-top-left, stack-bottom, centered-poster, statement, split-vertical, split-horizontal, numeral-bleed, full-bleed-caption, magazine-columns, cards-grid, frame-in-frame, diagonal, timeline-rail, quote-portrait, annotated-object, inset-zoom, corner-stack, map-callouts); ≤ 2 slides each, neighbours differ, cover ≠ last post's cover (gate "Layout rotation"); the type system stays fixed (engine/CAROUSEL.md).
- **Every slide declares `medium`** (editor 2026-11-30, E-077, studio/MEDIA.md): photo · archive · editor-art · engraving · riso · collage · 3d · shader · texture · type · document · chart · map · code-illustration · isometric · video; ≥ 3 per post, none on > 4 slides, ≤ 3 hand-drawn SVG, ≥ 2 picture media (gate "Medium mix"). All-SVG posts fall back on the primitives SVG makes cheap (circles, arcs, bars, glows).
- **Every slide declares `motif`** (editor 2026-11-30): the main SHAPE its picture is made of, one word from `engine/motif.py` MOTIFS (sun, coin, ring, dial · photo, portrait, figure · document, ticket, stamp · map, skyline, terrain · bars, candles, ruler, timeline · numeral, type, split-screen, collage, led-board…). A renamed look is still the same shape: the motif is what the gates read.
- **Round budget** (editor 2026-11-30: "that round round design coming in slides we keep repeating"): ≤ 1 round slide per post (sun, coin, ring, dial, gauge, orb, globe, pie, contour rings, bubbles — declared, or measured in the slide's page by `engine/motif.py probe`), and none when each of the last 2 posts had one. No motif on more than 2 slides; the cover's motif is not either of the last 2 covers'. Gates "Motif declared", "Motif repeat", "Round shapes"; history in `studio/carousels/motifs.json`.
- **Carry the idea, never the shape** (editor 2026-11-30): the cover's world threads through the post as an idea (the gap, the wait, the pressure) told in a new shape on each slide. The cover's character returns once, on slide 3 (coverEcho); its sun/coin/disc does not come back as every slide's ornament, and the follow slide does not "return the cover's dawn".
- A `meme` the editor adds never sits on slide 1 or the last slide.
- **One lesson, one look** (editor 2026-11-17: "step one is coming very nicely but step 2 looks totally different"): the steps of one
  explanation stay in one look (one slide, or a continuous sequence); never switch styles mid-lesson.
- **Order (editor 2026-11-17):** after the explainer comes the close + CTA; nothing new after it.
- **Follow twice (editor 2026-11-27):** slide 3 is the `signature-follow`, and the last slide is still the solo follow slide with the closing + CTA slide right before it (no summary slide — editor 2026-11-27) (gate "Follow visible" reads both renders).

## 4. The planning step (before any build)
`/carousel <slug>` (and `/reel` for its sections) writes a **slot plan** table into the storyboard first:
`slide · component · slot · look · motif · source · one-line idea` (run `python3 engine/motif.py ledger` first: see what the last posts' shapes were), then:
1. `python3 engine/film_style.py suggest <slug> --carousel` → the explainer(s).
2. (No meme: the editor adds memes by hand, 2026-11-26.)
3. The wild: `studio/editor-assets/<slug>/` if the editor dropped something; else propose two fusions from the reference
   library (cards tagged visual/style) and pick the stronger.
4. The signature: three concepts from the story's own material (the director's hook concepts), keep the strongest.
Then build. After the editor accepts: `film_style.py record … --carousel`, and the wild look is
already registered by the render.

- **The picture plan (editor 2026-12-14, FIRM, studio/SLIDE-GRAMMAR.md §5):** the planner writes `picture` {subject, kind, why} per slide — the real thing first (a market slide shows a market: NSE/BSE, Dalal Street, the Wall Street floor, a trading screen; a company slide its product, plant or leader), metaphors only on the cover, slide 3 and the wild slide; the cover's metaphor never fills other slides (the cracked ice of 11 December); every slide its own picture, never a crop of another (gates "Picture plan", "One picture, one slide").

## 4b. Fresh angles (editor 2026-11-30: "how do we stop it and bring fresh angles")
Reach here before drawing another disc. Each is a SHAPE family, so it also rotates through the motif ledger:
- **Real photography, duotoned:** the RBI building, the BSE tower, a trading desk, the CEO, the factory floor, the port — any source on the web (AGENTS.md assets rule); a photo slide every post where the story has a place or a person.
- **Typography as the picture:** a giant cropped numeral bleeding off the frame, a word built from the stock's own data, stacked condensed type with the photo inside the letters.
- **Documents and objects, typeset by us:** the RBI policy statement page with one line highlighted, a share certificate, a boarding pass, a ration receipt, a courier label, a bank passbook.
- **Isometric machines** (`.claude/skills/anatomy`): the mechanism as an object — a rate valve, a crude pipeline with gauges, a bond-yield press.
- **Maps that aren't contours:** a metro-line diagram of the week's events, a shipping-route board, a subway-style supply chain.
- **Split screen / before–after:** two halves with a hard edge (Friday | Monday, India | US), never a circle.
- **Boards and screens:** a railway departure board of the week's dates, an LED ticker wall, a terminal screen, a scoreboard.
- **Paper craft:** cut-paper layers, torn-paper collage, stamped ink, folded newspaper.
- **People as photographs** (COVER-PLAYBOOK §7c retired 2026-12-01, E-086): a cut-out photo of a hand placing a real domino, a 3D figure on a staircase of bars — never drawn in SVG.
- **Annotated charts:** a hand-drawn line with margin notes, a candle chart with sticky notes, a bar chart made of real objects (cylinders of oil drums, stacks of notes photographed).
- **Textures from the story:** sugar crystals, steel coil, fabric weave, circuit traces — photographed or macro, not drawn as rings.

## 5. Where things live
`studio/memes/` (meme library: one folder per format, `format.json` + `template.*`) · `studio/editor-assets/<slug>/` (the editor's
unique assets per post) · `studio/film-styles/` (explainer library) · `studio/type/` (font roster) · `studio/carousels/wild-looks.json`.
