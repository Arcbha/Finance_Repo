# midday-2026-12-15 · cover strategy (Opus, poster-artist + colorist) → Sol

**News in one line:** GAIL lost about 7% in one morning (₹200.88 Monday close → about ₹187 Tuesday low) after one global broker moved it to *neutral*, as reported. Neutral is not sell; it says the price has reached the broker's ceiling, and softer crude shrinks GAIL's gas-trading, petchem and LPG profits.
**Picture idea (both options):** *amber is not red, but the traffic brakes anyway.* The rating is a signal light, and the market treated caution as a stop.

No leader face: GAIL is a state utility with no public-facing founder or chairman in `studio/leaders.json` (`leaders.py need` → "no listed business in the story").
Pop culture: none (`popculture.json` cue null).
Freshness: nothing resting (`sameness.py brief`). The last five posts were cream/yellow grounds, comic-noir faces, a jewellery tin, bear/tree paintings, wrestlers and a red car at a pump. This post uses a cool cobalt + ice world, a glossy product object and no people or animals.

## Claim + dek (both options)
- **Claim (7 words, tension word NEUTRAL):** "One word, *neutral*, took 7% off GAIL." (`data-hero` on NEUTRAL; 7% two-sourced: 200.88 → 187.55 = −6.64%, "about 7%").
- **Dek (`data-sub`, 22 words):** "A big foreign broker stopped backing GAIL, as reported, without saying sell. The share fell from ₹200.88 to about ₹187 in one morning."
- No date label (deep dive, not pre/post-market). Top 124 px empty for the wordmark; bottom 92 px empty for Swipe →. Type ≥ 120 px on the claim; ≥ 72 px from the sides.

## Bookmark decision (60/40)
`coverTest.artwork`: `{"offered": 92, "looked": "20261130-173110-shots-21, 20261130-173110-shots-12, 20261130-173110-shots-19", "chose": "20261130-173110-shots-21", "why": "a traffic signal acts the tension word itself: neutral = the amber lamp, between buy and sell", "taste": {"from": ["20261130-173110-shots-21", "20261130-173110-shots-12"], "took": "one glossy hard object on a flat cobalt sweep, product-shot gloss and screws (21); big type beside the object, never over it (12)"}}`.
Reserved with `art choose` → `studio/artwork/bm-20261130-173110-shots-21-midday-2026-12-15`. Sol runs `art use bm-20261130-173110-shots-21-midday-2026-12-15 midday-2026-12-15-cover` if option a is chosen.
**Note for the orchestrator:** this bookmark is also reserved by `premarket-2026-12-14` (never rendered; blocked on Seedream 403) for a green-lamp concept. Release that reservation so the signal does not appear twice.

Reference image: `bookmarks/20261130-173110-shots-21/01.jpg` (1078×808, two panels). Sol crops the **left panel** (x 0–620), upscales it ×4 (`python3 engine/upscale.py … --scale 4`) and passes the result as `--ref`. All of its lettering is out of our art: kanji lamp glyphs, header, address and footer.

---

