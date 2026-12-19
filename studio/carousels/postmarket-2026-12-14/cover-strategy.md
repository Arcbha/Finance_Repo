# postmarket-2026-12-14 · cover strategy (poster-artist + colorist, Opus) → Sol

The news in one line: on Monday 14 December, Nifty slipped only 0.14% to 25,885.85, but Nifty PSU Bank fell about 2.9%. The cause was Friday's Supreme Court order, not bad loans. Retired PSU bank staff must get revised pensions on the RBI formula, with arrears from 1 March 2019 and three months for the banks to comply. Punjab National Bank, Union Bank of India and Canara Bank fell 3–4%.
Figures: only the two-sourced rows of `notes.md`. No decimal on the PSU Bank fall on the cover ("about 2.9%"). There is no buyback size, no Brent figure and no bank's exact close.
Date label on the cover: **"14 December · Close"**.

Palette: `color.json` (here and `studio/posters/postmarket-2026-12-14-cover/`). Both pass the colour gate. Seeds used: p0462, p0002 and p0470, each reshaped.
Roles:
- **Cobalt #1B3A8C** is the dither field and the ground of picture pages 1, 3, 5 and 7. It sits at L*27 with high chroma, so it is neither noir nor earth.
- **Dither white #F4F7FB** is the lit dots, type on cobalt and the plates.
- **Amber #FFB547** is the pension owed: the tension word, 1 March 2019, "three months" and the passbooks in the picture. As type it goes only on cobalt or ink, never on the ice step.
- **Loss red** is #D7263D in pictures and #B3172F as type on light grounds or white plates.
- **Gain teal** is #0B6E76 on light grounds, with aqua #6FD1D7 on cobalt.
- **Ink #0E1B3D** is all type on the ice step #DCE6F5, the ground of data pages 2, 4 and 6 and of follow slide 8.
- Chrome: on cobalt, wm/swipe in #F4F7FB and brand in amber. On the ice step, wm/swipe in #0E1B3D and brand in #B3172F. LESSONS: header contrast is ≥ 3:1. Keep the top 110 px of every picture flat cobalt so the wordmark sits on still, even pixels.

Freshness: nothing is resting. The last five posts were a painted dealer with a blade on cream, gold in hands on navy knit, a bear under an orchard, painted wrestlers on teal and a red car at a fuel pump. Neither option uses a painted figure, hands, an animal, a car or a cream/teal ground. A 1-bit dither and a cobalt field have not appeared in the last five.
Pop cue: none run in this stage. Sol checks `popculture.json` if the planner has it.

## Business face (COVER-PLAYBOOK §7h)
- **Cover: no leader face.** The driver is a Supreme Court order on state-run banks. PNB, Union Bank and Canara have no public-facing founder or chairman whom readers know by face. The court is the actor, so Lady Justice is the face.
- `leaders.py need` lists faces for the companies on the later slides. Record carousel.json `leaderFace`:
  - slide 5: `["Baba Ramdev", "Acharya Balkrishna"]` together (Patanjali Foods)
  - slide 6: `["Dilip Shanghvi", "Anil Agarwal", "Sriharsha Majety"]` as small portraits, one beside each move (Sun Pharma, Vedanta Aluminium, Swiggy; Avanti Feeds has no face)
  - Reliance is flagged only because the article mentions it. It is not on any slide, so it gets no face.
- Every face comes from real photos found on the web and upscaled, with watermarks removed, then run through the post's dither (route a) or kept photographic (route c). No AI likeness.

## Bookmark (60/40: this post takes a picture)
**Chosen: `20261207-172447-shots-28`**, a "1-bit dither" sheet.
- **What it shows:** a blindfolded classical marble statue of a woman in three-quarter profile, head tilted, curls and drapery. She is rendered as dense white pixel dots on black inside a thin-ruled panel, with a dithered street-sign panel beside her. No editor note.
- **Reserved file:** `studio/editor-assets/postmarket-2026-12-14/cover-bm-20261207-172447-shots-28-postmarket-postmarket-2026-12-14.jpg` (1028×2000 phone screenshot).
- **Sol prepares it first:**
  1. Crop the statue panel only: **x 24–528, y 620–1430** (≈504×810).
  2. Upscale ×4: `python3 engine/upscale.py <crop> --scale 4`.
  3. Drop the "DAFES LEARNING" UI, the street-sign panel and the grid lines.
  4. Use the result as the reference.
