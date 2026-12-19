# carousel-20261205-cover · notes

**Brief.** Slide 1 of carousel-20261205: Jio Platforms and Accenture commit US$480 million (US$240 million each, 50:50) to a company that builds software with Reliance Industries' businesses and sells it in the US and Europe. Editor art reserved: bm-20261130-173110-shots-15 (painted ringmaster ad). Editor asked for the magician as a cohesive Mukesh Ambani caricature in the painting's own vocabulary (no photo swap), and the rear performers as Akash and Isha Ambani if feasible.

## Facts (two sources each)
| Figure | Source 1 | Source 2 |
|---|---|---|
| US$480 million combined, US$240 million each, 50:50 | Accenture newsroom, 2 Dec 2026 | Jio Platforms NSE filing JPL, 2 Dec 2026 (+ Mint, 2 Dec) |
| First customers in the US and Europe (jar label) | Accenture newsroom, 2 Dec 2026 | Economic Times, 4 Dec 2026 |
| Built with Reliance group businesses ("tested in Reliance" label) | NSE filing JPL p.2, 2 Dec 2026 | Mint, 2 Dec 2026 |

## Pictures
- Base: `studio/editor-assets/carousel-20261205/any-bm-20261130-173110-shots-15.jpg` (219×167) → Real-ESRGAN ×4 → ×2 → faces painted in → ×1.5 = `assets/magician-ambani.png` (2628×2004). No signature or watermark found; the old jar brand labels are fully covered by the new labels.
- Likeness references (repainted, never shown as photos): Mukesh https://commons.wikimedia.org/wiki/File:Shri_Mukesh_Ambani_on_25_October_2014.jpg · Akash https://commons.wikimedia.org/wiki/File:Akash_Ambani_at_the_7th_Edition_of_the_India_Mobile_Congress_(IMC)_at_Bharat_Mandapam,_in_Pragati_Maidan,_New_Delhi.jpg · Isha https://commons.wikimedia.org/wiki/File:Isha_Ambani_at_Hamleys_1.jpg (watermark on the dress, outside the face crop).
- Option c texture: https://polyhaven.com/a/blue_painted_planks (CC0).

## Options
- **a · same-art (chosen)** "The software showman": reimagine, same medium (painting). Headline on ivory poster paper, double navy rule, the painting as the stage panel. Beyond the reference: the props now act the story (tested in Reliance / bound for US · Europe) and the cast is the family that runs telecom and retail.
- **c · wild** "Shipped from the stage": the same painted act rising out of a real photographed export crate inked navy; the headline is the crate's stencil, a light-vermilion stamp reads Export · US · Europe. From the story (export as cargo).

## Loops
1. (resumed run) Mukesh face v1 was a flat orange oval with no eyes → repainted (`tools/repaint_mukesh.py`): eye-aligned photo, wider jowls + rounder cheeks + bigger grin, skin transferred from the editor's original magician face, stylization + edge-preserving painted planes, inked contour, mask kept off the sky, hat brim and hair. Nostril highlight and chin blotch inpainted. v1 kept as `assets/magician-ambani-v1.png`.
2. Audit fixes: posterReady as a function; art panel cut to the frame (790 px) and `data-t` removed from the picture (chrome-zone + text-in-frame); `language.medium` = painting; reference path recorded; concept c recorded `from: story`. Audit PASS, 0 ✗, 0 ◦.

