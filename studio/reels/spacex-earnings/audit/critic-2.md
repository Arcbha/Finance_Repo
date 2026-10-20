# critic 2/2 · spacex-earnings · ESCALATE

**Verdict: ESCALATE**: 1 blocker (machine) · 1 fix · 2 minor notes. All 5 loop-1 fixes landed. The only thing left is a one-line B-roll retime. There is no craft blocker.

## Viewer pass (Netflix, not Discovery)
- **0–3 s: stays.** The flight path rises and falls, and −34.4% now sits whole inside the frame (x ≥ 112, 210 px) on "thirty-four". The hero figure lands in the first 1.3 s.
- **3–10 s: stays.** The whip goes into the Mint headline with Musk's face lifted from it, then the launch-night photo on "Last time". The StatCard now builds under the photo, with no flash-back of the headline card.
- **10–20 s: stays.** −13.6% lands with the punch on "six". The Nasdaq photo holds 12.24 → 14.06, and the chart takes over on "eight" with −8.1% → +2.1%. Then dish-launch → satellites on "Starlink". The 13.7 s hole is closed.
- **20–31 s: one soft spot at 27.5–29.1 s.** The $18.4 bn lime field holds clean through "mostly on AI" (T2 is now respected). Then the dish photo sits alone, with only the slow push, for 1.62 s before the data centre arrives on "data". This is the one place a thumb could move, though it's under 2 s and the question is still being spoken. I would not swipe.
- **Pattern breaks:** every 2–4 s across the reel (whip, photo, card, photo, chart, photos, stack, colour field, photos, end).
- **Freshness:** 0.5 vs jio-ipo-subtitle, plus a reel-own Trajectory. It is a fresh idea (T1, T5).

## Machine checks → cause
| ✗ check | cause in the shot list |
|---|---|
| Longest gap 1.62 s from 27.48 s | broll[3] images = dish at word:Can (27.48) and data centre at word:data (29.10). Nothing lands while "the dish pay for the" is spoken. `moves` is already at the T4 ceiling of 6, so the fix is a retime, not a new move. |

## Per shot
| # | shot | same material? | same calm? | one subject? |
|---|---|---|---|---|
| 0 | Trajectory (local) | ✓ noir, Inter, no plates | ✓ figure now enters inside frame | ✓ −34.4% |
| 1 | HeadlineProof | ✓ headline + face cutout, light chips | ✓ whip, one highlight | ✓ |
| 2 | StatCard | ✓ | ✓ focusPull finishes under the photo; punch on "six" | ✓ single card |
| 3 | SearchToChart | ✓ | ✓ bar1 on "eight", toggle, bar2 | ✓ |
| 4 | NumberStack | ✓ | ✓ | ~ the row-1 "+66.0% YoY" chip shows before "sixty-six" and duplicates row 2 (minor, carried from loop 1) |
| 5 | FieldFigure | ✓ lime field, light weight | ✓ pull on the figure, no cover | ✓ |
| 6 | EndBrand | ✓ | ✓ sweep | ✓ |

v1 failures: no caption plates, no stacked clutter, no template labels, and a hero figure in the first second. ✓

## Fixes
- broll[3] · at → ["word:Can", "word:for"] · because the longest gap is 1.62 s ✗ (target ≤ 1.5 s). The events become 27.48 → 28.59 → 29.88 (EndBrand), so the gaps are 1.10 s and 1.30 s. The dish holds over "Can the dish pay", and the data centre arrives on "for the data centre". The B-roll share is unchanged (27%).

Minor (not fixes): NumberStack shows the row-1 growth chip early, duplicating row 2. Timing runs on the estimated take, so re-check the 27–30 s gap after the voice.

## Left for the editor
- Apply the single broll[3] retime above, re-run style-audit and confirm the gap is ≤ 1.5 s. No other blockers.
