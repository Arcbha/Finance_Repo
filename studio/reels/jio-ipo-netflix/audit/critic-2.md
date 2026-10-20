# critic 2/2 · jio-ipo-netflix · ESCALATE

1 blocker (machine) · 2 fixes. Preview on estimated timing; word landings judged roughly.
All 4 loop-1 fixes landed: hard cut gone (0), display-size check clean, 3 pushes in. One check is still short: mean motion 1.93 against a floor of 2.0, with 20.7% still frames. The gap is 0.07, so two calm pushes should close it. Under the loop rule, a remaining blocker means ESCALATE: the editor applies the 2 fixes and re-runs style-audit. A third critic loop isn't needed if the check then passes.

## Viewer first ("Netflix, not Discovery")
- **3 s: stays.** ₹30,213 counts up from 0.35 s with "Cr" now inline at label size, so one hero lands in the first second. Weak spot: after the count ends (1.54 s), LotWall holds with only caption text changing until 3.99, with no camera event for 2.45 s.
- **10 s: stays.** focusPull 3.99 → push → focusPull 6.38 → punch 7.94 → whip 8.75. The 2.9% sliver is still the best idea in the reel. Sliver then holds 9.6 to 11.16 with no camera move after its whip.
- **20 s: stays.** The loop-1 swipe point is fixed: LotTicket now gets a push at 12.77 and a punch at 16.60, and MoveSplit pushes from 17.39.
- **Pattern breaks:** 0 / 3.99 / 6.38 / 7.94 / 8.75 / 11.16 / 12.77 / 16.60 / 17.39 / 21.68 / 23.16 / 26.40. The longest stretch is 4.4 s, so every break is inside the 3–5 s rule.
- **Swipe moment:** none hard. The softest moment is about 19–20 s: MoveSplit is the fifth tile-column picture, with one bar on a mostly empty card.
- **Freshness 0.25:** a fresh idea, not a re-skin.

## Machine checks
| ✗ check | shot-list cause |
| --- | --- |
| Mean motion 1.93 (2.0–4.0), 20.7% still | Two holds still have no camera move: LotWall 1.54–3.99 (after the count-up ends) and Sliver 9.20–11.16 (after the entry whip). Every other content shot now has a move. |

## Per shot
| # | Shot | Same material? | Same calm? | One subject? |
| --- | --- | --- | --- | --- |
| 0 | LotWall | ✓ ember tile field, the colour-field equivalent of golden's grid | ✗ (soft) count-up, then 2.45 s with no move | ✓ "Cr" now inline and small; one hero |
| 1 | HeadlineProof | ✓ golden's device: paper card, highlight, source | ✓ one push | ✓ the headline |
| 2 | RecordTowers | ✓ flat tiles, small labels, no plates | ✓ builds from empty; cut cleared | ✓ the Jio tower outgrowing Hyundai |
| 3 | Sliver | ✓ | ✗ (soft) whip in, then a static hold from 9.6 to 11.16 | ✓ 2.9% and its sliver |
| 4 | LotTicket | ✓ white card, soft shadow | ✓ push, then punch at the stamp | ✓ the ticket; stamp is secondary |
| 5 | MoveSplit | ✓ | ✓ one push | ✓ two bars; verdict still reads for only 0.57 s |
| 6 | BidWeek | ✓ | ✓ push at Retail | ✓ just about: the dark 19 plus the orange 21, pill, bracket and lot chip are at the clutter limit |
| 7 | EndBrand | ✓ golden layout, ember field | ✓ sweep | ✓ |

v1 failures: no caption plates ✓ · no stacked clutter ✓ · no template labels beyond golden's small caps ✓ · hero figure in the first second ✓.

## Fixes
- reel · moves → add `{"kind":"push","at":"word:Jio","amt":0.06,"dur":1.9}` (resolves to 1.99 s and ends 3.89, before the focusPull at 3.99) · because Mean frame-to-frame motion ✗ 1.93: LotWall has no camera move after its count-up
- reel · moves → add `{"kind":"push","at":"word:sells","amt":0.05,"dur":1.8}` (9.20 → 11.00, clear of the whip at 11.16) · because Mean frame-to-frame motion ✗ 1.93: Sliver holds after its entry whip

Editor fallback if motion is still under 2.0 after both pushes: raise the existing `word:India's`, `word:13,428` and `word:Since` pushes from amt 0.05 to 0.07. Leave durations unchanged.

## Minor notes (not blocking)
- MoveSplit verdict is on screen for 0.57 s before BidWeek. Re-check after the voice take; if it stays under 0.8 s, set `anchors.verdict` → "end:1.2".
- 5 of 6 content shots share the tile vocabulary, and there is no B-roll. It's coherent for this reel. For the next ember or Jio reel, the editor should ask for a non-tile device or a B-roll cutaway mid-reel.
