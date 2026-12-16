# Cover strategy — premarket-2026-12-16 (poster-artist, Opus → Sol)

**News in one line:** India and the US signed an interim pact (17% US tariff on eligible Indian goods) while US tech sold off overnight on rate fears: one trade is held, the other is let go.
**Claim (slide 1 title, 7 words):** Trade deal signed. AI trade is not. · **Tension word:** UNWIND · **Label:** 16 December · Open (first line of the text column, 136 px from the top, never near the wordmark)
**Dek (≤ 26 words):** A tariff pact is on paper; the tech sell-off is not over. Retail investors will see both at the open.
**No leader face:** macro/trade story; `leaders.py need` → no listed business. No real person on the cover.
**Clock is not the idea:** no dawn, dusk, sun or sky in any picture. Fresh brief: nothing resting (sameness brief, last 5 posts).
**Palette:** `color.json` (this folder and `studio/posters/premarket-2026-12-16-cover/`), theme thermal-heat-on-ice, colour gate ✓. Heat = held / hurting, cold = let go.

## Artwork decision (60/40)
`coverTest.artwork = {"offered": 89, "looked": "20261128-191440-shots-32, 20261128-191440-shots-02, 20261128-191440-shots-42", "chose": "bm-20261128-191440-shots-32-premarket-2026-12-16", "why": "a thermal-camera render: heat is the language of the day (rate fears are the heat; the AI trade is cooling, the deal is warm)", "taste": {"from": ["20261128-191440-shots-32"], "took": "false-colour thermal gradients, soft edges, one gesture of a hand"}}`
Bookmark note "Getting heat because of (XXXX)" — **bent**: the heat is US rate fears; what it burns is the AI trade, and the cold left behind is the unwind.
Reserved: `schedule.py art use` → `studio/editor-assets/premarket-2026-12-16/cover-bm-20261128-191440-shots-32-premarket-2026-12-16.jpg` (518×402: upscale ×4 with `engine/upscale.py` before using it as the i2i reference).

---

## Option a · same-art · route **reimagine** (Seedream 5.5 i2i, `--ref` the upscaled bookmark)
- **Idea:** two hands seen through a thermal camera. Left-low: a hand grips a fountain pen, hot (violet core at the fingertips, vermilion palm) — the signature just made. Right-high: a hand has opened and an AI processor chip (a square GPU package with a die in the middle, no markings) slides from the loosening fingers; the chip and those fingertips have cooled to frost and cold blue. The split of the day in one image: one grip held, one let go.
- **Anchored from the bookmark:** the false-colour thermal medium, smooth gradients with no skin texture, soft blurred silhouette edges, the hand as the subject seen close and slightly from below, the diagonal arm entering from the lower edge, a flat cold field around it. **Changes:** headphones → pen and chip; one hand → two; navy field lifted to cold #3546D6; no face in the frame (only wrists and hands).
- **Framing (4:5, 1080×1350):** hands occupy the lower 58% (y 560–1350), the chip hand right of centre at y 600–900, the pen hand lower-left y 900–1300. Top 124 px flat cold field (chrome); y 136–540 flat cold field for the label, claim and dek, left column x 72–1008. Nothing hot behind the text.
- **Light/texture:** no light direction, no shadows; faint thermal sensor noise; colour only from the thermal ramp in `color.json` `seedream`.
- **Type (renderer, never in the art):** claim in white #FFFFFF heavy display, ~132 px, two lines ("Trade deal signed." / "AI trade is not."), "not" the hero; UNWIND as a small white chip-free word above or a paper #F4F5F7 chip with heat_text; dek in white body size; label 136 px from top in white.
- **Focal:** the chip slipping from the opening fingers. **Ceiling:** better than the bookmark in one named way — the gesture *acts the number* (a grip opening = the unwind), where the reference only listens.
- **Motion (`motion`):** `action` = "the right hand's fingers slowly open and close around the chip, the chip tilts a little in the loosening grip, and the cold blue creeps up the fingertips and recedes with each opening while the heat in the pen hand gently pulses"; `still` = "the cold blue field, the pen hand's position, the top third of the frame where the text sits"; `loop` = `pingpong`.
- **Seedream prompt (a):** "Reimagine the reference thermal-camera image: same false-colour infrared medium, smooth continuous heat gradients, soft blurred edges, no skin texture, flat cold field. Two hands enter from the bottom edge, no face. Lower-left hand grips a fountain pen firmly, hot: violet 8A3FD1 fingertips, vermilion F2541B palm, yellow FFB627 wrist. Upper-right hand is opening, a square AI processor chip (no markings) slipping from its fingers; that chip and those fingertips have cooled to frost A9B5F5 and cold blue 3546D6, lime A8EE5A at the wrist. Background flat electric cold blue 3546D6. Top 40% of the frame empty flat cold blue. 4:5 portrait. No text, no numbers, no logos, no flags."

