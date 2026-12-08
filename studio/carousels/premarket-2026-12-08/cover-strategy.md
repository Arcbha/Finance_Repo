# premarket-2026-12-08: cover and visual strategy (poster-artist → Sol)

**The news in one line:** Brent was below $90 a barrel before India opened, as Gulf exports recovered, while Nvidia led US tech lower overnight (Dow −0.7%, Nasdaq Composite −1.5%) ahead of the Fed. Cheaper oil helps India's import bill, and the US tech fall tests sentiment.
Figures appear only as renderer type, using the two-source facts in `notes.md` (F1 Brent threshold, F3 Dow/Nasdaq, F2 GIFT Nifty direction). No number is drawn into a Seedream image, not even on the price board.

**Palette (colorist, gate PASS):** `studio/carousels/premarket-2026-12-08/color.json` = `studio/posters/premarket-2026-12-08-cover/color.json`, theme `forecourt-sky-tomato`, seeds p0538 · p0522 · p0015 (reshaped, `palette_seeds.py check` ✓).
Option a: powder sky C9E3E8, stone EFE3CF, petrol-teal ink 10303A. Tomato E04A32 means fuel price only. Sodium amber F5B841 appears only on dark grounds or lit lamps.
Option c: dark crude 0E1C20 with the same tokens. Paste `seedream` (a) or `seedream_c` (c) from color.json into every prompt.

**Resting (freshness, avoid):** E030, a giant numeral beside or under the headline on slide 2 (slide 2 readings stay equal size). E218, light/dark grounds alternating before a solid follow card. No round motif (two posts running without one). No dawn, horizon or sun for the open. Don't bring the character back as cropped fragments: the cover echo must be a whole new pose.

## Artwork decision (recorded)
- Offered 120 unused bookmarks (art-offer.json). I looked closest at:
  - `20261128-191440-shots-12`: painted forecourt, side-on red coupé, woman in a cap. Note: "A stock crashed or what stopped someones gas tank; or XXX thing out of fuel?"
  - `20261207-172447-shots-03`: overhead crossword desk.
  - `20261207-172447-shots-11`: photographed relief with one route.
- **Chose `20261128-191440-shots-12`.** Shelf id `bm-20261128-191440-shots-12-premarket-2026-12-08` (`art choose` done, `art use` done → reserved for this post).
  - Base file: `studio/editor-assets/premarket-2026-12-08/cover-bm-20261128-191440-shots-12-premarket-2026-12-08.jpg`
  - Original: `bookmarks/20261128-191440-shots-12/01.jpg`, 1822×992, landscape.
- **Why:** a fuel forecourt is today's lead story in one picture. The pump and the canopy price board become the Brent gauge.
- **Note:** bent, not executed. "What stopped someone's gas tank" becomes the opposite today: the tank fills cheaper. The "stock crashed" half goes to the headline's "tech slides".
- **Marks to clean (E-056):** the price digits on the top-left totem ("20.12 / 20.99") and the "G"-style shop logo on the right canopy. Tell Seedream "blank price panels, no logos, no lettering". Crop the totem digits out of any `--ref` copy, or inpaint them first. No artist signature is visible; zoom-check the bottom corners anyway.
- **Taste drawn on:**
  - `20261128-191440-shots-12`: cel-shaded figure on a painterly background, wet-paving reflections, the red/white/blue canopy stripe.
  - `20261207-172447-shots-11`: photographed tactile relief with one continuous route, for slide 5.
- `coverTest.artwork` = `{"offered": 120, "looked": "20261128-191440-shots-12, 20261207-172447-shots-03, 20261207-172447-shots-11", "chose": "bm-20261128-191440-shots-12-premarket-2026-12-08", "why": "the forecourt is the oil story; pump + canopy price board = the Brent-below-$90 gauge; note bent from 'out of fuel' to 'the fill-up got cheaper'", "taste": {"from": ["20261128-191440-shots-12", "20261207-172447-shots-11"], "took": "cel-shaded figure over painterly background and wet-paving reflections; one continuous route on a photographed relief (slide 5)"}}`
- `coverTest.lineage`: "editor's painted forecourt → same medium and side-on camera, the coupé and woman recast at the pump, the price board made the hero (reimagine); note bent". Sol saves `studio/posters/premarket-2026-12-08-cover/lineage.jpg` (bookmark | cover).

