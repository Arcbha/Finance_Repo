# evening-2026-11-29-v3-cover — notes (poster-artist, learn mode, carousel cover)

## Brief
v2 cover of the Kalyan Jewellers "your ₹1 lakh" deep dive. Claim (verbatim): "Same ₹1 lakh: gold shrank, Kalyan Jewellers nearly doubled."
Look id `two-lakh-bundles-cover`. The reader's ₹1 lakh twice: gold shrinks (matte, tarnished), Kalyan Jewellers grows; one sapphire glint on the rising thing; one hero number; a code-drawn character that slide 3 echoes. Evening deep dive: no Open/Close date label (pre/post-market only, engine/CAROUSEL.md). Loop for slide 1 (SHAPES §5).

## Facts (two sources each, from studio/carousels/evening-2026-11-29/notes.md)
| On the poster | Source 1 | Source 2 |
|---|---|---|
| ₹1 lakh in Kalyan Jewellers → ₹1.86 lakh, +86% (27 May → 27 Nov 2026; 354.8 → 659.5) | Mint (86%) — F2 | Yahoo Finance KALYANKJIL.NS closes (+85.9%) — F2, F18 |
| ₹1 lakh in gold → about ₹80,000, about −20% (MCX ₹1,57,859 → ₹1,25,350 / ₹1,26,000) | Business Today 28 May + Goodreturns 27 May — F14 | Mint + The Open Press 28 Nov — F15; computed F16, F18 |
| Heights drawn to scale: gold pile 0.79 of its dashed ghost, note tower 1.86 of its ghost | F18 | F18 |

No photo used (face and figure drawn in code). No logo.

## References
- `ig-DTuwsd6DuuV` (50 design styles): flat editorial illustration grammar, one object story, one light. Took the grammar only.
- `studio/posters/evening-2026-11-29-2-cover` (exemplar): the house craft, SVG world over a numpy ground, a coverLoop that returns to t = 0. A different world and a character instead of an object.

## Concepts
A (chosen) the jeweller weighs the reader's two ₹1 lakh in open palms · B two note-boats on a velvet river (needs two focal points; boats used on 27 Nov) · C an hourglass, gold to notes (says gold became money: wrong story). A wins: the symmetry of the palms is "same ₹1 lakh", the heights are the two fates, and the jeweller is Kalyan Jewellers itself, so slide 3 can send him to the bank.

## Loops
1. First render: velvet folds read as rain streaks; gem glow had a hard circle edge; a cheek rim-light read as a headset wire; cuff lines dangled like sticks; neck thin.
2. Softer, wider folds, sheen alpha 70 → 38; glow r fixed; rim/cuff lines removed; neck widened; ghost label moved off the dashed line.
3. Gold read as brown wood: lighter matte gradient, tarnish opacity 0.75 → 0.42; ghost outlines moved into the arm groups so they travel with the stacks in the loop.
4. Spacing gate: claim's top line → rest 10 → 24 px, claim → ticker tag 18 → 30 px.

## New move
`twin-palms-same-sum-two-fates`: a character presents the same starting sum in two open palms; each outcome is measured against a dashed ghost of where it began, to scale.

## Open doubts
- The jeweller is a generic stylised figure standing for the company, not a real person (no likeness of the chairman).
- The gem's soft glow sits near the top-right of the tower; at grid size it reads as a small blue light. That is fine as the one sapphire.

## Lessons (proposed for POSTERS.md)
- A "same sum, two outcomes" story reads at once as two open palms at one height: the eye compares the piles before it reads the type.
- A dashed ghost of the starting height makes "to scale" readable without a chart axis, and it carries across slides as a device (slide 3 reuses it).

