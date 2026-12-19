# news-20261126-1717-cover — notes (replicate mode, carousel cover)

## Brief
Editor 2026-11-26: the kraft-carton cover was "very bad … not as per what we are doing" (discarded; poster.json/html rewritten).
Replicate the art style of `reference.jpg` (two-ink screenprint poster: cream paper, compressed red headline top-left, a bowed,
turned-away figure printed in red ink with oxblood stipple shadows standing in front of the type, vertical native-script column at
the right edge, thin roundel with stars, ruled credit stack bottom-left). Ours: Donald Trump, the claim "25% or 17%?", our data, our brand.

## Facts (each two sources, fetched 2026-11-26)
| on the poster | source A | source B |
|---|---|---|
| 25% (India's proposed Section 301 overcapacity rate, net of the forced-labour 301 tariff) | Kelley Drye, "USTR proposes Section 301 overcapacity tariffs on 14 of 16 economies" ("25% … could be reduced to 17% if India and the U.S. reach a bilateral agreement") | CM Trade Law, 2026-11 ("up to 25%"; 17% with an Agreement on Reciprocal Trade); also Wiley (carousel notes F2/F3) |
| 17% with a trade deal | Kelley Drye (as above) | CM Trade Law (as above) |
| 14 stars = 14 economies with proposed tariffs | Kelley Drye ("new import tariffs on 14 of the 16 economies investigated") | CM Trade Law ("14 economies") |
No source is named on the poster (T36).

## Reference, sampled (PIL, reference.jpg 1080 × 1437)
- Paper (244, 228, 202) ≈ colorist's #F3E2C8, std < 1 per channel: almost no grain.
- Headline: x 59–575 (48 % of W), two lines, caps 60–312 and 328–579 (cap 252 px = 0.233 W), 16 px apart; ~0.34 cap per letter (very compressed).
- Figure: x 197–954, from y 150 to the bottom edge; head at ~x 520–750; back edge at x ≈ 200.
- Column: x 922–1018 (0.089 W), y 667–1379, 6 glyphs ~90 px tall, gaps 15–20.
- Roundel: x 931–1021 (Ø 90), y 64–149, ~2 px ring, 4 stars in 2 × 2.
- Credit stack: x 60–265; rules at y 1086 / 1232 / 1337 (30, 30, 60 px wide); native line ~15 px glyphs, Latin caps ~19 px; script signature at 1371–1384.
Colours: the colorist measured and approved them (color.json, replicate mode). Our mapping: paper #F3E2C8 (+#EFDCC0 blotches), figure = figure_ramp (7 steps), column + roundel #F3554A, small type #BA342F, headline #812522 (see doubts).

## Photo
- `assets/trump-arlington-profile.jpg` = Wikimedia Commons "File:SD attends Memorial Day event at Arlington (34841776631).jpg",
  https://commons.wikimedia.org/wiki/File:SD_attends_Memorial_Day_event_at_Arlington_(34841776631).jpg (downloaded at 3840 px).
  "President Donald Trump takes a moment before taking the stage during a Memorial Day ceremony at Arlington National Cemetery, May 28, 2017.
  DOD photo by U.S. Air Force Tech. Sgt. Brigitte N. Brantley." Licence on Commons: CC BY 2.0 (Flickr, Secretary of Defense stream);
  also a U.S. federal work (public domain in the U.S.). Credit in poster.json `credits[]` (travels to the carousel caption).
- Why this one: profile to the RIGHT, head bowed, eyes down, shoulder in frame = the reference's pose and mood. Searched ~60 Commons files
  (Laconia profile series, Arlington wreath layings, Pentagon 9/11, prayer events, hairstyle close-ups). Runner-up: Bastille Day 2017
  (DoD, CC BY 2.0) seated 3/4 away, but it needs mirroring, a talking mouth, a gesturing hand and a chair removed.
- The photo stops at the shoulders, so the suit body below/behind it is painted (recipe `extend` + `paint_over`): an illustration of the
  jacket and hanging sleeve, not a second photo. The head, ear, collar and face are the real photo, posterised.

## References used and what each taught
- `reference.jpg` (editor, replicate): everything above — layout, type mass, the two-ink figure, the column, roundel and credit stack.

## Concepts
A (chosen) "The man who sets the rate, head bowed" — Trump in the reference's pose in front of the claim. B "Back turned, Bastille Day pose"
(rejected: mirroring + clutter). C "Two rates on the jacket" (rejected: second idea). Cover route: literal (the person whose
administration proposed the rate, beside the two rates). Recent covers: mix, metaphor, mix → literal varies it.

## Loops
1. First build: Arlington photo at zoom 0.24, painted body as one polygon → a flat slab with a seam at the photo's bottom edge; face too noisy.
2. New recipe features: bilateral planes + speckle clean, spline contours, fold noise, crossfade overlap → face reads as printed planes; body still a cloak.
3. Head to zoom 0.27, column shortened (starts under the chin), dark-lift on the suit so it prints mid-red like the reference's gi, three-step sleeve shading.
4. `paint_over` (painted jacket replaces the black photo suit from the collar down) + shoulder squared + back shadow → one continuous sleeve from shoulder to frame edge.
5. Headline bug found: glyphs sat 110 px high, inside the carousel wordmark band, while the audit measured the wrapper box (see Lessons) → one measured
   text element, top verified on the PNG (caps at y 123–351 / 364–592); figure moved (+15, +30) so the hair overlaps the "?" like the reference's spikes over DRAGON.
6. Credit type down to the reference's scale (19 / 22 px). Compare loops: 3.

7. Coordinator round 2: the column now stacks by akshara with tops from each akshara's ink box (Mukta 500, 88 px), so the rakar of ट्र
   has its own room and reads ट्रम्प टैरिफ (checked on a PNG crop); the suit is now drawn (recipe: gradient planes + ink lines):
   shoulder-top light, armhole seam, sleeve with a three-step lit face pinched at the elbow, dark sleeve-back shadow, the sleeve's
   cast shadow on the chest, lapel face + roll shadow, armpit and elbow folds; the stray front stripe is gone. build/variant-vermilion.jpg re-rendered.

## New move
`posterised-ink-planes-from-photo`: a real photo regrouped into hard-edged ink planes (local contrast + bilateral + cut into the colorist's ramp)
with stipple only at plane borders and a shadow-dot sprinkle; plus `painted-body-extension` for a head-and-shoulders photo in a full-figure layout.

## What still differs from the reference
- Headline ink: ours #812522 (contrast 7.44 on the paper, passes the cover gate); the reference is vermilion (#F3554A = 2.66, fails COVER-PLAYBOOK
  "contrast ≥ 7"). A vermilion variant is at `build/variant-vermilion.jpg` (not shipped) — the editor's call; shipping it needs an editor waiver of the contrast gate.
- Figure scale: the reference's figure fills ~70 % of the width from the top third down, with spiky hair crossing the first line; Trump's head is
  rounder and further back, so a larger head would bury "17%?". Ours: head ~37 % of width, overlapping only the end of line 2.
- The body is painted planes (suit + sleeve), simpler than the reference's drawn muscles and sash.
- Roundel and credit stack sit lower than the reference's (carousel chrome: top 110 px / bottom 92 px stay empty); column is shorter (5 aksharas under the chin).

## Story slides in the same language (coordinator round 2)
studio/posters/news-20261126-1717-s2 · s3 (WILD) · s4 · s5 · s7 — each has color.json copied verbatim from the carousel's colorist file.

## Open doubts
- Vermilion vs deep red headline (above).
- Painted body over a real person's photo: it is a stylised suit, but say so if the editor prefers a photo-only figure (then the layout needs a waist-up photo; none found on Commons in this pose).

## Lessons (proposals for POSTERS.md — the learner decides)
- PK.capTop silently fails when the element's computed font-stretch is a percentage ("100%"): the canvas `font` shorthand rejects it, the metrics come
  from a 10 px fallback, and the headline lands ~one bar-height too high. Verify display-type position on the PNG; engineer: map stretch % to a keyword in poster-kit.js.
- The chrome-zone and grid audits measure the `data-t` element's box, not its glyphs: absolutely positioned children can overflow into the wordmark band
  unseen. Put `data-t` on the element that holds the text (one element with `<br>` for stacked lines).
- A dark suit posterised from a photo prints as a black cloak; lift the darks inside the clothing region so it lands on the ramp's mid steps (the reference's gi is mid red).
- A head-and-shoulders photo can carry a full-figure layout if the painted body uses the photo's light direction (lit sleeve front, dark back edge) and
  replaces the photo's suit from the collar down, so there is no seam.
- poster.py audit crashes ("'str' object has no attribute 'get'") when two posters in a row share the lead recipe and `palette` is the
  string the `new` template writes: Rotation calls palette.get("ground"). Use a dict palette {"ground": …} until the engineer guards it.
- The cover contrast gate (≥ 7) and a vermilion-on-cream replicate conflict; render the gate-passing ink and give the editor the reference ink as a variant.
