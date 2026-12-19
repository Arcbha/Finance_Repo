# Cover strategy · premarket-2026-12-07 (poster-artist → Sol)

The story in one line: from today the Indian closing bell rings at different times for different holdings. Eligible stocks go to a 3:30–3:40 pm closing auction, most equity futures and options trade until 3:45 pm, and index contracts that expire today stop at 3:30 pm.
Cover slug `premarket-2026-12-07-cover` · 1080×1350 · two options, **a · same-art** and **c · wild**. The run stops after both stills render.
Palette: `color.json` (colorist, theme `oat-graphite-split`, seeds p0518 · p0524 · p0025). It is identical in this folder and in `studio/posters/premarket-2026-12-07-cover/`, and both copies pass the colour gate.
Studio pick: **a**. It rests on the editor's art, it is a direct route (the last three covers were metaphors, so gate "Cover route" needs a literal or mix cover now), and the pairing is the story.

## Bookmark decision

- **Chose `20261128-191440-shots-01`** (`bookmarks/20261128-191440-shots-01/01.jpg`, 2000×1069). It shows two steel-framed posters standing side by side in a garden, an orange and a yellow sheet, with thick-outline cartoon animals on cream and a rounded bold sans.
- Editor note: "maybe 2 related news or maybe 2 sectors which were hot today". **Bent:** the post uses two related times rather than two news items or sectors. The same bell is cut in two by the stand's centre post.
- Looked at closely: `20261130-173110-shots-14` (stacked cassettes: a physical pair, but packaging) and `20261126-173349-shots` (overhead routes: a good diagram but illustrated maps; kept for the slide 4 idea). `-01` fits best because its whole composition is a pair.
- **Sol reserves and copies it before the first Seedream call:**
  ```
  python3 engine/schedule.py art choose 20261128-191440-shots-01 2026-12-07 --slot premarket --note "paired frames = one closing bell split across two times; reimagine"
  python3 engine/schedule.py art use bm-20261128-191440-shots-01-premarket-2026-12-07 premarket-2026-12-07
  ```
  → reference path for Seedream: `studio/editor-assets/premarket-2026-12-07/cover-bm-20261128-191440-shots-01-premarket-2026-12-07.jpg`
  (also present after `choose`: `studio/artwork/bm-20261128-191440-shots-01-premarket-2026-12-07/art.jpg`).
- Clean before use: the reference carries the "Brix & Bark" brand, its logo, the "brixbark.com" URL and the copy. None of it may reach the output. The prompt asks for blank posters. Inspect the result at 100% and inpaint any leftover lettering to `-clean.png`.
- Record: `coverTest.artwork {"offered": 80, "looked": "20261128-191440-shots-01, 20261130-173110-shots-14, 20261126-173349-shots", "chose": "bm-20261128-191440-shots-01-premarket-2026-12-07", "why": "a two-poster stand is the split itself", "taste": {"from": ["20261128-191440-shots-01"], "took": "paired frames, thick-outline print on flat grounds, rounded bold sans, garden-photo daylight"}}`.

## Shared copy (both options)

- Claim (headline, ≤ 9 words, tension word **splits**): **The closing bell splits.** The desk passed it.
- Date label (gate "Date label"): **7 December · Open**
- Object print (`data-t="object"`, outside the word budget), on the picture's own surfaces:
  - "3:30 pm · expiring index contracts stop"
  - "3:45 pm · most futures and options"
  - "India · new closing rules from today": this names the market (§1b).
- Body: no subheading. The cover has 7 counted words. The auction details (3:30–3:40) go to slide 4.
- Gap to slide 2: which holding stops first, and which gets the extra minutes?
- Type: the headline's largest line ≥ 120 px, ink `#1E2B2C`, contrast ≥ 7. Body and labels use **Satoshi**. All type is set by the renderer as code typography; Seedream never draws letters.
- Chrome: keep the top 110 px and bottom 92 px free of type. Text sits ≥ 72 px from the sides.
- Never: a giant numeral beside the headline (E030 rests), a dawn or sunset sun, sky colour, the 3D keycap, a front-facing character, or a half-page headline over a picture.

