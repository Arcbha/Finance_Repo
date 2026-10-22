# critic 1/2 · vodafone-idea-q2 · FIX

Preview on estimated timings (stamp ignored, word landings judged roughly). Judged from style.txt, style-sheet.jpg, golden sheets, contrast-v1-vs-v3, timeline.json and frame strips sampled from build/frames.

## Blockers (6)
1. ✗ Longest gap is 1.88 s, from 11.80 s. Shot 2 is covered by the B-roll `photo-vi-idea-store.jpg`, which comes in at `word:stock-0.2` (11.80) and stays until 14.2. It is a still photo with no event until "peak" (13.68). "ran" (12.39) should anchor a new event.
2. ✗ Shot 5 SignalBars (27.2–29.4 s): the `below` ghost **band** covers the bar feet and hides the x-labels (21 Oct · Centrum · UBS · 7 Sep high). On screen there is a giant ghost "below", a serif caption "below", and loose caption words ("Both", "the September high.") scattered over the band. That is two subjects and stacked clutter (v1 failure).
3. ✗ Shot 4 SearchToChart: the title "21 Apr → 21 Oct · six months" runs into the "VS NIFTY 50" toggle label (18.3–20.4 s).
4. ✗ Stale cards (P13/stagnation): SearchToChart is the same search pill → toggle card → green/red bars → "✓ Stock move" chip as jio-ipo @19.8 s. That is a template re-skin with new numbers. FieldFigure (label · big number · sub) ran in spacex-earnings and jio-ipo. The new towerwaves texture helps, but the layout is the stock card.
5. ✗ broll[3] `photo-phone-wall.jpg` (29.4–31.3 s, the closing line): a bare wall and window with a half person cut off at the left edge. It has no subject, and it is the moment a viewer swipes away on the last line.
6. (counted with 4) The "Stock move / Market move" verdict chips read as template labels (v1 failure).

## Per shot
| # | Shot | Same material? | Same calm? | One subject? |
|---|---|---|---|---|
| 0 | SpeedDial (own) | ✓ paper dial, Inter, ember palette, no plates | ✓ one needle sweep per close | ✓ the readout. Minor: ₹15.60 shows twice at 3.3 s (readout + peak label) |
| 1 | HeadlineProof | ✓ matches golden | ✓ focus pull, one highlight | ✓ |
| B | broll Government of India | ✓ colour photo, lower third | ✓ | ✓ |
| 2 | FieldFigure + towerwaves | ✓ towerwaves reads as new | ✓ one count-up | ✓, but a stale card (blocker 4) |
| B | broll Vi store | ✓ | ✗ idle 1.9 s (blocker 1) | ✓ |
| 3 | StatCard | ✓ | ✓ | ✓ −25.4% |
| 4 | SearchToChart | ✓ | ✓ | ✗ title/toggle collision; stale template (blockers 3, 4) |
| B | broll phone market | ✓ | ✓ | weak: a vendor stall, no phone or Vi in frame (minor) |
| 5 | SignalBars (own) | ✓ | ✓ until 27.2 s | ✗ the "below" band hides the labels and doubles the word (blocker 2) |
| B | broll phone wall | ✓ | ✓ | ✗ no subject (blocker 5) |
| 6 | EndBrand | ✓ | ✓ | ✓ |

## v1 contrast
No heavy weights. Hero figure in the first second (dial readout counting from 1.0 s). The caption plates (wipe) sit over photos, where they act as a legibility scrim: acceptable. The one over the solid orange FieldFigure (10.3–11.5 s) is not needed (minor). Template labels: the SearchToChart verdict chips. Stacked clutter: the SignalBars band.

## T8 (visuals talk)
Pass. No line or label decodes the telecom metaphor. Labels are plain (UBS, Centrum, ₹ levels, 21 Oct). "round trip" is the story, not the metaphor.

## Novelty / stagnation / freshness
- Novelty: speed-dial and signal-bars read as genuinely new on screen. The cell-coverage hex background and the towerwaves field are visible and differ from spacex-earnings (dark orbit) and jio-ipo (blue/white). Pass.
- Own-shot share 42%. But two stale cards are on screen (blocker 4). From 14.6–20.4 s the reel turns back into jio-ipo: StatCard → SearchToChart, the same order and look.
- Freshness 0.53 vs jio-ipo-mix: OK.

## As a viewer
- 3 s: stays (the dial sweep to ₹15.60 is a real hook).
- 10 s: stays (the government photo cuts to the orange tower field).
- 20 s: soft. The 11.8–14.2 still photo is the first swipe point, and the familiar search-to-chart card comes next.
- End: the blank wall photo on "November decides the next leg" kills the close.
- Pattern breaks land every ~2–4 s (dial, headline, photo, field, photo, card, morph, photo, bars, inset, band, photo, end). The rhythm is good.

## Fixes
- broll[1] (Vi store) · captions.ghosts → append `{ "word": "ran" }` (keep the other entries) · because gap > 1.5 s at 11.80 s; "ran" (12.39) splits it into 0.6 s + 1.3 s
- shot 5 (SignalBars) · captions.ghosts entry `{ "word": "below", "band": true }` → `{ "word": "below" }` · because one subject: the band hides the bar labels and doubles "below" (the ghost stays as the 26.4→28.1 s event, so the gap does not reopen)
- shot 4 (SearchToChart) · props.title → `"21 Apr → 21 Oct"` · because the title collides with the "VS NIFTY 50" toggle label
- DIRECTOR: SearchToChart + FieldFigure · stale cards (ran in 2 of the last 3 reels). Replace SearchToChart with a reel-local shot for this story, e.g. a speed-test result row (two readouts, "Vodafone Idea +21.9%" vs "Nifty 50 −7.2%", plain labels, no "Stock move" chips). Fold the AGR ₹23,649 Cr figure into a reel-local shot that keeps the towerwaves texture (e.g. the AGR bill as a dues line cut on "cut"), so the novelty survives · because P13 / stagnation
- DIRECTOR: broll[3] · replace `assets/photo-phone-wall.jpg` with a photo that has one clear subject (a Vi tower, or a customer on a phone at a Vi counter), tightly cropped. If none, reuse a crop of `photo-vi-idea-store.jpg` signage · because one subject on the closing line
