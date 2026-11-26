# trump-tariff-exporters-cover · learn mode (editor visuals as inspiration) · carousel-cover · 2026-11-26

## Brief
Hero-cover genre, slide 1 of `trump-tariff-exporters`. Fresh design (editor: no reuse of any earlier creation; only the photo file
was taken from the earlier poster folder). News in one line: the US proposes tariffs of up to 25% on Indian goods (17% with a deal);
textiles, seafood, chemicals, solar and engineering exporters feel the heat, IT services and medicines are spared.

## Facts
| on poster | source A | source B |
|---|---|---|
| "up to 25%" (tag) | USTR India notice (carousel notes R-F2, S11) | Wiley client alert (R-F2, S2); article |
No other figure on the cover. 17% (R-F3) is for slide 2.

## Photo
`assets/trump-arlington-profile.jpg`: Wikimedia Commons "File:SD attends Memorial Day event at Arlington (34841776631).jpg",
DoD photo by Sgt. Amber I. Smith, U.S. Army; public domain (US federal work). Strong right-facing profile, head slightly lowered.
Cut-out: hand-traced polygon (source px, in poster.json) + Chaikin smoothing (3) + bright-wisp band (44 src px, lum > 0.36). No rembg in this session.

## References
- cover-inspiration-1.webp (editor): hero-cover grammar — cream paper, one figure in one ink family, cut by the bottom, tall condensed
  title top-left with the crown touching line 2, vertical non-Latin column, thin round emblem, tiny two-entry label stack.
- cover-inspiration-2.webp (editor): the series logic — same layout re-inked per character, so the ink carries the meaning; ours: ink = tariff heat.
Ours: Trump in profile (not from behind), rotated Devanagari spine (not upright glyphs) set in his gaze line, sun seal, sentence case,
title in the deep ink (12.0:1 on cream) because the red ink is only 3.2:1.

## Concepts (A chosen)
- A · the man at the stove: two-pass screenprint of Trump, gaze on "निर्यात पर आँच" — mix; the man who sets the rate is the heat. Chosen.
- B · thermometer seal (25/17 dial): splits focus between two numbers; person too small.
- C · stamp on export cartons: no hero figure, off the editor's genre.

## Halftone recipe (reusable for slide 3 on white) — `recipes/ink_screen_figure.py`
Two AM screens (euclidean-like spot, cos+cos): mid ink #E2492D at 15°, deep ink #4A160E at 75°, pitch 4.6 CSS px both, deep pass
offset (0.6, 0.4) px (misregistration). Tone = 1 − luminance after local contrast (gain 0.7, blur 70 src px) and levels
(black 0.02, white 0.68, gamma 1.0). Mid coverage ramps tone 0.10→0.46, deep 0.30→0.82; highlights stay paper. Grain 0.05, seed 11.
Dissolve: radial zone centre (0,1270) CSS, radius (560,430), hard 0.55 — the shoulder melts into paper behind the tag stack.
Place: src (0,0) → CSS (19,410), zoom 0.40. `mask_out` writes an alpha mask for a paper knock-out under the figure (so the hair
overlapping the title shows paper, not letters). On a white ground: same params, paper = the white token; the figure layer is RGBA.
Ground: `recipes/paper_ground.py` (paper token × neutral cloud 0.03 / fibre 0.022 / grain 3).

## Loops
1. Knock-out layer covered the whole page (L-mode mask has no alpha) → mask written as RGBA alpha.
2. Deeper shadows (deep 0.36), wider shoulder dissolve; figure up to 388 → hair covered 35 % of "heat".
3. Figure to 410 (crown touches ~15 % of "heat"); deep 0.30; polygon top-right retraced (it included ~100 src px of dark door).
4. Chaikin smoothing on the polygon (faceted back of head gone); tag width 190; levels white 0.68 for heavier, reference-like weight.
Remaining differences vs the reference (deliberate): sentence case + dark title (house rules), profile not back view, larger tags (phone), no signature mark (brand lives in the carousel chrome).

## New move
`two-pass-screenprint`: red screen + deep screen at two angles, mis-registered, highlights = paper.

## Open doubts
- The tag stack is `data-t="object"` (the figure's caption label); as copy it would push the budget over 12 words.
- Cover budget word count splits Devanagari at matras (regex `\w` misses combining marks): "निर्यात पर आँच" counts 7, not 3. Engine fix for the engineer.
- Title is not the reference's single ink (red fails contrast ≥ 7); red lives in the figure, spine and seal.

## Lessons (proposals for POSTERS.md)
- A two-pass screen (mid ink + deep ink at two angles, slight misregistration) turns a photo into a print with one recipe; tone ramps overlap (mid 0.10–0.46, deep 0.30–0.82) so shadows read as ink over ink.
- A figure that overlaps the title needs a paper knock-out under it, or its highlights show the letters through.
- Hand-traced cut-outs: retrace against a brightened gridded crop and smooth with Chaikin; check the crown edge at full size for background pixels.
- A profile gaze can carry the composition: set the non-Latin line in the gaze's leading room.