3. **Editor fix 2026-12-05 (override, request build-20261205-184955-carousel-20261205).** Editor, verbatim: "Jio news piece cover is not good it doesn't look like Mukesh ambani face. Either make it better and cohesive to full art or do something new from saved artworks or make a fresh one". Saved direction: slide 1 art only; redraw Mukesh Ambani as the magician and Akash and Isha Ambani as the two background performers, recognisable and cohesive with the painted scene; reference photos for likeness only; new shapes, paint and contours, no photo crops, filters, embossing, warping or face-pixel compositing; headline and approved palette unchanged; slides 2+ and caption untouched. Route chosen: **make it better** (same painting, same staging).
   - Method (`tools/paint_faces.py` + `tools/brush.py`): rebuilt from the clean editor art (`assets/magician-x8.png` → `tools/jar_labels.py` → ×1.5), so the photo-warp faces are gone entirely. Every face is new marks: tapered Catmull-Rom strokes, filled shapes and a height-field light model (light from upper left, as in the painting) mapped onto skin, hair and lip colours sampled from the painting. The magician's bushy wig was trimmed back to the painting's own sky (a quadratic fitted to the clear sky with local residual correction), and the hat brim was restored from the painting.
   - Likeness marks taken from the photos by eye: **Mukesh**: broad round face widest at the jowls, soft double chin on the collar, thick arched brows, deep-set smiling eyes with puffy lower lids, a long broad nose with a fleshy tip, a wide smile with a full row of upper teeth, deep nasolabial folds, short black back-and-sides greying at the temples. **Akash**: full short black beard joined to the moustache, round face, thick brows, dark hair swept up, half-smile, head tipped back toward the confetti (the painting's brown hat kept). **Isha**: oval face, closed-lip smile, defined arched brows, dark almond eyes, long dark-brown waves from a side part falling over both shoulders.
   - Retired: `tools/caricature.py`, `tools/repaint_mukesh.py`, `assets/magician-ambani-v1.png` (photo-pixel methods; never use).
   - Review: each face checked at full size (crops `work/d-muk.jpg`, `work/d-ak.jpg`, `work/d-is.jpg`), at 864 px (`work/r864.jpg`) and at a 216 px thumbnail (`work/thumb.jpg`). Render audit PASS, 0 ✗.

4. **Editor fix, second pass (2026-12-05, request build-20261205-205136-carousel-20261205; same editor message as loop 3, verbatim above).** Override as loop 3: slide 1 art only, copy and palette unchanged, slides 2+ untouched. Route: **make it better** (same painting). Diagnosis of v2: the top hat hid his strongest mark (thick, side-parted, swept-back black hair), and the face was a generic balloon (too even, flat-lit, eyes and brows too thin and generic).
   - `tools/paint_mukesh_v3.py` rebuilds from the clean labelled base (`magician-x8` → `jar_labels.py` → ×1.5). It lifts the painting's own hat 76 px (the same hat pixels, tipped back; the brim tip that was tangled with the old wig is cut at the brim line), clears the old head to the painting's sky, then paints Mukesh from scratch with new marks (`brush.py`). The proportions were measured by eye from the frontal reference (`assets/ref/mukesh-b.jpg`, https://commons.wikimedia.org/wiki/File:Mukesh_Ambani_was_Awarded_the_Asia_Society_Leadership_Award.jpg) and checked against the 3/4 smile (`mukesh-a.jpg`): hairline→chin ≈ cheek width; eyes at 0.36 of that length, 0.44 of the width apart; brows low, thick, long and near-straight; smiling hooded eyes with puffy bags; a long broad nose with a round tip and wide wings; a wide grin with the full upper row of teeth; deep nasolabial folds; full jowls and a soft double chin over the collar; a cool beard shadow on the jaw. The caricature push: the forelock is swept from a part on his right, the jowls are fuller and the grin is wider. Lit from the painting's upper-left key on its own skin ramp, with the bow tie and collar kept exactly as painted. Akash and Isha are unchanged from v2 (`paint_faces.akash/isha`).
   - Review: face at full size (`/tmp` crops, 600×750 px of the 2628 art), at 864 px and as a 270 px thumbnail of the simulated cover. At 864 px the hair silhouette and the grin carry the likeness. The v2 art is kept as `assets/magician-ambani-v2.png`.

**New move:** caricature-painted-into-editor-art (option c: headline-as-export-crate-stencil).

## Open doubts
- (2026-12-05) Akash and Isha are ≈ 28–32 px tall on the 1080 cover. The beard and the long waves carry them, but at thumbnail size they read as types more than portraits. Mukesh reads as a round-faced, broadly smiling showman. The hat hides his hair, his strongest mark, so recognition rests on face shape, brows and smile. The editor's eye is the real test.
- The Mukesh face is a painted caricature from one 3/4 photo; a loop that turns the head would need a second reference.

- (v3) A recognisable face is still procedural paint. If the editor wants a closer likeness, the next step is a larger head (a tighter crop of the painting in the panel) rather than more facial detail. The hat now sits higher, so the stage looks slightly emptier around the head than the original wig did.

## Lessons (proposed for POSTERS.md)
- Don't cover the subject's signature feature with a prop from the reference: if the editor art's hat hides the hair that makes the likeness, tip the hat back.
- Measure a caricature's proportions from a frontal photo, not a 3/4 view (eye line, eye spacing, mouth width, face width:length), then exaggerate one or two traits. An "average" face reads as nobody.
- A caricature painted into editor art needs eyes and a defined jaw: align on the eyes, transfer skin from the art's own face, and keep the mask off the sky so the jaw edge comes from the painting.
- A drawn likeness in a soft painting holds together when it is lit as a form (a height field of cheek, jowl, nose and chin bumps under the painting's key light, mapped onto its own skin ramp). Stacked flat shadow shapes read as a mask.
- The expression decides the likeness: a smile needs the lower lids lifted, a U-shaped lower lip and folds round the mouth. With straight lids and a flat mouth it reads as a grimace.
- Mark the picture with `data-asset` only, never `data-t`, or the chrome-zone gate reads the picture as text.

## Cover-only render review

Mukesh's swept hair, broad cheeks and smile carry the foreground likeness in the rendered poster. Akash and Isha retain their existing painted faces on the tightrope. Both are visible at full size and read as supporting figures at thumbnail size. Restored the original raised hand, shoe and rope pixels at the edges of the portrait edit. The revised poster passed the render audit.
