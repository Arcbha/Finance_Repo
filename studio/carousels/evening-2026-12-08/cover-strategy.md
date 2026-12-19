# evening-2026-12-08 · cover + visual strategy (Opus, poster-artist + colorist, 2026-12-08)

News in one line: Tata Steel offers ₹2,301.40 a share for 26% of APL Apollo Tubes, but if every eligible holder tenders, only about 36 of every 100 tendered shares get that price; the stock closed at ₹1,568.20 (8 Dec).
Lens: an open offer is a price for a slice, not for your stock. Shape: `your-money`.

Palette: ONE shared palette, written as colorist → `studio/posters/evening-2026-12-08-cover/color.json` = `studio/carousels/evening-2026-12-08/color.json` (`chosen_by: colorist`, seeds p0012 + p0008 reshaped, color_gate ✓ both). Roles:
- ground charcoal `#141718` / step `#1F2426` — every page, every slide (no light pages, no dark/light alternation: E218 rests).
- type porcelain `#EEEDE7`, soft `#B9BDBC`; porcelain objects `#E6E4DD`; ink on porcelain sheets `#111415`.
- **gilt `#E2BE6A` = the offer** (₹2,301.40, 26%, the ~36 accepted shares). One warm colour per picture, only there.
- **steel blue `#86B4CF` = the market** (₹1,568.20, the ~64 returned shares, the unbuilt 15.5 MTPA); `#2F5B78` when printed on porcelain.
- Fonts (not colours): a · high-contrast serif display 400, "only" italic; c · condensed grotesk 700. Body Inter.

Resting (sameness brief): **E030** giant numeral in a side column beside the headline — never on slide 2 or anywhere; **E218** dark and light alternating grounds before a solid follow card — every page stays charcoal and slide 8 is picture art, not a solid card.
Route check: the last two covers were `mix` → the studio pick must be `metaphor` (§8b, never three in a row). Option a is metaphor; c is literal (a fair second choice).

## Artwork decision (coverTest.artwork)
```json
{"offered": 105, "looked": "20261130-173110-shots-32, 20261130-173110-shots-33, 20261207-172447-shots-22",
 "chose": "bm-20261130-173110-shots-32-evening-2026-12-08",
 "why": "the porcelain stag with an anatomical heart floating between its antlers: a monochrome sculpture on black where one precious thing floats above the body — exactly 'a gilt slice lifted off the whole'. The crows (-33) are too dark for a number; the lone red bus (-22) is mood without a split.",
 "taste": {"from": ["20261130-173110-shots-32", "20261130-173110-shots-33"], "took": "porcelain-matte sculpture photographed on charcoal, top light, film grain, one surreal floating object; nothing else in the frame"}}
```
`art choose` run → `studio/artwork/bm-20261130-173110-shots-32-evening-2026-12-08/art.jpg` (reserved, not yet settled). The bookmark has no note.

---

