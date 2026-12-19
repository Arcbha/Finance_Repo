# critic p2 2/2 · spacex-earnings · PASS

**Verdict: PASS** · 0 blockers · 0 fixes · 2 minor notes.
All four p2-1 fixes have landed. The middle of the reel now belongs to this story's own world rather than the house template. Every machine check is ✓: own share 60%, no stale cards, Freshness 0.4, B-roll 27%, longest gap 1.39 s.

## Figures in the three reel-local shots (checked in frames against prices.json)
| shot | on screen | data | ✓ |
|---|---|---|---|
| NextDayClock @11.6 s | −13.6% · "close $125.33 → $108.27" | SPCX_Q2 125.33 → 108.27 = −13.61% · Q2_REACTION −13.6 | ✓ |
| GoNoGo @18.0 s | SpaceX −8.1% NO-GO | SPCX 160.95 (12 Jun) → 147.96 (19 Oct) = −8.07% | ✓ |
| GoNoGo @18.0 s | Nasdaq +2.1% GO | ^IXIC 25888.84 → 26430.89 = +2.09% | ✓ |
| StarlinkTrain @23.3 s | $4.3 bn · "+66% YoY" chip | STARLINK_REV 4.3 · STARLINK_GROWTH 66 | ✓ |
| FieldFigure @27.4 s | $18.4 bn | CAPEX 18.4 | ✓ (machine) |
Spoken matches screen in every case ("thirteen point six", "eight point one", "two point one", "4.3 billion", "sixty-six").

## Viewer pass (Netflix, not Discovery)
- **0–3 s: stays.** The Trajectory flight path, with −34.4% landing over the Earth limb.
- **3–10 s: stays.** The whip into the Mint headline with Musk, then the launch-night photo and the mission clock.
- **10–20 s: stays now.** Before, this was the swipe zone. Now it runs: the clock flips to "T+1 DAY · 5 AUG CLOSE", the Nasdaq photo, the GO/NO-GO poll (red lamp, then green lamp), the dish and sats cutaway. Each beat is a new device, and none of it is a stock card.
- **20–31 s: stays.** The Starlink train stretches past its ghost run, then the lime starlink-shells field, the dish and data-centre photos, and EndBrand.
- **Swipe moment:** none found. The weakest stretch is 15.7–18 s: the events rail plus a static console, saved by the green GO lamp landing on "two point one".
- **Pattern breaks:** every 2–4 s. ✓
- **Freshness:** shot order 0.4 vs jio-ipo-mix. It does not re-skin an earlier reel.

## Novelty and stagnation
- next-day-clock, go-no-go-poll and starlink-train all read as new on screen and on-story. They rhyme with the webcast/telemetry world (T+ clock, mission poll, satellite train) instead of sitting on top of it.
- No library card covers the middle any more. The only stock shots are HeadlineProof, FieldFigure and EndBrand, which are bookends and proof, not templates repeated across reels.
- The telemetry scramble locks in about 5 frames (~0.17 s, checked on "next" at 10.9–11.1 s). At speed it reads as a lock-in, not a typo.

## Per shot
| # | shot | same material? | same calm? | one subject? |
|---|---|---|---|---|
| 0 | Trajectory (local) | ✓ | ✓ | ✓ −34.4% |
| 1 | HeadlineProof | ✓ | ✓ whip, one highlight | ✓ |
| 2 | NextDayClock (local) | ✓ Inter, thin rule, no plate | ✓ clock run, then one readout | ✓ −13.6% hero; clock is secondary |
| 3 | GoNoGo (local) | ✓ | ✓ rows poll in turn | ✓ active row is the hero; same size used for both rows, never both at full weight |
| 4 | StarlinkTrain (local) | ✓ | ✓ one stretch on "sixty-six" | ✓ $4.3 bn; the growth chip is now a small label at the train head (early-chip duplicate fixed) |
| 5 | FieldFigure + starlink-shells | ✓ | ✓ | ✓ $18.4 bn |
| 6 | EndBrand | ✓ | ✓ sweep | ✓ |

v1 failures: no caption plates, no stacked clutter, no template labels, hero figure in the first second. ✓

## Fixes
None.

## Minor notes (not blocking)
1. SHOT: GoNoGo · the Nasdaq row shows a small grey placeholder dash before it is polled (~15.5 s). Hide the value until `row2`, or show "STBY" only (the lamp already says it). Also make the `strike` rule on the SpaceX row visible at 1080 px: at 18.1 s the row dims but the strike line is hard to see.
2. Captions `events` (cues 4–5): function words ("the", "up") get their own dot and T+ stamp. Merge them into the next word's dot so the rail has fewer, weightier stops.

Timing runs on the estimated take. Re-check the anchors (`value`, `row1`/`row2`, `grow`) after the voice.
