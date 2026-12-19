# Cover and visual strategy · postmarket-2026-12-07 · 7 December · Close

Poster-artist + colorist (Opus). For Sol: generate every image with `engine/seedream.py`, compose and render. Colours come only from `color.json` (gate ✓). Cover slug `postmarket-2026-12-07-cover`.

**The news in one line:** Software stocks lifted the Nifty 50 (+0.87%, 25,921.20) while software rose 4.62% and property fell 2.04%. One sector carried the gain.
**Claim (both options, desk-approved):** Software stocks lift the market. Tension word: **lift**. Date label: **7 December · Close**.
**Gap to slide 2:** what rose and what sank underneath.

## Artwork decision (coverTest.artwork)

- offered: 79 (`studio/artwork/offers/postmarket-2026-12-07.json`)
- looked: `20261128-191440-shots-37` (backlit sliced silhouette), `20261130-173110-shots-09` (psychedelic gig-poster sheet), `20261128-191440-shots-44` (doodled 3D tile), `20261130-173110-shots-03` (voxel cloud)
- chose: `bm-20261128-191440-shots-37-postmarket-2026-12-07`. Already reserved with `art choose` + `art use`. File: `studio/editor-assets/postmarket-2026-12-07/cover-bm-20261128-191440-shots-37-postmarket-2026-12-07.jpg` (524×408).
- why: the reference's optical slicing (a figure dissolving into vertical strips) already looks like a bar chart. Turning the strips so they *rise* gives "lift" a picture, and the guitar can become a laptop. The tile is too close to Friday's glossy keycap (rest). The cloud is a sky concept (banned today). The gig-poster sheet's arches would repeat the latest showman and theatre world.
- taste: from `20261128-191440-shots-37`, `20261130-173110-shots-25` (the yellow submersible with 70%/50% bars). We take the economy of near-black on pale paper with one small spot of colour, and data told as one object.
- route (§7d) / mode (§7g): option a = **reimagine** (same medium: a high-contrast backlit photographic silhouette with optical slicing; same composition: figure on the right, quiet paper on the left). Option c = our own wild photograph (`from: story`).
- lineage: Sol saves `studio/posters/postmarket-2026-12-07-cover/lineage.jpg` (the bookmark beside cover a) and writes `coverTest.lineage` like this: "kept the backlit side profile, the pale paper, the one-direction slicing and the right-weighted composition. Fresh: the guitar becomes an open laptop with a jade screen, and the slices rise like a stepped bar chart instead of falling. The B logo is removed."
- Bookmark note: none on this picture.

## Type (both options, whole post)

- Display: **Funnel Display 800** (fallback Host Grotesk 700). None of the last 10 covers used it: Geist, Bricolage, Zodiak, Fraunces, Unbounded, Antonio, Big Shoulders, the condensed face midday used today. Its open, rounded grotesk counters stay readable at 360 px. Use −0.02em tracking, 0.94 leading and `PK.fitWidth`.
- Body/labels: **Inter** 500/600; labels at 28 px semibold, body at 44 px (storyboard spacing).
- Headline ≥ 132 px, ink `#0B2A30` on `#EAF2EC` (13.3:1). "lift" in jade `#00785A` (4.8:1, display size only) or ink with a 10 px jade underline. Date in `type_soft #4D6468`, 28 px semibold, 32 px above the claim.
- Chrome: top 110 px and bottom 92 px empty. Text sits ≥ 72 px from the sides. ≤ 12 words.

---

## Option a · same-art · REIMAGINE · "The sliced lift" (studio pick)

