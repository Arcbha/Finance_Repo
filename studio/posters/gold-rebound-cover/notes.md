# gold-rebound-cover · learn · carousel-cover (gold-rebound slide 1)

## Brief
Cover for the gold-rebound carousel. News: on Fri 27 Nov 2026 gold bounced 1.6% to $3,622.91/oz after its lowest level in over a year (Wed 25 Nov); silver +4.6%; the lift came in the US Thanksgiving lull while bets on another Fed hike next month still weigh. Claim = the storyteller's hook (coordinator update): **"Gold's holiday bounce comes with a Fed bill."** (8 words, tension "bill"). Kicker "27 November · Gold". Head font: Big Shoulders Display 800 (editor 2026-11-27: Boska rejected, "the heading font style is bad"). Editor treatment: classical marble statue on black, gold chains, grit; built in code.

## Facts (no figure on the cover; the story behind it)
| fact | source 1 | source 2 |
|---|---|---|
| G1 spot gold +1.6% to $3,622.91, Fri 27 Nov | news/inbox/gold-rebound/article.md para 1 | article-et.md 09:01:51 IST |
| G2 lowest in over a year on Wed 25 Nov | article.md para 1 ("15-month low two days ago") | article-et.md ("lowest level since September 2025 on Wednesday") |
| holiday lull eased selling | article.md para 3 | article-et.md "Thanksgiving holiday lull eases selling pressure" |
| F3 Fed expected to hike next month + early 2027 | article.md para 4 | article-et.md synopsis / 10:03:00 IST |
Full table: studio/carousels/gold-rebound/notes.md (G1–G3, F1–F4).

## Art (editor override, 2026-11-27)
Editor: "The statute is not good. Dont render a fresh composition the iamge I had shared , use the statue in its same shape size manner and use that as cover art just have more gold on it" and "The statue you made is comically, carton whereeas my refernce was real statue type which could be used as Hero Image gnere for hte poster".
- Art = studio/editor-assets/gold-rebound/cover-inspiration.webp (copy: assets/editor-statue.webp, 762×835), the editor's asset, licences held. Upscaled once (Lanczos ×1.417 to 1080 wide, image top at y 120), no redraw; shape, pose, crop, lighting unchanged (compare.jpg). The artist's mark on the image is left as it was.
- Ground: the photo's own edge rows mirrored into the 120 px above and 47 px below, blurred to tone + grain, graded into #0A0807; warm haze (#5B4F42, wisps #FFD9A0) behind the bust, vignette; soft elliptical shade under each claim block.
- More gold (recipes/editor_gold.py): the photo's own chain (gold hue mask inside a band round its two strands) mesh-warped into two longer drops, pinned at the neck, dropped 58 / 118 src px and widened 0.30 / 0.62 so the links thicken as they hang; each takes the stone's local light, a contact shadow down-right, the photo's grain; the original chain is laid back on top.
- recipes/marble_idol.py + gilded_idol.py: the rejected code-drawn bust, kept as history, not used by any layer.

## Loops (after the override)
1. Strip-unroll strands (chain texture re-laid on new curves): holes and stone patches → gap fill → smeared; tube shading → read as satin tubes with a chain print. Dropped.
2. Whole-chain mesh-warp clones: real links; sepia stone fringe → stricter hue mask (g/b > 1.45) and a band round the strands' centrelines.
3. Layout: claim top-right beside the raised face (3 gilded lines, line step = font size), "comes with a / Fed bill." bottom-right 32 px apart, kicker 30 px above; "bounce" over the right shoulder (2.3:1) → smaller top block + shade → 11.3:1.
4. Depth: haze colour #1E1812 was too close to the ground (flat 65 %) → #5B4F42 at 0.6 → flat 51.9 %, cinema 2.76.

## Measured
Depth (carousel measure): flat 51.9 % · cinema 2.76. Contrast: gilded 11.3–12.3 · cream 14.0–15.5 · "bill." 8.6 · kicker 7.0. Largest claim line 132 px. Spacing: kicker → claim 30 px, lines step = font size, "comes with a" → "Fed bill." 32 px.

## Colour
All from color.json. "bill." uses #8FA8FF (rim_cool) instead of tension_word #7C8CFF (6.6:1 on the ground; #8FA8FF 8.6:1 here). Colorist to confirm.

## New move
photo-chain-cloned-into-longer-drops: more jewellery made from the photo's own gold, mesh-warped (pinned at the neck, dropped and widened) so it stays photographic.

## Open doubts
- At 1:1 the clones' left side near the shoulder shows a short stretched column of links; at phone size it reads as layered chains.
- The haze lifts the statue's deepest shadows slightly (the lit stone is untouched).
- coverTest.story.mode is "metaphor" (the engine accepts literal|metaphor|mix); "editor art" is recorded in story.art and inspiration[].mode.

## Lessons (proposals for POSTERS.md)
- When the editor's own art is the picture, extend it with its own mirrored edge rows (blurred to tone + regrained), never stretch or crop the subject.
- More jewellery on a photo: clone the photo's own piece and mesh-warp it (pinned at the anchor, dropped + widened); unrolling it into a strip and re-laying it on new curves reads as a printed tube.
- The depth gate counts pixels within 14 levels of the median: a haze one ramp step above a near-black ground does nothing; lift it by ~40 levels behind the subject.
- PK.capTop/capHeight break when computed font-stretch is "100%" (canvas rejects the shorthand); line-height-1 block lines avoid the need.
