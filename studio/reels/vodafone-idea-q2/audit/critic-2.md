# critic 2/2 · vodafone-idea-q2 · PASS

This is a preview on estimated timings. I ignored the stamp and judged word landings only roughly. Sources: style.txt (all checks pass), style-sheet.jpg, the golden and contrast sheets, timeline.json, and 40 frames sampled from build/frames. I compared it against the spacex-earnings and jio-ipo sheets.

## Blockers from critic-1, rechecked
1. Gap at 11.8 s: fixed. The "September" image swap comes in at 13.02 s, so the store B-roll now holds two events. The longest gap in the reel is 1.48 s, at 20.42 s. Note that the "ran" ghost is drawn under the B-roll photo and can't be seen at 12.4–12.7 s. It adds nothing on screen, but it does no harm.
2. SignalBars band: fixed. The bar labels (21 Oct · Centrum · UBS · 7 Sep high) are now readable. Minor note 1 below covers what is left.
3. Title running into the toggle: fixed. SearchToChart is gone.
4. Stale cards: fixed. AgrField and SpeedResult are written for this reel. The stale-card count is 0 and the reel's own shots fill 80% of the runtime.
5. Closing photo: fixed. photo-mast.jpg is a low-angle telecom lattice mast: one subject, and it echoes the towerwaves mast.
6. Verdict chips: fixed. SpeedResult rows use plain labels ("Since the high", "Vodafone Idea", "Nifty 50"), with no "Stock move" chips.

## Per shot
| # | Shot | Same material? | Same calm? | One subject? |
|---|---|---|---|---|
| 0 | SpeedDial (own) | ✓ paper dial, Inter, ember, no plates | ✓ one needle sweep per close; the ₹15.60 · 7 Sep high label appears only after the needle leaves (4.5 s) | ✓ the readout |
| 1 | HeadlineProof | ✓ matches golden | ✓ focus pull, one highlight, then the tags | ✓ |
| B | Government of India | ✓ colour photo, lower third | ✓ | ✓ |
| 2 | AgrField (own) + towerwaves | ✓ solid ember field, mast arcs, a light label, no plate on the figure | ✓ one count-up to ₹23,649 Cr | ✓ |
| B | Vodafone Idea store ×2 | ✓ | ✓ two images (Idea signage, then the Vodafone storefront) | ✓ |
| 3 | SpeedResult (own) | ✓ a white card on cream, meters, no chips | ✓ one row at a time; the earlier row dims back as the pair lands | ✓ the active row. −25.4%, +21.9% and −7.2% all land on their words |
| B | phone market | ✓ | ✓ | weak: a betel-nut stall with no phone or Vi in the frame (minor 2) |
| 4 | SignalBars (own) | ✓ | ✓ the bars fill on their words, the pull on "Both", the dashed fourth bar on "September" | mostly: the giant ghost "below" sits behind the bars while the serif caption "below" is also on screen (minor 1) |
| B | telecom mast | ✓ | ✓ | ✓ |
| 5 | EndBrand | ✓ the ember gradient | ✓ the follow tap | ✓ |

## v1 contrast
- Weights: no heavy weights.
- Hero figure: there is one in the first second. ₹9.55 is on the dial by 1.3 s.
- Template labels: none.
- Caption plates: the wipe plates sit only over photos and the orange field, where they act as a legibility scrim.
- Chip captions: at 23–26 s, "UBS · targets · ₹14.50" repeats the bar label. That is acceptable, because the chips are brief and the bars carry the figure.

## T8 (visuals talk)
Pass. No line or label decodes the speed-test or signal metaphor. The labels state plain facts: UBS, Centrum, 21 Oct, 7 Sep high, "AGR dues cut · DoT, Apr 2026", "Since the high".

## Novelty / stagnation / freshness
- **New devices:** speed-dial, signal-bars, cell-coverage, towerwaves and speed-result all read as new on screen. The dial and the signal icon carry the reel.
- **Texture and background:** the cream hex cell map and the ember palette share nothing with spacex-earnings (dark orbit, lime green) or jio-ipo (blue and white).
- **Freshness:** 0.33 (closest is eternal-q2).
- **Recurring idea:** the "stock vs index as rows" beat comes back, after spacex's GoNoGo. Here it is drawn new (speed-test rows with meters), so it is not a re-skin. Watch it in the next reel.

## As a viewer
- At 3 s: stays. The needle sweeps 9.55 → 15.60, a real hook.
- At 10 s: stays. The headline gives way to the Delhi photo, then the orange mast field counts to ₹23,649 Cr.
- At 20 s: stays. The store photos, then the result rows counting.
- Softest moment: 20.4–23.5 s, the stall photo under "Q2 results land by mid-November". This is the one place I would swipe. The serif "mid-November" is cream on a busy photo and is only just legible.
- At the end: the low-angle mast holds the close. There is a brief (~0.2 s) blurred triple exposure (mast, bars and caption) at 31.3–31.5 s before the sweep. It is acceptable.
- Pattern breaks: one every 2–4 s throughout.

## Minor notes (2; neither blocks)
1. SignalBars 27.2–29.4 s: the ghost "below" sits behind the bars and doubles the serif caption "below". "Both" also floats to the right of the caption block.
2. broll[2] photo-phone-market.jpg has no story subject (no phone, no Vi, no results).

## Optional fixes (apply before the voice pass if cheap)
- shot 4 (SignalBars) · captions.ghosts → remove `{ "word": "below" }` (keep "trip" and "ran") · because one subject. The gap stays under 1.5 s (pull 26.87 s → peak 28.15 s = 1.28 s).
- DIRECTOR: broll[2] · replace `assets/photo-phone-market.jpg` with a photo that has one story subject (a Vi SIM or recharge counter, or a customer on a phone at a Vi store, tightly cropped), and keep its at/out · because the 20.4–23.5 s cutaway is the weakest moment.
