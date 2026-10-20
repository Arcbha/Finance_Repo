# critic 1/2 · jio-ipo-netflix · FIX

3 blockers (machine) · 4 fixes. Preview on estimated timing; word landings judged roughly.

## Viewer first ("Netflix, not Discovery")
- **3 s: stays.** Ember tile wall with ₹30,213 counting up from 0.35 s is a real hook, and a hero figure lands in the first second. The second-size "Cr" weakens it.
- **10 s: stays.** HeadlineProof (3.99), then RecordTowers (6.38), then Sliver (8.75): a new picture every ~2.4 s, and the 2.9% sliver is the best idea in the reel.
- **20 s: at risk.** **Swipe point is about 14 s.** LotTicket holds 11.16 to 17.39 (6.2 s). After ₹13,428 lands at 12.8 the card sits with no camera event until the quota punch at 16.6. That is 5.4 s without a pattern break, while the voice changes subject to RIL holders.
- Pattern breaks: every 2.4 to 4.7 s, except the 5.4 s LotTicket stretch. Freshness 0.25 against jio-ipo-mix: a fresh idea, not a re-skin.
- Caution: 5 of 6 content shots use the same tile vocabulary, and there is no B-roll (rate-limited). The device is coherent, but by MoveSplit (another tile column) it starts to feel samey. Pushes (fixes 3 and 4) carry the variation for now.

## Machine checks
| ✗ check | shot-list cause |
| --- | --- |
| Hard cut at 6.4 s | Shot 2 RecordTowers enters at 6.376 (focusPull). The focusPull into the paper card at 3.99 did not register as a cut, so the likely cause is RecordTowers' first frame arriving already built (grey tower and labels). That frame-one jump reads as a cut. |
| Mean motion 1.85 (2.0–4.0), 28.6% still frames | Long holds with no camera event: HeadlineProof 3.99–6.38 and MoveSplit 17.39–21.68 have no move, and LotTicket has none between 11.16 and 16.60. |
| Two display sizes at 0.5 s: '₹20,676' + 'Cr' | LotWall sets the unit "Cr" as a second line at display size (still true at 2.4 s on the sheet). |

## Per shot
| # | Shot | Same material? | Same calm? | One subject? |
| --- | --- | --- | --- | --- |
| 0 | LotWall | ✓ colour field and tile grid, the ember version of golden's blue grid field | ✓ one count-up | ✗ "Cr" is a second hero size |
| 1 | HeadlineProof | ✓ golden's own device, paper card, highlight, source | ✓ | ✓ the headline |
| 2 | RecordTowers | ✓ flat tiles, small labels, no plates | ✗ entry reads as a hard cut at 6.4 | ✓ the orange tower outgrowing the grey one |
| 3 | Sliver | ✓ | ✓ one reveal (dense grid, but the density is the point) | ✓ 2.9% and its sliver |
| 4 | LotTicket | ✓ white card, soft shadow | ✗ 5.4 s with no event before the punch | ✓ just about (ticket is the subject; the quota stamp is a second idea riding on it) |
| 5 | MoveSplit | ✓ | ✓ | ✓ two bars. Note: verdict lands at 21.11 and the shot leaves at 21.68, only 0.57 s to read |
| 6 | BidWeek | ✓ | ✓ push at Retail | ✓ the calendar (pill, bracket and lot chip sit at the limit of clutter) |
| 7 | EndBrand | ✓ golden layout, ember field | ✓ sweep | ✓ |

v1 failures: no caption plates ✓ · no stacked clutter ✓ · no template labels beyond golden's small caps ✓ · hero figure in the first second ✓.

## Fixes
- SHOT: RecordTowers · the frame at `in` (6.38 s) must open near-empty (baseline rule and tower labels only). Grey Hyundai tiles build up in rows from the baseline over ≥0.4 s starting at `in`, and the Jio tower builds from `rise`. Never a fully built tower on frame one · because Hard cuts ✗ 1 at 6.4
- SHOT: LotWall · set the unit "Cr" at label size (≤64 px, secondary tier) on the number's baseline, inline after the figure, not as a second display line. "₹30,213" during its count-up must be the only text ≥140 px in every frame from 0 to 4 s · because One display size per frame ✗ (0.5 s '₹20,676' + 'Cr')
- reel · moves → add `{"kind":"push","at":"word:India's","amt":0.05,"dur":2.3}` and `{"kind":"push","at":"word:Since","amt":0.05,"dur":3.6}` · because Mean frame-to-frame motion ✗ 1.85 (28.6% still); HeadlineProof and MoveSplit have no camera move
- reel · moves → add `{"kind":"push","at":"word:13,428","amt":0.05,"dur":3.0}` (ends 15.77, clear of the quota punch at 16.60) · because of the pattern break every 3–5 s: LotTicket runs 11.16 to 16.60 with no camera event (5.4 s), the swipe point

## Minor notes (not blocking)
- MoveSplit verdict is on screen for 0.57 s before BidWeek. Re-check after the voice take; if it stays under 0.8 s, move `anchors.verdict` to "end:1.2".
- If the RecordTowers SHOT change does not clear the cut, the builder fallback is shot 2 `in` → "sweep" (it is currently the second focusPull in a row).
