# critic 1/2 · jio-ipo-subtitle · FIX · 3 blockers · 3 fixes

Judged as a subtitle-led variant (theme ember, captions play, ghosts, camera moves), using golden v3's material and calm as the floor. Preview timing is estimated, so word landings are judged only roughly.

## Machine checks: what causes each blocker
- ✗ **Figure mismatch.** Shot 2 (StatCard) puts ₹27,870 Cr (Hyundai) on screen at 8.84s. The voice only says "Hyundai's 2024 record", so the shot's hero figure is never spoken. The anchor word is "Hyundai's"/"2024", not a figure.
- ✗ **Gap 2.18s from 7.74s.** Shot 2 has only an `in` anchor (word:breaks, 7.74s). Nothing new happens over "Hyundai's 2024 record" until the next cue at 9.92s. "Hyundai's" (8.20s), "2024" (8.79s) and "record." (9.12s) should each land an event.
- ✗ **Mean motion 1.28 (target 2.0–4.0).** The cream canvas is low-contrast, and the colour field appears only in shots 0 and 8. The 2.4s push at 0.08 adds almost no frame-to-frame change. The camera budget needs a high-energy move at a shot change, plus one more punch in the long 12–19s stretch, which has no moves.

## Per shot (left: golden, right: this)
| # | Shot | Same material? | Same calm? | One subject? |
|---|------|----------------|------------|--------------|
| 0 | OpeningFigure | ✓ ember field, Inter, no plates | ✓ one count-up | ✓ figure lands at 1.0s. Minor: the hero numeral is much smaller than golden's |
| 1 | PhotoHero (Jio logo) | ✓ | ✓ | ✓ logo + label |
| 2 | StatCard (Hyundai) | ✓ | ✗ idle 7.74→9.92s | ✗ hero figure is unspoken (₹27,870 Cr) |
| 3 | StatCard 2.9% | ✓ | ✓ pull on "just" | ✓ |
| 4 | NumberStack | ✓ | ✓ | ✓ (₹0 mid-count is estimated timing, ignored) |
| 5 | EntityCard RIL | ✓ | ✓ | ✓ |
| 6 | SearchToChart | ✓ matches golden | ✓ | ✓ |
| 7 | HeadlineProof | ✓ | ✗ the push at 8% drives the card into the right edge, with a sliver of another element showing at 26.2s | ✗ the edge bleed takes the eye off the highlight |
| 8 | EndBrand | ✓ | ✓ | ✓ |

v1 failures: none. No caption plates, no stacked clutter, no template labels, and a hero figure in the first second (1.0s).

## Fixes
- shot 2 (StatCard) · swap to the existing type EntityCard with `in` focusPull kept: props → {"letters": "Hyundai", "sub": "Hyundai Motor India · 2024", "tag": "Previous record"}; anchors → {"in": "word:breaks", "letters": "word:Hyundai's", "sub": "word:2024", "tag": "word:record."} · because the figure check (spoken = screen) fails and the 2.18s gap is over the limit. Typing the name on the voice puts events at 8.20s, 8.79s and 9.12s, and mirrors golden's StatCard→EntityCard pair. (If shot types can't be swapped: ENGINE: the editor adds the figure to the script, "It breaks Hyundai's {₹27,870 Cr|27,870 crore rupee} record", then re-estimate.)
- reel · moves[2] {"kind":"push","at":"word:Retail",…} → {"kind":"whip","at":"word:Since","amt":0.6} · because mean motion is 1.28 (<2.0). The whip crosses the EntityCard→SearchToChart change, where the script turns to price. Removing the push also stops shot 7's HeadlineProof card from bleeding off the right edge.
- reel · moves → append {"kind":"punch","at":"word:own","amt":0.12,"dur":0.9} · because mean motion is 1.28. The 12–19s stretch has no move, and "own" is the line's emphasised word (tag lands on it). That makes 4 moves in total, which is under the max of 8.

## Minor note (not blocking)
- shot 0 (OpeningFigure): the hero numeral reads small next to the serif caption word "wants". Check again after the voice. If it still competes, ENGINE: a larger hero size for OpeningFigure in play mode.
