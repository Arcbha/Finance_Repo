# Cover strategy · midday-2026-12-09 · Swiggy · shape: zoom

Poster slug `midday-2026-12-09-cover` · 1080×1350 · two options (COVER-PLAYBOOK §11) · studio pick **a**.
Palette: `color.json` (colorist, butter-wall-swiggy-orange-seat-kraft-parcel) — same tokens in `studio/posters/midday-2026-12-09-cover/color.json`.
News in one line: Swiggy hit a record intraday low of ₹169 and rallied up to 10% off it the same session, on the same report that Instamart will exit about 10 smaller cities.

## Palette roles (all slides)
- Ground `#F4EDC8` butter wall · step `#ECE3B4` · paper `#FBF8EA`. One light ground family on 1–8; no dark page, no alternation (E218 resting), no earth, no noir.
- Ink `#10203E` (13.7:1) · soft ink `#4A5675` for subs and chrome.
- Swiggy orange carried (editor 2026-12-09, COLOR.md B2C brand-colour rule): type orange `#A6420A` = the rally, the smaller loss, what the market now pays for (5.2:1 ground · 4.8:1 step · 5.8:1 paper); bright orange `#F47B20` (shade `#C9560C`) = the glossy seat and printed marks only, never text (2.3:1).
- Cobalt `#0F4AA0` = the fall, the loss, the record low, the exited cities (7.1:1).
- Kraft `#C69A6A` · shade `#A97C4E` · lit edge `#DDBB8F` = the Swiggy parcel carton, picture object only, never a page ground.
- Peach `#FCD7B8` = soft tag fill (ink on it 12.0:1).

## Fonts
- Display: **Unbounded 800** (rounded wide geometric — the carton's puffy screen-print letters; leaves Zodiak's serif class, not in the last 12 covers). Body: **Inter 500/600**.
- Option c only: Cabinet Grotesk 800.

---

## Option a · same art (studio pick) — "the box at the bottom of the seat"
- Reference: `bookmarks/20261128-191440-shots-46/01.jpg` (copy: `studio/artwork/bm-20261128-191440-shots-46-midday-2026-12-09/art.jpg`) — a white gable-top carry box on a glossy green moulded seat, studio light. Small (506×390): use it as the Seedream i2i base; upscale only if Sol keeps any of its own pixels (`engine/upscale.py --scale 4`).
- Route: **reimagine** (photo stays photo). Anchored: gable carton + die-cut handle, glossy moulded shell, soft daylight from the left, mirror reflection in the plastic, puffy screen-print ink, seamless pale wall. Changes: low three-quarter side angle so the shell's profile reads as a deep dip (high rim off frame-left → low at the box → shorter right rim climbing back), seat recoloured glossy Swiggy orange `#F47B20` (shade `#C9560C`), the carton made the real brown kraft Swiggy parcel `#C69A6A` / `#A97C4E` / `#DDBB8F` (editor 2026-12-09), HOP and the slogan gone, the carton's side carries one screen-printed two-colour tick on a cream `#FBF8EA` keyline: a long stroke down in cobalt `#0F4AA0` ending in a small down-arrowhead at the low, then a shorter stroke up in orange `#F47B20` ending in an up-arrowhead (cobalt vs orange 3.1:1, cobalt vs kraft 3.3:1). **No letters or numbers in the picture.**
- Seedream 5.5 prompt and negative: `studio/posters/midday-2026-12-09-cover/concepts/concepts.json` → `concepts[0].seedream`. Save as `studio/posters/midday-2026-12-09-cover/assets/seedream/option-a.png`.
- Framing: box centred, top edge ≈ 58 % of height; upper 42 % empty butter wall for the claim. Layout **centered-top** (not stack-top-left).
- Type (page `concepts/a.html`): wordmark centred top 44 · `NSE: SWIGGY` 24 px tracked, centred at 122 · claim Unbounded 800 in three lines centred — "Swiggy hit" 124 / "a record low," 94 / "then **rallied 10%**" 80, "rallied 10%" type orange `#A6420A` · sub "Same day, same news" Inter 600 34 px soft ink at 500 · Swipe → bottom right. All type on the still wall, none on the box.
- coverTest: tension *rallied* · focal the carton in the dip · contrast 13.7 · typePx 124 · gap "Why would the market buy a business shrinking its map?" · 3-second test 5/5 (what: Swiggy record low + rally · who: Swiggy named · tension: low vs rally · one focal: the box · gap: why).
- World: place = a studio, one box on one seat · number = the seat's profile is the price line (rim ≈ ₹416.50 close, dip = ₹169, short rim = bounce) · props = the printed line · headline = the claim.
- Motion (pingpong): the carry box rocks gently side to side in the bottom of the seat, a few degrees toward the low rim and back, its reflection rocking with it. Still: the seat shell, the wall, the floor; camera locked.
- New move: a piece of furniture's profile used as the price chart.

