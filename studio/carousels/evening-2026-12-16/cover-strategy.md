# Cover strategy · evening-2026-12-16 (evening deep dive, explained)

News in one line: India is the costliest market on earth to round-trip $1 million of index futures — about $550, against $2.08 in the US and $46 in China (≈265× and 12×) — after the April 2026 STT hike; market makers may shrink India books (possible effect only).

Claim (kept, 6 words, tension "toll"): **India's $550 toll on one trade**
Dek (≤ 26 words): India charges about $550 to round-trip $1 million of index futures. America charges $2.08.
Date label: none (deep dive, not pre/post-market). Never name the news source on the cover.

Leader face (§7h): **Nithin Kamath** (Zerodha) — the named voice of the story; carried on slide 5 as a real photo, not on the cover (the cover's subject is the market's toll, not Zerodha). `leaderFace` recorded in carousel.json.

Freshness: last 5 posts rest nothing (sameness brief). Avoid echoing them anyway: no painted noir man (12-11), no knit/gold props (midday 12-11), no storybook bear/tree (12-10), no wrestlers/teal print (12-09), no red sports car at a pump (12-08). No dusk sky: evening is never the idea.

Palette: `color.json` (chosen_by colorist, theme `festival-toll-gate`; seeds p0016, p0464, p0469 reshaped; gate ✓). Cobalt #1B44C2 field on the cover only; light grounds butter/blush/sky for slides; toll red #F0435A object/display, #B0142F for India's figures as text; cobalt for US/China figures; saffron/mint/pink ornament only.

---

## Option a · same art (reimagine) — "The Toll Gate"

- **Artwork:** bookmark `20261130-173110-shots-09` (chosen via `art choose`, reserved `art use`). Reference path: `studio/editor-assets/evening-2026-12-16/cover-bm-20261130-173110-shots-09-evening-2026-12-16.jpg`. It is a 2×3 collage: **use only the top-left poster** (arched festival gateway; crop ≈ x 0–345, y 0–525 of 699×904), upscale ×4 (`engine/upscale.py`) and pass it as the Seedream `--ref`. Remove the card-overlay "Bea is available for hire" and any signature/credit before use.
- **Route:** reimagine. Why: the reference's ornate arched gateway already reads as a gate you must pass through — recast as a toll gate it carries the whole story at a glance.
- **Anchored from the reference:** frontal, symmetric, one-point view; a tall ornate arch filling the frame's upper two-thirds; a rayed sun inside the arch; stepped platform at the base; flame-leaves at both feet; puffy cloud scrolls on the frame; 70s screen-print flat inks with slight misregistration and paper grain.
- **What changes:** the arch becomes a **toll gate** — a striped boom barrier (toll red and butter) lowered across the arch's mouth at step level; the rayed sun becomes a **toll meter**: a big round brass-rimmed dial with a single needle swung hard into the red, its rays saffron; a tiny paper trade ticket (mint stub) waits at the foot of the steps before the barrier — one small trade against a monumental gate (the scale is the 265×). The festival lettering band on the arch stays as an **empty** ornamental band (no letters; the renderer sets type). Planets/moons/stars on the crown become small coins.
- **Seedream (Sol, 5.5, `cover option-a`, i2i on the crop):** "Reimagine this 1970s psychedelic festival poster as a monumental toll gate: same frontal symmetric arch, same screen-print inks and grain; inside the arch a huge round toll meter dial with saffron rays and one needle pushed into the red; a red-and-cream striped boom barrier lowered across the arch at the top step; a single tiny paper ticket stub on the ground before the steps; flame-leaves at both feet; empty ornamental band on the arch with no letters; deep cobalt field; flat calm cobalt in the top 15% and the lower 35% of the frame; " + color.json `seedream`. 1080×1350 (2× for render).
- **Layout:** arch + meter in the upper ~62% (below the 124 px header band); claim in white display (pick a 70s groovy/heavy rounded face from library.css, rotate from the registry) ≥ 120 px over the flat cobalt lower band, "$550" the hero (white, data-hero), dek in white Inter at body size below it; Swipe sits straight on calm cobalt (no box). Text never on the arch.
- **Motion (`motion.loop: cycle`):** action — "the toll meter's sunburst rays turn slowly around the dial and its needle trembles in the red zone, while the flame-leaves at the gate's feet sway"; still — "the arch, the barrier, the steps, the cobalt field and the clouds". Rays rotate one ray-spacing per cycle so the pose repeats exactly.
- **Ceiling (named):** the reference is a celebration gate; ours is a gate that charges — a better *idea* in the same hand, the number acted by the needle and the tiny ticket.

