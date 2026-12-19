# Cover strategy · premarket-2026-12-17 (poster-artist / colorist → Sol)

**Literal event (SLIDE-REVIEW § Market desk):** US chip stocks rebounded on Wednesday (Nasdaq +1.48%, AMD +9.30%, Micron +7.87%),
but India's open points lower: GIFT Nifty about 25,684, −0.18% vs its previous close (indicative, 6:40 am IST), after the Sensex
fell 1.09% for a third straight day. Fed rate-hike fears and Brent +3.62% are the weights (F1–F11).
Date label (first line of the text column, 136 px block): **17 December · Open**.
Claim (both options, 9 words, tension = the turn "bounced back" → "lower"): **US chip stocks bounced back. India's open looks lower.**
groups: [US chip stocks / bounced back.] [India's open / looks lower.]
Dek (both, `data-sub`, body size, 18 words; its job = the WHY, not a paraphrase): "Wall Street's chipmakers jumped after a selloff.
India still carries fears of more US rate hikes and costlier oil." (cite F9, F11, F7)
No figure on the cover: every number has one home, slide 2 (desk rule: no duplicate numbers).
Palette: `color.json` (theme signal-lamps-sea-blue, chosen_by colorist; seeds p0008 · p0019 · p0478; color_gate ✓ both folders;
palette_seeds check ✓).
Studio pick: **a** (on the editor's art; 60/40; the last 10 picks are 9 a / 1 c). c is built to the same floor.
**No leader face on the cover:** a market-wide open (indices, chips, oil); Reliance (Jio Financial), Aditya Birla (Hindalco) and
Patanjali are rows of slide 6. Business face goes on **slide 6: Baba Ramdev** (Patanjali Foods buyback is the row with a public
face) → carousel.json `leaderFace: "Baba Ramdev"`.
Pop culture: none.
Freshness: nothing resting (sameness brief). Avoided anyway: the crimson world (12-16 post), cream paper (12-11), teal (12-09/10),
the royal-blue toll-gate cover (evening-12-16): our blue is a deeper, greener sea blue and the object is a 3D product render, not
a printed poster. No dawn, no sun, no clock.

Chrome on both covers: top 124 px and bottom 92 px empty (wordmark, Swipe →); text ≥ 72 px from the sides; claim ≥ 120 px;
≤ 12 words in ≤ 3 groups; contrast ≥ 7. Seedream never letters anything: every word is set by the renderer. Text sits on still,
flat ground, OFF the moving object (E-091). Header contrast lesson: nothing but flat ground under the wordmark band.

---

## Option a · same art · reimagine — "The signal"

- **Route:** reimagine (COVER-PLAYBOOK §7g). Bookmark `20261130-173110-shots-21` (glossy 3D traffic signals on electric blue).
  Reserved: `studio/editor-assets/premarket-2026-12-17/cover-bm-20261130-173110-shots-21-premarket-2026-12-17.jpg` (Seedream `--ref`).
  One line why: the pre-market's own word is "signal" (GIFT Nifty signals a lower start), so a signal with the US lamp green and
  India's lamp red says the morning literally, no decoding.
- **Anchored from the reference (its language):** a photoreal 3D product render; chunky anodised signal housings with visors, side
  louvres and visible Phillips screws; a brushed-chrome pole; black curved bracket arms; glossy lenses with a fresnel dot texture;
  one flat saturated studio-blue backdrop; soft even key light from the front-left, crisp specular highlights, soft contact
  shadows; centred, frontal, slightly low camera.
- **Changed (fresh):** two heads, not three; the kanji go (no letters at all); the **left head (US)** has a single lamp lit
  **signal green `#3CC27C`** with a **processor chip moulded into the lens** in relief (a square die with fine pins on four sides,
  the way the kanji sat in the original lenses); the **right head (India)** has two lamps: top lit **signal red `#D7343C`** (the
  brightest thing in the frame), bottom amber `#F4B223` unlit, dim. Housings cerulean `#1C6FA8`, backdrop sea blue `#0F5285`
  (deeper and greener than the reference's royal blue). The pole rises from the bottom edge at ~58 % width; heads on bracket
  arms either side of it.
- **Framing (1080×1350):** top 124 px empty; flat empty sea blue from 124 to ~640 px (text zone); the heads' tops at ~680 px,
  the pole running off the bottom edge; left head centred at x ≈ 300, right head centred at x ≈ 760; each head ~300 px wide.
  Clear sea-blue ground ≥ 60 px below each head's lowest point at the sides for the two labels.
- **Type (renderer):** date label (soft-weight chalk) at 150 px; claim in chalk `#F6F7F2` on sea blue (7.6:1), 4 lines at ≥ 120 px
  from y ≈ 200 to ≈ 560; dek at body size under it (~590–660), above the heads. Two small object labels in chalk on flat ground
  beside the heads' bases: **US** (left) and **India** (right) (`data-t="object"`; total words 11 ≤ 12).
- **Seedream prompt (Sol, `python3 engine/seedream.py cover option-a --prompt "…" --ref studio/editor-assets/premarket-2026-12-17/cover-bm-20261130-173110-shots-21-premarket-2026-12-17.jpg`):**
  "Photoreal 3D product render, the same style as the reference: chunky anodised cerulean-blue traffic signal housings with
  visors, side louvres and visible Phillips screws, a brushed chrome pole, black curved bracket arms, glossy lenses with a fine
  fresnel dot texture, soft even studio key light from front-left, crisp specular highlights, soft contact shadows. One flat
  seamless deep sea-blue backdrop (#0F5285). The chrome pole rises from the bottom edge slightly right of centre. On the left
  bracket: a single-lamp signal head lit bright green (#3CC27C), a computer processor chip moulded in relief into the green lens,
  a square die with fine pins on all four sides. On the right bracket: a two-lamp head, the top lamp lit bright red (#D7343C)
  and glowing, the bottom amber lamp unlit and dim. Both heads in the lower half of the frame, tops at about half height. The top
  half of the frame is empty flat sea blue. Frontal, slightly low camera. No text, no letters, no characters, no logos, no
  numbers. Portrait 4:5, 1080x1350."
- **Motion (poster.json `motion`):** `action` = "both signal heads sway gently on their bracket arms, a few degrees back and forth
  as if in a light wind, and the red lamp pulses slowly brighter and dimmer while the green lamp shimmers steadily" · `still` =
  "the chrome pole, the sea-blue backdrop, the empty top half" · `loop` = `pingpong`. Labels sit ≥ 40 px clear of each head's
  sway envelope; claim and dek are above the heads' highest point.
- **coverTest:** claim as above · tension "lower" against "bounced back" · focal the lit red lamp · oneThing "abroad green, India
  red" · gap "why red, and how far?" → slide 2 · typePx ≥ 120 · contrast 7.6 · mode reimagine · artMedium "3D product render" ·
  base the Seedream option-a file (visible `<img>`) · `language {medium: "photoreal 3D product render", kept: "anodised housings,
  chrome pole, fresnel lenses, flat studio backdrop, product light", fresh: "two heads (US, India), chip relief in the green lens,
  no letters, sea blue"}` · story {news: literal event above, shows: "the open's signal: US lamp green, India's lamp red", mode:
  "mix", why: "the source's own verb is signal; the colours carry up/down"} · world {place: "a studio signal post", number: "red
  lamp = India's lower open", props: "chip lens = US chip rebound; unlit amber = oil and Fed still waiting", headline: claim}.
- **coverTest.artwork:** `{"offered": 85, "looked": "20261130-173110-shots-21, 20261130-173110-shots-25, 20261130-173110-shots-24", "chose": "bm-20261130-173110-shots-21-premarket-2026-12-17", "why": "the signal is the pre-market's own word; its 3D lamps carry green abroad / red at home with no pun; the submarine-and-bars (25) is 216 px and off-story, the black-red brawler (24) reads as a fight", "taste": {"from": ["20261130-173110-shots-21"], "took": "photoreal 3D product render, one flat saturated studio backdrop, lit lenses as the colour"}}`
  Lineage: Sol saves `studio/posters/premarket-2026-12-17-cover/lineage.jpg` (bookmark | cover).

## Option c · wild · new — "The rebound, photographed"

- **Route:** new (any pixel medium): macro high-speed product photography shot like a sports photo. One line why: the chip
  rebound is the morning's one physical fact; a real processor caught mid-bounce at floor level says "chips bounced back" before
  a word is read, and the claim says what India does.
- **What makes it wild (`beats`):** a 3 cm processor shown 60 cm wide, floor-level camera, frozen mid-air at the top of its bounce
  with a dust puff still hanging where it struck — a stock-market story shot as a sports moment.
- **Subject and framing (1080×1350):** a real desktop processor (green-gold substrate, brushed silver heat spreader, gold contact
  pads visible on its tilted underside) hangs in mid-air at the top of a bounce, tilted ~20°, centred at x ≈ 540, y ≈ 900,
  ~560 px wide; below it on a seamless chalk-white floor, a faint grey dust puff and a soft round contact shadow at y ≈ 1210.
  Top 124 px empty; flat chalk from 124 to ~640 for type; nothing in the top half but even light.
- **Light / medium / texture:** studio strobe, crisp, slightly cool; one hard rim light on the heat spreader's edge; shallow depth
  of field (the far corner of the chip softly out of focus); a real photograph's micro-texture, faint 2 % grain.
- **Palette in the art:** chalk seamless `#F6F7F2`, cool grey shadow; the substrate a natural green (near gain `#1E7552`); no red
  in the picture — the claim's last line "India's open looks lower." carries the red: set it in loss `#B3242D` (6.1:1 on chalk);
  the rest of the claim in ink `#0D2433` (14.8:1); date label in soft `#46606F`.
- **Seedream prompt (Sol, `python3 engine/seedream.py cover option-c --prompt "…"`, no ref):** "High-speed macro product
  photograph, sports-photo energy. A real desktop computer processor chip, green-gold substrate with a brushed silver heat
  spreader and gold contact pads, frozen in mid-air at the top of a bounce, tilted about 20 degrees, in the lower half of the frame.
  Below it on a seamless chalk-white studio floor, a faint grey dust puff where it struck and a soft round contact shadow. Camera
  at floor level, looking slightly up. Crisp cool studio strobe light, one hard rim light along the heat spreader edge, shallow
  depth of field. The top half of the frame is empty, evenly lit chalk white. No text, no letters, no logos, no brand marks on the
  chip. Portrait 4:5, 1080x1350."
- **Motion (poster.json `motion`):** `action` = "the chip bounces in a steady rhythm: it drops to the floor, strikes, and springs
  back up to the same height and tilt; its contact shadow tightens and darkens as it lands and spreads and fades as it rises" ·
  `still` = "the chalk floor, the backdrop, the empty top half" · `loop` = `cycle` (back in the exact peak pose each cycle).
  Type is entirely in the top half, above the chip's highest point.
- **coverTest:** same claim/dek/date · focal the chip · oneThing "chips bounced back" · route new · world {place: "a studio floor",
  number: "the bounce = the US chip rebound", props: "the dust where it hit = the selloff", headline: claim} · artwork `chose:
  null` would apply only if c is picked (then `taste {from: ["20261130-173110-shots-21"], took: "product-shot light, one flat
  seamless ground"}`).

---

## Slides 2–8 · visual brief for Sol (one artist, one series)

If **a** is chosen, every slide picture is a new piece in the cover's hand: photoreal 3D product render, anodised cerulean
`#1C6FA8` and chrome, glossy lit lenses, one flat seamless ground, soft product light, contact shadows (gate "Same artist").
If **c** is chosen, the same subjects as macro studio product photographs on seamless grounds, strobe light, shallow focus.
Seedream never letters anything; all figures and words are set by the renderer. One picture per slide; text and picture in
separate zones (SLIDE-GRAMMAR); header band 0–124 px is the wordmark's alone. Leader-face slide: 6.

### Slide 2 · data · market moves (ground sky `#E7EFF3`)
- **Kind:** literal data first. The chart fills ≥ half the slide: horizontal bars of **% change vs previous close**, one axis, zero
  line, India rows in loss `#B3242D`/bars `#D7343C`, US rows in gain `#1E7552`/bars `#3CC27C`. Each row one complete string
  (level · signed % · baseline). Paragraph interprets without repeating any table value.
- **marketMoves (verified, half-up to 2 dp; all baselines "previous close"):**
  ```json
  {"GIFT Nifty": {"previousClose": 25729.5, "value": 25684, "cite": "F1", "label": "indicative, 6:40 am IST", "pct": "-0.18"},
   "Sensex":     {"previousClose": 84459.91, "value": 83537.32, "cite": "F3", "pct": "-1.09"},
   "Nifty 50":   {"previousClose": 25900.60, "value": 25666.70, "cite": "F2", "pct": "-0.90"},
   "S&P 500":    {"previousClose": 6893.46,  "value": 6974.08,  "cite": "F4", "pct": "+1.17"},
   "Nasdaq":     {"previousClose": 23106.43, "value": 23448.50, "cite": "F5", "pct": "+1.48"}}
  ```
  Rows print e.g. "GIFT Nifty 25,684 −0.18% vs previous close (indicative)". Brent, AMD and Micron live on slides 5 and 3 only.
- **Picture (Seedream 5.5, `slide slide-2 --slide-number 2`, ref = the chosen cover):** a strip 1080×300 under the heading band: the
  two signal lenses close up side by side, green lit (left) and red lit (right), filling the strip edge to edge, chrome visors
  above, flat sea-blue between. artFact: "abroad green, India red". No text.

### Slide 3 · signature-follow · US chip rebound + Fed (ground sea blue `#0F5285`, type chalk)
- **Story text:** AMD +9.30% and Micron +7.87% on Wednesday, helped by a report that Trump and Xi would cooperate on chips (reported,
  not confirmed). The Fed raised rates a quarter-point last week; fear of more hikes still weighs on tech; the US 10-year yield is
  about 4.9% (F8–F11).
- **Cover character back, new pose (coverEcho):** the green chip-lens signal head alone, seen from a steep low angle three-quarter
  below, its bracket arm reaching in from the right edge, the chip relief catching a hard highlight, the lamp brighter than on the
  cover; behind it out of focus, the red lamp a soft blurred disc (India still red). Background art fills the right 60 %; text
  column left on flat sea blue. artFact: "the chip lamp is the green one".
- **Prompt (Flash, `slide slide-3 --slide-number 3`, ref = chosen cover):** "Same photoreal 3D product render style as the
  reference. A single anodised cerulean signal head with one glossy green lit lamp, a computer chip moulded in relief into the
  lens, seen from a steep low three-quarter angle, bracket arm entering from the right edge. Behind it, far out of focus, a soft
  red glowing disc. Flat deep sea-blue backdrop, product light, crisp specular. Subject in the right 60 % of the frame; left 40 %
  empty flat sea blue. No text, no letters, no logos. Portrait 4:5."
- **Follow footer** (amber `#F4B223`, subtle, no arrow), own words, e.g. "Follow The Rupee Magazine to read the signal before the
  bell." — run `engine/follow.py check`.

### Slide 4 · India macro · three trade pacts + Nifty IT (ground sky)
- **Literal:** India closed three trade pacts in six days, 12–16 Dec (Canada talks substantially complete, first tranche with the
  US, EU legal documents signed), together about 50% of world GDP (F12). Nifty IT is up about 19% this quarter vs −28% for MSCI
  Asia Pacific IT — its widest lead since 2000 (F13). Graph the two comparable figures (+19% vs −28%, two bars, one zero line).
- **Picture (Flash):** three glossy cerulean document folders standing on edge in a row like dominoes that did not fall, each with
  a chrome clip and a lit green indicator bead on its spine (signed), product light on a flat sky `#E7EFF3` seamless; top 40 % of
  the slide. artFact: "three pacts signed in six days". No flags, no text.

### Slide 5 · wild · geopolitics and oil (ground amber `#F4B223`, ink type)
- **Literal:** tanker attacks reported near Hormuz and Basra; Iran said four tankers were burning (not independently verified);
  Brent settled $86.18, +3.62% vs previous close $83.17 (F7, F15). Say "reported" on screen.
- **Wild form:** a miniature model tanker on a cut-away cube of dark-blue sea resin, shown as a museum product render on a plinth,
  a small orange flame (amber_deep `#E58A12`) and a curl of grey smoke on its deck; flat amber seamless backdrop; the plinth fills
  the lower 55 %. artFact: "a tanker on fire near Hormuz". No text, no flags.
- **Prompt (Flash):** "Photoreal 3D product render of a museum-style miniature oil tanker model sitting on a cut-away cube of glossy
  dark-blue sea resin on a plinth, a small orange flame and a curl of grey smoke on its deck, soft product light, flat seamless
  amber-yellow backdrop (#F4B223), contact shadow. Subject in the lower 55 % of the frame, top empty amber. No text, no letters,
  no flags, no logos. Portrait 4:5."

### Slide 6 · stocks in focus (ground sky) · leader face
- **Rows (numbered, one figure home each):** Jio Financial: RBI and CCI cleared a Bank of America unit's investment of up to ₹18,268
  crore in Jio Credit (F16) · Patanjali Foods: buyback up to ₹965 crore at up to ₹400 a share, 21.2% above the ₹330 close,
  promoters excluded (F17) · Honasa Consumer: a block deal of about ₹1,600 crore reportedly due Thursday (F18) · Hindalco and
  Maruti Suzuki: in focus (F19, no details: single-source).
- **Picture:** a real photo of **Baba Ramdev** (any web source, upscaled with `engine/upscale.py`, marks removed, URL in notes.md),
  cut out and set inside a glossy cerulean anodised frame rendered in the series' style (the photo stays a photo), beside the
  Patanjali row. artFact: "Patanjali Foods buys back shares".

### Slide 7 · what to watch (ground sky2 `#D5E4EC`)
- **Literal:** Accenture reports Thursday; analysts expect revenue about $19.3bn, +3% (F14), read for Indian IT demand · Honasa block
  deal (F18) · Patanjali buyback details. "Within two working days" is in the brief but **not in notes.md** — the planner must add a
  two-source row or drop the phrase.
- **Picture (Flash):** three anodised signal heads in a row, each with only its amber lamp lit (one per item, numbered by the
  renderer), product light, flat sky2 seamless, top 40 %. artFact: "three things on amber: wait and watch".

### Slide 8 · solo follow (ground sky)
- The editor's logo on the end card (never an RM disc); own follow line. **Picture (Flash):** the cover's signal post seen from
  behind and above, lamps dark except the green one glowing through its visor, soft product light, flat sky backdrop, lower half.
  artFact: "the signal for tomorrow". No text.
