# midday-2026-12-04-cover · Phase A (concepts)

Brief: cover for the eight-slide KSH International case file. Claim (8 words): **Copper can reprice KSH International’s ₹1,850 crore deal.** Tension word: reprice. Figures from the carousel notes.md (order-value: NSE filing + Mint; order-scope: NSE filing + Mint/ET). No price change on any slide.

## Artwork decision (coverTest.artwork)
- offered: 85 unused bookmark pictures (studio/artwork/offers/midday-2026-12-04.json); taste sheet viewed.
- looked: 20261126-205945-shots (copper-wrapped head), 20261130-173110-shots-12 (halftone letter on a page), 20261130-173110-shots-02 (glossy 3D keycap).
- chose: **bm-20261126-205945-shots-any-2026-12-04** (`art choose` + `art use` → studio/editor-assets/midday-2026-12-04/).
- why: the head is literally bound in copper ribbon; its copper-on-pale-studio look matches KSH's own conductor photos, so the post stays one artist and one light.
- note "Blinded by (some news)": **bent** — not "blinded", but the deal's face can't be read until copper and the rupee set it.
- taste: from 20261126-205945-shots (skin-tight material wrap, extreme material crop), 20261130-173110-shots-12 (printed page as an object → option c's printed insulation strip).
- 60/40: 6 of the previous 9 posts used artwork; this post makes 7/10.

## Concepts (concepts/concepts.json)
- **a · same-art (chosen)** — keep mode: the wrapped head upscaled ×4, chrome/text/label tapes removed, claim in the picture's own heavy geometric sans. Slide 2: screenshot + ribbon band with parties/scope. Slide 3: head in profile, one ribbon unwinding into KSH's real copper conductor — longer bill, same per-tonne length.
- **b · new-palette** — a's pages, pixels gradient-mapped into colorist palette b (copper seen another way, e.g. aged patina).
- **c · wild (from story)** — KSH's paper-insulated wire, one kraft tape peeled off and printed with the contract, bare copper showing beneath; riso pass. Slide 3: peeled further, more copper, longer strip, per-tonne section unchanged.
- Why a: the editor's art as base (the floor they like); the editor picked option a on both earlier option runs (cover-picks.jsonl).

## Freshness check
No creature eyes/torch, isometric room, collage foot band, bar staircase or horizon sun; no white deal cards; no isolated giant numerals; wire only in straight runs, no coil silhouette; no round props travel to slide 3.

## Sources
- Editor art: bookmark 20261126-205945-shots (screenshot; source post's text, handle and brand removed before use).
- KSH product photos: see studio/carousels/midday-2026-12-04/notes.md (kshinternational.com KI-Product-055.jpg, KI-Product-Paper-Coated.png).

## Open doubts
- Slide 3 "new pose" for a/b is a profile crop + composited unwinding ribbon (pixels only); a real re-pose would need stage3d.
- Ribbon label tapes carry scribbled marks → inpaint on the ×4 copy (E-056).

## Phase B (2026-12-04) · 9 stills built
- Pages: concepts/a|b|c.html + -2/-3, written by work/pages.py (a and b share one template, so the geometry is identical). Pixels: work/clean.py (E-056: source post text cropped away, asterisks + tape scribbles inpainted) → ×4 (Lanczos fallback; Real-ESRGAN did not finish inside this run's time cap) → work/segment.py + layers.py (base with blades inpainted · blades · head, ground baked in; b = gradient map to options.b metal_map; c = two-ink riso pass of KSH's own photos + kraft tape).
- Colours: color.json tokens only (a/c main + wild_c, b options.b). No SVG, no canvas.
- Slide 2: our own term card (deep plate over the wrap's ribbon / kraft tape), wordmark on the card; the filing stays off screen.
- Slide 3 coverEcho: the head turned (mirrored); copper bars (KSH conductor photo) tuck behind it as the unwinding wrap; an arc-blue bracket marks the same-length earnings-per-tonne segment on both bills. Follow: "Follow The Rupee Magazine for the copper-versus-margin check on KSH International." (run follow.py check).
- Loop code (not shot): a/b coverLoop swings the blades round the neck and turns the head 4°; c peels the printed kraft tape and drifts the strands. Framing fixed, type still.
- New move: editor-art-split-into-blade-and-head-layers.

## Open doubts / risks
- ×4 is Lanczos+unsharp, not Real-ESRGAN: before finishing, run `python3 engine/upscale.py studio/posters/midday-2026-12-04-cover/work/clean.png --scale 4 -o …/work/clean-x4.png`, then `cd work && python3 layers.py`.
- Slide-3 "new pose" is a mirrored crop, not a true re-pose.
- A faint inpaint smudge remains on the brow tape (100 % crop only).
- c cover: the heavy claim is ~150 px Antonio on 2 lines on a −7° tape; check rotated bounds against x 72–1008 (spacer).
- Slide-3 labels sit close to the bracket tops; the spacer fix pass may move them.

## Lessons
- A keep-mode editor picture can still move without a zoom: split it once into flat parts (texture variance + saturation) and inpaint the base.

## Selected cover still
Editor picked a. Started the approved ground gradient earlier to retain depth around the headline. Checked the portrait against the supplied art and the conductor against the two equal earnings brackets.

## Lessons
Separate the portrait from its neck blades to move the material while keeping the claim fixed.
