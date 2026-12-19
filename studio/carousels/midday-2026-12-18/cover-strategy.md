# Cover strategy — midday-2026-12-18 (Kotak Mahindra Bank × IndusInd Bank)

Poster-artist (Opus) → Sol. Opus made no pixels. Sol generates all art with `engine/seedream.py` and renders.

## Literal event (market desk)
On 18 Dec 2026, India's central bank, the RBI, approved Kotak Mahindra Bank's application to hold up to 9.99% of IndusInd Bank's
capital or voting rights. The approval lasts one year from the letter. If the stake falls below 5%, Kotak needs a fresh approval.
The letter names no price, no share count and no date. Nothing has been bought yet. Shares affected: IndusInd Bank and Kotak Mahindra Bank.
No price rows: NSE and Yahoo prices could not be verified (notes F8 and F10). Slide 2 carries no marketMoves and shows no index or stock price.

## Leader face (§7h)
**Uday Kotak**, founder and non-executive director of Kotak Mahindra Bank, appears on **cover c** and on **slide 5** under both options.
Use a real frontal press photo from any source. Upscale it ×4, remove watermarks and log the source URL in notes.md. Treat it as a
riso duotone in ink and cobalt, never as AI likeness. Ashok Vaswani, Kotak's MD and CEO (S3), is the fallback face only if no usable
frontal Uday Kotak photo exists. Recorded as `leaderFace` in carousel.json.

## Cover words (both options; the words are typeset by the renderer and never painted into the art)
- Claim (≤ 9 words, tension word **one year** in vermilion_text): **Kotak can buy 9.99% of IndusInd. It has one year.**
- Dek (`data-sub`, body size): RBI let Kotak Mahindra Bank hold up to 9.99% of IndusInd Bank for one year. The letter names no price.
- Kicker: `18 December 2026 · explained` (soft). No other figure appears on the cover: no 5% and no price.
- Zones: top 124 px plain paper (wordmark), bottom 92 px plus the bottom-right corner calm paper (Swipe, no box). Text ≥ 72 px from
  the sides. Type ≥ 120 px. Ink on paper gives a 16.4:1 contrast ratio. Words sit on still paper, never over the moving strip or sand.