## Cover option a · same-art · route **reimagine** · mode metaphor
- Reference: `bookmarks/20261130-173110-shots-32/01.jpg` (also `studio/artwork/bm-20261130-173110-shots-32-evening-2026-12-08/art.jpg`). 244 px wide: likeness of language only — Seedream image-to-image as style base, never upscaled into the cover.
- Reason: the reference's grammar (a pale sculpture with one precious object floating above it) IS the story: the offer lifts a slice above the whole.
- **Claim (8 words):** `Tata Steel offers ₹2,301 for only a slice` — tension "only" (gilt italic). Anchor (§2 price vs price): `₹2,301.40 offer vs ₹1,568.20 NSE close, 8 Dec`.
- Labels set by the engine on the objects (≤ 4 words each): on the floating slices `₹2,301.40 · 26%` (gilt); on the loaf `₹1,568.20 · market` (steel blue); ticker tag under the claim `APL Apollo Tubes · NSE: APLAPOLLO` (type_soft, tag size).
- **World (§10):** place = a dark sculpture gallery plinth; number as a thing = the company is a porcelain loaf, the offer is the gilded front slices floating above it (26% of the loaf), the rest of the loaf stays on the plinth at the market price; props = none (one focal point). `coverTest.world {place: "porcelain loaf on a charcoal plinth", number: "gilded front slices = the 26% the offer buys; the loaf left behind = the market price", props: "none", headline: "Tata Steel offers ₹2,301 for only a slice"}`.
- `coverTest.story {news: as above, shows: "a white porcelain loaf whose gilded front slices float above it", mode: "metaphor", why: "the offer buys a slice of the company, not your whole stock"}`; `language {medium: "photo of a sculpture (studio)", kept: "matte porcelain-white sculpture on charcoal, soft top light, film grain, one object floating above the body", fresh: "the stag becomes a loaf; the heart becomes the gilded slices the offer lifts"}`; `artMedium: photo`.
- Better in one named way: a sharper acting of the number — the reference floats a symbol; ours floats a measurable 26%.
- **Seedream prompt (cover option-a, 5.5, 1080×1350 4:5, ref above):**
  "Studio photograph of a surreal porcelain sculpture on a near-black charcoal background. A whole loaf of bread cast in matte white bisque porcelain rests on a low dark plinth in the lower half of the frame, seen at a slight three-quarter angle from just above. Its front end has been cleanly sliced: about a quarter of the loaf, five thin slices, floats in the air above and slightly in front of the loaf, the slices spaced apart and hanging level, each slice covered in real hammered gold leaf with crisp edges and tiny cracks in the leaf. The rest of the loaf stays plain matte porcelain with a clean cut face. Soft single top light, deep falloff to black, soft contact shadow under the loaf, faint reflection on the plinth, fine film grain, monochrome except the gold. Calm, museum-like, shot on a medium-format camera, shallow depth of field. Empty dark space across the top 40% of the frame for a headline. No text, no letters, no logos, no hands, no people, no props, no table setting, no crumbs."
- Negative space: top 40% clean charcoal (claim ≥ 120 px in porcelain, 2–3 lines); keep 110 px top chrome and 92 px bottom chrome empty; slices sit at 42–58% height, loaf at 60–85%.
- Concept HTML (`concepts/a.html`): full-bleed type-free plate; claim top-left, 72 px side margin; slice label as a small gilt tag line pointing (hairline, ≤ 24 shapes) to the slices; loaf label beside the loaf's cut face; ticker tag under the claim.
- **Motion:** `action` = "The gilded slices drift slowly upward and back down in the air, each turning a few degrees out of step with the others, and a soft glint travels across the gold leaf." `still` = "The porcelain loaf, the plinth, the charcoal background and the light stay completely still; camera locked." `engine: seedance`.

