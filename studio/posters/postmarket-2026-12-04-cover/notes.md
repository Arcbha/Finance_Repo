# postmarket-2026-12-04-cover · Phase B (two cover options, not finalised)

## Brief
Carousel cover for postmarket-2026-12-04. Claim **Banks rallied after the RBI raised rates** · date **4 December · Close**. Options: a · same-art "The 6% key" (studio's pick) and c · wild "Lift to floor 6". Palette: colorist `spruce-vault-lamp` (color.json, chosen_by colorist). The black ground from Phase A is replaced by the spruce ground.

## Facts (only the cover's numerals)
| Figure | Source 1 | Source 2 |
|---|---|---|
| 6.00% repo rate (a legend, c plate) | RBI resolution prid=64116: "the MPC voted to increase the policy repo rate … by 50 bps to 6.00 per cent" (fetched 2026-12-04) | Mint: "taking the repo rate to 6% after the RBI raised 25 bps to 5.5% in its October policy review" (fetched 2026-12-04) |
| 5.50 → 6.00 (c plate) | RBI: +50 bps to 6.00% ⇒ 5.50% before | Mint: 25 bps to 5.5% in October |
| "rallied" (words only) | desk.md PASS (Nifty Bank +1.33%, Upstox close) | Mint market reaction (notes.md) |
No bank profit move is shown or implied. The keycap and the lift button are policy/market metaphors only.

## Assets and marks check
- **a**: `assets/key-original.jpg` is the editor bookmark `bookmarks/20261130-173110-shots-02/01.jpg`, 370×432. Chain: Real-ESRGAN ×4 to 1480×1728 (`key-x4.png`). On the ×4 the white share-icon circle (UI mark, top right) went to the void, and the "Esc" legend went through a median-difference mask with normal-convolution fill and grain, checked at a 100% crop (`key-clean-x4.png`). Then ×2 to 2960×3456 (`key-clean.png`). This was Lanczos + unsharp: the Real-ESRGAN ×2 pass on 1480×1728 passed 20 min on CPU and was stopped. The key shows at about 977 CSS px, so the ×4 alone needs ×1.32 at a 2× render, and Lanczos ×2 brings that under the ×1.25 limit. The void was then tinted into spruce shadows only (`key-spruce.png`, sheen untouched). No signature, watermark or licence mark in the picture.
- **c**: `assets/panel-original.jpg` is from https://commons.wikimedia.org/wiki/File:Al_Iskandar_Al_Akbar_Street_-_elevator_buttons_in_a_building.jpg (CC BY 4.0), 1920×2560 after EXIF rotation. Crop x 660–1340, y 1275–2125 (`panel-crop.png`). It leaves out the "OTIS RIFFE" maker plate and the handwritten graffiti, and shows no watermark. Then Real-ESRGAN ×4 to 2720×3400 (`panel-x4.png`), then a two-ink riso to 2160×2700 (`panel-riso.png`, script below).
- Scripts (deterministic, seeded) live in `tools/`: `clean_key.py`, `key_spruce.py`, `riso_dark.py`.

## Options
- **a · same-art · The 6% key** (reimagine). The key's own pixels are a visible `<img>`. Legend 6.00% is in Geist 300 in lamp yellow (FFE27A→FFD23F) and set in the cap face's perspective as a CSS affine on the measured face corners: P0 (295,634), u (504,−314), v (454,403) in ×4 px. Headline is Geist 300 with **rallied** at 600, 124 px, top-left. Layout `diagonal-object-bleed`, motif `object`.
- **c · wild · Lift to floor 6** (from: story). A full-bleed riso of the real brass panel. The 6 button is solid lamp ink with its numeral knocked out to the paper, and a lamp-ink spill sits around it. An engraved plate reads 5.50 → **6.00**. Headline is Big Shoulders Display 800 caps, 150 px, low over the spruce scrim band. Layout `full-bleed-low-band`, motif `lift-panel`.
- Why a is the studio's pick: the cover is on the editor's art. c is built to the same floor in case the editor switches.

## Loops on the option stills (1 loop, own test shots at 1×)
- a: the gradient-clipped legend read olive because the text-shadow bled through, so it is now solid lamp ink, Geist 400, 176 face px, with FFE27A on the %. The image's left edge showed a seam against the page gradient, so its left and top edges are now feathered with a mask.
- c: the headline ran into the bottom 92 px chrome zone, so it moved up 64 px and the scrim band moved up with it.

## Dropped from Phase A (one line each)
- a: "the key sits a visible half step higher" was not done in the still. Warping the photo's sidewall would redraw it. The step is left to the loop (press, then lift past rest).
- c: the "up-arrow lamp" was not added. The photo has no arrow lamp, and drawing one would break E-086. The lit 6 and its spill carry "up".

## New moves
- a: `legend-swap-on-photographed-key`. A real object's printed face becomes the figure, set in its perspective in the material's light.
- c: `riso-on-dark-stock`, opaque inks on a chromatic dark paper with a solid-ink lit button.

## Colour
Only color.json tokens are used. No new colour requests.

## Open doubts
- a: the CSS affine is a parallelogram on a slightly domed cap. Check the legend's edges on the still.
- c: the riso cell (15 px at 2×) may soften the 7/5/4 numerals. That is accepted, because only the 6 is the focal point.

## Lessons (proposed for POSTERS.md)
- Swapping a legend on a photographed object: measure the face's three corners on the ×4 and place real text with a CSS affine. The figure then stays measurable text but reads as print on the object.
- A riso on dark stock needs opaque ink compositing (multiply vanishes on dark paper). Put the focal element in solid ink.