## Cover claim and typesetting (both options)
- **Claim:** "Oil falls below $90 as tech slides". 7 words, tension words "falls / slides", no short forms. "$90" is the only figure (F1, threshold wording: Mint/Reuters + ET Now).
- **Date label:** "8 December · Open" (gate "Date label"). Brand chrome stays where the carousel puts it.
- **Zones:** the top 110 px and bottom 92 px stay empty. Text sits at least 72 px from each side (content x 72–1008). Max 12 words in 3 groups: date · headline · nothing else (no sub-line on the cover).
- **Option a type:**
  - Bricolage Grotesque 800, ink 10303A on the powder-sky area above the canopy. Left-aligned at x 72.
  - Date label: Inter 600, 28 px, letter-spacing 0.04em, ink 3E5F66, y 150.
  - Headline cap-top 32 px below the date (spacing table). Three lines: "Oil falls" / "below $90" / "as tech slides". `PK.fitWidth` to 936 px with a 120 px floor; line-height 1.0, tracking −0.02em.
  - "$90" stays in the same ink and weight, so the price board stays the only red. The block ends by about y 560.
- **Option c type:**
  - Big Shoulders Display 900, stone EFE3CF on crude, left-aligned at x 72.
  - Date label: Inter 600, 28 px, 8FBFC8, y 150.
  - Headline: "Oil falls below $90" / "as tech slides" in two lines, `PK.fitWidth` to 936 px, about 150–170 px, line-height 0.95.
  - Only "$90" is set in tomato E04A32, because it sits level with the dipstick notch (3.4:1 on crude at display size; color_gate approved). The block ends by about y 520.
- The renderer sets all type. Never let Seedream generate lettering. `data-cite` on "$90" → F1.

---

## Option a · same-art: REIMAGINE the forecourt (studio pick)
- **Route:** reimagine. Seedream 5.5 image-to-image:
  `python3 engine/seedream.py cover option-a --prompt "<brief a>" --ref studio/editor-assets/premarket-2026-12-08/cover-bm-20261128-191440-shots-12-premarket-2026-12-08.jpg`
  Pass a copy with the totem digits cropped or inpainted.
- **Reason:** the editor's forecourt already speaks fuel. Keeping its painted cel-anime language and side-on camera, and recasting the moment as a fill-up under a falling price board, tells "oil got cheaper" in one glance.
- **Anchored from the reference:**
  - Medium: cel-shaded figure with crisp ink lines over a painterly background (loose brush trees, flat-lit canopy underside with rectangular ceiling lights).
  - Ground: wet cobbled/stone paving with mirror reflections of the car and canopy stripe.
  - Camera: side-on eye level, slight 3/4 on the car nose, the car parallel to the frame, the canopy cutting across the upper frame.
  - Grain, warm stone, tomato-red car paint.
- **What changes:**
  - Reframe from 16:9 to 4:5 portrait. The canopy edge sits at about 38% height, so powder sky shows above it for the headline (the canopy is pushed down, not cropped off).
  - A fuel pump stands in the right foreground, big, cut by the frame edge, its body tomato.
  - The woman (same cap, white top, light jeans, yellow overshirt) now stands at the car's rear quarter, lifting the nozzle from the pump toward the filler flap with an easy half-smile.
  - Behind on the left, the tall canopy price totem: blank panels lit amber, plus one tomato arrow pointing down.
  - On the car's roof sits a closed silver laptop with a small dimmed screen-glow at its edge: the quiet prop for "tech slides".
  - No people other than her, no logos.
