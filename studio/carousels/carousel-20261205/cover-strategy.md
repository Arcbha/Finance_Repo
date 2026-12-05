# Cover strategy · carousel-20261205 (for Sol)

**Story.** Jio Platforms and Accenture commit US$480 million (US$240 million each, 50:50) to build software with Reliance Industries' businesses and sell it in the US and Europe. Claim: **Jio Platforms’ $480 million software bet**.

**Options** (`studio/posters/carousel-20261205-cover/concepts/`, sheet `concepts/sheet.jpg`). Studio's pick: **a**.
- **a · same-art · "The software showman"**: the editor's painted ringmaster, with a Mukesh Ambani caricature painted in and Akash and Isha Ambani on the tightrope. The jars read SOFTWARE · tested in RELIANCE / bound for US · EUROPE. The headline sits on ivory poster paper (Fraunces 800, 124 px) above a double navy rule, with the painting as the stage panel at y 560–1350. Already copied to `poster.html`. `poster.py render` PASSES (0 ✗, 0 ◦).
- **c · wild · "Shipped from the stage"**: the same painted act rises out of a real photographed export crate inked navy. The headline is the crate's stencil (Tanker, 128 px, ivory) and a light-vermilion stamp reads Export · US · Europe. To finish: copy `concepts/c.html` to `poster.html`, change `../assets/` to `assets/`, set poster.json `coverTest.mode`/`base` (same as a) plus `focal`/`style` from concepts.json c, then render.

**Finishing the chosen cover.** Set carousel slide 1 to `{"type": "cover", "poster": "carousel-20261205-cover", "title": "Jio Platforms’ $480 million software bet"}`. Shoot the loop with `python3 engine/poster.py loop carousel-20261205-cover` only after every review passes. Loop ideas are in concepts.json → `loop`: cut-out arms and jars tip toward the viewer, Akash steps along the rope, Isha swings. Keep the framing fixed and never use a zoom. The magician-ambani.png layers need cut-outs. Use the v2 face. `assets/magician-ambani-v1.png` is the old face: never use it.

## Palette: colorist, one set for the whole post (`color.json` in both folders, seeds p0462 + p0007, gate PASS)
| Role | Token | Use |
|---|---|---|
| Ink / dark ground | `#14224A` navy | headlines and body on light grounds (14.6:1); dark plates; slides 2, 4, 6 ground |
| Light ground | `#FFF8EA` ivory · `#FBF3E2` ivory-low | slides 1, 3, 5 grounds; type on navy |
| Pointer (one hit per slide) | `#C2321F` vermilion on light (5.3:1) · `#F07A5E` on navy (5.6:1) | tags, one stamp word, one rule; slide 3 follow footer `#C2321F` |
| Warm glint | `#F2B33D` marigold | only on navy (8.3:1) or as art (button, seal, marker); slide 7 ground with navy type |
| Secondary | `#3F6E80` steel teal | captions, secondary labels, hairlines on ivory (5.3:1) |
| Gain | `#2A7A5E` | only if a rise is ever shown (none planned) |
Grounds by slide: 1 ivory · 2 navy · 3 ivory-low · 4 navy · 5 ivory · 6 navy · 7 marigold, so neighbouring slides never share a look. Any other colour needs colorist `approve`.

## Downstream direction, same artist, one series (COVER-PLAYBOOK §7g, gate "Same artist")
The cover is the editor's painting, so every slide art is a new piece **in that painted vintage-showbill hand**: oil-look planes, soft studio light from upper left, warm skin, navy cloth with teal reflections, cream highlights and a carved proscenium. Make these pieces by upscaling and cutting from `magician-ambani.png` or the editor's original. Never draw them in SVG or canvas, and never use flat vector (E-086, V-05).
- **If a is chosen.** Motifs: the stage, the jars as the product, the tightrope as the venture's balance, and ivory poster-paper headers with a double navy rule. Slide 3 (signature + follow) brings the showman back in a new pose, in context, from a crop/cut-out of the painting: one jar lifted toward a Reliance shop counter or network mast, the editor's sky behind. Infographics read like a theatre bill: Fraunces numerals on ivory or navy, vermilion ticket stamps for the one key fact, and steel-teal hairline rules. Slide 2 is the 240 + 240 numeral bleed on navy with a marigold 50:50. Slide 6's timeline is a playbill rail with a marigold 2027 marker.
- **If c is chosen.** Motifs: cargo and travel. Use the navy painted-plank crate (Poly Haven texture in `assets/`, inked navy), stencil type, consignment stamps and shipping-label furniture, with the painted act as the cargo. Slide 3 gives the showman a new pose: climbing out of, or sealing, the crate on a dock. Infographics are crate-side stencils and manifest labels (Tanker for display, Satoshi for labels, light-vermilion stamps on navy, marigold seal). The slide 4 photo of real hardware is lit as a dock at night in navy shadows.
- **Both options.** Data art fills at least half the slide and carries its slide's one fact (`artFact`). Never repeat the cover's whole composition. The rest of the post can be made from the facts: no chart is needed, and there is no stock move, first customer or forecast (notes.md claim boundaries). The freshness brief rests stacked heading+figure, comparison panels and horizontal bars as the main device.