## Artwork decision (coverTest.artwork)
- offered: 80 unused bookmark pictures. Looked at shots-24 (the planner's pick, already used by premarket-2026-12-18 and so blocked),
  shots-27, shots-29, shots-31, 20261207-…-06 and 20261130-…-26. Chose **20261207-172447-shots-29**.
- why: its stippled spray-grain animals sit on perforated postage stamps. A regulator's nod is a stamp, and a sheet of 100 stamps turns
  9.99% into a strip of ten that you can see. The editor's own grain medium carries the whole post.
- Reserved: `art choose` and `art use` → `studio/editor-assets/midday-2026-12-18/cover-bm-20261207-172447-shots-29-midday-2026-12-18.jpg`.
- taste for c: from shots-29 (stipple grain, white stamp paper) and premarket-2026-12-02 (LOVED: one real photo as one panel).
- 60/40: option a takes a picture as its base. If c is chosen, record `taste {from, took}`.
- Freshness: `sameness.py brief` lists nothing resting. No dawn or dusk, no sun.

## Palette (colorist, `color.json` in both folders, gate ✓)
The post-office palette is paper F2F1EC, white stamp paper, ink 121317 (the stipple grain), postmark vermilion E2491B (object paint) /
B83A0E (text), and cobalt 1F4BD1 / 1A3FB0 for Kotak's side. Mist grounds are cobalt DCE6FA and vermilion FBE3D2. All grounds are
light. Prompt colour strings are `seedream` (option a and slides) and `seedream_c` (option c) in color.json.

---

## Option a · same-art (reimagine shots-29) · `from: story` + editor art
- **Reference:** `studio/editor-assets/midday-2026-12-18/cover-bm-20261207-172447-shots-29-midday-2026-12-18.jpg`, the bookmark picture
  that Seedream receives as `--ref`. The source picture is a phone screenshot. Crop away the Instagram chrome before passing it.
- **Route:** reimagine. The medium is kept exactly: subjects built from fine black airbrush stipple particles, dense in shadow and
  dissolving to dust at the edges, on bright white stamp paper with real perforated deckle edges. Flat, even light comes from the top
  left, with soft contact shadows on pale paper. Fresh in this version: a sheet of stamps instead of four animal cards, a slight
  perspective and one strip lifting off. The reference's words, numbers and animals stay out.
- **Subject and framing:** seen from slightly above (about 20° tilt), a sheet of **100 identical stamps (10 × 10)** lies flat in the
  lower 60% of the frame. Each stamp holds one stippled **sand-timer / hourglass**, the one-year clock, all identical.
  The **top row of ten stamps is torn along its perforation** and lifts off the sheet, curling up toward the camera. That strip is
  very lightly cobalt-tinted on its stamp paper: the 9.99% Kotak may hold. A single vermilion **postmark ring** (concentric circles
  with wavy cancel lines, **no letters**) sits on the corner of the lifted strip. The rest of the sheet is pure ink on white.
- **Negative space:** the top ~45% of the frame (y 124 → ~600 px) is plain paper for the claim and dek. The bottom-right corner is
  calm paper.
- **Texture:** visible stipple grain, paper fibre, crisp perforation holes and a thin shadow under the lifted strip.
- **Typeset by Sol (renderer):** a small `9.99%` label beside the strip in vermilion_text, the only figure on the art. No other
  numbers. Do not ask Seedream to print any digits.
- **Seedream prompt (cover option-a, 5.5):** "Reimagine the reference's stippled airbrush-grain illustration on perforated postage
  stamps: a sheet of one hundred identical white postage stamps, ten by ten, lying flat on pale warm paper, seen from slightly above;
  each stamp holds the same small black stippled hourglass made of fine ink particles dissolving to dust at the edges; the top row of
  ten stamps is torn along its perforations and curls up off the sheet toward the camera, its stamp paper faintly cobalt blue; one
  vermilion postmark ring with wavy cancel lines and no letters on the corner of the lifted strip; flat soft studio light from top
  left, soft contact shadows; empty plain paper across the top half for a headline; calm bottom-right corner; 4:5 portrait; no
  lettering, no numbers, no logos, no people." + `color.json.seedream`.
- **Motion (`poster.json motion`):** `action`: "The torn strip of ten stamps flutters gently on a slow breeze, its curled edge lifting
  and settling, and the stipple sand in its ten hourglasses drifts down in a thin stream." `still`: "the sheet of ninety stamps, the
  paper ground and the postmark". `loop`: `pingpong`. The claim sits over the still paper above, never over the strip.
- **Slide 3 echo:** the same strip, now folded into a franked envelope (the filing).

## Option c · wild · leader face + one real object
- **Reference:** a real frontal press photo of Uday Kotak, sourced by Sol and saved as `studio/posters/midday-2026-12-18-cover/assets/uday-kotak.jpg`
  (likeness only; never a Seedream input for his face) plus `color.json.seedream_c`.
- **Route:** new. It is a collage of two real pixel sources, with Seedream making only the object plate.
- **Subject and framing:** on the right two-thirds, Uday Kotak's real photo, cut out at chest height and looking into the lens, printed
  as a **two-ink riso** (ink + cobalt halftone, visible misregistration of 2–3 px). It is large, cropped by the right edge and kept on
  still paper. In front, lower left, a real-photographed tall **glass hourglass** with a dark iron frame and **vermilion sand**. The
  top bulb is nearly full, and a thin stream falls through the neck. That is the one-year window: nothing has been bought, the
  clock has just started. One focal point, the hourglass stream crossing in front of his shoulder.
- **Negative space:** the top-left quadrant above the hourglass is plain paper for the claim and dek, clear of the face.
  The bottom-right corner (his jacket, flat cobalt) stays calm for Swipe.
- **Seedream prompt (cover option-c, 5.5, object plate only):** "Real studio still-life photograph of a tall clear glass hourglass
  with a dark neutral iron frame, filled with vermilion sand, the top bulb nearly full, a thin steady stream of sand falling through the
  neck, standing at lower left on a seamless pale paper sweep; 85 mm lens, one hard key light from top left, crisp contact shadow,
  fine film grain; right two-thirds and top-left empty plain paper; 4:5 portrait; no lettering, no numbers, no logos, no people."
  Sol composites the riso portrait behind it in the renderer.
- **Motion:** `action`: "The thin stream of vermilion sand keeps pouring through the hourglass neck and the falling grains glint as
  they land on the small mound below." `still`: "the portrait, the glass, the frame, the paper ground". `loop`: `cycle`. The sand
  level must look unchanged across the cycle.
- **Wild beats:** the founder's face printed like a stamp-office riso next to a real object. The clock stands for the letter, and
  he stays still while the sand runs.

## Studio's pick
**a**. It uses the editor's art, and the stamp sheet turns 9.99% into a visible strip of ten that reads in 3 seconds. The last 10 picks
are almost all a, and the editor's art carries the post. c stays fully buildable: it satisfies §7h on the cover itself.

---

## Downstream slides (Sol; one fact per slide as `artFact`; the stipple-stamp hand throughout under option a)
Under **option c**, swap the hand on every slide to the riso photo plus real-object still-life (`seedream_c`). Subjects stay the same.

| # | Layout · ground | Picture (subject · framing · medium · light) | artFact | Copy space |
|---|---|---|---|---|
| 2 | numeral-bleed · paper | **Graph (renderer, not Seedream):** two labelled bars from 0 to 10%, "Floor 5%" and "Cap 9.99%", in IndusInd paid-up capital or voting rights, as of RBI letter 18 Dec 2026 (notes F1, F4). Above the cap a vermilion "1 year" bracket (F3). Beside it, Seedream 5.5: one stipple stamp showing the hourglass, small, top right. | cap 9.99% vs floor 5% | bars fill ≥ half; bullets left |
| 3 | split-vertical · cobalt mist | Signature + coverEcho: the torn strip of ten stamps, now franked on a plain white envelope lying on a desk (the exchange filing), postmark ring in vermilion, no letters; stipple on white; top light. Follow footer in vermilion_text, no arrow. | IndusInd filed the RBI letter on 18 Dec | text on a paper plate over the still half |
| 4 | statement · vermilion mist | A stamp album page with a ruled lower line; one stamp has slipped below the line and lies loose, stipple grain; flat light. | below 5% → fresh RBI nod | top 55% empty |
| 5 | cards-grid · paper | **Leader slide:** Uday Kotak riso duotone photo (ink + cobalt), real photo, cut at chest, beside one large **unfranked** stamp (no postmark), meaning a nod, not an order. | approval, not a purchase | right column for text |
| 6 | frame-in-frame · cobalt mist | Four stamps of different sizes in a row, each a stippled closed rulebook, for the four rule sets (Banking Regulation Act 1949, RBI 2025 Directions, FEMA 1999, SEBI rules). Names typeset by renderer. | four rule sets | names under each stamp |
| 7 | split-horizontal · vermilion mist | A desk calendar's single page beside a stamped, still-unopened envelope, stipple grain. The next filing is the thing to watch. | next: a share-purchase filing | top half text |
| 8 | centered-poster · paper | Solo follow: one stamp from the cover's sheet, centred, postmark ring half on it; the editor's logo on the end card. | — | centre type |

Every prompt includes "no lettering, no numbers, no logos, no people" (except where the slide 5 photo is composited by the renderer).
Slides 2 uses 5.5, 3+ use 5.0 Flash per seedream-art.md.