## Cover option c · wild · route **new** · mode literal
- Reference: none (from the story, §10 `"from": "story"`).
- Reason: the deal's own physical truth — a steelmaker's crane lifting part of a pipe maker's stock — read in one second.
- **Claim (9 words):** `Tata Steel's ₹2,301 lifts only part of your stake` — tension "only". Anchor as in a.
- Labels: on the lifted bundle `₹2,301.40 · 36 tubes` (gilt); on the stack left on the ground `₹1,568.20 · 64 tubes` (steel blue); ticker tag `APL Apollo Tubes · NSE: APLAPOLLO`.
- **World:** place = a steel-tube stockyard at night; number as a thing = 100 square hollow steel tubes in one bundle; an overhead electromagnet crane lifts 36 of them, the 64 stay on the rack below; height = price (the lifted bundle hangs at the ₹2,301.40 level, the rack sits at ₹1,568.20 — the ladder's 2,301.40 / 2,100 / 1,568.20 marks can be a hairline scale on the right edge, engine-set); props = none.
- **Seedream prompt (cover option-c, 5.5, 1080×1350):**
  "Cinematic night photograph of a steel tube stockyard. In the lower third, a long neat stack of square hollow-section steel tubes lies on a rack, ends facing the camera, dull grey-blue raw steel in cold blue-white floodlight. Above it, an overhead electromagnet crane hangs from thick chains and has lifted a smaller bundle of the same square tubes, about a third of the stack, clean off the rack; the lifted bundle hangs in the middle of the frame, its square tube ends catching one warm pale-gold spotlight, the only warm light in the scene. Deep charcoal night sky with faint haze above, empty and dark across the top 35% of the frame. Low camera, slight upward angle, 35mm, crisp metal texture, light rain haze, film grain. No people, no text, no logos, no signage, no sparks shower, no orange sodium light."
- Negative space: top 35% charcoal sky for the claim; lifted bundle 38–60% height; rack 65–88%.
- Concept HTML (`concepts/c.html`): type-free plate full bleed; condensed claim top, left-aligned; a thin porcelain price scale on the right edge with three ticks (₹2,301.40 gilt at the bundle's height, ₹2,100 type_soft "Tata Steel paid", ₹1,568.20 steel blue at the rack) — data furniture, not illustration.
- **Motion:** `action` = "The lifted bundle of tubes sways gently on its chains and turns a few degrees, and light rain drifts through the floodlight beams." `still` = "The stack on the rack, the ground, the crane rails and the sky stay still; camera locked." `engine: seedance`.

Studio pick: **a** (on the editor's art; metaphor keeps the route rotation; the floor clears: one focal point, claim ≥ 120 px at ≈15:1).

---

## Slides 2–8 (Sol; Seedream `slide slide-N --slide-number N`; slide 2 = 5.5, slides 3–8 = 5.0 Flash; same brief, palette and 1080×1350)
**One artist, one series:** if **a** wins, every picture is a new porcelain/gold-leaf sculpture photographed on charcoal with top light and grain (same studio, same plinth, same lens). If **c** wins, every picture is the same night stockyard, same floodlight and single gilt key light. Each slide below gives the a-version, then `c:`. Type, numbers, labels, charts and the follow line are engine-set; Seedream images carry no text. Every slide art carries its `artFact`; data art ≥ half the slide. Neighbours never share a kind.

| # | kind · layout · medium | artFact | Seedream paints (a) | c: | Engine sets |
|---|---|---|---|---|---|
| 2 | `versus` · two-column scale · editor-art (photo) · **5.5** | the offer is ₹733.20 above the market (₹2,301.40 vs ₹1,568.20) | two porcelain square-tube columns standing on the plinth, heights in ratio 1.00 : 0.68, the taller one capped with gold leaf, the shorter plain porcelain; top light; empty charcoal above the shorter column for type | two square steel tubes stood upright in the yard, heights 1.00 : 0.68, the taller lit by the gilt key light | heading top; ₹2,301.40 (gilt) and ₹1,568.20 (steel blue) labels at each top, a hairline bracket "₹733.20" between; three dates small (23 Nov deal · 1 Dec asset transfer dropped · 8 Dec offer statement). No side-column numeral (E030) |
| 3 | `character` · signature-follow, text top · editor-art · Flash | about 36 of every 100 tendered shares are bought (26% offer ÷ ~72% public) | coverEcho: the same porcelain loaf, now lying on its side seen from above, cut into many thin slices; the heel end wrapped in plain grey paper and tied (promoters, can't tender); of the open slices about a third gilded and lifted a finger's width off the plinth | the same crane magnet seen from below, holding its 36 tubes, the 64 left on the rack in shadow | slide text (insight line), labels `promoters: can't tender` · `26% of the company` · `~36 in 100 accepted`; follow footer in steel blue, no arrow. `coverEcho {element: "porcelain loaf + gilt slices", cover: "upright, slices floating", s3: "on its side, heel wrapped, a third of slices lifted", context: "who can tender and how many get bought"}` |
| 4 | `data-art` · full-bleed object, caption bottom · editor-art · Flash | capacity 7.5 MTPA now → about 15.5 MTPA planned (5 + 1.7 + 0.8) | two square-tube bundles side by side on the plinth to scale: the left solid matte steel-grey porcelain (7.5, built from three visibly joined blocks 5 / 1.7 / 0.8), the right twice as tall in unfired chalky white plaster with rough edges (15.5, not built yet) | two bundles in the yard: a real steel bundle and a taller one only marked out by chalk lines and empty cradles | `7.5 MTPA today` / `15.5 MTPA planned` (steel blue, "company's ambition"), block labels 5 · 1.7 · 0.8; line on 50 MTPA steel plan small |
| 5 | `document` · sheet centred · document + editor-art · Flash | the rules: 26% of the company, no minimum, promoters excluded, one price for all | a single sheet of porcelain-white paper lying flat on the charcoal plinth under top light, slightly curled corner, one small gold-leaf seal blank in the lower right; sheet empty | a clipboard with a blank sheet hung on a tube rack under the floodlight | the offer's rules typeset on the sheet in ink (≤ 25 body words), "26%" gilt mark on the seal |
| 6 | `data-art` · grid fills ≥ 60% · editor-art · Flash · **screenshot slide** | tender 100 shares → ~36 bought at ₹2,301.40 (₹83,196) + ~64 returned (₹1,00,365 at ₹1,568.20) ≈ ₹1,835 a share | 100 small porcelain cubes in a neat 10×10 grid on the plinth, seen from 45° above; 36 of them (first three and a half rows) gold-leafed and nudged forward a few millimetres | 100 short square-tube offcuts stood on end in a 10×10 grid on the yard floor, 36 under the gilt light | `36 × ₹2,301.40 = ₹83,196` (gilt), `64 × ₹1,568.20 = ₹1,00,365` (steel blue), `≈ ₹1,835 a share`; "for example, if every holder tenders; not advice" |
| 7 | `photo` · real photo, scrim bottom · photo · Flash only for grade-matching if needed | the calendar: 30 Dec · 13 Jan · window 15–29 Jan · paid by 12 Feb | **real photo** (≥ 1 a post): APL Apollo's square hollow sections stacked at a plant/yard (company site or press photo, URL in notes.md), upscaled, graded to charcoal + steel blue, cropped so the tube ends fill the top 60%. Under route a it is presented as a photographic print leaning on the charcoal plinth under the same top light | same real photo, full bleed | dates as a steps list (window 15–29 Jan gilt, "tentative, per the offer statement"); closing line: "₹2,301 is the price of the first 36 shares. The other 64 are priced by the market." No CTA line |
| 8 | follow · picture + type · editor-art · Flash | what's left after the offer: the 64 shares the market prices | the porcelain loaf alone on the plinth, the gilt slices gone, its cut face toward camera, lots of empty charcoal above — on the same ground, never a solid colour card (E218) | the rack of 64 tubes alone under the floodlight, the crane empty | the post's own follow head + sub (fresh, `follow.py check`; e.g. about the 15 January window), porcelain on charcoal |

Kinds: versus · character · data-art · document · data-art · photo · follow — ≥ 4 kinds, no neighbours equal. Media (route a): editor-art ×5, document, photo — "Medium mix" waived under Same artist.

## Story shape fields (for carousel.json)
```json
{"shape": "your-money",
 "shapeWhy": "the viewer is a holder deciding whether to tender; the non-obvious number is the acceptance ratio",
 "insight": {"line": "The offer buys 26% of the company; if every eligible holder tenders, only about 36 of every 100 tendered shares get ₹2,301.40", "slide": 3},
 "dinnerNumber": {"text": "about 36 of every 100 shares", "slide": 3, "cite": "26% offer ÷ ~72% public holding (notes.md, computed)"},
 "rupeeMaths": {"text": "Tender 100 shares: ~36 bought at ₹2,301.40 = ₹83,196; ~64 returned, worth ₹1,00,365 at ₹1,568.20 — about ₹1,835 a share (for example; not advice)", "slide": 6},
 "screenshot": {"slide": 6, "why": "the 100-cube grid with the rupee maths stands alone on WhatsApp"},
 "artShelf": {"bookmark": "20261130-173110-shots-32", "why": "sculpture-with-a-floating-precious-object = the offer lifting a slice"}}
```
