# Cover strategy · postmarket-2026-12-18 (post-market, 18 December · Close)

**Literal event:** on Friday 18 December the Nifty 50 rose 0.27% to 25,728.55 but ended the week 0.75% lower; Nifty PSU Bank (state-run banks) rose 3.13%, the best sector. Atomberg closed its first day 40% above its IPO band; foreign funds bought ₹4,126 crore (provisional).

Claim (8 words, tension "lost / rescued"): **Nifty lost the week; state-run banks rescued Friday**
Dek (19 words): Nifty rose 0.27% on Friday but still ended the week 0.75% lower, as state-run banks did the lifting.
Date label: "18 December · Close", first line of the text column at 136 px, never near the wordmark. No source named. No short forms in the claim ("PSU" written as "state-run").
**Duplicate figures:** 0.27% and 0.75% live on the cover dek only; slide 2's heading must not repeat them (give slide 2 the levels and the "why": e.g. "Friday's rise came from banks, not the whole market"). 3.13% has one home on slide 4 (cover a shows no number in the art).

No leader face on the cover: the subject is the whole market's day. Uday Kotak is slide 6's real photo (Kotak's RBI nod for up to 9.99% of IndusInd) — `leaderFace: "Uday Kotak"` recorded in carousel.json.

Freshness (fresh-brief): nothing resting. Kept off: evening-12-16's photoreal trading desk / broker wall, ticker drum, dusk office (so the planned slide 2 "closing bell board at dusk" and slide 8 "ticker drum" pictures are REPLACED below), the painted noir man (12-11), gold props (midday 12-11), storybook bear (12-10), wrestlers on teal (12-09), E030 giant-numeral column, E218 dark/light alternation ending on a solid follow card. No dusk/dawn light anywhere.

## Palette (colorist, `color.json`, theme `comic-sky-saffron-rescue`, seeds p0003 + p0025 reshaped, gate ✓)
- sky `#CFE4FA` — cover a field / comic sky only
- saffron `#F2A33A` — object paint only (rescuers' capes, option c's bell base, date chip)
- green `#0F6E5C` — every rise, any text size; slide 3 follow line
- brick `#AE3426` — every fall as text · brick_hi `#E0563F` — object paint (the falling week strip)
- ink `#141B26` all type/chrome · soft `#465063` dek/sources
- grounds: paper `#F9FAFC` (2, 6, 8) · lilac `#EEE8F6` (3, 5, 7) · mint `#E2F2EE` (4). All light; no dark slide.
- Seedream style strings: `color.json` → `seedream` (series a) and `seedream_c` (series c).

## Artwork (60/40)
`coverTest.artwork`: offered 79 · looked 20261128-191440-shots-36, -42 ("portfolio dancing to news"), -47 ("who scared them") · **chose `bm-20261128-191440-shots-36-postmarket-2026-12-18`** (reserved with `art use`; file `studio/editor-assets/postmarket-2026-12-18/cover-bm-20261128-191440-shots-36-postmarket-2026-12-18.jpg`, 2000×1264, landscape). Why: the editor's note "When your Avengers for your portfolio will arrive" IS today — the week was losing and one group of banks charged in on Friday. Note taken and bent: no superhero characters or franchise costumes; the squad is our own.
Taste drawn on: the taste sheet's "2–3 graphics per artwork, text on a clean negative-space band" (shots-01).

## Option a · same-art (reimagine) — "The rescue squad"
- **Route:** reimagine (COVER-PLAYBOOK §7g). Seedream image-to-image with the bookmark as base. `coverTest.mode: reimagine`, `artMedium: comic-book splash, inked + flat cel colour + halftone`, `base` = the upscaled bookmark shown as a visible `<img>` (small inset or lineage) — the "Editor art kept" gate needs it.
- **Anchored from the reference:** the low diagonal composition of a squad leaping in from the right toward the lower left, foreshortened bodies, heavy black inking, halftone shadows, speed lines, saturated flat colour, the energy of a splash page.
- **Changes:** five ordinary Indian bank-clerk heroes (no franchise characters, no masks resembling any franchise, no logos), saffron `#F2A33A` capes over white office shirts and green `#0F6E5C` ties, one holding a rubber stamp like a hammer, one a passbook like a shield. They leap in to catch a long brick-red `#E0563F` paper strip printed with five blank day boxes (no letters) that is toppling off a ledge; the last box (Friday) is the one they hold up. Sky `#CFE4FA`, NOT the deep-space blue/purple of the reference.
- **Framing (4:5, 1080×1350):** the squad and strip occupy the right and lower two-thirds (x 360–1080, y 420–1258). Negative space: a flat-sky column on the left, x 54–600, y 136–700, for the date label, claim and dek. Top 124 px and bottom 92 px plain sky.
- **Ink check:** claim in ink on sky 13.3:1; no letter over a figure or speed line — if any line crosses the column, use the `scrim` plate.
- **Motion (`motion`):** `action`: "the heroes' saffron capes ripple and flap in a steady wind while the red week strip they hold sways gently up and back"; `still`: "the sky, the ledge, the left text column"; `loop: pingpong`.
- **Series a downstream (one artist, one series, `medium: editor-art` on every slide art):** same inks, halftone, speed lines; the squad recurs.

## Option c · wild — "The bell on Friday's block"
- **New**, real studio still-life photograph (Seedream, `seedream_c` string). `from: story` (data becomes a world: `coverTest.world` {place: a bank counter top as a table, number: five weekday blocks stepping down = the −0.75% week, props: the bell = state-run banks' +3.13% Friday, headline}).
- **Subject:** five plain pale-wood blocks in a row, each a step lower left to right (Mon highest → Thu lowest, no letters on them), and the fifth (Friday) a little higher than Thursday; on it a worn brass bank-counter bell on a saffron `#F2A33A` enamel base, struck. A thin brick-red `#E0563F` thread runs block to block like a price line.
- **Framing:** 85 mm, table height, blocks along the lower third (y 760–1240), bell the one focal point at right x ≈ 820. Plain pale backdrop `#F9FAFC` fills the top two-thirds for the claim (left column x 54–700, y 136–620). Hard top-left key, crisp contact shadows, shallow focus.
- **Motion:** `action`: "the bell's brass dome trembles with a ringing shimmer and its plunger bobs down and back up in a steady rhythm"; `still`: "the wooden blocks, the thread, the backdrop"; `loop: cycle`.
- Wild because: no editor art, no figure, the week's shape is a physical object; nothing like it in the last 5.

**Studio pick:** `a` (cover on the editor's art; last 10 picks all `a`).

## Slides 2–8 briefs (Sol; one picture per slide, each carries its slide's fact as `artFact`; text never over art)
| # | slot | series a (comic, same hand) | series c (studio still-life photo) | ground |
|---|---|---|---|---|
| 2 | data | marketMoves table (Nifty 50, Sensex, Nifty Bank + India VIX) as the body; picture: a comic panel of one hero holding a scoreboard of blank bars, arm braced — framing top band, table below. **Sensex has no sourced previous close: no Sensex %; spec wants Nifty 50/Sensex/Bank Nifty rows, flag to the planner.** | four wooden bars on the pale table at the levels' relative moves, top band | paper |
| 3 | signature-follow | IT's six-day slide snapped: a hero flicking a laptop's lid open, its screen glowing green, in a dark office row (no dusk) — picture top 55%, bullets + green follow line below | a laptop lid half-open with a green glow on a pale table, top band | lilac |
| 4 | data | sector board (PSU Bank +3.13, Pharma +1.48, IT +1.35, Private Bank −0.46, Realty −1.83) as a graphed bar chart filling ≥ half; picture strip: the squad lifting a bank vault door while a toy house tips | torn newspaper stock-table strip (fresh-brief idea 1) photographed flat | mint |
| 5 | wild | Atomberg +40%: a hero riding a ceiling-fan blade like a rotor, spinning up | a boxed new ceiling fan with one blade out, top-lit | lilac |
| 6 | explainer-numbered | Uday Kotak real photo (upscaled, cut out) beside a comic stamp "approved" burst panel (no words in art); numbered Kotak/IndusInd, Urban Company, Krsnaa, Waaree | Uday Kotak photo + a brass rubber stamp on pale paper | paper |
| 7 | proof-bullets | foreign funds ₹4,126 cr in, domestic ₹151 cr out: a subway-line diagram (fresh-brief idea 2) drawn as chart furniture + a comic hero waving a crowd of crates in | the same subway diagram + a stack of brass weights | lilac |
| 8 | end-follow | the editor's logo; one small comic panel of the squad resting on the Friday box; no ticker drum | the bell alone on the block | paper |
Per slide: picture zone and text zone separate (SLIDE-GRAMMAR); header 0–124 px wordmark only; no SVG figures.

## Reference paths
- Editor art: `studio/editor-assets/postmarket-2026-12-18/cover-bm-20261128-191440-shots-36-postmarket-2026-12-18.jpg` (upscale ×4 with `engine/upscale.py` before use; check for signatures/marks and inpaint a `-clean` copy).
- Taste sheet: `studio/carousels/postmarket-2026-12-18/taste-sheet.jpg` · fresh brief: `fresh-brief.md`, `recent.jpg`.
- Uday Kotak photo (slide 6): any web source, URL in notes.md.