## Option a · same-art: "The amber lamp" (reimagine, §7g)
- **Route / mode:** reimagine. Seedream 5.5 image-to-image: `python3 engine/seedream.py cover option-a --prompt "<below>" --ref <upscaled left panel>`.
- **Anchored from the reference:** the medium: a glossy 3D product render of Japanese-style signal hardware. Keep the cobalt enamel housings with Phillips screw heads, deep visors, a brushed chrome pole and black rubber cable arms. Also keep the soft studio light, crisp contact shadows, the flat seamless electric-cobalt sweep and the object-on-sweep composition.
- **Changed:** one **vertical three-lamp head** (not the reference's two-head arrangement). It has a top **red lamp unlit** (dark ruby glass), a middle **amber lamp lit** (signal amber, real glow, a warm halo on the visor and a soft amber spill on the cobalt sweep) and a bottom **teal-green lamp unlit** (dark smoked teal glass). Lamp faces are plain glass: no glyph, letter, arrow or number. The head is closer and larger than the reference, seen from a slight low front three-quarter view, and the pole runs off the bottom edge.
- **Framing (1080×1350):** head fills the right ~50% (x ≈ 520–1040, y ≈ 300–1180), pole exits bottom right. Left column x 72–520 and the top band y 124–300 are still cobalt sweep, empty for type. The claim sits top-left: "One word," small, then **NEUTRAL** huge in amber across the left (it may bleed behind the head's left visor only if it still reads; `data-bleed`), then "took 7% off GAIL." in white. The dek goes under it at left. Bottom-right Swipe falls on the sweep or pole.
- **Light:** key softbox top-left, the amber lamp the only warm source; slight vignette into deeper cobalt at the corners.
- **Negative space for copy:** left 45% of the frame, y 150–1150, plain cobalt.
- **Prompt (Sol may tighten, not change the idea):** "Glossy 3D product render, same style, material and lighting as the reference: a single vertical Japanese-style traffic signal head with three round lamps, cobalt blue enamel housing with Phillips screws, deep visors, black rubber cable arm, brushed chrome pole running off the bottom of the frame. Top lamp red and switched off (dark ruby glass), middle lamp AMBER and brightly lit with a warm glow and halo, bottom lamp teal-green and switched off (dark glass). Plain glass lamp faces, no characters, no text, no numbers. Seamless flat electric cobalt studio backdrop, soft studio light, crisp contact shadow, slight low front three-quarter angle, signal placed in the right half of a 4:5 portrait frame, large empty cobalt space on the left and top. No lettering anywhere."
- **Motion:** `action` = "The amber lamp flashes on and off in a slow steady rhythm, like a caution light, its glow and the warm spill on the visor and backdrop swelling and fading with it; the signal head rocks very slightly on its bracket in time." · `still` = "the cobalt backdrop on the left and top where the headline sits, the chrome pole below the bracket, the red and green lamps stay dark" · `loop` = `cycle` (one flash ≈ 1.2–1.6 s, back to the lit pose at the end).
- **New move:** the rating scale as physical hardware. A single lit lamp *is* the hero word, and the headline's NEUTRAL shares the lamp's amber, so the word and the light read as one thing.
- **coverTest.story:** `{news: "a neutral rating took 7% off GAIL", shows: "a signal with only the amber lamp lit", mode: "metaphor", why: "everyone reads traffic lights: amber is between go and stop, yet the market braked"}` · `coverTest.world`: `{place: "a cobalt signal studio", number: "7% → the head's glow", props: "red (sell) and green (buy) lamps dark", headline: "One word, neutral, took 7% off GAIL."}`.

## Option c · wild: "Turned down, not off" (new, photographic)
- **Route:** new, Seedream 5.5 text-to-image (`cover option-c`). The reference may be passed only as a colour cue for cobalt; no hardware from it.
- **Why wild:** the company's own product, piped gas, becomes the rating dial. A gas stove knob turned from HIGH to the middle mark is "neutral". The flame is lower, not out.
- **Subject / framing:** a top-down editorial food-photography shot of a **vintage cobalt-blue enamel gas cooktop**. One large brass burner with a black cast-iron trivet sits upper-right, its ring of **blue gas flames turned down to a medium-low height** with faint amber tips. A big chrome control knob sits lower-left, its pointer turned to the **middle position**. Around the knob, small embossed tick marks are left plain: no printed words, numbers or OFF/HIGH. Sol typesets any knob labels.
- **Medium / light / texture:** real photograph look: medium-format, top-down, hard window light from the left, enamel gloss with fine chips and wear, soft reflections of the flame in the enamel, shallow grain. Not CGI-clean.
- **Negative space for copy:** a clean cobalt enamel band down the left and across the top (y 124–560). The claim goes top-left, NEUTRAL in amber. The dek sits in the lower-left area between knob and edge, kept off the flame.
- **Motion:** `action` = "The ring of blue gas flames flickers and dances steadily around the burner, tips licking up and settling, their soft reflection shimmering in the enamel." · `still` = "the enamel cooktop, the knob, the trivet and everything outside the burner ring" · `loop` = `cycle`.
- **Prompt:** "Top-down editorial photograph of a vintage cobalt blue enamel gas stove top, one large brass burner with black cast-iron trivet in the upper right, ring of blue gas flames turned down to a medium-low height with faint amber tips. A large chrome control knob in the lower left, its pointer turned to the middle position. Plain tick marks, no text, no numbers. Hard natural window light from the left, glossy enamel with small chips and wear, flame reflections in the enamel, fine film grain, medium-format realism, 4:5 portrait, generous empty cobalt enamel space top and left for a headline."
- **Risk to check:** flame area must be ≥ 6% of frame at peak (burner ring diameter ≥ 420 px). If the flame reads small, Sol re-requests with the burner larger and more central-right.
- **New move:** the company's own commodity as the rating instrument (gas knob = rating dial).

**Studio pick (`chosen`): a.** It is on the editor's art, the 60/40 tally favours a base picture, and the last 10 cover picks are all a. Its idea is also the strongest single glance (amber = neutral needs no explanation).

---

## Downstream slides: one artist, one series
Option a chosen → every slide art is a new piece in the **same glossy 3D product-render hand**. That means cobalt enamel, screws, chrome, rubber cables, soft studio light and a flat sweep. Grounds: cobalt on 1/3/5, ice/paper on the rest (color.json `slides`).
Option c chosen → every slide art is a **top-down or close photographic kitchen/gas still life on cobalt enamel**: real grain, window light, brass and steel.
Seedream: slide 2 = 5.5, slides 3+ = 5.0 Flash with the same brief and the chosen cover as `--ref`. Charts, figures and type are in the renderer, never in the image. Every art carries its slide's `artFact` and fills ≥ half the slide on data slides.

| # | slot | art fact | brief: route a (signal) | brief: route c (stove) | copy space |
|---|---|---|---|---|---|
| 2 | data/proof, lock-in | ₹200.88 → about ₹187 (−6.6%) | the same signal head seen from straight front, amber lit, small on ice sweep (#EAF1FB) at top-right; below it the renderer draws the two-point price drop as a big step chart | the knob close-up, pointer on middle, from above, top-right | left and bottom 60% for the figures |
| 3 | signature-follow | the day: rating cut, price to the ₹185 zone | **cover's character in a new pose:** the signal head now seen from the side and slightly behind, amber lit, its glow falling on a row of small glossy cobalt toy cars stopped in a queue on the cobalt sweep; the first car's brake lights on | the same burner seen at eye level from the side, the flame lowered, a steel pressure gauge beside it with its needle dipped | top 45% text on a #F7FAFE plate over still sweep; follow footer in amber |
| 4 | explainer | crude falls → GAIL earns less on gas trading, petchem, LPG | three glossy product objects on a #D9E5F7 sweep, same hand: a chrome gas pipe valve, a small LPG cylinder and a plastic-pellet sack (petchem), each with a thin downward amber tag string (no text) | three objects on cobalt enamel: a brass pipe valve, a small LPG cylinder, a bowl of plastic pellets, top-down | upper half text, art lower half |
| 5 | wild | neutral is not sell; ceiling ₹210 = +4.5% | extreme macro of the amber lamp's glass lens filling the frame: Fresnel ridges, warm light, one tiny reflection of a chrome ceiling bar. Renderer sets ₹210 / +4.5% huge on it in white on a still cobalt band | extreme macro of the blue flame tips meeting the underside of a steel pan (the ceiling), the pan's rim glowing | bottom 40% cobalt band for ₹210 / +4.5% |
| 6 | data/proof | ladder 200.88 / 192.84 broken / 185.02 support; ₹203 rejection; Brent −7.5% | art is a background only: a long chrome pole with three bracket arms at three heights (the ladder rungs), shot on #F7FAFE sweep, vertical, left third; the renderer draws the price ladder against the rungs | a vertical steel gas pipe with three brass joints at three heights, left third | right two-thirds for the chart; data fills ≥ half |
| 7 | explainer, what to watch | watch the December-quarter gas-trading margins and ₹185 | the signal head at rest on ice sweep, all three lamps dark except a faint amber afterglow, a small glossy calendar block beside it (blank faces) | the stove with the flame steady at medium, a kettle beside, top-down | upper 55% text |
| 8 | follow | — | no new art required; if any, a tiny crop of the amber lamp's halo as a corner glow, the editor's logo on the end card | a soft blur of the blue flame as a corner glow | solo follow, ice ground |

**Infographic direction (both routes):** charts are flat and exact on ice/paper grounds. Colours: ink lines, red for the fall and the broken level, teal for support, deep amber for the ₹210 ceiling and ₹203 rejection. Lamp-round markers (filled amber / hollow red / hollow teal) are the post's data glyph and echo the signal. Every percentage says "of what"; no buy/sell language; the broker appears only as "one global broker, as reported".

Palette: `color.json` (both folders, `chosen_by: colorist`, gate ✓). Display faces: see `fonts_note`.

## Recovery checkpoint
Both options reuse the generated assets for this job. The fall is intraday. Do not attribute the move to a rating without corroboration. Keep the signal bookmark reserved until selection. For C, clear coverTest.artwork.chose before settlement as only A uses the signal.

## Editor decision, 15 December
Use C (blue flame, option-c2.png). Keep “GAIL fell nearly 7% in hours.” and the exact subheading “JPMorgan cut its rating on GAIL to “neutral”.” The rating is JPMorgan’s reported view (Mint, 15 Dec, standfirst). No definition question, price target or causal claim. Explain softer oil and trading profits in the body. Keep this an intraday story.
