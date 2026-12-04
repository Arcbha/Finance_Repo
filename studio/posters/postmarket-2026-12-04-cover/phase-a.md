# postmarket-2026-12-04-cover · Phase A (poster-artist)

Two-cover SOP (COVER-PLAYBOOK §11): **a · same-art** and **c · wild**, covers only. No HTML, stills, loop or slides in this phase.

## The news in one line
The RBI raised the repo rate by half a point, from 5.50% to 6.00%. Bank stocks led the recovery that followed (Nifty Bank +1.33%), while 31 of the 50 Nifty stocks fell.

## Cover numerals (desk-cleared only)
- **6%** / **6.00%**: repo rate after the hike. Sources: RBI resolution (prid=64116) and Mint's rate story. Both are in carousel notes.md.
- **5.50% → 6.00%**, the half-point step: same two sources.
- Nothing else is a numeral on the cover. Nifty Bank +1.33% and the 31 decliners stay on slide 2, because those slide edits are still in progress.

## Exact copy (same for a and c)
- Date label: **4 December · Close**
- Claim (headline, 7 words, no short forms beyond RBI): **Banks rallied after the RBI raised rates**
- Tension word: **rallied** (it goes against the obvious reading of a hike)
- Figure on the art: **6.00%** (a) / **6** + "5.50 → 6.00" (c), with `data-cite` on both sources.
- Gap to slide 2: one sub-line, at most 5 words, optional: "Most Nifty stocks did not." Use it only if the 12-word cap holds: headline 7 + date 3 = 10, so the sub-line fits only at 2 words. **Decision: no sub-line.** The gap is carried by the question the headline raises (why rally on a hike?).

## Taste sheet + bookmark decision
`coverTest.artwork`:
```json
{"offered": 75, "looked": "20261130-173110-shots-02, 20261128-191440-shots-46, 20261130-173110-shots-25",
 "chose": "bm-20261130-173110-shots-02-postmarket-2026-12-04",
 "why": "One oblique keycap on black = one decisive press. The RBI pressed one key today. Its legend can become the rate, and the key can rise a half step: the hike and the lift in one object.",
 "taste": {"from": ["20261130-173110-shots-02", "20261128-191440-shots-46"], "took": "single photographed object, macro oblique crop, one printed face carrying the word"}}
```
- 46 (gable box): the freshness brief's suggestion. Rejected because its printed copy and HOP brand are the picture's whole identity, and a lunch box carries no rate or bank meaning.
- 25 (submarine + 70%/50% bars): a flat vector drawing. V-05 risk, and the bars would read as a chart wall (resting).
- Reserved: `schedule.py art choose` → `bm-20261130-173110-shots-02-postmarket-2026-12-04`; `art use` → `studio/editor-assets/postmarket-2026-12-04/cover-bm-20261130-173110-shots-02-postmarket-2026-12-04.jpg`. Source: `bookmarks/20261130-173110-shots-02/01.jpg`, **370×432**. Remove the white share-icon circle at the top right (UI mark, E-056).
- Bookmark note: none.
- 60/40: this post takes a picture as the base.

## Route balance
The last covers were metaphor ×3 and mix ×1 (`poster.py check`). Both options are **mix**: the literal rate number sits on a metaphor object. Never a fourth abstract cover.

---