## Option c · wild — "the aisle that is the chart"
- Route: **new** (from the story alone; Seedream 5.5 text-to-image). Prompt/negative: `concepts[1].seedream`. Save as `assets/seedream/option-c.png`.
- Picture: a quick-commerce dark-store aisle seen straight side-on at eye level; steel shelving, orange uprights, white shelf edges; kraft crates stacked per bay, stepping down from very tall at the left to two **empty** bays right of centre with small blank cobalt tags (the cities being shut, the record low), then the last bay restocked one crate higher (the bounce). Warm butter light, strip lights, faint haze. Lower 40 % = polished pale floor, empty. No labels, no people, no logos.
- Type (page `concepts/c.html`): layout **bottom-band** on the floor — `NSE: SWIGGY` left and sub "Same day, same news" (cobalt) right at 808–812, claim Cabinet Grotesk 800 left-aligned "Swiggy hit a" 124 / "record low," 124 / "then **rallied 10%**" 106 from 856.
- coverTest: tension *rallied* · focal the empty bays and the one bay climbing back · contrast 15.2 · typePx 124 · gap "Why would the market cheer empty shelves?" · 3-second test 5/5.
- Motion (cycle): the cobalt tags swing on their clips, the strip lights flicker softly, haze drifts. Still: shelving, crates, floor, walls; camera locked. Doubt: the tags are small — if `poster.py loop` says the motion area is too small, ask Seedance for a stronger haze drift through the whole aisle light rather than adding moving parts.

---

## Downstream slides 2–8 (direction for option a; if c is picked, the same plan with the aisle as the world: crates, shelf edges, tags, strip light)
One artist, one series (§7g): every picture slide is a new studio product photograph by the same hand — the kraft Swiggy parcel, the glossy orange seat, the butter seamless wall, soft left daylight, mirror reflections, screen-print ink. Data is made from that material (printed on cartons, stacked cartons, the seat's curve), never a flat chart beside it — except slide 6, the one `medium: chart` slide, set on paper with the same ink colours. Layouts follow the storyboard; neighbours differ; no round motifs anywhere (no coins, dials, suns, rings).

| # | Layout | Picture (Seedream 5.0 Flash from slide 3; slide 2 on 5.5) | artFact | Facts | Copy space |
|---|---|---|---|---|---|
| 2 | numeral-bleed | ₹169 typeset huge in Unbounded cobalt, bleeding off the left edge; a slim photographed strip of the orange seat rim runs through the numeral as "today's line", dipping under the 1 and lifting past the 9 | ₹169 = the record low, the line through it = the same-day bounce | F1, F4 | ₹895 crore and labels in ink on the butter ground, right column |
| 3 | full-bleed-caption | **coverEcho** — the same carton, now tipped up on one corner, climbing out of the dip toward the short right rim (mid-rock, caught going up); a second, ghosted faint print of the tall left rim reads as December's height | the box leaving the low = "the market now pays for a smaller loss, not a bigger map" | F6, insight | heading + insight on the wall top 45 %; follow footer in type orange, 28 px, no arrow |
| 4 | split-vertical | left: one carton opened from above showing three printed cost bars inside the kraft lid (rent, staff, delivery) in cobalt; right: a short stack of tiny order tickets on the seat, too few to fill the box | a small-city store's daily cost vs too few orders | F2, F5 | labels Rent / Staff / Delivery / Orders a day on peach paper tags (typeset, not in the picture) |
| 5 | statement (WILD) | type only: "The retreat is the rally." set across the butter page, "retreat" cobalt, "rally" type orange, the full stop a small printed carton-handle cut-out | the retreat and the rally are one thing | F1, F4 | the sentence is the art; body line below in ink |
| 6 | inset-zoom (chart) | the year's 13 verified closes from `prices.json` as an ink line on paper; the fall segment cobalt, today's bounce tick type orange; an inset zoom of 9 Dec (₹169 → the bounce) | ₹1 lakh at the ₹416.50 close → about ₹42,000 at ₹174.70 | F6 (+ F1 for the intraday low, labelled intraday) | screenshot slide: makes sense alone |
| 7 | magazine-columns | top-down photo of three kraft cartons in a row on the butter wall-floor, each lid printed with one plain icon-free stripe of colour (orange, cobalt, ink) as column heads | three things to watch: the January quarter's loss, more city exits, Blinkit and Amazon Now | F4, F2, F7 | columns typeset on paper below |
| 8 | centered-poster | follow slide on the same butter ground; its device = the carton's handle seen close, with a peach paper tag tied through it carrying the follow line | — | — | "Every big move has a reason." + own follow line, "Follow The Rupee Magazine" type orange ≥ 56 px; no arrow, no dark switch |

Rules for Sol: never letters or numbers inside a Seedream picture (typeset everything); words never on a moving object; facts only from notes.md (₹169 and the bounce are intraday — say so; "up to 10%" per Mint; JPMorgan only attributed or not at all); no Swiggy/Instamart logos on any picture.

## coverEcho (slide 3)
`{"element": "the kraft Swiggy parcel carton", "cover": "resting at the bottom of the seat's dip, rocking", "s3": "tipped on one corner, climbing out of the dip toward the shorter rim", "context": "the low and the bounce came from one report — the box is already leaving the bottom because the market now pays for a smaller loss"}`
