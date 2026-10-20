# critic 2/2 · jio-ipo-subtitle · ESCALATE · 3 blockers · 5 fixes

This is the final loop, and blockers remain, so the verdict is ESCALATE. The fixes below are still meant for the builder to apply before the editor looks. Judged against the same subtitle-led brief as loop 1 (theme ember, captions play, ghosts, camera moves), with golden v3's material and calm as the floor. Preview timing is estimated, so word landings are judged only roughly. Loop 1's figure and Hyundai-gap blockers are cleared.

## Machine checks: what causes each blocker
- ✗ **Gap 1.96s from 16.94s.** Shot 5 (EntityCard RIL) puts its last event, `tag`, on "own" (16.938). Nothing new happens over "₹2,500 Cr quota" until SearchToChart comes in at 18.897. The spoken figure "2,500" (17.197) has nothing on screen to anchor to, because the card never shows the quota.
- ✗ **Mean motion 1.19 (target 2.0–4.0).** 35% of frames are still. The reel stays on cream cards from 2.6s to 28.1s, and its only full-bleed field is at 0–2.6s and 28.1s+. Golden reaches 2.32 because it runs a full-bleed FieldFigure with the cell texture in mid-reel (9–13s on the golden sheet). This reel has no mid-reel field. The whip at 0.6 and the pull at 0.2 are too small to make up for that.
- ✗ **Safe zone (builder note).** At 17.4s the RIL card's left edge is about 22px from the frame edge. The cause is the punch at "own" (amt 0.12, 16.94–17.84): it scales the left-aligned card outward past the 70px line.

## Per shot (left: golden, right: this)
| # | Shot | Same material? | Same calm? | One subject? |
|---|------|----------------|------------|--------------|
| 0 | OpeningFigure | ✓ ember field, Inter, no plates | ✓ one count-up | ✓ figure from 1.0s. Minor: the numeral is still small next to golden's |
| 1 | PhotoHero (Jio) | ✓ | ✓ | ✓ |
| 2 | EntityCard Hyundai | ✓ | ✓ fixed: events on Hyundai's / 2024 / record | ✓ fixed: no unspoken figure |
| 3 | StatCard 2.9% | ✓ | ✓ pull on "just" | ✓ |
| 4 | NumberStack | ✓ | ✓ | ✓ (₹0 mid-count is estimated timing, ignored) |
| 5 | EntityCard RIL | ✗ the card breaks the safe line at 17.4s | ✗ idle 16.94→18.90s | ✗ the spoken ₹2,500 Cr is never shown, so the card has no hero |
| 6 | SearchToChart | ✓ matches golden | ✓ | ✓ |
| 7 | HeadlineProof | ✓ | ✗ a faint orange "il" still bleeds in at the right edge at 26.2s, even with the push gone. It is the ghost word "Retail" (24.86–28.50) running off-frame | ✗ the edge fragment competes with the highlight |
| 8 | EndBrand | ✓ | ✓ | ✓ |

v1 failures: none. No caption plates, no stacked clutter, no template labels, and a hero figure in the first second.

## Fixes
- shot 5 (EntityCard → FieldFigure) · type → "FieldFigure"; `in` → "sweep"; props → {"subject": "RIL holders' quota", "value": "figures:RIL_QUOTA"}; anchors → {"in": "word:R-I-L-0.3", "subject": "word:holders", "value": "word:2,500", "valueEnd": "end:rupee"} · because of the gap check (events at 15.20 / 15.76 / 17.20 / ~17.9 / 18.90, all ≤1.5s), mean motion (it adds a mid-reel full-bleed field, as golden does at 9–13s), and the safe zone (no card left near the edge). The figure is spoken and in prices.json, so the figure check stays green. If compile rejects these FieldFigure props, keep the EntityCard and set anchors.sub → "word:own" and anchors.tag → "word:quota." (gaps become 1.18 / 1.37 / 0.59s).
- reel · moves[2] whip at word:Since · amt 0.6 → 1.2 · because mean motion is 1.19 (<2.0). This is the top of the allowed range, and it crosses the field→chart change.
- reel · moves[1] pull at word:just · amt 0.2 → 0.4 · because mean motion is 1.19 (<2.0). This is the top of the allowed range.
- reel · moves[3] punch · at "word:own" → "word:2,500" (amt 0.12, dur 0.9 unchanged) · because of the safe zone (the punch on "own" pushes the RIL card to about 22px from the left edge at 17.4s). It now lands with the hero figure.
- reel · captions.ghosts → remove "Retail" (keep EVER with band, and just) · because shot 7 isn't calm and has two subjects: the ghost bleeds off the right edge at 26.2s.

## Left for the editor (ESCALATE)
- Mean motion: even with all five fixes, the ember/play variant may stay under 2.0, because the cream canvas is low-contrast and 6 of 9 shots are cards. If the re-audit is still below 2.0, the editor decides between ENGINE: refit the motion target for light-theme subtitle-led reels, and ENGINE: a second mid-reel field (for example, shot 3 StatCard 2.9% as a FieldFigure step).
- If compile rejects FieldFigure with props subject/value: ENGINE: document the FieldFigure prop schema so the critic can name it literally.
- Minor: shot 0's hero numeral is undersized compared with golden. Re-check after the voice, then decide on ENGINE: a larger OpeningFigure hero in play mode.
