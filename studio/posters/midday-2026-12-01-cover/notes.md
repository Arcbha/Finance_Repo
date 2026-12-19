# midday-2026-12-01-cover: notes

**Brief:** slide 1 of the midday deep dive on November 2026 GST (shape zoom). Gross +27.2% to ₹2.17 lakh crore; refunds +113.6%; net domestic only +8.2%.
**Claim:** "India's sales tax jumped 27%. Only 8% was real." (9 words; tension "only"; no short forms: "GST" written as "sales tax".)

## Facts (two sources each)
| Figure | Value | Source 1 | Source 2 |
|---|---|---|---|
| Gross GST Nov 2026 | ₹2,16,548 cr, +27.2% | Mint, 1 Dec 2026 | Forbes India (article/3001178); Indian Masterminds (254713) |
| Net domestic GST Nov 2026 | ₹1,25,038 cr, +8.2% | Mint, 1 Dec 2026 | Forbes India (₹1.25 lakh cr, +8.2%) |
Small pig drawn at 8/27 of the big pig's body height (≈ ratio of the two growth rates). Full facts table: studio/carousels/midday-2026-12-01/notes.md.

## Artwork (60/40)
- Share before this post: 40% of the last 10 (4/10) → this post had to take a picture.
- Offered 89 unused; looked closest at 20261128-191440-shots-25 (pink papercraft on a cutting mat), 20261130-173110-shots-12 (halftone A poster), 20261130-173110-shots-23 (falling bars rider).
- Chose **bm-20261128-191440-shots-25-midday-2026-12-01** (`art choose` + `art use`). No note on the bookmark.
- Mode **reimagine**, medium kept = papercraft (folded low-poly paper, creases, cutting mat, high 3/4 view, daylight, shallow focus, cropped scraps, hex holes → the snout's nostrils). Fresh: the subject becomes India's tax piggy bank, cut open and hollow, with a solid green 8% pig inside; the cut flank on the mat = refunds; the mat recoloured to the post's mint/green.
- The bookmark (508 px) never reaches the post: rebuilt in 3D code at full size. No signature/watermark in it. lineage.jpg = bookmark | cover.

## Taste / references
- bookmark shots-25: the papercraft language (above).
- ig-DTuwsd6DuuV (50 styles): Swiss flush-left stack above the object, the stake line scaled up.
- taste: 173110-shots-03 (one soft object on a calm field, shallow focus), 173110-shots-12 (type kept apart from the object).

## Concepts
1. **The hollow paper pig** (chosen): metaphor, abstract side (last two covers were direct: gate "Cover route"); one focal object, the picture alone says "big but mostly hollow, small real core".
2. Riso numeral washed off (from story): strong but repeats giant-numeral covers.
3. The refund tap (from story): only one of the three causes; the tank is the colorist's slide-4 object.

## Build
stage3d (three.js): icosahedron-based flat-shaded paper bodies + EdgesGeometry creases, a five-plane clipIntersection window cutting the big pig's flank (inner faces in accent_ink), a canvas-drawn grid texture on the mat, DOF + film grain, NoToneMapping so the colorist's pink and mint render true. Labels projected from 3D points. Colours: color.json tokens only (colour gate ✓).
Loop: the small green pig hops once inside the hollow pig and settles (t = 0 = the still).

## Loops
1. Pig far too big, claim on the pig, label off-frame, leader wrong (camera matrices not updated before projection) → camera pulled back, look target raised, claim moved below the 110 px bar.
2. ACES tone mapping washed the fluoro pink to pastel and the mint to grey; tail floated; +27% hit the ear → NoToneMapping + env 0.55, tail re-seated, +27% right-aligned.
3. Gap between claim lines 2 and 3 too wide → line 3 raised 50 px. Audit 21/21 PASS.

## New move
`hollow-paper-shell-with-solid-core-inside` (plus `clipping-plane-cut-window`, `cutting-mat-grid-as-ruler`).

## Open doubts
- "was real" is the storyteller's framing ("only 8% of it was real growth at home"); the 27% is real money collected, the 8% is net home sales growth. The desk-editor may want "real growth" wording on slide 2.
- The cut flank reads as a hexagon more than a torn panel.
- Slide 3 coverEcho: the small green pig should return (e.g. climbing out of the hollow shell, or standing on the refund flank).

## Lessons (proposals for POSTERS.md)
- three.js covers on a pale palette: turn tone mapping off (NoToneMapping, environmentIntensity ~0.55) or ACES greys the colorist's fluoro and mint.
- A clipping-plane window (clipIntersection) turns any 3D object into a "hollow shell vs solid core" picture in one move: a gross-vs-net story as a physical cutaway.
- Project HTML labels from 3D points only after camera.updateMatrixWorld(); before the first render the projection is wrong.