- **Seedream brief (a):** "Reimagine the reference in the exact same painted anime style: cel-shaded figure with crisp ink line work over a painterly background, flat-lit canopy underside with rectangular ceiling lights, loose-brush trees, wet stone paving with mirror reflections. Portrait 4:5, 1080×1350, side-on eye-level camera. The fuel-station canopy runs across the frame with its lower edge at 38% height; above it, clear flat powder-sky daylight (C9E3E8) fills the top 36% of the frame with no clouds, no sun, no birds, empty for a headline. Below: the same tomato-red classic coupé parked side-on, nose left, filling the middle band. The same young woman in a white cap, white tank top, open yellow overshirt and light-blue jeans stands at the car's rear quarter, lifting a fuel nozzle from the pump toward the open filler flap, relaxed half-smile. Right foreground: a tall tomato-red (E04A32) fuel pump, cut by the right frame edge, hose curving to her hand. Left background: a tall canopy price totem with blank amber-lit panels and one tomato-red downward arrow. A closed silver laptop lies on the car roof, its edge glowing faintly. Canopy stripe tomato-red and white. Petrol-teal (10303A) shadows and line work, warm stone (EFE3CF) paving, wet reflections of car, pump and stripe. No digits, no lettering, no logos, no signature, no purple, no sunset or sunrise glow."
- **Negative space:** top 36% clear sky for the date and three headline lines. The canopy edge must not cross the headline block, so the bottom headline line ends at least 40 px above the canopy. Bottom 7% is wet paving with no detail for the Swipe chrome.
- **Focal point:** the downward tomato arrow on the price totem and the nozzle in her raised hand, on one diagonal toward the headline.
- **World (`coverTest.world`):** `{"place": "a painted fuel forecourt mid-morning", "number": "Brent below $90: the totem's red arrow points down past the headline's $90; the tank fills under a lower board", "props": ["nozzle = the cheaper fill-up / India's import bill", "closed laptop on the roof = US tech sliding, set aside", "wet reflection = tanker risk can ripple it back"], "headline": "Oil falls below $90 as tech slides"}`. `"from": "editor-art"`.
- **coverTest:** `mode: "reimagine"`, `artMedium: "painted cel-anime illustration"`, `base: <Seedream asset>`, `language: {"medium": "cel-shaded painted anime", "kept": "side-on forecourt camera, canopy stripe, wet-paving reflections, the woman and the red coupé", "fresh": "portrait reframe with sky for type, the fill-up at the pump, price totem with down arrow, laptop prop"}`, `route: "heavy copy improved and customised (§7d)"`.
- **Ceiling (named):** better acting than the reference. The reference only poses; here the character does the news (fills up as the board drops) and the price board becomes a gauge.
- **New move (`newMove`):** the reference's mirror reflection carries a story beat. In the loop the wet-paving reflection of the price arrow ripples while the real one holds still: relief on the surface, risk underneath.
- **Fixed-camera loop (a)** (`window.coverLoop(t)`). Framing locked, headline still, no zoom.
  1. *Hero (t 0→0.55→1):* she lifts the nozzle from its cradle and swings it about 30° to the filler flap, then returns it. Layer: arm + nozzle + hose cut out from the generated still, pivoted at the shoulder, with the hose arc following via a two-point mesh warp. Clean plate: ask Seedream for a variant with her arm lowered at her side, or inpaint behind the arm. Swept area ≥ 12% of the frame.
  2. *Response (t 0.30→0.70):* the totem's amber panels dim and relight top to bottom like a board ticking down, and the tomato arrow slides 60 px down then back. Layer: arrow cut-out plus a light pass over the panels. No digits ever.
  3. *Independent (period 0.5, two cycles):* the wet-paving reflection ripples (displacement on the reflection band only, y > 84%). The canopy ceiling lights flicker once at t ≈ 0.8.
  - Reset: every layer is back at rest by t = 1, matching the poster. Check the seam at 360 px wide.

