# evening-2026-11-29-v2-cover — notes (poster-artist, learn mode, carousel cover)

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