## Option a · same-art (STUDIO'S PICK) · "The 6% key"
- **Mode:** `reimagine`. artMedium: photographed/rendered iridescent keycap on black. `language {medium: "glossy photographic keycap, black void, oil-slick iridescence (orange→green→blue→violet sidewalls)", kept: "single key, oblique top-down crop, soft printed legend on the cap face, falloff to pure black", fresh: "legend 'Esc' replaced by '6.00%' in the key's own thin sans, set into the cap's perspective; the key sits higher, so its own sidewall shows taller than a pressed key — the half-point step"}`.
- **Base:** `engine/upscale.py <file> --scale 4`, plus a second pass to reach ≥ 2160 px on the long side. Clean the old "Esc" legend and the share icon on the ×4 copy (`key-clean.png`). Apply the new legend as a perspective-warped type layer with the cap's gradient multiplied through it (the ink belongs to the plastic). The picture stays pixels, never redrawn (E-086).
- **World (`coverTest.world`):** place: a single key in a black void. number: 6.00% = the key's legend. The half-point = the key standing a visible step above its rest position (contact shadow on black, gap measured). props: none. The bank rally is said by the headline, nothing pictured.
- **Composition:** the key large and oblique, lower right, filling about 55% of the frame. It crops off the right edge. Headline top-left, stacked in 3 lines over pure black. Date label above it.
- **Focal point:** the key's face with 6.00%.
- **Display face:** **Geist**, light/regular at large size (it echoes the keycap's legend sans; Unbounded, Cabinet Grotesk and Antonio rest from recent covers). Headline ≥ 120 px. Body/date: Satoshi.
- **Loop brief (for the orchestrator later, not shot now):** the key itself acts, framing fixed. At t = 0 it rests at full height (the finished poster). Around the midpoint it drops (pressed, sidewall shrinks, iridescence slides across the cap as the light angle changes), then springs back up past rest and settles: the hike as a press-and-lift. Cut-out key layer plus a moving light sweep: ≥ 10% of the frame at the peak. Never a zoom.
- **New move:** `legend-swap-on-photographed-key`: a real object's printed face becomes the figure, warped into its perspective and lit by its own material.
- **Why it fits:** a rate hike is one button the RBI presses. The headline names the twist that followed.

## Option c · wild · "Lift to floor 6" (from: story)
- **Medium:** real photograph of an old brass elevator panel (Wikimedia Commons / Openverse: a numbered push-button panel with a lit button). Riso two-ink pass (`riso` recipe) over the photo, so the grain and misregistration read as print.
- **World (`coverTest.world`):** place: the lift lobby of an old bank building (the panel's brass and engraving read institutional). number: the **6** button is lit and the 5½ position sits just below it (an engraved plate reading "5.50 → 6.00" set into the panel's own label strip, as real engraving texture). The up-arrow lamp is lit = the banks went up. props: the panel's own call buttons, nothing added.
- **Composition:** distinctly different from a: full-bleed tight vertical crop of the panel, buttons running down the centre-right. Headline set low, bottom-left, over a dark scrim band (above the bottom 92 px). Date label sits on the panel's label strip at top-left.
- **Focal point:** the lit 6 button.
- **Display face:** **Big Shoulders Display** (engraved building-signage condensed). Headline ≥ 120 px. Body: Satoshi.
- **What makes it wild:** the rate becomes a floor number. A hike that also carried the banks up is one ride in one machine, and it is real photographed brass, not a chart.
- **Loop brief:** the floor-indicator lamp travels from 5 to 6, the up-arrow pulses, and the doors' reflection band slides across the brass. Light shifting over ≥ 10% of the frame, framing fixed.
- **Freshness check:** no giant face, cliff, stepped chart wall, house cutaway, horizon/sun or clock imagery. The round buttons stay on the cover and never travel to other slides.
- **Asset to fetch in Phase B:** a Commons/Openverse brass elevator push-button panel, ≥ 1500 px, credit URL in notes.md. Clean any watermark.

## Studio's pick: **a**
The cover is on the editor's art (rule: a when it is editor art). The last 10 cover-picks: the editor chose a every time.

## Cover test (target, scored on stills in Phase B)
claim "Banks rallied after the RBI raised rates" · tension "rallied" · focal: 6.00% key face (a) / lit 6 button (c) · oneThing: the hike and the lift in one object · gap: why would banks rise on a hike? · typePx ≥ 120 (aim 132) · contrast ≥ 7 (headline on near-black) · words 10 in 2 groups · chrome: top 110 / bottom 92 clear, sides ≥ 72 px · score: target 5/5 · story {mode: mix}.

## Slide 3 (later, after the pick): coverEcho
For a: the same key returns, seen from the side, mid-press. A thin trail of the key's iridescent light runs into a bank's lending line (annotated-object), so the hike passes through to loans. Keycap only, no round props.

---

## Colour brief → colorist (`choose studio/posters/postmarket-2026-12-04-cover`), one palette for a and c
- **Mood:** nocturnal studio-macro. Deep black void and glossy plastic or brass catching one light. Confident, not alarmist: a hike that turned into a rally.
- **Ground:** near-black (neutral, free), with a faint cool cast allowed if the colorist wants depth.
- **Picture colours to approve:** keep the keycap's own oil-slick spectrum (orange, green, blue, violet, sampled from the bookmark in Phase B), approved as picture tokens. Riso pair for c: two inks, from the same palette, that hold on brass.
- **Accent / counter-colour (one):** a rally signal that reads as "up" without stock-ticker green clichés. It carries the 6.00% legend or the lit button glow and the slide 3 follow footer. It must hold ≥ 3:1 on black and stay distinct from the key's sidewall hues.
- **Must stay legible:** white/near-white headline at ≥ 7:1 on black. The 6.00% legend at ≥ 4.5:1 against the cap's gradient. Date label in the accent or a light grey.
- Draw on ≥ 1 library palette (`palette_seeds.py fetch`) and reshape it, never copy it.

## Blockers / requests
- None blocking. Phase B needs `color.json` (colorist), then a double ×4 upscale of the 370 px keycap, plus the Commons panel photo for c.