---

## Option a · same-art · "One bell, two frames" (reimagine)

**Idea.** This keeps the editor's paired steel poster stand in the same garden, eye-level and photographic. One cartoon closing bell, printed in the poster's own thick-outline style, is drawn across **both** posters. The stand's centre post cuts it in half. The headline splits the same way: "The closing" on the left poster and "bell splits." on the right.
- Mode `reimagine` · route `heavy copy, customised` · story mode `mix` (the story's own object plus the real times) · artMedium `photo` (a mock-up photo of printed posters).
- Kept: the two steel frames joined by a centre post, the eye-level frontal camera, the soft overcast garden daylight, grass in front, hedge behind, the poster paper grain, and the print grammar (cream figure, heavy black outline, little motion ticks on a flat ground).
- Fresh: the subject (dog and cat become one bell in two halves), the grounds (mustard on the left for the side that stops, sea-glass on the right for the side that runs on), a vermilion clapper as the only cut mark, and the headline moved into the posters' type position.
- Display face: **Bricolage Grotesque 800**, the nearest library face to the reference's rounded bold sans. It is not among the last 10 covers' faces. Set it tight (−0.02em, leading 0.94) and fit with `PK.fitWidth`.
- Focal point: the bell, cut by the post.
- newMove: `one-figure-split-by-the-frame-post`.

**Framing (1080×1350).** Crop the stand so both frames fill the width: left poster inner area ≈ x 64–522, right ≈ x 558–1016, posters ≈ y 170–1170. The steel top rail sits near y 150. Hedge shows only above it, in the chrome zone. Grass and the stand's feet occupy y 1170–1258 and are clean below that.

**Text layout.**
- Left poster: label "India · new closing rules from today" at y ≈ 200 in Satoshi 700 26 px, ink. This takes the slot of the reference's logo lockup.
- Left poster headline: "The" / "closing", two lines at ≥ 124 px, left-aligned at x 92, tops at ≈ 250.
- Right poster: date label "7 December · Open" at y ≈ 200 in Satoshi 700 26 px.
- Right poster headline: "bell" / "splits.", same size and baseline as the left, left-aligned at x 586. Both posters share one baseline grid, so the line reads straight across the post.
- Bell halves: y ≈ 600–1060.
- Time labels: in Satoshi 700, 34 px time and 24 px line, at y ≈ 1090–1150. Left: "3:30 pm" / "expiring index contracts stop". Right: "3:45 pm" / "most futures and options".
- Every type element is flat, frontal print on the poster (the camera is frontal, so there is no warp), multiplied 6% into the paper grain.

**Seedream (option-a, 5.5, `--ref` the editor-assets path above). Prompt, image only:**
> Photograph of two identical steel-framed outdoor poster stands joined by one shared centre post, standing in a lush garden, eye-level straight-on camera, the same viewpoint, crop, overcast soft daylight, galvanised grey steel, grass in front and dense green hedge behind as in the reference. Portrait 4:5 composition with the double frame filling the width. Left poster printed on flat matte mustard yellow paper (#F0BE4A), right poster on flat matte sea-glass green paper (#86CDBB), fine paper grain. One large cartoon hand bell drawn in thick rounded black outline with a cream body (#EFE6D2), in the same simple sticker-like line style as the reference animals, hangs centred on the shared post so the post cuts the bell exactly in half: the left half on the mustard poster, the right half on the sea-green poster, lower half of each poster. Vermilion (#E0452A) clapper peeking below the left half; three short black motion ticks beside the left half only. Upper half of both posters completely empty flat paper for typography; empty strip at each poster's bottom. No letters, no logo, no words, no numbers, no URL anywhere. Photographic, real paper, real steel, gentle contact shadows.

**Cover motion (fixed camera; headline and type locked; `window.coverLoop(t)`).**
- Layer 1 (hero): the two bell halves are separate cut-outs, pivoting at the crown where they meet the post. Both swing from rest. The **left half** makes one and a half swings (±14°) and stops dead at t ≈ 0.38, the 3:30 stop. Its vermilion clapper and motion ticks flash on the strike. The **right half** keeps swinging (±16°, decaying) until t ≈ 0.86. The same bell has two stopping times, and that is the story acted out.
- Layer 2 (responding): the foreground grass and lower hedge, on a masked plate, sway on a slow independent sine (two whole cycles over the loop). The right poster's motion ticks pulse once per right-half swing.
- Concealed reset: each half's inner cut edge stays behind the steel post as it swings, so the post occludes the seam. Both halves settle back to rest by t = 1 (decayed pendulum = t 0), and the grass completes whole cycles.
- Scale: the halves span ≈ 620×460 px, so the peak motion is about 14% of the frame. Do not use a push-in or zoom.
- Plates Sol needs: the poster areas behind each half, inpainted clean (flat mustard and sea-green), the two bell-half cut-outs and a grass mask.

---

## Option c · wild · "One bell, two shadows" (new, from the story)

**Idea.** A studio still-life photograph from high above shows one real polished brass hand bell standing on a pale oat stone floor. Two lamps throw **two shadows of different lengths** from the one bell. The short shadow ends exactly at a groove engraved "3:30". The long shadow runs on to a groove engraved "3:45". The data becomes a world: the floor is the trading session, the shadows are the holdings, and the length difference is the extra 15 minutes.
- Mode `new` · route `own` · story mode `mix` · medium: photograph (studio still life).
- Composition, distinct from a: a high camera (≈ 70° down) instead of eye level, one object instead of a pair, a long diagonal instead of a symmetric split, and stone instead of garden.
- Display face: **Zodiak 700**, a sharp editorial serif against the photo's softness. It is not in the last 10 covers.
- Focal point: the bell and its two shadow ends.
- newMove: `two-lamps-two-shadow-lengths-as-data`.
- `coverTest.world {place: "the session floor", number: "15 minutes = the long shadow past the short one", props: "engraved time grooves, auction band", headline: "The closing bell splits."}`, `from: story`.

**Framing.** The headline is a block at top left (y 140–420). The bell stands at about x 300, y 660, with its base ≈ 220 px wide. Both shadows fall toward the lower right: the short one ends near x 700, y 900 and the long one near x 960, y 1100. The engraved grooves are short perpendicular cuts across each shadow's tip. Leave the bottom-left quadrant (x 70–520, y 950–1250) clean stone for the date and labels.

**Text layout.**
- Headline: "The closing" / "bell splits.", Zodiak 700 at ≥ 128 px, ink, left-aligned at x 76, tops at ≈ 150.
- Date "7 December · Open": Satoshi 700 26 px at y ≈ 440.
- "India · new closing rules from today": Satoshi 500 24 px under the date.
- Groove labels, set by the renderer with the floor's slight perspective (skewY ≤ 4°) as if engraved (inner shadow, 85% ink):
  - "3:30 pm · expiring index contracts stop" with a thin vermilion `#E0452A` rule along the groove.
  - "3:45 pm · most futures and options" with a deep jade `#176457` rule.
- The auction band between them is a faint mustard `#F0BE4A` inlay strip along the long shadow, 3:30 to 3:40, with no label on the cover.

**Seedream (option-c, 5.5, no reference). Prompt, image only:**
> High-angle studio still-life photograph looking down at about 70 degrees onto a large smooth pale oat-coloured limestone floor (#EFE6D2 to #D6CDBB), fine stone texture, matte. A single polished antique brass hand bell with a turned dark wooden handle stands upright left of centre, slightly below the middle of a portrait 4:5 frame. Two cool neutral studio lamps from the upper left at different heights cast two crisp graphite-teal shadows (#1E2B2C, soft edges) from the same bell toward the lower right: one shorter shadow and one clearly longer shadow, diverging by about 15 degrees. At the tip of each shadow, a short straight groove engraved across the stone. Large empty clean stone in the upper left third and the lower left corner for typography. Even, calm daylight-balanced light, no warm sunset tones, no sky, no window, no text, no numbers, no logos. Real brass reflections, real contact shadow under the bell rim, shallow depth of field at the far top edge.

**Cover motion (fixed camera; type locked).**
- Layer 1 (hero): the bell is a cut-out that rocks on its rim. It tilts 7° toward the shadows and back, twice, and decays to rest. Both shadow layers (separate masks over a clean inpainted stone plate) sweep with it. The long shadow sweeps about 2.5× farther than the short one, so the two ends visibly separate and rejoin their grooves. Peak changed area is ≈ 12% of the frame.
- Layer 2 (independent): the mustard auction inlay fills along its groove from 3:30 toward 3:40 like light poured into it (t 0.20–0.55). It holds, then fades out (t 0.70–0.90) while the long shadow passes over it.
- Concealed reset: the shadow covering the band hides the fade, and the rock decays to rest, so t = 1 equals t = 0. Do not use a zoom or push-in.

---

## Downstream plan · Sol builds slides 2–8 in the chosen direction

Both directions use the same eight slots and grounds as `color.json` `slides` (rhythm 1 picture · 2 light · 3 picture · 4 stone · 5 dark · 6 dark · 7 light · 8 mustard). Layouts rotate, and each slide declares `layout` and `artFact`. Seedream: slide 2 on 5.5, slides 3–8 on 5.0 Flash, with the chosen cover's `seedreamAsset` as `--ref` on every slide, plus the editor-assets path for direction a.
**One artist, one series.** Direction a: every slide is a photograph of printed posters on the same galvanised steel stands, in the same daylight, with the same thick-outline cream-figure print. Direction c: every slide is a high-angle studio still life on the same oat limestone floor, with the same cool two-lamp light. Only the renderer sets data and type.

| # | Slot | Copy owner | Direction a · frames | Direction c · stone floor | artFact | Negative space |
|---|---|---|---|---|---|---|
| 2 | Lock-in · data (oat, light) | storyboard slide 2 | Close crop: one steel-framed poster, straight on, filling the slide on oat paper. Printed in the outline style on its lower third: a small cartoon cash register beside a stock ticket stub, with a cartoon receipt curling **down** from the register (Wall Street fell). Upper ⅔ is blank paper for the six-cell sheet. | Top-down still life: a crisp printed opening sheet lies on the stone, its blank grid cells empty. A brass paperweight bar holds one corner, and a torn Friday ticker slip crosses the opposite corner. | GIFT Nifty near 25,900 vs Friday Nifty 50 cash 25,698.90. The two cells are labelled separately and have equal weight, with no giant numeral. | ⅔ of the slide for the sheet |
| 3 | Body 1 · **signature-follow, cover echo** (picture + oat plate) | slide 3 | The **bell returns as a doorbell**: one steel-framed poster stands on a sidewalk in front of a white clapboard US house and a low hedge, 3/4 angle (not the cover's frontal pair). The printed cartoon bell, whole now, is mounted beside a cartoon front door with a price tag swinging from its clapper. Upper half of the poster is blank. | The **same brass bell turned upside down** on the stone, used as a cup holding a folded grocery receipt. One lamp now (the other off), and a single shadow points to an engraved groove. | Households' price expectations (9:30 pm IST survey) can move Fed bets, US yields, the dollar and the rupee. | Upper half: plate for text; follow footer on oat |
| 4 | Body 1 / rehook · proof (stone, light) | slide 4 | The pair of posters returns at three-quarter view, receding. The posters show three printed horizontal tracks in outline style (empty bars) of different lengths, with a small cartoon bell at the end of each track. The renderer sets 3:30 / 3:40 / 3:45 and the volume-weighted 3:00–3:30 window. | Top-down: three straight grooves cut into the stone at to-scale lengths for 3:30, 3:40 and 3:45, with a polished brass rod resting in each. The shortest rod is capped vermilion. | Three stops: expiring index contracts 3:30, auction 3:30–3:40, most futures and options 3:45, with expiry settlement on the 3:00–3:30 volume-weighted average. | Grooves/tracks on the right ⅔ and labels on the left |
| 5 | Body 2 · **WILD** (graphite, dark) | slide 5 | **Extreme low-angle** photo along a harbour quay under heavy flat overcast, graded down to graphite: no sun, no sky glow, no blue or violet cast, no dusk. An endless row of identical steel poster stands recedes beside stacked containers. Each poster is printed with one outline cartoon: a folded kurta, a necklace, a shirt on a hanger, repeating. | Wild form change on the same floor: the camera drops to **floor level**. A folded cotton shirt and a gold necklace sit on the pan of an old brass customs scale, an oversized US price tag string draped over it, with the stone stretching out of focus. | US import taxes can raise what American buyers pay for Indian clothing and jewellery; Goyal expects an initial deal, with terms and date open. | Top 40% dark for copy, scrim rgba(30,43,44,0.80) |
| 6 | Body 2 · explainer (lifted graphite) | slide 6 | Four small steel-framed posters mounted in a 2×2 grid on a weathered pillar, each printing one outline cartoon: a port crane, a refinery column with an ammonia flask, a chemical drum with a small sun-shield, and a solar pump on a farm field. | A 2×2 still life on darker stone (graded down for slide 6): a coiled mooring rope cleat, a brass refinery valve, an amber glass vial (light stabiliser), and a solar pump impeller. Each object sits in its own pool of light. | Four announcements: Adani Ports Karanja approval, IOC ₹16,649 crore projects, Aether–BASF Gujarat plant, Oswal Pumps Maharashtra supply. | Each object takes the top half of its cell, with copy below |
| 7 | Closing · explainer (oat, light) | slide 7 | A garden path at eye level with three small A-frame sandwich-board stands placed at increasing distance. Their faces are blank, printed only with a small outline bell, clipboard and US house icon. | Three paper luggage tags hang into frame from strings of different lengths, each casting one shadow on the stone. | 3:30 pm auction, 5:00 pm Encube Ethicals UPI cutoff, 9:30 pm New York Fed survey. | Left half for times; boards/tags on the right |
| 8 | CTA · follow (mustard) | slide 8 | A single poster close-up on mustard paper. Lower right shows the outline bell, whole and still, with its clapper hanging quiet. The rest is blank for the follow lockup. | Mustard-tinted stone in a tight crop. Only the bell's rim edge and its single resting shadow are visible at lower right. | The follow line is the post's own (`engine/follow.py check`), e.g. "Know what the closing bell means for you". | ¾ open for type |

Slide rules for Sol:
- The slide 3 footer reads "Follow The Rupee Magazine" in `#A9301A` on oat, with no arrow.
- `coverEcho`: a: element "the cartoon closing bell", cover "split across two frames", s3 "whole, as a US front-door bell with a price tag", context "household price expectations". c: element "the brass bell", cover "standing, two shadows", s3 "upside down, holding a grocery receipt, one lamp", context "household price expectations".
- Round props (bell, scale pan) appear only on 1 and 3. Slides 4, 6 and 7 carry the idea in straight grooves, tracks, tags and boards. The slide 8 bell is the follow object of this world; drop it if gate "Round shapes" objects.
- Data stays in the layout engine at sized type, with no chart-in-image. Slide 2 has no hero numeral.

## Lessons (proposed for POSTERS.md; the learner decides)
- A two-panel bookmark can carry a **time split**, not only two subjects: one figure cut by the frame post, so each half can stop at its own moment in the loop.
- When a headline must be split across narrow panels, two words per panel at a shared baseline keeps it ≥ 120 px and turns the split into part of the claim.