## Option c · wild · route **new** (Seedream 5.5 t2i, macro still-life photograph)
- **Idea:** UNWIND made literal. On a pale ice seamless paper, a bare AI processor chip has been used as a bobbin: copper-gold wire is wound round it, and the wire is unwinding off it in a long loose coil that spills across the paper and off the front edge. Beside it, a folded trade agreement is bound tight with vermilion red tape tied in a firm knot (held). Tight vs. loose; tied vs. unwinding.
- **Framing:** low three-quarter view, 90 mm macro. The chip-spool right of centre at y 780–1080, its wire loop sweeping down-left off the bottom edge; the tied document lower-left, smaller, softer in focus. Top 124 px and y 136–560 clean ice paper for type. Generous negative space upper left.
- **Medium/light/texture:** real photograph, one soft overhead softbox, small crisp contact shadows, fine grain; colours only heat (tape), cold (a thin blue PCB substrate edge), glow (the copper glint), neutral silicon/metal grey (see `color.json` `seedream_c`).
- **Type:** ink #12131A claim ~132 px, two lines, "not." in heat_text #B3260A; dek ink; label soft #474A57.
- **Focal:** the chip-spool and its pay-out loop. **Wild because:** the chip becomes a sewing bobbin, a physical pun no earlier cover used; red tape as the deal's honest metaphor.
- **Motion:** `action` = "the chip-spool turns slowly on the paper as the copper wire keeps paying out, and the loose loop of wire sways gently back and forth"; `still` = "the ice paper, the tied document, the top half of the frame"; `loop` = `cycle`.
- **Seedream prompt (c):** "Macro still-life studio photograph, 90 mm lens, soft overhead softbox, small crisp contact shadows, shallow depth of field, fine grain. Seamless pale ice-blue paper E4F3F7. Right of centre: a square AI processor chip (silicon die on a thin blue 3546D6 substrate, no markings) wound like a bobbin with fine copper-gold wire, the wire unwinding in one long loose looping coil across the paper and off the bottom edge, one warm FFB627 glint. Lower left, softer focus: a folded document bound tightly with vermilion F2541B red tape in a firm knot. Top 40% empty paper. 4:5 portrait. No text, no numbers, no logos, no flags, no people, no hands."

**Studio's pick:** `a` (built on the editor's art; recent picks: a 9 of the last 10, the editor tapped c yesterday — both built to the same floor).
`coverTest.world`: {place: "a thermal camera's view of the trading desk" (a) / "an ice-paper studio table" (c), number: "17% pact held vs Nasdaq 100 −0.86% let go", props: "pen = signed pact, chip = AI trade", headline: the claim}. `coverTest.story.mode`: metaphor (a), mix (c).

---

## Downstream direction (Sol: Seedream 5.5 for slide 2, 5.0 Flash from slide 3; type and figures in the renderer)
**If a is chosen — one artist, one series:** every slide picture is a thermal-camera image in the same medium (gradients, soft edges, no text), on its slide's light ground as a framed or bled panel; hot = held/rising, cold = let go/falling. Gate "Same artist" applies; Medium mix waived.
**If c is chosen:** every slide picture is a macro still-life photograph on ice/peach paper in the same studio light; the copper wire is the thread motif (once per slide at most, never as filler); ≥ 3 media (photo, document, chart).

| slide | ground | picture (a · thermal) | picture (c · studio photo) | copy space |
|---|---|---|---|---|
| 2 data | ice | four index screens above a desk seen in thermal; the Nifty screen faintly warm, the others cooling blue | four enamel price tiles standing on paper, one tipped slightly forward | top half for heading + rows; art lower half ≥ 50% |
| 3 signature-follow (coverEcho) | paper | (a) the same hand from the cover, now open palm-up and empty, resting on a server rack whose rows cool from vermilion to blue, aisle receding | (c) the chip-spool almost bare on top of a server rack, the last loop of wire hanging | text on paper plate over still upper area; follow footer cold #3546D6, no arrow |
| 4 deal | peach | a signed page in thermal, the signature line still hot where the pen pressed, a second blank page beside it cold | the red-taped agreement untied on one side only, pen resting on it, a second blank page | left column text, art right |
| 5 wild | ice | two shipping containers in a port in thermal, the nearer (India) warm orange, the farther (China/Vietnam) cooler blue, a gantry crane over both | two toy-scale steel containers on paper with two different customs tags (blank), crane shadow | top text, art bottom |
| 6 stocks | peach | a shrimp-box and a bolt of textile on a desk in thermal, both hot; a laptop beside them cooling at the screen | shrimp packaging box and a textile bolt on paper, a phone with a dark screen | rows left, art right |
| 7 watch | ice | a wall clock and a desk calendar in thermal, the clock hands warm, the screen behind cooling | a desk clock and a calendar block on paper, no printed date | list left, art right |
| 8 follow | peach | a phone face-down on a desk in thermal, still faintly warm — the reader's next check | the phone face-down beside a small coil of copper wire, neatly wound again | centred follow line over plain peach, art lower |

Every slide art carries its slide's fact (`artFact`); no corner props; no text, numbers or logos in any Seedream image; record `seedreamAssets` per slide and `seedreamAsset` per cover concept.

## Sol's next steps
1. `python3 engine/upscale.py studio/editor-assets/premarket-2026-12-16/cover-bm-20261128-191440-shots-32-premarket-2026-12-16.jpg --scale 4` (check marks; none visible).
2. `python3 engine/seedream.py cover option-a --prompt "<prompt a>" --ref <upscaled bookmark>`; `python3 engine/seedream.py cover option-c --prompt "<prompt c>"`.
3. `poster.py new premarket-2026-12-16-cover --cover premarket-2026-12-16`; write poster.json (coverTest with mode `reimagine`, artMedium `thermal render`, base = the upscaled bookmark path, language {medium: thermal false-colour, kept: gradients/soft edges/hand gesture, fresh: pen+chip split}, artwork block above, motion above), concepts/a.html + c.html, concepts.json (`seedreamAsset`, `artworkReference`).
4. `poster.py render premarket-2026-12-16-cover` → `poster.py concepts premarket-2026-12-16-cover` → `carousel.py premarket-2026-12-16 --options` → `jobs.py block`. No loop, no slides 2–8 before the pick.