- **Seedream:** `python3 engine/seedream.py cover option-a --prompt "<below>" --ref studio/editor-assets/postmarket-2026-12-07/cover-bm-20261128-191440-shots-37-postmarket-2026-12-07.jpg`. Write `artworkReference` = that path and `seedreamAsset` into concepts.json.
- **Anchored from the reference:** a side profile facing left, backlit near-black silhouette with soft rim light in the hair, flat pale paper, crisp vertical slicing on one side of the body only, the figure weighted right with empty paper on the left, and fine grain.
- **Changed:** the guitar becomes an open laptop and the slices step upward. The logo goes, and one jade glow from the screen is the only colour.
- **Prompt (Seedream 5.5, 1080×1350):**
  > Reimagine the reference photograph in exactly its visual language: a high-contrast backlit side-profile silhouette, near-black deep teal (#0B2A30) against flat, even pale mint paper (#EAF2EC), a soft thin rim of light along the hair and shoulder, fine photographic film grain, crisp optical vertical slicing. Subject: a young Indian software engineer seen in strict side profile facing left, curly hair, open-collar shirt, holding an open laptop at hip height the way the musician in the reference holds his guitar. The laptop screen faces him and casts a small jade-green glow (#2EE6B0) on his chin, jaw and fingers; that glow is the only colour in the image. From his shoulder blade backward his body breaks into thin vertical slices with the same slicing as the reference, but the slices step UPWARD to the right like a rising bar chart: each slice slightly taller than the one before it, the last slices climbing out of the top-right edge of the frame. The figure fills the right 58% of a portrait 1080×1350 frame, his head at about 40% of the height, body cropped at the bottom edge. The left 42% of the frame and the top 12% are empty flat paper. No logo, no letters, no text, no watermark, no signature, no stage lights, no sky, no sun.
- **Headline zone:** x 72–540, y 150–640 (date at y ≈150, claim below on 3 lines: "Software stocks / lift the / market."). Art occupies x ≈ 470–1080. Any slices behind the type stay ≤ 4% ink density there; otherwise mask them.
- **Focal point:** the jade screen glow on the face, with the rising slices leading the eye up and right.
- **Loop (fixed camera, `window.coverLoop(t)`):** Sol masks the slice field into 4–5 cut-out strip groups with a clean inpainted paper plate behind them. A wave runs through them: each strip group rises about 14% of the frame height and settles, left to right, staggered 0.08 t apart. The peak covers about 12% of the frame. In response, the screen glow layer brightens and spreads over the jaw on the rise, and the figure's head and laptop layer tilts 2° up. **Hidden reset:** the wave leaves past the top-right frame edge. The next one starts from strips hidden behind the figure's back. At t = 0 and t = 1 the frame is the finished poster. The headline, date and framing stay locked. No zoom.
- New move: `rising-slice-wave` (the reference's optical slicing used as a live bar chart).

## Option c · wild · "The laptop jack" (from: story)

- **Seedream:** `python3 engine/seedream.py cover option-c --prompt "<below>"`. No reference image is needed. Optional `--ref` to the editor asset, for the grain only.
- **Idea:** a studio still-life photograph. A silver laptop is the jack. Its half-open lid props up and lifts a heavy carved sandstone block, a fragment of a classical exchange façade with two fluted column stubs and a cornice: the market's weight. At the low end of the tilted block, a small terracotta brick house model is sliding off into shadow (property −2.04%). It is wild because the software does physical labour: a fragile object holds the heaviest thing in the room. The cover is a mix of literal (laptop, buildings) and metaphor (jack, weight).
- **Prompt (Seedream 5.5, 1080×1350):**
  > High-key studio still-life photograph on a seamless pale mint paper sweep (#EAF2EC), hard single soft-box from upper left, crisp contact shadows, 85 mm lens at table height, shallow depth of field, real material texture. A thin silver aluminium laptop stands at the lower right, its lid half open and wedged upward like a car jack, the screen glowing jade green (#2EE6B0) on the underside of a heavy carved sandstone block. The block is a fragment of a classical stock-exchange façade, two short fluted column stubs and a cornice, tilted upward on the laptop side. On the low end of the tilted block a small terracotta brick toy house is sliding off the edge, one corner already in mid-air, falling into the block's shadow. A few grains of sand dust fall from the stone. The objects fill the lower 60% of a portrait 1080×1350 frame, the laptop and block from x 30% to the right edge. The top 40% is empty, evenly lit mint paper. No text, no logos, no letters on the laptop, no watermark, no people, no sky, no sun.
- **Headline zone:** x 72–1008, y 150–560 (claim on 2–3 lines across the top). Art occupies y 560–1258, and the house's falling corner may sit at about x 200, y 900.
- **Focal point:** the jade glow wedged under the stone.
- **Loop (fixed camera):** Sol uses three cut-out layers: lid, block and house, over a clean plate. The lid opens about 8° and the block rises about 7% of the frame height in response, moving more than 10% of the frame at the peak. The house slides down the tilt, tips and drops behind the laptop body, which occludes it. The screen glow brightens as the block rises. **Hidden reset:** while the house is behind the laptop, the block eases back and the house re-enters at its start mark, still hidden behind the lid edge. The finished frame returns at t = 1. The headline stays locked, with no zoom.
- New move: `laptop-as-jack-still-life`.

## Studio's pick

**a.** The cover is on the editor's art (§11 rule). The last 10 picks were a nine times and c once, so a stays the default.

## coverTest draft (Sol fills the measured values)

- claim "Software stocks lift the market." · tension "lift" · focal "jade screen glow + rising slices" (a) / "laptop under the stone" (c) · oneThing "one sector carried the index" · gap "what rose and what sank underneath" · typePx ≥ 132 · contrast 13.3 · style "backlit optical-slice photograph" (a) / "high-key still life" (c)
- story {news: "software +4.62% carried the Nifty 50 +0.87%; property −2.04%", shows: a "a coder whose body becomes rising bars" / c "a laptop jacking up the market's stone", mode: a metaphor / c mix, why: "the lift is one sector's work"}
- world (c) {place: "studio table", number: "the lift", props: "laptop, exchange-façade stone, brick house", headline: claim}

---

## Slides 2–8 (each line gives a and c; Sol uses the chosen option's line)

Models: slide 2 uses Seedream 5.5, slides 3–8 use Flash, and the same prompt, palette and dimensions go to each. Figures come from the layout engine and are never painted. **Pending figures stay out until confirmed** (notes.md, "Figures to recheck"): Sensex, VIX, breadth second source (42/8 is NSE-only), Realty second-universe check, every single-stock closing print, FII/DII, rupee and Brent. Never use the 15:35 closing-bell prints.

| # | Slot · ground | Option a (sliced silhouette world) | Option c (studio still-life world) | Composition |
| --- | --- | --- | --- | --- |
| 2 | Lock-in · data · paper `#EAF2EC` | **chart only, no picture art.** Compact index readout: Nifty 50, Sensex (once confirmed) and Nifty Bank in one row with the values in ink and the moves in jade. Below it, breadth as a 50-slat strip: thin vertical slats, rising ones taller in jade and falling ones short in coral. This echoes the slicing in data. Draw it only after the second source confirms it, otherwise leave out breadth. | Same data. The 50-slat strip becomes a row of 50 short stone-tile bars (CSS fill from one Flash texture tile `slide-2-stone-tile`, sandstone, flat, seamless). | Readout in the top third, slat strip full width (x 72–1008) in the middle, no oversized side numerals (rests E030). |
| 3 | Signature · ink `#0B2A30` · **cover hero returns** | Flash, `--ref` = the chosen cover's Seedream asset. *Negative print of the cover:* the same engineer in **pale mint** silhouette on deep-teal ink, now seen from low three-quarter rear, **raising the open laptop overhead with both arms**. The slices from his back have become a full staircase of tall light columns rising to the top edge, with jade light on their tops. Grain, the same slicing. | Flash, `--ref` = cover c. The same set, camera low at table level. The laptop is now **opened flat to 180°**, pressing the stone façade high above the frame's middle. Its shadow falls over three small brick houses on the paper below, lit only at the edges. The ground for this slide is the photo's darkened set graded toward ink. | Body text top-left (x 72–600, y 150–560). Art right/lower two-thirds. Follow nudge in aqua `#9FF2CF`, 28 px, in y 1080–1180, written from this story, with no arrow. |
| 4 | Body 1 + rehook · paper-step `#DCE8E0` | **chart** (`medium: chart`): horizontal sector bars from a centre axis. Software is jade at the top, Realty coral at the bottom, Pharma and Metal in type_soft. Each bar is cut into vertical slices by a CSS stripe mask, the post's slicing grammar. The rehook line comes 32 px after the data. | Same chart. Bar fills are textures: brushed aluminium for gains (Flash `slide-4-aluminium-tile`) and terracotta brick for Realty (Flash `slide-4-brick-tile`). | Chart fills ≥ 55% of the slide (y 330–1000). Labels attach to the bars. |
| 5 | Body 2 · **wild** · paper `#EAF2EC` | Flash: **lightbox X-ray catalogue.** An overhead view of about 40 real replacement car parts (brake disc, gear, piston, oil filter, bearing, spark plug, wiper arm), laid in a loose grid on a glowing pale-mint lightbox. They show as crisp near-black silhouettes with translucent edges, in the cover's silhouette language. One gear has a coral `#C42F52` paper tag (the tag is blank, and the figure is typeset). | Flash: **workshop flat-lay.** Top-down high-key studio photograph of the same about 40 parts in an exploded-catalogue grid on mint paper, with hard shadows and the cover's soft-box light. One gear has a coral tag. | Art bleeds top-to-middle (y 0–760). "1,650+" figure and caption below at x 72 (two sources ✓: filing + ET). artFact = the catalogue's breadth. |
| 6 | Proof · roundup · ink `#0B2A30` | Flash: **five tall documentary photo strips** in one image, side by side like five slices: a ship-to-shore container crane at a harbour (Karanja), a transmission tower, a refinery column, a pram wheel close-up (Swara Baby's offer), and a parked airliner tail with wheel chocks (SpiceJet). Backlit and low-key, each strip graded toward the ink, with no logos or airline marks. | Flash: **miniatures on a shelf:** five desk-scale models lit from the side on a dark ink-graded shelf: a toy container crane, a model pylon, a steel pipe valve, a baby's shoe and a model aircraft on chocks. | Image strip across the top 40% (y 150–620). An aligned list below with 16 px between items. Figures in aqua; the SpiceJet loss of ₹704.61 crore in coral-on-ink `#FF7A93`. |
| 7 | Body 3 + closing · paper-step `#DCE8E0` | Flash: two backlit sliced silhouettes at the right edge, a large gear (Milestone Gears offer, 8 Dec) and a classical column (the US Federal Reserve meeting, 8–9 Dec US time, decision 10 Dec IST). Their slices drift right. | Flash: a still life of a blank desk calendar flip block with a brass gear resting on top and a small marble column fragment beside it, high-key, on mint paper. | Calendar entries left (x 72–600) attached to dates in jade. Art in the right 40%, full height. Nikkei −0.54% (sourced) in coral. Closing line 32 px below. |
| 8 | Follow · jade field `#00785A` | Flash: **payoff:** the engineer's ink silhouette, small, walks off to the right edge. His trail of slices runs along the floor and starts to lift the silhouettes of a brick, a pill bottle and a steel bar: will buying spread beyond software? | Flash: **payoff:** wide shot of the studio table. Beside the laptop jack, a second small jack (a phone) has started to lift a single brick. The headline text stays in the layout. | Headline + follow line top-left, 40 px apart, in `#F4F8F5`. Small lines on an ink plate. Art in the lower 55%, never a flat solid card. The follow line comes from this post's own words (`follow.py check`). |

**Every slide:** each image carries one fact of its slide (`artFact`). No signatures or marks. Check a 100% crop. The cover hero returns on slide 3 only. Grounds follow the plan above (rests E218, no yellow follow card). Record every Seedream source in `seedreamAssets`.

## Hand-off state

- Done: palette (`color.json` in the carousel and poster folders, both ✓ `color_gate.py`; `palette_seeds.py check` ✓); artwork chosen and reserved; this strategy.
- Not done (Sol): Seedream for option a and option c, `concepts/a.html` + `c.html`, `poster.py concepts`, `carousel.py --options`, `jobs.py block "COVER OPTIONS postmarket-2026-12-07: …"`. After the pick: the finished cover, lineage.jpg, the loop (orchestrator), slides 2–8.
