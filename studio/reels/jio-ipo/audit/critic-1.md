# critic 1/2 · jio-ipo · FIX · 1 blocker · 3 fixes

Preview on estimated timing (stamp ignored). Word landings were judged only roughly.

## Machine checks
- ✗ **Mean frame-to-frame motion 1.03 (target 2.0–4.0, golden 2.32).** This is the only blocker.
  - My own re-measure of the render (gray, 270×480, |Δ| per frame) gives 0.97 for this reel and 2.09 for golden v3. The scale matches, so I can compare the two section by section.
  - **Main cause: the reel has no mid-reel blue field.** Golden alternates blue (0–3 s) → light (3–9) → **blue field with a moving grid (9–14)** → light (14–27) → blue end. That 9–15 s section, with its two colour swaps and the grid move, supplies about 31 of golden's 60 motion-seconds, roughly half its mean. Without it, golden would sit near 1.0, which is exactly where this reel sits.
  - This reel goes light from 2.0 s to 26.4 s without a break: seven card shots in a row.
  - **Secondary cause: the light-section cards are idle.** Mean per shot (golden's light section averages ~0.75):
    - Dock 0.33
    - StatCard 0.34
    - NumberStack 0.38
    - **EntityCard 0.16, with 88% still frames.** No measured content event between 14.30 s and 17.37 s. The `sub` and `tag` anchors fire, but they are small grey/blue text, so the frame barely changes.
    - SearchToChart 0.98. The empty search bar idles from 17.2 to 18.6 s (0.06–0.17).
    - HeadlineProof 0.58
  - Builder-level anchor and transition fixes can only add about +0.1 to the mean. **The blocker clears only with the ENGINE request below** (a new shot, which goes to the editor).
- ✓ Pan 4.9%, reversals 0.21/s. Calm is not the issue; if anything the reel is too still (45.8% still frames vs golden ~33%).
- ✓ Gap ≤ 1.5 s (anchor-based). The measured-event gap is 3.07 s, though (14.30 → 17.37, EntityCard), which confirms the idle shot.
- ✓ Figures: 5/5 match. The StatCard "2.9%" is not among the checked figures (it has no value anchor). At 10.3 s it still reads 2.8% after "2.9%" has been spoken. This is folded into the ENGINE request.

## Per shot (sheet + frames pulled from renders/jio-ipo.mp4 at 0.5, 1.7, 2.3, 3.6, 4.6, 5.8, 7.0, 8.4, 8.9, 9.3, 10.8, 11.5, 12.2, 13.8, 14.6, 15.6, 16.9, 17.6, 18.2, 19.0, 20.6, 21.3, 23.2, 25.9 s)

| # | Shot | Time | Same material? | Same calm? | One subject? | Motion |
|---|---|---|---|---|---|---|
| 0 | OpeningFigure | 0–2.0 | ✓ golden blue field, Inter, white type | ✓ one count-up. Minor: at 0.5 s the title and number are mid-scale and clip both frame edges | ✓ ₹30,213 Cr is the hero by 0.35 s | 1.63 |
| 1 | PhotoHero (Jio logo) | 2.0–3.9 | ✓ light ground, plain mark, no plate | ✓ logo, then label | ✓ logo | 2.68 (blue→light swap); static after 2.5 s |
| 2 | Dock | 3.9–9.4 | ✓ matches golden dock + bar | ✓ newcomer, tag, bar, drain on words | ✓ Jio slot | 0.33; flat 8.9–9.4 |
| 3 | StatCard "On sale 2.9%" | 9.4–10.9 | ✓ card matches golden | ✓ single entry | ✓ | 0.34; count not tied to the spoken figure |
| 4 | NumberStack | 10.9–14.0 | ✓ | ✓ two rows land on "12" / "13,428" | ✓ | 0.38; empty card 10.9–11.8 |
| 5 | EntityCard "RIL" | 14.0–17.2 | ✓ | ✗ **idle**: sub and tag are tiny text appearances, 88% still | ✓ | **0.16** |
| 6 | SearchToChart | 17.2–21.6 | ✓ same as golden (search, bars, toggle, verdict) | ✓ | ✓ | 0.98; empty bar 17.2–18.0 |
| 7 | HeadlineProof | 21.6–26.4 | ✓ Mint clipping, chips, highlight | ✓ | ✓ | 0.58 |
| 8 | EndBrand | 26.4–28.0 | ✓ matches golden | ✓ | ✓ | 4.78 |

v1 failures (`contrast-v1-vs-v3.jpg`): no caption plates ✓ · no stacked clutter ✓ · no template labels ✓ · hero figure in the first second ✓.

## Fixes (most important first)
- ENGINE: add a mid-reel full-bleed **blue field shot** (golden's 9–14 s "G5" section: blue canvas, layered grid that moves, one white hero figure) to cover shots 3–4, so the reel goes light → blue at "just" (9.44) and blue → light at "R-I-L" (13.97, EntityCard in).
  - Content: hero `figures:JIO_FRESH_STAKE` (2.9%) with sub "of a ₹10.3 lakh Cr company", value anchored to `word:2.9%`; then the lot figures (12 shares, ₹13,428) as field figures on `word:12` / `word:13,428`; the grid tightens on each figure.
  - Alternative: if `shots.json` allows OpeningFigure mid-reel with an `in` transition, the editor can swap shot 3 to OpeningFigure {subject: "On sale", value: figures:JIO_FRESH_STAKE} and drop the card version.
  - Because: mean motion 1.03 < 2.0. Golden draws about half its mean from this section, and the "Yet…" turn is this reel's natural colour change.
- shot 5 (EntityCard) · `in` → `"morph"` · because the NumberStack card → RIL card handoff is card-to-card. Morph carries the geometry, where focusPull blurs in a near-identical white card. Morph adds real motion on "R-I-L" in the reel's most idle shot (0.16, 88% still).
- shot 6 (SearchToChart) · `anchors.query` → `"word:Since"` · because the empty search bar idles 17.2–18.0 s (motion 0.06). Typing from "Since" fills it, as golden types from the first word (golden 16 s).

Note for the editor (not a builder fix): the mean-motion check is fit to one reel and is dominated by full-bleed blue↔light swaps. A cards-only reel cannot reach 2.0 on content moves alone. Keep that in mind at `/consolidate`.
