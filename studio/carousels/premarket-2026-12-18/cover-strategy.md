# Cover strategy · premarket-2026-12-18 (poster-artist / colorist → Sol)

**Literal event (SLIDE-REVIEW § Market desk):** On Thursday 17 Dec US chip stocks surged for a second day (Nasdaq +3.86% to
24,353.43, F01; Nvidia and the Philadelphia chip index up, F03), and GIFT Nifty points to a higher Indian open: 25,781, +0.29% vs
its previous close 25,706.5 (indicative, 6:33 am IST, F02). After the US close, Micron — a memory-chip maker — fell about 8% in
extended trading on a weak quarterly outlook (F04). The rally and the warning are the same trade, two voices.
Date label (first line of the text column, 136 px block): **18 December · Open**.
Claim (both options, 9 words, tension = **warns**): **Chips surged overnight. India's open points up. Micron warns.**
groups: [Chips surged overnight.] [India's open points up.] [Micron warns.] — the last group in loss `#A8231A`, the rest ink.
Dek (both, `data-sub`, body size, 21 words; job = the WHY and who Micron is, no number):
"Wall Street's chip rally ran a second day. Micron, a memory-chip maker, said the next quarter looks weaker." (F03, F04)
No figure on the cover: every number has one home (slide 2 for the indices, slide 4 for Micron).
Palette: `color.json` (theme lava-lamp-cobalt-on-grey, chosen_by colorist; seeds p0518 · p0545 · p0525; color_gate ✓ both
folders; palette_seeds check ✓). Pale grey paper `#EDEDE9`, ink `#17191E`, cobalt `#2350D2` / `#16379C`, lava `#EE5520`,
wax `#F9B52C`, loss `#A8231A` (Micron only), gain `#186A40` (figures that rose).
Studio pick: **a** (on the editor's art; 60/40; last 10 picks 9 a / 1 c). c is briefed to the same floor.
**No leader face:** a market-wide pre-market roundup; the companies (Nvidia, Micron, Accenture) are US-listed, `leaders.py need`
→ "no listed business in the story". carousel.json `leaderFace` stays empty.
Pop culture: none. Freshness: nothing resting (sameness brief). Avoided anyway: yesterday's sea-blue 3D signal lamps and chip
lens (premarket-12-17 — today is a grainy print, warm glow, pale grey, no signal, no chip-in-a-lens), crimson (12-16), cream
paper (12-11), teal. No dawn, no sun, no clock.

Chrome on both covers: top 124 px and bottom 92 px empty; text ≥ 72 px from the sides; claim ≥ 120 px; ≤ 12 words in ≤ 3
groups; contrast ink/paper 15.0:1, loss/paper 6.2:1. Seedream never letters anything: every word is set by the renderer. Text
sits on still flat paper, OFF the moving object (E-091). Nothing but flat paper under the wordmark band.

---

## Option a · same art · reimagine — "The lava lamp"

- **Reference:** `studio/editor-assets/premarket-2026-12-18/cover-bm-20261207-172447-shots-24-premarket-2026-12-18.jpg`
  (bookmark 20261207-172447-shots-24, reserved with `art use`). Crop the Instagram chrome off before using it as `--ref`
  (the picture is the pale-grey panel only, ≈ y 300–1640 of the 1028×2000 file); the old copy "AI model that gives you…" and
  "RECRAFT V4.1 VECTOR" are NOT carried (no reference text).
- **Why (one line):** a lava lamp is a surge you can watch — molten wax rising after a hot night — and its own TV gives Micron's
  warning a screen, so the rally and the warning sit in one room with no pun to decode (the claim says it literally).
- **Anchored (its language):** a grainy print illustration with smooth gradient shading, crisp dark outlines, fine monochrome
  grain over everything; a tall lava lamp with a glossy cobalt cap and a two-cone cobalt base with white highlight streaks;
  an orange liquid with amber wax blobs outlined in dark; a small retro TV with rabbit-ear antennas and a cobalt cabinet; long
  hard black cast shadows falling to the right; flat pale grey sheet. Same medium → Seedream image-to-image keeps it a print
  illustration in pixels (not redrawn in code, V-05/V-06).
- **Changed (fresh):** (1) the wax blobs are **rising high and stretched upward**, the biggest blob near the top of the glass —
  the surge; tiny square **silicon dies** (chips with pin legs) ride inside three of the blobs like seeds, so the rally is
  visibly chips; (2) the TV's screen shows a **green memory stick (a RAM module with black chips on it)** lying on its side,
  greyed and dim; (3) of the TV's two side dials, the top one is a **lit red warning lamp** `#A8231A` (the only red in the
  picture); (4) palette pushed: cobalt `#2350D2`, lava `#EE5520`, wax `#F9B52C`, paper `#EDEDE9`.
- **Framing (1080×1350):** top 124 px empty; flat paper from 124 to ~660 (claim block, full width); the lamp on the right,
  x ≈ 600–1000, its cap top at y ≈ 690, base running to y ≈ 1290 with its shadow falling off the right edge; the TV at the
  bottom-left, x ≈ 80–470, y ≈ 960–1230, antennas up to ≈ 880; left column x 72–540, y ≈ 690–900 is flat paper for the dek.
  Bottom 92 px clear (Swipe →).
- **Type (renderer):** date label ink at the 136 px block (y ≈ 150), claim ink in 4 lines at ≥ 120 px (y ≈ 200–650: "Chips
  surged" / "overnight." / "India's open points up." may need 2 lines — fit with `PK.fitWidth`, keep ≥ 120 px — / "Micron
  warns." in loss), dek ink at body size in the left column beside the lamp, above the TV antennas.
- **Seedream prompt (Sol, `python3 engine/seedream.py cover option-a --prompt "…" --ref <cropped reference>`):**
  "Same style as the reference: grainy print illustration, smooth gradient shading, crisp dark outlines, fine monochrome grain,
  hard black cast shadows falling to the right, flat pale grey paper background (#EDEDE9). On the right, a tall lava lamp with a
  glossy cobalt-blue (#2350D2) cap and two-cone cobalt base with white highlight streaks; inside the glass a bright orange liquid
  (#EE5520) with amber wax blobs (#F9B52C) rising high and stretched upward, the largest blob near the top; three of the blobs
  carry a tiny square silicon computer chip with pin legs inside them. At the bottom left, a small retro TV with a cobalt cabinet
  and rabbit-ear antennas; its screen shows a green computer memory stick (RAM module) lying on its side, dim; of its two side
  dials, the top one glows red (#A8231A). The top half of the image is empty flat grey paper. No text, no letters, no numbers,
  no logos. Portrait 4:5, 1080x1350."
- **Motion (poster.json `motion`):** `action` = "the wax blobs inside the lava lamp rise slowly through the orange liquid,
  stretch, split and sink back down in a steady cycle, the chips riding inside them; the TV's red dial lamp pulses brighter and
  dimmer and the TV screen flickers faintly" · `still` = "the lamp glass, cap and base, the TV cabinet and antennas, the black
  shadows, the grey paper and the whole top half" · `loop` = `cycle` (blobs back in the cover's exact positions each cycle).
  The moving area is the whole lamp glass (hero, ≈ 400×500 px). All type sits above y ≈ 660 or in the left column, clear of the
  glass by ≥ 40 px.
- **coverTest:** claim as above · tension "warns" · focal the glowing lamp · oneThing "the chip rally rose, one warning light is
  on" · gap "how big was the rally, and what did Micron say?" → slide 2 · typePx ≥ 120 · contrast 15.0 · mode reimagine ·
  artMedium "grainy print illustration (raster)" · base the Seedream option-a file (visible `<img>`) · `language {medium: "grainy
  print illustration", kept: "lava lamp + retro TV, cobalt bodies, orange lava, hard black shadows, grain, pale grey sheet",
  fresh: "blobs surging high with chips inside, a memory stick on the TV, one red warning dial"}` · story {news: literal event
  above, shows: "chips rising in the lamp; Micron's memory stick on the TV beside a red warning light", mode: "mix", why: "the
  surge is literally chips rising; the warning is a lit lamp, no decoding needed"} · world {place: "a room the morning after a
  hot night", number: "how high the wax rose = the rally", props: "memory stick on the TV = Micron; red dial = the warning",
  headline: claim}.
- **coverTest.artwork:** `{"offered": 81, "looked": "20261207-172447-shots-24, 20261130-173110-shots-33, 20261130-173110-shots-38", "chose": "bm-20261207-172447-shots-24-premarket-2026-12-18", "why": "the lamp is a surge that moves on its own (a perfect seamless loop) and its TV gives Micron a place; the black 3D crows (33) say warning but not rally and are 243 px; the glass gradients (38) are 247 px and abstract", "taste": {"from": ["20261207-172447-shots-24"], "took": "grainy print illustration, cobalt + orange on pale grey, hard black cast shadows"}}`.
  Lineage: Sol saves `studio/posters/premarket-2026-12-18-cover/lineage.jpg` (bookmark | cover).
- **Ceiling (named):** better than the reference in one way — the lamp acts the number: the blobs are visibly mid-surge with
  chips riding them, where the reference's lamp just sits.

## Option c · wild · new — "The balancing act, photographed"

- **Route:** new, real studio photograph (macro product photography). **Wild beat:** a market story shot as a still-life
  balancing act — seven real desktop processors stacked into a tall, slightly leaning column, the top one catching a hard
  highlight, and at its foot a memory stick lying flat with a single red LED lit. The column is the rally piled high; the stick
  is the warning at its base.
- **Subject and framing (1080×1350):** pale grey seamless paper `#EDEDE9` floor and backdrop. The chip column centred at
  x ≈ 620, rising from y ≈ 1230 to y ≈ 700, each processor (green-gold substrate, brushed silver heat spreader) offset a little
  so the column leans 4–5° right; at its foot, left of it, a green RAM module lying flat (x ≈ 160–560, y ≈ 1150–1230), one small
  red LED lit on it. Top 124 px empty; flat paper 124–660 for type; dek in the left column y ≈ 700–950 (clear of the column).
- **Light / texture:** one hard key from upper left throwing long crisp shadows to the right (the series' signature with a),
  soft fill, shallow depth of field on the far edge, real micro-texture, 2 % grain.
- **Palette in the art:** grey seamless, the substrates' natural green-gold, silver; the only red the LED (`#A8231A`).
  Type: ink claim, "Micron warns." in loss, date label soft `#55595F`.
- **Seedream prompt (Sol, `python3 engine/seedream.py cover option-c --prompt "…"`, no ref):** "Macro studio product
  photograph. Seven real desktop computer processors (green-gold substrate, brushed silver heat spreader) stacked into a tall
  column, each slightly offset so the column leans a few degrees to the right, precarious, in the lower half of the frame, the
  top chip catching a hard highlight. At the foot of the column, to the left, a green computer memory stick (RAM module) lying
  flat with one small red LED lit. Seamless pale grey paper floor and backdrop (#EDEDE9). One hard key light from upper left
  casting long crisp shadows to the right, soft fill, shallow depth of field, real photographic texture, faint grain. The top
  half of the frame is empty, evenly lit grey paper. No text, no letters, no logos, no brand marks. Portrait 4:5, 1080x1350."
- **Motion:** `action` = "the stacked chip column sways gently left and right from its base like a tower about to topple, the
  top chips swaying most, and the red LED on the memory stick blinks steadily" · `still` = "the memory stick body, the grey
  floor and backdrop, the empty top half" · `loop` = `pingpong`. Type ≥ 40 px clear of the sway envelope.
- **coverTest:** same claim/dek/date · focal the chip column · oneThing "the rally piled high, a warning light at its feet" ·
  route new · world {place: "a studio table", number: "the column's height = the rally", props: "memory stick with a red LED =
  Micron's warning", headline: claim} · artwork if c is picked: `chose: null`, `taste {from: ["20261207-172447-shots-24"],
  took: "hard cast shadows to one side, one warm-vs-red tension on a pale grey sheet"}`.

---

## Desk flags for Sol (fix before slides — SLIDE-REVIEW § Market desk)

1. **Slide 3 "Nvidia rose more than 11%"**: F03 is PARTIAL (ET says 8.5%). No figure ships on one source: print "Nvidia and the
   chip index jumped" with no Nvidia %, or add a second source agreeing within 0.1%. Same for "chip index rose 7%".
2. **Slide 4 dek "$25 billion New York plant"**: notes.md F04 DROPPED it from screen (single source) — remove. Slide 4 needs a
   new dek: who holds Micron and what "weak outlook" means, from F04 only.
3. **Slide 5 Accenture 3–6%**: F05 PARTIAL (one source for the range). Second source or drop the range ("raised its outlook").
4. **Slide 7 rupee "near 92.2"**: 92.28 rounds to 92.3 — print "about 92.3". "Tonight's US numbers" names nothing: name the
   data or drop it.
5. **Slide 2 marketMoves** must hold both comparable indices (below). Nasdaq's previous close 23,448.50 comes from
   premarket-2026-12-17 notes (F5 there); copy it into this notes.md as a cited row before printing.

## Slides 2–8 · visual brief (one artist, one series)

If **a**: every slide picture is a new piece in the cover's hand — grainy print illustration, crisp dark outlines, gradient
shading, fine grain, hard black shadows to the right, cobalt + lava + wax on pale grey (gate "Same artist"). If **c**: the same
subjects as macro studio photographs on grey seamless with the hard upper-left key. Seedream never letters; all words and
figures are set by the renderer. One picture per slide; text and picture in separate zones; header 0–124 px is the wordmark's.

### Slide 2 · data · market moves (paper)
- Horizontal bars of **% change vs previous close**, one zero line, bars lava `#EE5520`, signed % in gain `#186A40`; each row one
  complete string. Chart ≥ half the slide. Paragraph interprets (the US jump was ten times India's indicated move) without
  repeating a table value.
- **marketMoves (half-up 2 dp):**
  ```json
  {"GIFT Nifty": {"previousClose": 25706.5, "value": 25781, "cite": "F02", "label": "indicative, 6:33 am IST", "pct": "+0.29"},
   "Nasdaq":     {"previousClose": 23448.50, "value": 24353.43, "cite": "F01", "pct": "+3.86"},
   "S&P 500":    {"previousClose": 6974.08, "value": 7174.92, "cite": "F11", "pct": "+2.88"}}
  ```
  Prints e.g. "GIFT Nifty 25,781 +0.29% vs previous close (indicative)". (S&P previous close 6,974.08 also from the 12-17 notes:
  cite it here too.)
- **Picture (a):** a strip 1080×300 under the heading band: three lava lamps of different heights in a row (short, tall,
  medium-tall) — heights only as art, no numbers — same print style. artFact "the US rose far more than India's indicated open".

### Slide 3 · signature-follow · the chip rally (ground cobalt_deep `#16379C`, chalk type)
- **Story text:** chip stocks rose a second straight day on Thursday (F03, figures per flag 1).
- **coverEcho (a):** the lamp back in a new pose — seen close and from below, the glass filling the right 60 %, wax blobs
  bursting upward with chips inside, glow lighting the cobalt cap; left 40 % flat cobalt_deep for the text. artFact "chips
  carried up in the surge". (c): the chip column from a low angle, top chip in hard light against cobalt_deep seamless.
- **Follow footer** in wax `#F9B52C`, subtle, no arrow, the post's own words (run `engine/follow.py check`).

### Slide 4 · the warning · Micron (paper) — the one loss-red figure
- **Literal:** Micron fell about 8% after the close on a weak quarterly outlook (F04). The -8% in loss `#A8231A`.
- **Picture (a):** the retro TV close up, filling the lower half, its screen showing the memory stick, the red dial glowing,
  a hard shadow to the right. artFact "the memory maker's warning". (c): the memory stick macro, red LED in focus.

### Slide 5 · wild · Accenture, the services test (ground wax `#F9B52C`, ink type)
- **Wild form (a):** a stack of grainy-print office binders on a desk, one binder lid flipped open with a small orange glow
  inside (the outlook beat), long black shadow; bottom 55 %. artFact "Accenture's outlook beat". (c): photographed binders on
  grey seamless under the same hard key. No logos.

### Slide 6 · India's own file · India–EU FTA (paper)
- **Literal:** signed Wed 16 Dec; 97% of India's tariff lines, 99.5% of trade value (F06). Graph the comparable shares (97 /
  94 / 91 / 99.5 as bars, one axis).
- **Picture (a):** two cobalt shipping crates side by side on a dock edge, their lids hinged open, a hard shadow, print style;
  top 40 %. artFact "duty-free trade opens". No flags, no text.

### Slide 7 · what to watch (paper2 `#E0E1DC`)
- Two numbered items: the rupee (about 92.3, F08) and the named US data (flag 4).
- **Picture (a):** the retro TV and a small desk radio side by side, both switched on, the TV screen glowing faint orange,
  print style; top 40 %. artFact "two things to watch".

### Slide 8 · solo follow (paper)
- The editor's logo on the end card (never an RM disc); own follow line. **Picture (a):** the lava lamp switched off on the grey
  sheet, wax settled at the bottom, one blob just starting to rise, long shadow. artFact "tomorrow's open". No text.
