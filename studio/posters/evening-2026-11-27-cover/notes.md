# evening-2026-11-27-cover — notes (poster-artist)

## Brief
Carousel cover, evening deep dive 27 Nov 2026: India's banking cash ran dry; system liquidity swung from about ₹11 lakh crore surplus (Sep) to a ₹47,641 crore deficit (26 Nov); the RBI eases the daily CRR floor 99% → 90% from 1 Dec. Learn mode, unattended run. Colour: colorist's dry-reservoir palette (color.json), nothing else typed.
News in one line: the system's spare cash is gone and banks borrow from the RBI every day.

## Facts (on the cover)
| Figure | Source 1 | Source 2 |
|---|---|---|
| about ₹11 lakh crore surplus in September 2026 | story article (nearly ₹11 trillion) | The Open Press 27 Nov (about Rs 11.16 lakh crore, Sep); alt-alpha (record Rs 11.2 trillion) — carousel notes.md #8 |
| "now: deficit" (no figure) | RBI PR 2026-2027/1574 (₹47,641 cr net injection, 26 Nov) | story article; Lapaas Voice (21 Nov deficit) — notes.md #9, #11 |

## Photo / assets
None. Everything drawn in code: `recipes/dry_bed.py` (sky, ridge, terrace banks, log-polar crack bed, grain) + SVG (water line, boat, stake sign). No photo, no editor pixels, so no signature/watermark to remove.

## References
- Editor art `studio/editor-assets/evening-2026-11-27/cover-bm-…jpg` (taped sculptural head, coral rays, light ground): took the treatment only — light airy ground, one warm solid hero lit from the side with a soft cast shadow, rays fanning out behind it. Ours: the rays become drying cracks fanning from the stranded boat; coral → the colorist's clay-ochre. Route `own` (its subject has nothing to do with liquidity).

## Concepts
A (chosen) drained reservoir, boat 'Banks' stranded under September's electric water line · B deflated cash cushion on a vault floor (cushion reads comfort, weak context) · C RBI tap dripping into an empty bucket (two actors, tells the injection not the loss). A wins: liquidity = water is the most natural metaphor a stranger has, and the line-vs-bed gap shows the swing without a chart.

## Loops
1. First render: headline lines stacked on each other (PK.capTop/capHeight returned bad metrics for Clash Display) → fixed tops in CSS; random spokes over Voronoi read as scribbles.
2. Cracks rebuilt as log-polar Voronoi around the hub (fan without a seam), headline 90/90/236 px; grid-crop and chrome-zone gates fixed.
3. Thinner cracks + a fine second crack network; removed the oar and the mud lip (read as a sled skid); contact shadow under the keel; bigger hull name.
4. Moved the crack hub under the hull so the fan's pinch point is hidden. Audit PASS.

## New move
`stranded-boat-under-ghost-waterline` — the hero sits far below one electric line marking where its water used to be; the empty gap between line and hull is the lost ₹11 lakh crore.

## Open doubts
- Boat is flat-illustrated (toy-like at close crop); acceptable at phone size.
- `PK.capTop` misplaced Clash Display lines (cap metrics); worth checking poster-kit with variable Fontshare faces.

## Lessons
- Log-polar Voronoi around the hero's ground point makes a crack/ray field converge on the focal object with no seam (duplicate seeds ±2π); perspective cancels the cell growth.
- A level line (water mark, high-water ring) plus a small "now" marker tells a swing story (surplus → deficit) without a chart or a second number on the cover.

## v2 rebuild (editor 2026-11-27): storybook dusk
- Brief: re-render in the editor's storybook art style (`studio/editor-assets/evening-2026-11-27/style-ref-storybook.jpg`), colorist v2 tokens only; claim unchanged ("Banks' ₹11 lakh crore cash cushion is gone.", tension "gone").
- Facts unchanged (facts[] in poster.json, two sources each, carousel notes.md #8, #9, #11).
- Reference taught: layered flat-painterly landscape, stipple sprayed toward each layer's shade side, depth by value, a milky speckle band + four-point sparkles, tiny figures for scale, text set into the sky. Nothing of its figures, copy or layout used.
- Concepts: A storybook dry reservoir (chosen), B dried village well, C river of notes (see poster.json). A wins: the water line shows the scale of what's gone.
- Build: one deterministic numpy recipe `recipes/storybook_reservoir.py` (reads every colour by token path from color.json; no scipy, jittered-grid Voronoi for the cracked bed). Old `dry_bed.py` removed.
- Loops: v1 stipple too coarse/hard, bowl read as an arena → finer soft stipple, smooth shade before stipple, darker framing near rim; v2 boat a banana with a flat interior → rowboat with transom, shallower interior, lantern ×1.6 on a pole in the boat; v3 walls/bed noisy → stipple densities halved, grain 10; v4 sawtooth bed edge → low-frequency wobble, thinner thwarts.
- New move: storybook-stipple-layer-painter.
- Open doubts: the bowl walls are still wide plain ochre; the boat side is lavender-shaded cream (dusk shade token) rather than pure cream.

## Lessons
- Storybook texture = smooth shade first, then a sparse SOFT stipple (blurred 1 css px dots) on top; hard pixel dots at high density read as digital noise, not paint.
- Keep the title on the deepest sky band: push the dusk gradient low (violet to y≈470) so cream type holds ≥ 8:1 while the warm band stays for the horizon.
