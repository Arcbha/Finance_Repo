# Cover strategy — midday-2026-12-12 · SAIL and the government's share sale

**News in one line:** the government put up to 7% of SAIL on sale at a ₹148 floor, 8.8% below the ₹162.25 pre-sale close. Big funds bid 6.74 times on day 1 and the green shoe was exercised; on retail's day, small investors walked past the same discount.

**Story shape:** versus (the institutional book against the retail book, same stock, same floor). **Business face:** none. SAIL is a PSU and is not in `studio/leaders.json`, so no leader photo (`leaderFace`: null, reason: PSU, no public-facing founder).

**Palette:** `color.json` (colorist, seeds p0012 + p0041, gates ✓). Roles in short: blush paper mat grounds `#FBE3DA` / `#F5CFC2` · steel navy type `#13284A` · burnt orange `#B23F0C` = the sale (floor, discount, the tension word) · molten `#F28A1A` = heat in the picture only · institution teal `#00708F` = the big funds and their full book · steel blue-grey `#6E7F99` = cold steel, the retail trolley, thin demand (never type). No dark page anywhere.

**Freshness:** resting = E030 (giant numeral in a side column beside the headline). No dawn/dusk, no clock world. A price tag was last used outside the last 5 posts; keep it a small paper hang-tag on the coil. It must not become a big red tag prop (E597).

## Artwork decision (record as `coverTest.artwork`)
```json
{"offered": 97,
 "looked": "20261128-191440-shots-08, 20261128-191440-shots-44, 20261128-191440-shots-21",
 "chose": "bm-20261128-191440-shots-08-midday-2026-12-12",
 "why": "Three low-poly papercraft cats on a blush paper mat, with the editor's note 'replace cats or dogs with something contextual with the story'. Three figures on one mat = the two buyers and the one who walked away; papercraft makes heavy steel feel handled and small, which is the point of a discounted sale.",
 "taste": {"from": ["20261128-191440-shots-08", "20261128-191440-shots-44"], "took": "08: faceted paper, soft top-left studio light, contact shadows, blush mat, shallow focus, figures in a loose row; 44: one hero object floating on a flat ground with energy around it (for c's composition only)"}}
```
Note from the editor taken and bent: the cats become story objects (forklifts, coils, a trolley), not other animals. 60/40: this post takes a picture as the base.
Reference paths: `studio/editor-assets/midday-2026-12-12/cover-bm-20261128-191440-shots-08-midday-2026-12-12.jpg` (= `bookmarks/20261128-191440-shots-08/01.jpg`, 510×406: small. Upscale ×4 with `engine/upscale.py` before using it as the Seedream image-to-image base).

---

## Option a · same-art: "The paper steel yard" (REIMAGINE, `coverTest.mode: reimagine`, `artMedium: photographed papercraft`)
- **Route:** Seedream 5.5 image-to-image on the upscaled bookmark. Anchored: camera height (low, a little above the mat), the straight-on lens, a loose left-to-right row of three subjects, the blush seamless paper mat and backdrop, soft top-left key light, real paper fibre, folded crease lines, crisp facet edges, soft contact shadows, shallow depth of field. Changed: the three cats become **(left) a teal low-poly paper forklift lifting a steel coil high**, **(centre, the focal point) a stack of three faceted paper steel coils, blue-grey with a thin molten-orange paper rim, wearing a small cream paper hang-tag on a string with "₹148" set by the renderer (leave the tag blank in the art)**, **(right) a small blue-grey paper shopping trolley, empty, turned slightly away, a few steps off.**
- **Framing (4:5, 1080×1350):** subjects in the lower 55%, the coil stack slightly right of centre, its top at about 48% height. Top 110 px and bottom 92 px kept clear for chrome. The upper 40% is the clean blush backdrop for the headline. Nothing on the moving forklift may sit under the type.
- **Medium/finish:** a photograph of real papercraft, never a CG render: matte cardstock, visible fibre at 100%, tiny imperfect glue seams, one fold slightly lifted. No SVG, no flat vector.
- **Headline (8 words, tension "cheap", says what happened):** "The government sold SAIL cheap. Big funds loaded up." Option for the desk: "SAIL went on sale. Big funds loaded up." (8). Sub (≤ 1 group): "₹148 floor · 8.8% under the last close". Headline navy, tension word burnt orange; sub `#4B5873`.
- **Type:** a soft heavy geometric/rounded display face that feels cut from card (not used in the last 10 covers), at ≥ 120 px; Inter for the sub.
- **Motion (`motion`):** `action`: "The teal paper forklift lifts its steel coil up and lowers it back down in a steady rhythm, and the small paper price tag on the coil stack swings gently on its string." `still`: "the paper mat, the backdrop, the coil stack itself, the empty trolley." `loop`: `pingpong`. The type sits over the still backdrop, clear of the forklift's travel.
- **What beats the reference:** the trio *acts the story*. Two subjects are working and one is idle, so the versus reads in one glance without a number. Named ceiling: the characters perform the number.