- **Why:** a blindfolded statue is Lady Justice, and Friday's court order is the day's one reason. The 1-bit dither is a fresh medium for the house, and the blindfold reads as "the court didn't look at the loan book".
- **Not taken:**
  - `20261130-173110-shots-29`: glossy 3D politician figure, 242 px, carries its own "Politician / Netflix" lettering.
  - `20261130-173110-shots-32`: marble stag with tree antlers. It is a beautiful material, but there is no thread to a court or a bank.
  - `20261128-191440-shots-02`: ghost story, note "negative news". The idea is too generic for a single named cause.

coverTest.artwork = {"offered": 95, "looked": "20261207-172447-shots-28, 20261130-173110-shots-29, 20261130-173110-shots-32", "chose": "bm-20261207-172447-shots-28-postmarket-postmarket-2026-12-14", "why": "a blindfolded classical statue is Lady Justice; Friday's Supreme Court pension order, not bad loans, is why the banks fell", "taste": {"from": ["20261207-172447-shots-28"], "took": "1-bit ordered dither of a marble statue, one lit subject on a flat field, three-quarter profile with tilted head, thin ruled panel furniture"}}.
Studio pick: **a**. The cover is on the editor's art, and the last 10 picks were all a.

## Cover a · same-art · reimagine (route: heavy copy, improved)
- **Seedream 5.5:** `python3 engine/seedream.py` image-to-image, ref = the upscaled statue crop, 4:5, 1080×1350.
  - Ask Seedream for a **clean continuous-tone photograph of the marble statue**, not for dither.
  - Sol makes the dither in code (an ordered/Bayer 1-bit pass, dot pitch ≈ 5–6 px at 1080). The Bayer pass is stable frame to frame, so the same pass runs on every frame of the Seedance loop without shimmer.
  - Two tones: cobalt #1B3A8C field, #F4F7FB dots. One spot mask (the passbooks) is dithered in amber #FFB547 instead of white.
- **Anchored from the reference:**
  - the same statue type: a classical marble woman, blindfold knotted at the back, loose curls, drapery at the shoulder
  - the same three-quarter profile with the head tilted slightly down-left
  - the same raking light from upper left, which puts deep shadow in the eye sockets and under the jaw
  - the 1-bit dither as the finish
  - a thin hairline panel rule as furniture, drawn by the renderer in #F4F7FB at 30%
- **What changes:**
  - She is now **Lady Justice holding a balance scale**. Her right arm comes in from the right edge, and the fist holds a bronze-turned-marble beam across the middle of the frame (beam at ≈ 52–58% of the height, reaching from x≈18% to x≈78%).
  - The statue's head and shoulder fill the **right 55%** of the frame, from y≈18% to the bottom edge, cropped at the chest.
  - The **left pan hangs low** (bottom at ≈ 78% height). It holds a **small classical bank façade**: four columns, a pediment, plain blank frieze, no name. On its roof sits a **tall, slightly toppling pile of tied passbooks and pension envelopes**, the one amber spot area.
  - The **right pan rides high** (≈ 44% height) and is **empty**: the bad-loan pan, nothing in it.
  - The scale tips about 14° to the left.
- **The ceiling (named): a sharper acting of the number.** The reference statue only poses. Ours holds the day's verdict in her hand: the bank goes down under the pension, and the loan pan is empty.
- **Negative space:**
  - The **upper-left 45% × top 40%** is flat cobalt field with no dots, as still ground for the headline.
  - The lower-left corner under the low pan (y 82–92%) is calm for the sub plate.
  - Keep the top 110 px and bottom 92 px clean.
