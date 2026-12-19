# critic 1/2 · spacex-earnings · FIX

**Verdict: FIX**: 5 blockers (3 machine, 2 craft) · 5 fixes

## Viewer pass (Netflix, not Discovery)
- **0–3 s: stays.** The Trajectory flight path rises to its apogee and drops, and −34.4% lands on "thirty-four". It is a fresh hook with a hero figure in the first second ($204 → $225 altitude readout). Flaw: the −% figure enters at 330 px from left −40 px, so at 1.5–1.8 s it is clipped at the left frame edge and touches the right edge. A clipped hero figure in the first 2 s reads as a mistake.
- **3–10 s: stays.** HeadlineProof with Musk's face from the headline, then the launch-night photo for "Last time". Good B-roll on the named moment. At 9.45–10.07 the old headline card flashes back behind the StatCard, then vanishes (this is the hard cut at 10.07).
- **10–20 s: swipe risk at 13.7–16.0 s.** The Nasdaq photo is up for only 1.4 s (half of it a blur-in). Then a dark chart card sits with one bar counting for 1.9 s with no new event. This is the moment I'd swipe. The SearchToChart's query and send happen entirely under the photo, so its own device is never seen.
- **20–31 s: stays, but the close is weak.** The lime grid field for $18.4 bn is a good colour-field break. But the data-centre photo covers the figure 0.08 s after it lands (26.21 → 26.29: T2 violation). The same data-centre photo then returns at 29.1 s, which reads as a loop rather than an idea.
- **Pattern breaks:** about every 2–4 s (whip, photo, card, photo, chart, toggle, photos, stack, colour field, photos, end). This is fine once the 13.7 s hole is closed.
- **Freshness:** 0.5 vs jio-ipo-subtitle, plus a reel-own signature (Trajectory). It is a fresh idea, not a re-skin.

## Machine checks → cause
| ✗ check | cause in the shot list |
|---|---|
| Hard cut at 10.07 s | StatCard `in` = word:point (9.53) starts its focusPull only after the launch photo exits (9.43). The HeadlineProof card is exposed under it and torn down at ~10.05. |
| Gap 1.93 s from 13.73 s | SearchToChart bar1 = word:down (13.73) → bar1End = end:percent#1 (15.67). Nothing lands while "eight point one" is spoken. |
| Min text 19.2 px 'vs Nasdaq' | SearchToChart toggle label is drawn at about 20 px, and the card's morph entrance scale takes it below 20. No shot-list field controls it → ENGINE. |

## Per shot
| # | shot | same material? | same calm? | one subject? |
|---|---|---|---|---|
| 0 | Trajectory (local) | ✓ noir, Inter, no plates | ✗ figure enters oversized, off-frame (left −40 px, 330 px) | ✓ the −34.4% |
| 1 | HeadlineProof | ✓ headline + face cutout, light chips | ✓ whip in, one highlight | ✓ |
| 2 | StatCard | ✓ | ✗ previous card flashes back and pops off (hard cut) | ✗ two cards stacked 9.7–10.05 s |
| 3 | SearchToChart | ✓ | ✗ 1.9 s idle after bar1; query/send hidden under photo | ✓ once toggled |
| 4 | NumberStack | ✓ | ✓ | ~ the "+66.0% YoY" chip on row 1 shows before "sixty-six" and duplicates row 2 (minor) |
| 5 | FieldFigure | ✓ lime field, light weight | ✓ pull on the figure | ✗ photo covers the figure 0.08 s after it lands |
| 6 | EndBrand | ✓ | ✓ sweep | ~ the closing caption chips linger over the sweep at 30.2 s (minor) |

v1 failures: no caption plates, no stacked clutter (except the 9.7 s overlap), no template labels, hero figure present in the first second. ✓

## Fixes (most important first)
- shot 2 (StatCard) · anchors.in → "word:fell" · because Hard cuts ✗ at 10.07: the focusPull must finish under the launch photo, so the headline card is never re-exposed. The count then lands on "six percent" as the photo leaves.
- shot 3 (SearchToChart) · broll[1].out → "word:eight"; anchors.bar1 → "word:eight"; anchors.bar1End → "end:one#2" · because the longest gap is 1.93 s ✗ (events become 14.06 → 15.07 → 16.00) and the Nasdaq cutaway grows from 1.4 s to 1.8 s (director note). −8.1% then lands on "one", not after "percent".
- broll[3] · at → ["word:Can", "word:data"]; images → ["assets/photo-dish.jpg", "assets/photo-datacentre.jpg"] · because T2 says never cover a figure as it lands ($18.4 bn holds 26.21 → 27.48 under "mostly on AI" + the AI ghost). It also removes the duplicate data-centre photo, so dish → data centre answers the closing question in order. B-roll stays at about 27%.
- ENGINE: SearchToChart toggle label ('vs Nasdaq') font-size ≥ 22 px at rest, so the morph entrance scale never takes it below 20 px · because Minimum text size ✗ 19.2 px.
- SHOT: Trajectory · figure entrance (line 114): lerp fontSize 250 → 210 (not 330 → 230) and left 112 → 112 (not −40 → 112). Keep the −% inside x 70–887 px on every frame · because the hero figure is clipped at the frame edge at 1.5–1.8 s (one subject / calm; safe zone).

Minor (not fixes): the push at word:Can now stacks on the dish photo entry (amt 0.06; acceptable per T4). NumberStack row-1 growth chip duplicates row 2.
