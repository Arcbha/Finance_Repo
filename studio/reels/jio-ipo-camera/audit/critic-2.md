# critic 2/2 · jio-ipo-camera · PASS

Brief judged: camera-led variant (theme noir, captions play, 5 moves after loop 1). Preview with estimated timing, so timing is judged only roughly.

## Machine checks
All ✓: pan 10.1%, reversals 0.68/s, motion 2.56, 0 cuts, gap 1.50s (from 15.05s, at the limit), 6/6 figures match. Nothing from style.txt blocks.

## Loop-1 blockers: status
| # | loop-1 blocker | now | evidence |
|---|---|---|---|
| 1 | ₹13,428 clipped by the punch | ✓ resolved | punch moved to "12" (11.80s). ₹13,428 sits inside the frame from 13.0 to 13.7s |
| 2 | EVER ghost band = caption plate | ✓ resolved | ghosts []. At 5.6 and 6.2s only the dock + "India's biggest IPO, *EVER.*". The Jio chip is the subject |
| 3 | Caption collides with the chart card | ✓ downgraded to minor | push removed. The cue is 2 lines. Card bottom edge ≈1312px, caption cap-top ≈1316px (19.5–19.8s). The text touches the card but no glyph overlaps it. Card edge contrast is low (luma 25 vs 17 bg) |
| – | PhotoHero label finishing on exit | ✓ resolved | "Anchor book opens" is fully written by 22.9s |

**Builder's question: is the 19.6s touch a blocker? No.** Golden v3's own SearchToChart (contrast-v1-vs-v3, bottom row, col 3) places "On 12 Oct, Micron closed" directly on the card's bottom edge with the same near-zero gap. Nothing overlaps or is hidden. The caption and the bar say the same thing (+2.3%), so the frame still has one subject. Matching golden material is the bar, so this is a minor note and not a blocker. The loop-1 ENGINE request remains as polish for the editor.

## Camera moves: motivated?
| # | move | word | verdict |
|---|------|------|---------|
| 0 | punch 0.14 | rupees (1.13s) | ✓ lands with the count |
| 1 | pull 0.22 | EVER (5.35s) | ✓ reveals the dock for the newcomer; clean now |
| 2 | whip 0.9 | Yet (8.75s) | ✓ the turn |
| 3 | punch 0.12 | 12 (11.80s) | ✓ "12 shares" stays inside the frame |
| 4 | whip 0.6 | Anchors (21.68s) | ✓ new topic |

## Per shot
| # | shot | same material | same calm | one subject | note |
|---|------|---------------|-----------|-------------|------|
| 0 | OpeningFigure | ✓ lime field, ink type, no plates | ✓ count + punch | ✓ ₹ figure is hero by 0.6s | |
| 1 | Dock | ✓ noir dock, chips, no plate | ✓ one pull | ✓ Jio chip + "New No. 1" | |
| 2 | FieldFigure | ✓ cells field = golden G5 | ✓ one punch, counts settle | ✓ one figure per step | |
| 3 | EntityCard | ✓ | ✓ | ✓ RIL | |
| 4 | SearchToChart | ✓ | ✓ morph only, no pumping | ✓ caption tight under the card, as in golden | minor 1 |
| 5 | PhotoHero | ✓ | ✓ | ✓ Jio mark | |
| 6 | HeadlineProof | ✓ | ✓ | ✓ headline + tag | minor 2 |
| 7 | EndBrand | ✓ | ✓ | ✓ | |

v1 check: caption plates ✓ none · stacked clutter ✓ none · template labels ✓ none · hero figure in the first second ✓.

## Minor notes (no fix required)
1. shot 4 (SearchToChart), 19.3–20.0s: the play cue sits right under the card edge with no gap. This matches golden spacing; carry the loop-1 ENGINE request (keep the card bottom above the play-cue top) as editor polish.
2. shot 6 (HeadlineProof), 25–26s: the lime italic "Retail" caption is heavier than the lime "Opens 21 Oct" tag. Two lime accents compete for a moment, but the headline card stays the subject.

## Fixes
None.