## Option c · wild — "The Receipt" (real photograph, data as a world)

- **Route:** new. Why: 265× made physical — the receipt for one trade in India is metres long; America's is a stub.
- **Picture:** real studio still-life photograph. Left of centre, a small vintage cobalt-enamel toll-booth ticket printer on the floor of a seamless butter-paper sweep; from its slot a white thermal receipt pours out, rises in one high loop and collapses into a huge tumbling heap of curled paper filling the lower-right third — one printed toll-red stripe running along it. Beside the machine, a second tiny receipt stub, the size of a fingernail (the US, to scale). No lettering on paper or machine.
- **Seedream (Sol, 5.5, `cover option-c`, no ref):** prompt from the picture above + color.json `seedream_c`. Keep the top 124 px and bottom-right corner plain paper backdrop; keep the upper-left third calm paper for the claim.
- **Layout:** claim upper-left in ink, very large condensed grotesk (different family from option a), "$550" in toll_text as hero; dek in ink Inter; small cobalt label "US: $2.08" set by the renderer beside the stub (data-cite). Chrome in ink.
- **Motion (`motion.loop: pingpong`):** action — "the tall loop of receipt paper sways gently forward and back as if in a soft draft, and its curled loose end flutters"; still — "the printer machine, the paper heap's base, the backdrop and floor".
- **What makes it wild:** no gate, no chart — a single photographed object whose length is the statistic.

Studio pick (`chosen`): **a** (cover on the editor's art; 60/40 bookmark share; recent auto-picks a).

`coverTest` notes for Sol: story {news as above, shows: a toll gate / a toll receipt, mode: metaphor, why: a fixed charge on every passage}; world {place: a festival toll gate, number: $550 on the meter needle, props: one ticket stub, headline: the claim}; artwork {offered: 86, looked: "20261130-173110-shots-09, 20261130-173110-shots-18, 20261130-173110-shots-17", chose: "bm-20261130-173110-shots-09-evening-2026-12-16", why: "arched gateway = toll gate"}; mode reimagine, artMedium "screen-printed psychedelic poster illustration".

---

## Slide briefs (Sol, after the pick — Flash from slide 3, 5.5 for slide 2)

One artist, one series: with **a**, every art is a new piece in the same 70s screen-print poster hand (flat spot inks, misregistration, grain, ornate frames); with **c**, every art is a studio photograph on the same paper sweep, same soft top-left key. Below: subject · framing · negative space. Each art carries its slide's fact (`artFact`); data art ≥ half the slide; text never over art.

2. **$550 vs $2.08 (numeral-bleed, butter).** a: two toll booths side by side, India's a towering ornate gatehouse, America's a doll-sized kiosk at its foot — heights to scale-ish, frontal. c: two receipts hung from clips on a line, one floor-length, one a stub. Art lower 55%; numbers top.
3. **April's STT (stack-bottom, blush, signature-follow, coverEcho).** a: the toll meter from the cover now mounted on a tax-office counter, a rubber stamp mid-strike over a challan beside it — the meter's needle jumped further; three-quarter view. c: the cobalt printer again, a rubber stamp beside a printed challan strip. Art top 55%, text and follow footer (cobalt) below on still ground. No arrow.
4. **Round-trip explained (stack-top-left, butter).** a: a single trade ticket making a loop through the gate and back (out and return), drawn as one continuous road ribbon through two arches. c: one receipt folded into a figure-eight loop on the paper floor. Art right/bottom 55%; para top-left.
5. **Kamath quote (quote-portrait, sky).** Real photo of Nithin Kamath (Commons / Zerodha press), upscaled, riso duotone cobalt + toll, tight head-and-shoulders crop on the right half; quote left. No Seedream likeness.
6. **12× China, 265× US (magazine-columns, butter).** a: three toll gates in a row, India's monumental, China's mid, US's tiny, one shared horizon. c: three receipts laid side by side on the paper floor to proportional lengths (cropped India roll running out of frame). Art full width lower half; rows above.
7. **Watch the desks (cards-grid, blush).** a: the gate's barrier half-raised, an empty market-maker's desk beyond it with phone off-hook. c: the printer unplugged, its cord coiled, paper heap gone quiet. Art top half.
8. **Follow (butter).** A picture from the cover's world (a: the gate's meter glowing at rest; c: the receipt end curled like a ribbon), own follow line from this story, editor's logo on the end card, no "RM" disc.