- **Negative prompt:** no text, no letters on the bank frieze, no logos, no gavel, no sword, no colour other than marble, no modern objects, no street sign, no grid, no extra figures.
- **Type (renderer, never in the image):**
  - Date label "14 December · Close" (small, #F4F7FB).
  - Headline in a heavy bitmap-cut grotesk (or a crisp high-contrast didone, matching the dither's 1-bit voice and not used in the last 10 covers), white, ≥ 120 px, upper left over still field: **"Pensions, not bad loans, sank the state banks."** (8 words). Tension word **"Pensions"** in amber.
  - Sub on a #F4F7FB plate, lower left, off the pans: "Nifty slipped 0.14%. Nifty PSU Bank fell about 2.9%." The −2.9% is in #B3172F.
  - Gap line on the same plate: "Why does a 2019 pension hit today's price?"
- **Motion** (`motion`):
  - action: "the balance scale sways slowly: the low pan with the bank and its pile of passbooks dips a little further and lifts back, the empty high pan rises and falls opposite, both pans swinging gently on their chains"
  - still: "the statue's head, blindfold and drapery, the cobalt field, the upper-left headline area and the lower-left plate"
  - loop: `pingpong`
  - Sol animates the clean photo plate with Seedance and dithers each frame with the same Bayer matrix. The type stays off the pans and chains.
- **coverTest:**
  - claim as above; tension "Pensions"; focal: the tipped scale with the bank on the low pan; oneThing: the court's scale, weighted by pensions
  - gap "Why does a 2019 pension hit today's price?"
  - mode **reimagine**; artMedium "1-bit ordered dither of a marble statue photograph"
  - base = the upscaled bookmark crop (visible `<img>` in lineage.jpg); route heavy-copy
  - story {news: above, shows "Lady Justice's scale tipping a bank down under pension passbooks, the loan pan empty", mode mix, why "the court, not credit, moved the banks"}
  - world {place: the court's scale; number: the low pan = PSU Bank −2.9%, the index-flat line = the beam's pivot level (Nifty −0.14%); props: passbooks = the arrears since 2019, empty pan = no bad loans; headline}
  - language {medium: 1-bit dither of marble, kept: "statue type, blindfold, three-quarter tilt, raking light, dither finish", fresh: "she now holds the scale; the bank and the pensions are on it; cobalt + amber spot instead of black + white"}
  - lineage.jpg is made by Sol.

## Cover c · wild (from the story alone, `from: story`)
- **Seedream 5.5:** no ref.
- **Picture:**
  - A crisp **documentary architectural photograph**, from a low street-level angle, 28 mm, at bright midday under clear sky with no sun disc.
  - The subject is a grand **columned state-bank façade**: six fluted columns, wide steps, pale cool-grey stone, a blank frieze with no name.
  - **Larger-than-life:** on the steps and leaning against the right three columns is a **towering heap of tied bundles of old bank passbooks and pension envelopes**, each bundle the size of a car, string-tied, worn paper edges, with a few amber-covered passbooks among them.
  - Under the weight, the **right corner of the building has sunk** into the paving. The stone steps crack and the whole façade leans about 3° to the right, while the left side still stands level. A thin shadowed crack runs up the stonework.
  - The sky is clear high blue, which Sol grades into the cobalt family. Fine film grain, real stone texture, no people.
- **Negative space:**
  - The **upper-left 40%** is clean sky, still ground for the headline.
  - The lower-left steps (level, uncracked) are calm for the sub plate.
- **Negative prompt:** no text, no bank names, no logos, no flags, no beige/sandstone, no sunset, no sun disc, no people, no cars, no CGI look.
- **Type:**
  - A wide engraved serif (façade lettering, not stencil), white on the sky, ≥ 120 px: **"A court's pension bill sank the state banks."** (8 words). Tension word **"pension bill"** in amber.
  - Sub on a #F4F7FB plate over the level steps: "Nifty slipped 0.14%. Nifty PSU Bank fell about 2.9%."
  - Gap: "Why does a 2019 pension hit today's price?"
  - Date label "14 December · Close".
- **Motion:**
  - action: "the loose top sheets of the passbook heap lift and flutter in a steady wind and settle back, and the string ends on the top bundles sway"
  - still: "the building, columns, steps, crack, sky and the headline area"
  - loop: `cycle`
- **coverTest:** route own; mode metaphor; world {place: one bank's front steps; number: the sunk right corner = PSU Bank −2.9% beside a level left side = Nifty −0.14%; props: the passbook heap = arrears since 1 March 2019; headline}.
- **What makes it wild:** the index's whole day is in one building. The market held level on one side while one corner sank, and the weight is paper owed to retirees, not a bad loan. It is shot straight, as news photography, with no chart drawn.

## Slides 2–8 (Sol builds after the pick; same hand as the chosen cover)
**Same hand for every slide:**
- **Route a:** every picture is a new marble/classical object or a real photo, dithered with the same Bayer pass, cobalt + white dots, amber as the only spot.
- **Route c:** documentary photographs of the same façade, its steps and the passbook heap, in the same light and grade.

**Rules for every slide:**
- Figures, labels and charts are set by the renderer, never inside the image.
- Every art carries its slide's `artFact`.
- Text sits over still ground.
- Data art fills at least half the slide.
- Slide 2 uses Seedream 5.5. Slides 3 onward use 5.0 Flash with the same reference: the upscaled crop for a, the chosen cover for c.

**Per slide:**
2. **The close (lock-in, data).** artFact: Nifty 25,885.85 −0.14%, Sensex 84,305.88 −0.35%, Nifty Bank 64,236.55 −0.49%, on the ice step #DCE6F5.
   - **a:** three dithered marble plinths in a row, cobalt dots on ice. Their tops sit at near-equal heights, and the third (Nifty Bank) is shaved a little lower. The renderer sets each close on its plinth.
   - **c:** a frontal crop of the façade's three left columns, standing level. The renderer sets the closes on the column shafts.
   - The loss % is in #B3172F.
3. **Why it moved: signature + follow · coverEcho** (cobalt).
   - artFact: the order (RBI formula, arrears from 1 March 2019, three months to comply), with PNB, Union Bank of India and Canara Bank down 3–4%.
   - **a:** Lady Justice back in a new pose, now front-on and lower in the frame, lowering three amber passbook bundles onto three small bank façades in a row. The renderer names the three banks under them and sets "3–4%" in red on a white plate.
   - **c:** the same façade from the side, close on the sunk corner and the crack. The renderer sets the three bank names on the three right columns.
   - Copy goes on the upper still field. The follow footer is written from this story, in amber, with no arrow (e.g. "Follow The Rupee Magazine: we read the ruling before the price").
4. **Sectors** (data, ice step). artFact: pharma +1.1%, media +0.8% up; PSU Bank −2.9%, IT −0.9% down; about 16% one-month run before it.
   - **a:** a dithered marble balance seen side-on with four weights. The two weights that rose sit on the high pan (teal labels) and the two that fell sit on the low pan (red labels). The pans are labelled by the renderer.
   - **c:** four stone steps of the façade from the side, two rising, two cracked and dropped.
   - The renderer sets the four % as a diverging bar on the steps or weights.
5. **Stock story: Patanjali Foods** (wild, cobalt). artFact: ₹352.05, +5.56%; the board weighs a buyback this week, not yet approved.
   - **a:** real photos of **Baba Ramdev and Acharya Balkrishna** together, upscaled and dithered in the same Bayer pass, cobalt/white, with a single amber spot on a stack of shares being drawn back in (or crop only).
   - **c:** the same two leaders as a straight photo crop, graded to the post's cobalt sky.
   - Figure in teal on a white plate. Copy says "a plan, not a floor".
6. **Stocks in the news** (explainer, ice step). artFact: Sun Pharmaceutical Industries ₹1,987.00 +3.11% · Vedanta Aluminium Metal ₹379.95 +2.15% · Avanti Feeds ₹793.90 +10.42% · Swiggy ₹204.60 −5.81%.
   - Small dithered (a) or photographic (c) portraits of Dilip Shanghvi, Anil Agarwal and Sriharsha Majety beside their rows. Avanti gets a dithered/real shrimp-farm pond crop instead of a face.
   - Gains in teal, Swiggy in red.
7. **Closing** (cobalt). artFact: rupee ~₹92.2, gold −0.9%, Bitcoin under $50k; Sebi board next week; November CPI after the close; IPO books open (OYO, Atomberg, Govindah).
   - **a:** Lady Justice's empty scale at rest, level again, small, with a lot of cobalt field around it for the lines.
   - **c:** the façade at a distance, the heap still there, the sky wide.
   - The renderer sets the closing line "The market lost 0.14% today. The banks lost the reason it held." with "the reason" in amber. No CTA line.
8. **Solo follow** (ice step #DCE6F5, never a dark card).
   - **a:** one small dithered amber passbook, closed, on the light ground.
   - **c:** a single tied bundle on a clean step.
   - The follow line and question are written for this story and set beside the object.

Fonts: route a uses a heavy bitmap-cut grotesk or crisp didone from `library.css`, not used in the last 10 covers, with Inter body. Route c uses a wide engraved serif with Inter body. Colours come only from color.json.