## Option c · wild: the dipstick (story-born)
- **Route:** new. Seedream 5.5, `python3 engine/seedream.py cover option-c --prompt "<brief c>"` with no ref. `"from": "story"`.
- **Reason:** the headline number becomes a physical gauge. An engine dipstick pulled out to read the level: the amber oil film stops just below a red notch, which the renderer labels "$90" in the headline. It is wild because the medium is a macro studio photograph (no painting), with a single object in the dark and an unexpected metaphor: checking India's oil level.
- **Seedream brief (c):** "Macro studio product photograph, 100 mm lens, shallow depth of field, real materials, fine grain. Dark crude-petrol background (0E1C20 fading to 10303A), seamless, no horizon. A gloved hand enters from the bottom right holding a long steel engine dipstick diagonally up through the frame, from the lower right to about 55% height at upper left. The blade has fine etched hatch marks and one tomato-red (E04A32) painted notch two-thirds of the way up. Glossy amber oil (F5B841 highlights) coats the blade from the tip up to just below the red notch, ending in a clean meniscus line; one heavy oil drop hangs at the tip. A thin strip of soft rim light runs along the steel. Nothing else in frame. Portrait 4:5, 1080×1350. The top 40% of the frame stays empty dark background for a headline. No digits, no lettering, no logos, no watermark, no purple, no blue glow."
- **Negative space:** top 40% dark for the headline (stone type, 13.7:1). The notch aligns horizontally with the headline's "$90" baseline zone, at about 42–45% height. If it lands elsewhere, Sol nudges the layout, never the image.
- **Focal point:** the red notch with the oil line just below it.
- **World:** `{"place": "an engine check under a work light", "number": "the oil film stops just below the red notch the headline names $90", "props": ["dipstick = reading India's fuel bill", "the drop at the tip = supply still dripping in (Gulf exports recover)", "the glove = a mechanic's careful check before the open"], "headline": "Oil falls below $90 as tech slides"}`
- **coverTest:** `mode: null` (own concept), `route: "own composition (§7d)"`, `artMedium: "macro studio photograph"`.
- **New move:** a measuring instrument as the chart. The level line on a real object replaces the price line.
- **Fixed-camera loop (c):**
  1. *Hero (t 0→0.5→1):* the hand draws the dipstick about 160 px up along its own diagonal, then slides it back. Layer: hand + dipstick cut-out over a clean dark plate (inpaint or a plate-only Seedream variant). Area ≥ 10%.
  2. *Response (t 0.2→0.6):* the oil film creeps 40 px down the blade, further below the notch (a masked shift of the amber film layer), and returns.
  3. *Independent:* the drop at the tip swells, falls out of the bottom frame edge at t ≈ 0.7 and re-forms by t = 1 (the reset is offscreen). The rim-light glint travels along the steel once.

**Studio pick: a.** It is built on the editor's art, and the last 10 picks went to a 8 times (the editor took c once on 7 Dec midday). Build c to the same finish so a switch costs nothing.

---

## Downstream slides 2–8 (Sol builds after the editor's pick; deferred)
One artist, one series: under **a**, every new image is the same painted cel-anime hand as the cover. Under **c**, every new image is the same macro studio photograph (real steel, oil, glass, hard rim light; crude backdrop on the cover and slide 5, pale sky/stone seamless elsewhere). Type, figures, rows and timelines are renderer type only. Each art carries one fact (`artFact`). Data art fills at least half the slide. Seedream: slide 2 = 5.5, slides 3–8 = 5.0 Flash with the same brief, palette line and `--ref` = the approved cover asset.

