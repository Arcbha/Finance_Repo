# critic 2/2 · jio-ipo · PASS · 0 blockers · 1 fix (optional)

This is a preview on estimated timing; I ignored the stamp and judged word landings only roughly. Sources: the sheet, plus frames I pulled from renders/jio-ipo.mp4 at 0.5, 1.0, 2.3, 3.5, 5.6, 7.2, 8.5, 8.8, 9.1, 9.3, 9.5, 9.7, 9.9, 10.1, 10.5, 10.6 (full-res crop), 11.0, 11.5, 11.9, 12.4, 12.6 (crop), 12.8, 13.2, 13.5, 13.6, 13.7, 13.85, 13.9, 13.95, 14.05, 14.15, 14.25, 14.3, 14.4, 14.6, 15.2, 16.0, 16.3, 16.7, 17.0, 17.2, 17.35, 17.5, 17.8, 18.2, 18.6, 19.0, 19.4, 20.0, 21.0, 21.8, 22.6, 24.0, 25.3, 26.5 and 27.6 s.

## Machine checks
- ✓ All checks pass. Mean motion is 2.23 (golden 2.32), up from 1.03 in loop 1, so the loop-1 blocker is cleared. Pan 6.9%, reversals 0.21/s, 0 cuts, Inter only, max weight 600, minimum text 20px, one display size per frame.
- ✓ Figures 6/6. The StatCard "2.8% while 2.9% is spoken" problem is gone: FieldFigure's 2.9% is now an anchored, checked figure.
- ⚠ The longest gap is **1.50 s, exactly at the limit** (EntityCard, `sub` 15.05 → `tag` 16.55). Recheck it after the paid take.

## FieldFigure and its hand-offs (9.44–13.97 s)
- **In (Dock → field, focusPull at "just" 9.44):**
  - A clean blue wash over the dock; the field is fully up by 9.7.
  - The empty field with "On sale" holds about 0.45 s before 2.9% counts on "2.9%". That is acceptable.
  - No hard cut and no double subject.
- **Inside:**
  - Three count-ups on "2.9%" / "12" / "13,428", one at a time, one hero size, one label above.
  - The grid's cell size steps down on each figure (large cells at 10.5, small at 13.x). That is the golden G5 move: deep blue, rounded-square grid, radial glow, light-weight white numeral, faint sub.
  - Calm: each step is one deliberate move, and the field never stacks two figures.
- **Out (field → RIL card, focusPull at "R-I-L" 13.97):**
  - For about 0.15 s (14.05–14.15) the blurred white card rises over a still-legible ₹13,428. This is transitional, not a second subject.
  - The RIL card is settled by 14.4.
  - Keeping focusPull here is right. Loop 1's `in: morph` fix was for a card-to-card hand-off, which no longer exists, so withdrawing it is correct.
- **Minor:**
  - Step 3's sub "12 × ₹1,119" fades in at about 13.6 and is blurred away by 14.05. That is a flash of about 0.4 s.
  - It also repeats the ₹1,119 that step 2's sub already showed ("at ₹1,119, top of the band").
  - ₹13,428 already says it; see fix 1.

## Per shot

| # | Shot | Time | Same material? | Same calm? | One subject? |
|---|---|---|---|---|---|
| 0 | OpeningFigure | 0–2.0 | ✓ golden blue field, Inter, light white numeral | ✓ one count-up. At 0.5 s the oversize title and number are mid-scale and clip the frame edges; same as golden's entry scale, accepted | ✓ ₹30,213 Cr |
| 1 | PhotoHero (Jio mark) | 2.0–3.9 | ✓ light ground, plain mark, no plate | ✓ mark, then label | ✓ |
| 2 | Dock | 3.9–9.4 | ✓ matches golden dock and bar | ✓ newcomer, squeeze, metric, drain on words | ✓ Jio slot |
| 3 | FieldFigure | 9.4–14.0 | ✓ matches golden 9–14 s G5 field (blue, moving grid, light numeral, faint sub) | ✓ three single count-ups, grid tightens per step | ✓ one figure at a time; step 3 sub flash is minor (fix 1) |
| 4 | EntityCard "RIL" | 14.0–17.2 | ✓ | ✓ quiet but no longer the idle stretch of loop 1; gap 1.50 s at the limit | ✓ |
| 5 | SearchToChart | 17.2–21.6 | ✓ golden search → bars → toggle → verdict | ✓ the card morphs into the search bar at 17.2–17.5. The query types from "Since" (R at 17.5, "RIL vs Nifty" at 18.2), so the empty-bar idle from loop 1 is gone | ✓ |
| 6 | HeadlineProof | 21.6–26.4 | ✓ Mint clipping, chips, highlight | ✓ | ✓ |
| 7 | EndBrand | 26.4–28.0 | ✓ matches golden | ✓ sweep | ✓ |

Colour rhythm now matches golden: blue → light → **blue field (mid)** → light → blue end.

v1 failures (`contrast-v1-vs-v3.jpg`):
- No caption plates ✓
- No stacked clutter ✓
- No template labels ✓
- Hero figure in the first second ✓

## Fixes
- shot 3 (FieldFigure) · props.steps[2].sub → "" (or omit the field) · because of the one-subject / calm rule: the sub flashes for about 0.4 s before the hand-out and repeats step 2's ₹1,119. *Optional; this does not block PASS.*

## Notes for the voice pass (not builder fixes)
- EntityCard's 15.05 → 16.55 gap sits exactly at 1.5 s. If the real take stretches "get … rupee", it fails. The first lever is to pull `anchors.tag` earlier, onto the spoken figure ("2,500").
