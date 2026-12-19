# critic 1/2 · jio-ipo-mix · FIX · 3 blockers · 5 fixes

Judged as a mix of the reference library (paper / ink / marigold, play captions, 2 ghosts, 4 camera moves), not as a golden copy. The preview stamp is ignored and timing is judged roughly.

## Machine checks
- ✗ Mean motion 1.84 (target 2.0–4.0). Cause: only about 5.9 s of the reel is full-bleed (opener 0–1.9, field 8.75–11.06, end 26.9–28.6). Golden has about 8.5 s (0–3, 9–13, 27–28). Every other shot is a still card on paper, and the 0-duration whip at "Yet" adds almost nothing. The fix is to keep the field running through the lot figures (NumberStack 11.06–13.97, on a still card today) and to stretch the push at "Retail" over the PhotoHero tail.
- All other checks pass (gap 1.49 s, borderline, at 17.86 s; figures match).

## Per shot (frames 5.6 / 6.1 / 10.6 / 11.9 / 13.4 / 15.0 / 17.4 / 23.0 / 24.5 / 26.4 checked as well as the sheet)
| # | Shot | Same material? | Same calm? | One subject? |
|---|------|----------------|------------|--------------|
| 0 | OpeningFigure | ✓ marigold full-bleed, light Inter oversize numeral | ✓ one count-up | ✓ (minor: grey "₹30,213 Cr." caption is faint on marigold) |
| 1 | HeadlineProof | ✓ newsprint card, small tags | ✓ focusPull, one highlight | ✓ |
| 2 | Dock | ✗ the EVER ghost **band** is a full-width marigold strip with the caption "India's biggest IPO, EVER." sitting on it. It reads as a v1 caption plate (same finding as the camera variant) | ✗ punch 0.14 + band + ghost land on one word, and the punch pushes the Dock off frame-left ("Paytm" pill clipped at 5.6–6.1 s) | ✗ Dock vs giant EVER vs italic "biggest" |
| 3 | FieldFigure | ✓ marigold grid, one light numeral | ✓ sweep | ✓ |
| 4 | NumberStack | ✓ | ✓ count-up + pull | ✓, but a still card in the stretch where the reel needs sustained motion |
| 5 | EntityCard | ✓ | ✓ (very still: card is empty 14.0–15.7) | ✓ |
| 6 | SearchToChart | ✓ | ✓ | ✓ |
| 7 | PhotoHero | ✓ logo disc on paper | ✗ ghost renders doubled ("RETARETAIL") at 24.5 s during the push | ✗ "Retail" three times at once: ghost RETAIL + label "Retail · 21–23 Oct" + caption accent *Retail* (v1 stacked clutter) |
| 8 | EndBrand | ✓ | ✓ | ✓ |

v1 check: no template labels. The hero figure is up in the first second. Caption plate: yes (EVER band, shot 2). Stacked clutter: yes (shot 7).

## Fixes
- shot 4 (NumberStack) · remove the shot, and shot 3 (FieldFigure) · props.steps → [{"label":"The slice on sale","value":"figures:JIO_FRESH_STAKE","sub":"of a ₹10.3 lakh Cr company"},{"label":"One lot","value":"figures:LOT","sub":"at ₹1,119, top of the band"},{"label":"Minimum bid","value":"figures:MIN_BID","sub":"one lot, 12 shares"}] · anchors.values → ["word:2.9%","word:12","word:13,428"] · anchors.valuesEnd → ["end:2.9%","end:shares","end:rupees"] · because mean motion 1.84 < 2.0: the full-bleed field plus counting figures runs 8.75–13.97 instead of handing off to a still card (check the still at 13.4 s: ₹13,428 must sit inside the safe width)
- moves[3] (push @ word:Retail) · dur 2.0 → 3.2 · because mean motion: one long, slow move over PhotoHero's 4.3 s tail (ends just before EndBrand at 26.87)
- captions.ghosts[0] (EVER) · band true → false · because a ghost band under its own caption word reads as a v1 caption plate (contrast-v1-vs-v3)
- moves[0] (punch @ word:EVER) · amt 0.14 → 0.06 · because the punch clips the Dock off frame-left at 5.6–6.1 s (safe zone, one deliberate move)
- shot 7 (PhotoHero) · props.label → "21–23 Oct" · because "Retail" is on screen three times (ghost + label + caption accent); one subject

ENGINE (to the editor, not the builder): the PhotoHero ghost "RETAIL" draws twice, overlapping ("RETARETAIL"), at 24.5 s while the push runs. Check the ghost's slide-in under a camera push.