| Slide | Job (storyboard) | Under a · painted forecourt | Under c · macro photograph |
|---|---|---|---|
| 2 · data | Opening dashboard, equal-size rows: GIFT Nifty above Monday's close · Dow −0.7% · Nasdaq Composite −1.5% · Brent below $90 · rupee ₹92.72 · FII +₹684 cr / DII +₹3,345 cr (typed) | Layout `rows` on sky C9E3E8. Art (5.5): the forecourt's **pump display panel**, front-on, cel-painted, its six blank amber-lit windows filling the top 55% of the slide; the renderer types each reading into a window at equal size. `artFact`: the readings are what the pump shows today. Leave a clean 40 px gutter between windows; no digits in the art | Layout `rows` on sky. Art (5.5): a macro photo of an analogue **gauge cluster** (six rectangular steel-framed windows, no needles), blank glass, top 55%; the renderer types the readings in. No round dials (no-round run) |
| 3 · signature + follow | US tech weakness + the rate watch; 7 pm labour-cost revision; follow footer | **Cover echo, new whole pose:** the same woman sits on the coupé's bonnet in the same late-morning light, reading a newspaper-like tablet whose glow is dim. The closed laptop from the roof is now open beside her, its screen a soft dimmed teal. Above the canopy, a far-off billboard frame stands empty (no text). Copy on the sky area, top 45%. Follow footer A8321F, subtle, no arrow. `artFact`: US tech fell overnight; she checks it before the open | Same macro world: the gloved hand from the cover now lifts a **laptop's lid** a crack on a pale seamless sky backdrop (C9E3E8, same rim light); a thin oil smear on the trackpad, the screen glow very dim. Copy top 45% on sky, ink type; follow in A8321F |
| 4 · proof pair | Matangi Rubber regular trading 10 am · Encube Ethicals allotment today | Layout `notice-pair` on stone EFE3CF. Art (Flash, ≤ 45% of slide, top band): a cel-painted **tyre-and-hose rack** at the forecourt's service bay (rubber, the debut) beside a pinned paper envelope on a corkboard (the allotment letter), both blank. `artFact`: rubber debut + allotment day | On stone: macro photo of a **new rubber hose coil** on steel, and a sealed envelope edge under a clip; blank labels |
| 5 · wild | Gulf exports recover; Iran says tankers struck mines in Hormuz | The only dark slide (0E1C20). **Change of medium within the same hand:** the painter's **tactile relief map** of the Gulf (taste: `20261207-172447-shots-11`) as a cel-painted tabletop model: one coral-hi route line from the Gulf through the strait toward India, three tiny amber-lit tankers on it, one tanker paused with a small ripple ring (sea texture, not a round motif focus). Fills 65%. `artFact`: supply recovers along the route while one risk point remains. No mines drawn, no explosions | Dark: macro photo of a **plaster relief map** model lit low from one side, a thin steel wire as the route with tiny amber bead lights for tankers, one bead dimmed at the strait. Fills 65% |
| 6 · list | Five company dispatches (Fortis, AU SFB, Dilip Buildcon, LG Electronics India, Tips Films) | Layout `columns` on stone. Art (Flash, a narrow strip ≤ 30%): the forecourt **notice board** with five blank paper slips pinned in a row, cel-painted, one per company; renderer types names and figures beside them. No logos | On stone: five blank **steel tags** on a hook rail, macro, hard light |
| 7 · timeline | 10 am Matangi · 7 pm US labour costs · 12:30 am Thu Fed decision; closing line "For India, cheaper oil helps while Gulf cargoes keep moving." | Layout `rail` on sky. Art (Flash, bottom 40%): the **canopy's underside** seen in long side view, its ceiling lights as three lit stations along the rail, the third (Fed) still unlit. Renderer types times on the rail | On sky: a macro **work-light rail**, three bulbs on a steel bar, the third unlit, photographed low |
| 8 · follow | Solo follow call (own words, `follow.py check`), not a flat colour card | Picture detail of the cover world: the **nozzle hung back in its cradle**, close, cel-painted, wet light, sky ground; follow line in ink on the sky band. `artFact`: the fill-up is done, so come back tomorrow before the open | Pale-sky seamless detail: the **dipstick seated back in its tube**, only the tomato pull-ring and a glint visible; follow line in ink |

Rhythm: one continuous daylight surface (sky / stone) with one dark beat at slide 5 (E218 resting). Under c, only the cover and slide 5 sit on crude; slides 2–4 and 6–8 are the same macro photography on pale sky/stone seamless (no light/dark alternation). Slide 2 never gets a giant numeral (E030).

## Hand-off notes for Sol
- Run `cover option-a`, then `cover option-c`. Inspect each at full size and at 360 px wide for likeness to the reference style (a), stray lettering or digits, logos and signatures. Re-roll once if the sky band is not clean.
- Write `studio/posters/premarket-2026-12-08-cover/concepts/{a.html,c.html,concepts.json}`.
  - concepts.json: ids `a` (kind `same-art`, `artworkReference` = the editor-asset path above) and `c` (kind `wild`, `beats` = "macro photograph, dipstick as the chart, no painting").
  - `seedreamAsset` on each entry. `"chosen": "a"`, with `why` as above.
- Then run `poster.py concepts` and `carousel.py <slug> --options`, and block for the editor's pick. Slides 2–8 are not built until the pick.
- Loop: shoot it after reviews pass (`poster.py loop`). The loop must clear the measured motion floor. A plain zoom fails.