## Carousel audit fixes (coordinator)
- Ticker tag 24 → 28 px (type ladder).
- Depth: flat 66 % → 46 % (loop 43 %): velvet recipe gained fold_gain / diag / vignette and a four-stop tone map (fold valleys to the #050505 black point, crests to #183526), sheen alpha 64; counter front is now a #183526 → #0A1A14 → #050505 gradient with a double brass inlay line instead of the empty outlined box.
- Desk editor: gold plaque now "about ₹80,000 · about −20%" ("about ₹80,000" at 34 px, "· about −20%" at the 28 px tag size on the same line); gold plaque 372 → 466 px wide, Kalyan Jewellers plaque 452 → 448 px (22 px gap between them). Flat 46 % (loop 43 %).

---

# v3 (2026-11-29) — the colorist's mor-pankh-dusk palette, with peacocks

## Brief (editor, verbatim)
"generate the kalyan post with new coloursit skills woth peakcocks" = the new colorist palette (color.json v3, theme mor-pankh-dusk, peacock block) + peacocks. Claim, plaques, figures, date label, ticker tag: unchanged words and data.

## Colour
- Mechanical swap first: studio/carousels/evening-2026-11-29/recolor-map.json applied case-insensitively to poster.html + poster.json (99 + 5 hits); palette note now points at the v3 color.json. color_gate PASS (35 tokens).
- Then by eye: the jeweller and his stacks left the cover (see below), so no skin/sleeve fix was needed here; counter = metal ramp (#DAB29A → #C2904E → #7A5228), counter front #1B2470 → #080A2C → black, plaque values #C2904E (gold) and #7FEDE3 (Kalyan Jewellers).
- Peacock built only from color.json → peacock: neck #0A1050/#152A8C/#2346B8 + sheen #3FA9C8 (one thin line), train #101A0E/#24361C/#3E5A2A/#7E8C44, eye halo #7E8C44 · ring #C2904E · inner #24DED4 · core #120B3A · catch-light #E4FFFB, crest #152A8C + #24DED4 tips, beak/legs #8A7B6A/#4A3F36, wing #7A5228 → #3A2410 (metal ramp). One fully lit eye; the rest 42–60 %; gold-half eyes with the turquoise at 22 % so they read as matte copper rings.
- No colour outside color.json was needed.

## The art (concept A, metaphor)
A living peacock stands on the jeweller's brass-railed counter and fans one lopsided train against one dashed "₹1 lakh" ghost arc (R0 = 220 px, centre 540,1046): the left half (over the gold plaque) ends at 0.79 R0 and droops, its eyes matte copper; the right half (over the Kalyan Jewellers plaque) ends at 1.86 R0, upright, turquoise eyes, one fully lit with a glint; the bird turns its head up to that eye. Every feather tip ends exactly at its half's radius (eyes placed at R − 0.82 × eye length), so the reach is to scale (F18).
Why the jeweller left the cover: with him holding the stacks the peacock was a backdrop (two focal points) and the gate "Cover route" failed (third direct cover in a row after evening-2026-11-29-2-cover and v2-cover). The peacock carries the abstract route; the jeweller stays on slide 3.

## Loop (window.coverLoop)
Head lifts 6° toward the lit eye and settles; the long half shivers ±0.7° (train rattle), the short half stays limp; a shimmer wave runs across the turquoise eyes (enveloped by sin²(πt), so frame 0 = poster); the lit eye glints twice; velvet sheen drifts. loop.mp4: 100 frames, 4 s, frame 0 vs poster.png Δ 0.0.

## v3 loops
1. Swap only: blue-velvet v2 with copper stacks; route gate fails → redesign around the peacock.
2. First peacock: right half drawn as a solid wedge read as a pie chart with a hard edge; feather tips overshot the to-scale radius.
3. Train rebuilt from overlapping vanes (radial gradient root→tip, dark separating stroke, a second shorter vane row), tips clamped to R, gold half sags 14°; bird scaled 1.15. Audit PASS.

## New move
`lopsided-peacock-train-to-scale`: one bird's fanned train split into two halves, each half's reach the outcome of the same starting sum against one dashed ghost arc.

## Open doubts
- The step between the halves at the vertical is honest (it is the data) but hard; the neck covers its lower part.
- The jeweller no longer appears on the cover; slide 3 introduces him with the peacock.

## Lessons (proposed for POSTERS.md)
- When the colorist's palette is itself an object (the feather eye), let that object carry the story: the ring and the heart of one eye said "gold fell, Kalyan rose" before any type.
- A to-scale comparison can live inside a creature: halves of one fan against one ghost arc read faster than two stacks, and stay abstract.