## Option c · wild: "Clearance on a 20-tonne coil" (NEW, real-photo medium)
- **Route:** Seedream 5.5, new, photographic. A real steel-plant coil yard, cool blue-grey haze: one **red-hot hot-rolled steel coil** hangs from an overhead crane's hook and chains in the middle of the frame, its outer wraps glowing molten orange, cooling to blued steel at the core. Tied to the crane chain with plain string is a **supermarket-style cream paper clearance tag** (blank in the art; the renderer sets "₹148" and "8.8% off"). Far below in soft focus at the bottom right, one tiny figure in ordinary clothes walks away carrying a shopping bag, back to camera. Two teal yard forklifts are parked at the left edge, already loaded.
- **Wild beat:** a retail clearance sticker on industrial tonnage. A government stake sale is framed as a shop's end-of-season sale that the shoppers walked past.
- **Framing:** coil centre, slightly above middle; the upper 30% is a pale hazy roof and skylight wall for the headline on a `#FDF4EF` plate, or the headline set straight on the haze if header contrast measures ≥ 3:1. Chrome zones clear. The walker sits at bottom right inside the safe area, away from the "Swipe →" corner.
- **Light/texture:** cold ambient daylight from the skylights, the coil as the only warm light source, heat glow on the chains, fine dust in the air, real 35 mm grain, shallow depth on the walker.
- **Headline (8 words):** "Government sold SAIL 8.8% cheaper. Retail walked past." Condensed industrial grotesk display, navy on the plate, "cheaper" in burnt orange.
- **Motion:** `action`: "The glowing coil sways gently on its crane chains and the clearance tag swings with it, while heat shimmer and a thin curl of steam rise off the hot steel." `still`: "the yard floor, the walls, the parked forklifts, the walking figure." `loop`: `pingpong`. The headline plate sits over the still roof wall, not over the chains.
- **Fact caution:** "Retail walked past" rests on the 16.5% retail book, which has a single source (A). The claim is qualitative, with no number on screen. The desk-editor confirms it or swaps it for "Big funds bid 6.74 times." (option a's line avoids it).

**Studio's pick (`chosen`): a**, built on the editor's art. The last 10 picks are mostly `a`, so option c is built to the same floor and is a real alternative.

---

## Slides 2–8: art briefs per option
Seedream 5.5 for slide 2; 5.0 Flash from slide 3. Every art carries its slide's `artFact`; data art fills ≥ half the slide. Grounds and roles follow `color.json.slides`. **If a wins:** every slide is a new photographed papercraft piece on the same mat, with the same light and the same hand (gate "Same artist"). **If c wins:** every slide is a new photograph from the same yard, with the same haze and the same single warm source.

| # | job | artFact | a · papercraft | c · coil-yard photo |
|---|---|---|---|---|
| 2 | lock-in | ₹162.25 close vs ₹148 floor = 8.8% | Two paper steel bars standing to scale, the shorter one with a paper strip sliced off the top (the 8.8%, molten-orange cut edge); figures set by the renderer beside the bars. No side-column numeral (E030). | Two real coils side by side, one with a measured band chalk-marked and cut away, glowing at the cut; figures on a paper label. |
| 3 | what happened + follow | Up to 7% (3.5% base + 3.5% green shoe), ₹4,279 crore at the floor; institutions Thu 10 Dec, retail Fri 11 Dec | `coverEcho`: the teal forklift returns in a new pose, reversing with two coils (base + green shoe), with a paper ticket stub on its mast as the follow carrier (follow footer in `#B23F0C`, no arrow). | The crane hook returns from above, now carrying two coils on one spreader bar; a yard ticket clipped to the chain is the follow carrier. |
| 4 | mechanism | Floor is a reserve; day 1 institutions, day 2 retail; 10% retail quota = 2.89 crore shares | Two paper loading bays side by side marked by folded paper day-cards (renderer types "Thu" / "Fri"): a big teal bay piled high, a small blue-grey bay holding a reserved 10% stack under a paper rope. | Two gates of the yard from above (drone view): one crowded with teal forklifts, one small gate with a single reserved stack. |
| 5 | WILD rehook | By retail's day the gap had shrunk: ₹148 was 6.8% under Thursday's ₹158.74 close (8.8% before) | Form change: a paper measuring ribbon stretched between two coils, the orange stretch visibly shorter on the second ribbon; a top-down close-up, not a row. | Form change: a tight side view of the cover's coil set down and cooling, its glowing orange band now visibly thinner than on the cover (the heat = the discount fading), blued steel taking over. |
| 6 | evidence | Institutional book 6.74 times on day 1; green shoe exercised; retail book thin (number only if a second source arrives) | Two paper order books (folded paper ledgers) to scale: a teal tower about 6.7 units tall against a short blue-grey sheet stack. | Two real stacks of coils to scale on the yard floor: a tall teal-tagged pyramid and a low stack. |
| 7 | what to watch + closing | ₹148 floor as the level to watch against the price | A paper strip of floor line (orange) laid across the mat, one coil rolling along it. | The coil set down on the yard floor next to a painted orange floor line. |
| 8 | solo follow | — | The empty trolley again, now one paper coil inside, with the follow line as its own words. | The walker from the cover, turned back towards the yard. |

**Words:** never name the source outlet; no buy/sell or "subscribe/skip" language; acronyms: OFS is written out as "offer for sale"; SAIL and PSU are allowed as names.
