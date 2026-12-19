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


## Phase B · after the pick (2026-12-04)
- **Pick:** the editor tapped option **a** ("go with the studio's cover"). Recorded in concepts.json `picked`, poster.json `pick`, and studio/cover-picks.jsonl.
- **Finished cover:** poster.html is now final (scaffold note removed). Fixes in loop 1:
  - date label `data-t` changed chrome → kicker, so the poster no longer claims carousel chrome
  - `data-t` removed from the bleeding key image, so "Text in frame" no longer counts the picture as text
  - `coverTest.artMedium`/`language.medium` set to `photo` (gate "Editor art kept")
  - concepts now carry `from`
  - the taste reference is the editor-asset path
  - a soft studio light pool (neutral white, 7.5 %) plus a neutral vignette on the spruce ground (Depth 67 % → pass)
- Loop 2: sentence case and zero tracking on the date label, headline and legend (CAROUSEL.md type case). Audit: all ✓.
- **Loop written, not shot:** `window.coverLoop(t)`. The key is pressed down 168 px (≈ 12 % of the frame height). A neutral light sweep, masked to the key's own cut-out alpha (`assets/key-cut.png`), slides across the plastic. The key springs back past rest (the lift) and settles by t = 0.92. coverLoop(0) = the finished poster. There is no zoom and the text never moves. The Sol coordinator shoots it: `python3 engine/poster.py loop postmarket-2026-12-04-cover`.
- **Ceiling (named):** the editor's keycap now carries the story's figure, printed in the plastic's own perspective and light. The object is the news, not decoration.
- **Slides 2–3 (same artist):** `tools/key_cut.py` cuts the editor's key out of its void with a real alpha: the convex hull of its lit parts, so the shaded sidewall stays dark plastic. Both slides use only that photo's pixels; nothing is drawn.
  - s2 `postmarket-2026-12-04-s2`: three keys on the glacier-mint sweep, lifted to scale (95 px per 1 %), each move on its cap; 50 mini keys below for 19 rose and 31 fell
  - s3 `postmarket-2026-12-04-s3`: a strobe multiple exposure; the ghost printed 5.50 % is screened over the risen key printed +0.50
- Slide grounds and accents follow the colorist's `slides` plan. No new colour requests.

## Lessons (Phase B)
- A photographed object on a black void can go onto a light ground by cutting it out with the convex hull of its lit pixels. The shaded side then stays as dark plastic, which reads as studio light, not as a hole.
- A strobe/multiple exposure of a photographed object should add light (screen), not occlude. Earlier positions show through the final one, the way real film does.

## Revision round 1 (2026-12-04)
- 6.00% legend: data-t figure -> object (data-hero + data-cite kept) so the carousel type ladder counts the 124 px headline. Re-rendered: poster.png pixel-identical to the loop-era still (max diff 0); loop not reshot.
- Found poster.html edited after the loop (letter-spacing 0, kicker sentence case) without a render or reshoot; restored the values the loop was shot with so still, measure and loop agree. Blocker: carousel gate "Type case" (uppercase kicker, tracking -0.035em / 0.06em / -0.01em) needs a loop reshoot to clear.
