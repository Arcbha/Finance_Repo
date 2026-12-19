# evening-2026-12-07 — cover + visual strategy (poster-artist → Sol)

**News in one line:** In July–September, India's fixed investment grew 10.4% (7.2% a year earlier) while household spending grew 7.1%: the country built faster than it shopped. Equipment orders (Larsen & Toubro) show the build side; sales volumes (Hindustan Unilever) show the basket.
Figures on the cover/slides are typeset by the renderer only after two sources are in notes.md (Mint article + MoSPI press note p.3 for 10.4 / 7.1 / 7.2; L&T and HUL figures from the storyteller's facts). No figure lives inside a Seedream image.

**Palette:** `color.json` here and in `studio/posters/evening-2026-12-07-cover/` (colorist, gate PASS). One olive-black ink 1F2D21 on chalk paper F4ECD6, a safety-orange spot E06A1B for investment, an oxblood-berry spot 8C2141 for households. Paste the `seedream` line from color.json into every prompt.

**Resting (freshness, do not use):** E030 giant numeral in a side column beside the headline (slide 2) · E218 dark/light alternating grounds before a solid follow card. No dawn/dusk, no sky as the idea.

## Artwork decision
- Offered 109 bookmarks. I looked closest at `20261128-191440-shots-30` (engraved tortoise with a trophy), `20261207-172447-shots-18` (painted city market square) and `20261207-172447-shots-17` (painted forest with torch beam).
- **Chose `20261128-191440-shots-30`.** Shelf id `bm-20261128-191440-shots-30-any-2026-12-07`, reserved (`art use`). File: `studio/editor-assets/evening-2026-12-07/cover-bm-20261128-191440-shots-30-any-2026-12-07.jpg` (original `bookmarks/20261128-191440-shots-30/01.jpg`, 532×398).
- Why: the fable already tells the story (the slow, heavy one won), and the picture shows a big detailed figure next to a small one. That size pair becomes the data: 10.4 against 7.1, so the small figure is about 68% of the big one's height.
- Marks to clean (E-056): the captions "(detailed version - 2")" and "(simplified version - 1")" and the cut-off "SM" stamp at the right edge. Don't carry any of these into references or outputs. Crop them off the reference before passing `--ref`, or tell Seedream "no captions, no lettering".
- Taste drawn on (for coverTest.artwork.taste): 20261128-191440-shots-30 (single-ink engraving, cross-hatched volume, white paper, no ground line) and 20261207-172447-shots-18 (a dense, busy market as a picture of households, carried into slide 4).
- coverTest.artwork = `{"offered": 109, "looked": "20261128-191440-shots-30, 20261207-172447-shots-18, 20261207-172447-shots-17", "chose": "bm-20261128-191440-shots-30-any-2026-12-07", "why": "fable of the slow builder winning + the reference's big/small figure pair = 10.4% vs 7.1% to scale", "taste": {"from": ["20261128-191440-shots-30", "20261207-172447-shots-18"], "took": "single-ink engraving hatch on bare paper; a crowded market for the household side"}}`

## Cover claim (≤ 9 words, a tension word, no short forms)
- Lead: **"India built faster than it shopped"**: tension "faster than", 6 words.
- Alt: **"Builders outran shoppers in India's growth race"**.
- Sub-line (optional, ≤ 6 words, small): "Investment 10.4% · spending 7.1%". Set it only once both sources are confirmed.
- Type: a condensed engraved-era serif or wood-type grotesk from library.css, set heavy in ink at ≥ 120 px. Keep the top 110 px and bottom 92 px clear. Leave ≥ 72 px at the sides. The headline is set by the renderer and never generated.

---

## Option a · same-art — REIMAGINE the engraving (studio pick)
- **Route:** reimagine. Seedream 5.5 image-to-image, `python3 engine/seedream.py cover option-a --prompt "…" --ref studio/editor-assets/evening-2026-12-07/cover-bm-20261128-191440-shots-30-any-2026-12-07.jpg`.
- **Reason:** keep the editor's engraving language and the big/small pairing, but recast it. The trophy-holding tortoise becomes the builder, and the small figure becomes the shopper.
- **Anchored from the reference:** single-ink copperplate/woodcut engraving with parallel and cross-hatch lines that follow form. Bare white paper with no background scene, only a short hatched contact shadow. Three-quarter frontal standing pose. Large figure on the left half, small figure on the right. Eye-level camera, no perspective drama, generous paper around both.
- **What changes (fresh angle):**
  - The tortoise's shell is a construction site. A small engraved tower crane rises from the top of the shell with a girder on its hook. The shell plates are poured concrete floor slabs with rebar ends, and a hard hat sits on its head. In one arm it holds the trophy up at chest height.
  - The small figure is now a **hare**, a step behind at about 68% of the tortoise's height. It carries two shopping bags (loose vegetables, a bar of soap, a tea packet, all unbranded) and looks across at the trophy.
  - Spot plates: orange on the crane, girder, hard hat and the trophy's inner bowl. Berry on the hare's bags only.
- **Seedream brief (a):** "Two-plate engraving print in the exact style of the reference: fine parallel and cross-hatched engraved lines, single olive-black ink on bare chalk-cream paper, no background scene, short hatched contact shadows. Left, large: an upright tortoise in three-quarter view, hard hat on its head, holding a big engraved trophy cup at chest height with both arms. Its shell is built like a construction site, with concrete floor slabs, rebar ends and a small lattice tower crane rising from the top of the shell, a steel girder hanging from the hook. Right, smaller (two-thirds the tortoise's height), one step behind: an upright hare holding two paper shopping bags of unbranded groceries (leafy vegetables, a soap bar, a tea packet), glancing at the trophy. Flat safety-orange spot ink (E06A1B) only on the crane, girder, hard hat and the inside of the trophy bowl; flat oxblood-berry spot ink (8C2141) only on the hare's bags. No lettering, no captions, no signature, no logos, no blue. Portrait 4:5, 1080×1350. Leave the top 34% as empty paper for the headline; figures stand on the lower 62%, feet at 88% height."
- **Negative space:** top 34% empty paper for the headline (two lines). Optional sub-line under the headline, left-aligned. Bottom 8% clear.
- **Focal point:** the trophy in the tortoise's arms, with the crane above it.
- **World (coverTest.world):** `{"place": "an engraver's print of a race finish", "number": "10.4 vs 7.1: the figures' heights to scale (hare = 0.68 × tortoise)", "props": ["crane on the shell = construction 9.8%", "girder = equipment orders", "shopping bags = household spending"], "headline": "India built faster than it shopped"}`
- **New move (newMove):** two spot plates with fixed story meanings across a single-ink engraving. The colour is the data key (orange = built, berry = bought), with no legend needed.
- **Fixed-camera loop (a):** the page and headline are locked and nothing zooms.
  1. *Hero:* the crane on the shell swings its jib about 40° left and back, and the girder on the hook swings with a lag (layer: crane + girder, cut out from the generated image and pivoted at the mast base). Period: t 0→1.
  2. *Response:* the tortoise raises the trophy about 60 px at t ≈ 0.35 and lowers it by t ≈ 0.7 (layer: arms + trophy, with a clean inpainted shell behind).
  3. *Third, independent:* the hare takes one hop forward at t ≈ 0.55 and lands back on its mark by t ≈ 0.85, bags swinging (layer: hare + bags over a clean paper plate; a hatched dust puff fades in and out at its feet).
  - Reset: every layer is back at rest by t = 1, matching the poster. The crane sweep plus the trophy lift covers over 10% of the frame at peak. Ask Seedream for a clean-plate variant (same seed or prompt "without the hare", "without the crane") or inpaint behind the cut-outs. Check the seam at phone size.

## Option c · wild — a photograph: the crane lifts the shopping cart
- **Route:** new (story-born, `"from": "story"`). Seedream 5.5, `python3 engine/seedream.py cover option-c --prompt "…"` with no ref (optional composition ref: none needed).
- **Reason:** the quarter in one surreal, true-feeling photo. Investment did the lifting and household spending rode along with it. It is wild because it's a real-photo world, not print, and a construction crane hoisting a full supermarket trolley is an image that stops the thumb.
- **Seedream brief (c):** "Documentary photograph, overcast flat daylight, 35 mm lens, slight film grain, real materials. A half-built concrete building frame fills the lower third: grey slab edges, rebar, timber formwork, a stacked pallet of cement bags. A safety-orange (E06A1B) lattice tower crane rises from the right edge. From its hook hangs a full steel supermarket shopping trolley on four chains, mid-air at about 55% frame height, slightly swinging. It is loaded with unbranded household groceries: rice sacks, soap bars, tea packets, cooking oil, a pressure cooker, with one oxblood-berry (8C2141) shopping bag on top. The sky is plain pale cream-grey haze (F4ECD6 to E3D4B0), no sun, no clouds with drama, no birds. Colours: olive-grey concrete, crane orange, the berry bag, everything else neutral. No people's faces, no lettering, no logos, no watermark. Portrait 4:5, 1080×1350. Leave the top 30% as clean haze for a headline."
- **Negative space:** top 30% haze for the headline in ink 1F2D21 (12:1 on the haze; add the paper scrim rgba(244,236,214,0.88) only if the haze varies).
- **Focal point:** the trolley on the hook.
- **World:** `{"place": "a building site under construction", "number": "investment 10.4% lifts households 7.1%: the trolley hangs at the 7.1 storey of a frame that reaches 10.4", "props": ["crane = investment", "trolley of groceries = household spending", "cement pallet = construction 9.8%"], "headline": "India built faster than it shopped"}`
- **Fixed-camera loop (c):**
  1. *Hero:* the trolley rises about 140 px on the hook and swings about 6° (layer: trolley + chains, cut out over a clean haze plate).
  2. *Response:* the crane's trolley carriage slides out along the jib and the hook line lengthens and shortens to match (layer: carriage + cable). The trolley's soft shadow on the slab slides with it.
  3. *Independent:* the berry bag on top tips and settles, offset in time.
  - Reset: the trolley lowers back to its mark at t = 1. Nothing moves in the text area, and there is no zoom.

**Studio pick: a**, because it's built on the editor's art (rule). Recent picks went a 8/10 times, and the editor picked c once today (midday). Build c to the same finish so the editor's switch costs nothing.

---

## Slides 2–8 (series for the chosen cover)
One artist, one series. If **a** wins, every slide is a new two-plate engraving by the same hand: single olive-black ink, chalk paper, orange spot = built, berry spot = bought, hatch and contact shadows matched to the cover. Check each side by side with the cover. If **c** wins, every slide is a photo from the same overcast building-site/market world: same lens, haze and grade, with the same orange/berry spot logic on real objects. Slide 2 uses Seedream 5.5, slides 3–8 use 5.0 Flash with the same brief, palette line and the chosen cover as `--ref`. Charts and figures are always renderer layers, and every art carries its slide's `artFact`.

| # | Story (from storyboard when written) | Art brief (a / engraving) | Copy space | artFact |
|---|---|---|---|---|
| 2 | The split: investment 10.4% (7.2% a year ago) vs household spending 7.1% | **The race ledger.** A long engraved running track seen side-on across the full width, in two lanes. The tortoise-builder in the upper lane hauls a girder on a sled, the hare-shopper in the lower lane trots with bags. Lane surfaces are hatched, and the renderer draws the bars to scale over them (orange lane to 10.4, berry lane to 7.1, a faint ink tick for last year's 7.2). Art + bars fill the middle 60%. **No giant numeral in a side column (E030):** the figures sit at each bar's end. | headline top 22%, footnote bottom 10% | 10.4 vs 7.1 as lane lengths |
| 3 | Signature art + follow nudge: where the money went (construction 9.8%, cement, bricks, tiles, fittings) | **Cover echo, new pose, in context.** The same tortoise, hard hat on, now kneeling on a half-built slab and guiding a girder down from its own shell-crane, with cement bags and a stack of tiles beside it. Orange spot on crane, girder and hard hat. Medium three-quarter shot, figure in the lower 55%. | story text top 35% on paper; follow footer (berry 8C2141, subtle, no arrow, the post's own line via `follow.py check`) bottom 9% | construction 9.8% |
| 4 | Households: spending 7.1%, trade/hotels/transport 6.9% | **The busy market, slower.** The hare in a crowded engraved weekly market lane (taste from 20261207-172447-shots-18: dense stalls, awnings, crates). It pauses at a stall weighing a bag, and the crowd is drawn with dense hatch. Berry spot on bags and awnings only. Ground kraft E3D4B0 behind the print. Art fills the lower 60%. | headline + 2 lines top 32% | 7.1% / 6.9% |
| 5 | **WILD**: Larsen & Toubro equipment orders (figure from notes) | **The inverted plate.** A form change, same hand: a full-bleed macro of an engraved tunnel-boring-machine cutter head facing the viewer. The lines are cream on olive-black, like the printing plate itself, with orange-hi FF8A3D spot only on the cutting discs. It fills the frame edge to edge with a slightly off-centre axis. Renderer sets the order figure big in cream over the dark hub. The only dark slide. | figure + 1 line in the dark hub, lower-left 40% | the order size |
| 6 | Hindustan Unilever sales volumes (figure from notes) | **Soap bars to scale.** An engraved still life of soap bars, tea packets and detergent boxes (unbranded) lined up in rows on a shop shelf. The number of rows or how full the shelf is reads as the volume growth, and the renderer marks the rows. Berry spot on the packs. Shelf fills ≥ 50% of the slide, on kraft. | headline top 25%, figure beside the shelf | the volume growth |
| 7 | Closing: what next (S&P raised its FY28 forecast to 7.2%; will spending catch up?). No CTA line. | **The next lap.** A long engraved road to a low horizon, empty paper sky (no sun). The tortoise and hare small in the mid-distance walking side by side, the hare now level and carrying fewer bags, the crane folded on the shell. Small orange and berry spots only. | text top 40%, road in the lower half | 7.2% forecast |
| 8 | Follow, solo slide | **An engraved finish-line ribbon medal** (or a race plaque) hanging on paper with one orange spot on the ribbon. The renderer typesets the post's own follow line across the plaque face. It is an object of this world, not a solid colour card and not the V-01 kit. | follow line + handle centred on the plaque | — |

Rhythm: paper · paper · paper · kraft · olive-black · kraft · paper · paper, with only one dark slide so nothing alternates before the follow slide (E218). Layouts must rotate (each slide declares `layout`), and neighbouring slides never share a look.

## Notes for Sol
- Record `seedreamAsset` per cover option in concepts.json, and `artworkReference` = the editor-assets path on option a.
- Ask Seedream for a cleaned, upscaled base if the reference crop is soft (`engine/upscale.py`, per studio/UPSCALE.md). Never search the web for a larger copy.
- Inspect every output at 100% for stray lettering, signatures or hatch "text". Inpaint a `-clean` copy if any appear.
- Stop at the two-option checkpoint (`jobs.py block … "COVER OPTIONS evening-2026-12-07: …"`).

## Cover options render

Both options use Antonio and Satoshi. Option a uses `assets/seedream/option-a.png` in the cover poster folder, generated from the reserved tortoise reference. Option c uses `assets/seedream/option-c-photo.png`. The first c output followed the engraving instruction in the shared prompt. The new request applied the approved colours to the photograph without the engraving instructions. Estimated Seedream spend for all three requests was US$0.068.

Use the sourced story and slide claims in `notes.md` and the slot plan in `storyboard.md` with the selected visual direction. Keep the nominal spending shares distinct from the real growth rates. The cover stills include the reporting period and the year-on-year basis.
