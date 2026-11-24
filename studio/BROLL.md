# BROLL: the broll-artist's taste memory (metaphorical, larger-than-life B-roll)

**The library expands the horizon; it never limits creativity** (editor, 2026-11-10). These are directions, never a shot list to repeat.

Editor, 2026-11-24 (Nvidia trailer v7): *"in these cinematic type videos, use larger-than-life B-roll also like universe explosion,
nebula, space, large industry etc. which has no connection with the story but can be used to drive the larger-than-life vibe of the
news / cinematic."* And after v8: *"every cinematic video, we have to choose some metaphorical and philosophical B-roll images which
expand the hype of the video like we did with the Nvidia one."* Owner: the **broll-artist** agent (`.claude/agents/broll-artist.md`).

## 1 · The two layers
| layer | what | job | v8 share |
|---|---|---|---|
| **Literal** | the story's own people, products, places, documents, tickers | proof: this is real | ~60 % of B-roll time |
| **Metaphorical** | images with no literal link to the story | scale and meaning: this is BIG | ~40 % of B-roll time |

A trailer without the metaphorical layer reads as news; one without the literal layer reads as a screensaver. Use both, chosen per sentence.

## 2 · How to pick a metaphor (the method)
1. **Read the sentence's idea, not its nouns.** "For ONE man" is about *one against the vast*, so the Webb deep field (a billion galaxies
   behind one word). "Not for a product" is about *making things*, so grinder sparks (industry in close-up).
2. **Scale contrast.** Put the smallest idea (a person, a signature, a portfolio) against the largest image (galaxies, a planet at
   night, a rocket). The gap between them is the hype.
3. **Match the emotional temperature of the beat:**
   - The rise / hook: **creation and launch** (nebula birth, rocket ignition, sparks).
   - The fall / past: **distance and night** (Earth at night from orbit, empty archival streets), drained to B&W.
   - The turn: **light returning** (aurora, sunrise over a horizon, a building lit up).
   - The resolve: **order and glow** (clean light, a lit city, a horizon).
4. **Motion must carry the idea too:**
   - A slam-zoom into a nebula = an explosion of value.
   - A slow drift across the deep field = vastness.
   - A pull-back on "zoom out" = literal perspective.
5. **One metaphor per sentence; never explain it.** The voice says the literal thing and the image says the feeling. No caption names
   the metaphor.
6. **Never the same metaphor twice in a reel**, and rotate across reels (ledger `studio/ledger/broll-artist.json`). Keep a hero metaphor
   out for 5 reels.
7. **Grade it into the journey.** Metaphor shots follow the colour journey (cold blue open, B&W past, vivid end). They are never a
   different film. One texture binds the layer: ganimate all mono + grain/halftone, mnowak low-key with one highlight.
   [+3: ganimate, mnowak, nvidia v8]
8. **Cast by the word, not the picture.** A spoken *noun* gets a literal ("machines" → machines, "bankers" → traders, "calculate" →
   computer room). A *time* word, a *scale* word, an abstract verb or a question gets the metaphor ("for centuries", "to create",
   "the greatest", "a once-in-a-generation bet?"). A *number* gets a money object or a grid of worlds ($93 money grid, $61 billion
   bag, $951 billion grid). [+4: ankush, ganimate, mnowak, nvidia v8]
9. **Share by flavour.** News trailer: 30–45 % of B-roll time (Ankush 38 %, Nvidia v8 39 %). Manifesto / product trailer: up to
   ~75 % (ganimate 75 %, mnowak 76 %), because their subject is itself abstract. A market-news reel stays in 30–45 %. [+4: ankush, ganimate, mnowak, nvidia v8]
10. **Metaphors hold longer than literals.** Mean metaphor 0.84–0.95 s vs literal B-roll 0.61–0.71 s (+25–40 %); a literal can
    flash at 0.27 s, a metaphor rarely under 0.35 s; cap one metaphor at ~2.2 s (longest measured 2.23 s) unless a card sits on it
    (Nvidia Earth-at-night 2.7 s under the bleeding card). [+3 −1: ankush, ganimate, mnowak · nvidia v8 cuts slower,
    literal ~1.4 s vs metaphor ~1.0 s: at our pace keep the metaphor ≥ the literal around it, never shorter]
11. **Metaphors before the reveal, literal after it.** mnowak by thirds 8 / 3 / 0 (gone once the product UI arrives); Nvidia v8
    puts 4 of 5 metaphor shots in the first 7.4 s plus one in the fall, none in the drop. Proof (the man, the chart, the product)
    owns the drop. One exception: the closing question may get a last short run (Ankush: eye → Earth → instrument readout on
    "a once-in-a-generation bet?"). [+2 −1: mnowak, nvidia v8 · ankush spreads 4 / 4 / 5]
12. **Run length.** News: ≤ 3 s of back-to-back metaphor before a literal anchor (Ankush max run 2.87 s). Only an escalating
    ladder (rule 13) may run to ~4 s (ganimate 4.08 s, mnowak 3.87 s). [+3: ankush, ganimate, mnowak]
13. **The scale ladder.** One sentence about size or greatness → 3–5 metaphors, each bigger than the last, one per word
    (ganimate: sea → crowd → cathedral → dome on "the greatest things we've ever built"; Nvidia: the grid of worlds on
    "$951 billion"). It is the one place a montage beats a single image. [+2: ganimate, nvidia v8]
14. **The punch-in pair.** The hero metaphor is cut twice: a short flash, then the longer hold of the same subject (ganimate
    hummingbird 0.54 + 0.88 s, brain sculpture 0.38 + 1.38 s; mnowak brain scans 1.33 + 0.40 s; Ankush money 0.30 + 0.93 s).
    [+3: ankush, ganimate, mnowak]
15. **Archival means time.** B&W film, an old painting, archival crowds carry "for centuries", a date, "the past" (ganimate 4 of
    17 metaphors archival; Ankush a painting on "In March 2025", an archival control room; Nvidia's B&W past). [+4: all four]
16. **Spread the families.** 41 metaphor scenes in the refs span ~10 families (archival, nature, monument, abstract light /
    particles / fire / water, industry / craft, body macro, money objects, crowds, space); no family > 25 % of one reel. Space is
    rare in the refs (2 of 41): our cosmic layer is a house move, not a borrowed one; keep it, rotate it. [+3: refs]

## 3 · The Nvidia v8 map (the reference implementation)
Measured from `index.html` `T` (holds in s). B-roll time 19.3 s, metaphor 7.6 s = **39 %**; 4 of 5 metaphor shots before 7.4 s.
| sentence | picture | layer | hold | why it works |
|---|---|---|---|---|
| "In one day," | Orion Nebula, slam-zoom ×1.9 → 1.12 (NASA) | metaphor | 1.17 | value born out of nothing: a star nursery |
| "Nvidia added $951 billion." | 6-tile grid, tiles swap every ½ beat (6 of 10 pool clips metaphor) | both | 2.93 | the number as a wall of worlds |
| "Not for a new chip." | Grace Hopper board | literal | 1.41 | the thing it was NOT about |
| "Not for a product." | grinder sparks (Coverr), push | metaphor | 1.29 | making things: industry, heat |
| "For ONE man." | Webb deep field, drift ×1.35 → 1.05 | metaphor | 0.70 | one against a billion galaxies |
| (cut on "man") | the board he signed | literal | 1.17 | the man as a mark on the machine |
| "Earlier this month, Jensen Huang stepped down…" | archival Wall St, Huang B&W, crowd | literal | 1.05 · 2.81 · 0.94 | the past, drained |
| "your portfolio bled for weeks." | Earth at night (B&W, 55 %) under the bleeding card | metaphor | 2.70 | the lights going out, at planet scale |
| "By the closing bell…" | data-centre cabling, the 3D chart | literal | 1.41 · 2.81 | the machine and the proof |
| "But zoom out," | a trader's screen, pulled back from ×1.7 | literal + move | 1.64 | the move IS the metaphor |
| "31% below its October peak." | Times Square tickers inside the letters | both | 4.22 | the street inside the number |

## 4 · Metaphor bank by story type (start here, then go further)
| story | metaphors that carry it |
|---|---|
| comeback / recovery | sunrise from orbit, aurora, a rocket relight, a phoenix-like fire, a city's lights coming back on |
| crash / fall | Earth at night, a glacier calving, a dying star, an empty trading floor, a long fall shot from above |
| record high / mania | supernova, nebula birth, a launch at max-Q, fireworks over a city, a crowd as one wave |
| IPO / listing | rocket on the pad → ignition, a ship leaving harbour, a door opening onto light |
| merger / deal | two galaxies colliding, rivers meeting, two hands of a bridge closing |
| regulation / policy | a dam, a storm front over a city, a lighthouse, a chessboard from above |
| one person decides | the deep field, a lone figure on a vast plain, a single lit window in a dark tower |
| technology shift | lightning, a forge, molten metal, a wafer catching light, a sky full of satellites |
| rupee / macro | monsoon clouds over India from orbit, a river delta, ships at a port at night |

**By the idea word** (rule 8). Rows marked † were seen in the refs: take the idea, find our own picture.
| the word carries | metaphors |
|---|---|
| time ("for centuries", a date, "back then") | † archival street or house, † an old painting, † silhouettes marching, a sundial's shadow, tree rings |
| greatness ("the biggest", "ever built") | † cathedral, † dome, † moon landing, a dam wall, a suspension bridge from below |
| create / make | † hummingbird in flight, † a pen drawing one line, a forge pour, a potter's wheel |
| thought / idea / question | † brain sculpture, † an eye in macro, † a man writing in the dark, a light streak, a chess hand hovering |
| finished / permanent | † pencil on stone, letters cut in granite, a bronze cast cooling |
| not yet / fragile | † a water drop, † particles hanging in air, a seed splitting, a match before it strikes |
| together / the many | † crowd from above, † archival crowds, starling murmuration, a stadium's phone lights |
| a generation / an era | † Earth from orbit, † a precision instrument readout, a solar eclipse, a glacier face |
| a number's size | † money bag, † money grid, the grid of worlds, a vault door, a container port from above |

## 5 · Sourcing and prep
- **Sources:**
  - NASA (`images-assets.nasa.gov`, public domain: nebulae, Webb fields, launches, Earth from the ISS)
  - Coverr (industry, cities)
  - Wikimedia Commons (direct upload.wikimedia.org paths)
  - Internet Archive (archival film; scale burned-in timecode out of frame)
  - Pexels / Pixabay video as backup
- **Logging:** log every source URL plus timecode in notes.md.
- **Big NASA files:** seek remotely with ffmpeg (`-ss` before `-i` on the https URL); don't download 900 MB.
- **Picture rules:**
  - **Crop 9:16 tight on the subject**; nothing important in the subtitle band (y 1240–1480).
  - Never a visible caption or logo from the source: crop it.
  - Small sources: Real-ESRGAN ×4 (`tools/sr.py`). Cosmic: Lanczos + unsharp.
- **Frames:** 48–60 per clip to `build/frames-section/<name>/NNNN.jpg` (`prep7.sh` is the template).

## 6 · What the broll-artist hands over (broll.md / broll.json)
- **Per sentence:** the literal pick, 2 metaphor candidates (with the idea in 5 words), source URL + timecode, crop box, and the move
  (slam / drift / pull-back / push).
- **Per reel:** the metaphor share (target 30–45 % of B-roll time) and one never-used metaphor (the reel's new move).

## 7 · Reference patterns (launch-trailer-vibe, measured 2026-11-24; grammar only, never their shot lists)
| ref | flavour | B-roll scenes | metaphor share (count · B-roll time) | hold metaphor / literal | where | families |
|---|---|---|---|---|---|---|
| R2 Ankush | news trailer | 42 | 31 % · 38 % | 0.84 / 0.61 s | even, 4 / 4 / 5 | money, industry, archival, crowd, macro, space |
| R3 ganimate | manifesto | 24 | 71 % · 75 % | 0.88 / 0.71 s | 6 / 7 / 4, none in the close | archival, nature, monument, sculpture, abstract |
| R4 mnowak | product | 16 | 69 % · 76 % | 0.95 / 0.67 s | front-loaded 8 / 3 / 0 | body macro, stone, gears, abstract light |
| Nvidia v8 | news trailer | 11 shots | 39 % of time | ~1.0 / ~1.4 s | hook + fall, none in the drop | cosmic, industry, planet |
- **Ankush:** literal proof (execs, listing, traders) carries the facts; metaphors slip in on time words and numbers, and close
  the film on its question.
- **ganimate:** no product until the end; archival + nature tell the thesis; each sentence gets a ladder; one long, quiet
  nature shot (2.0 s) breathes before the last card.
- **mnowak:** metaphors (brain, stone, gears, light) build the idea in the dark; the first product UI ends the metaphor
  layer for good.
- **Shared:** captions run over metaphor shots (82 % of scenes carry words); the metaphor never gets a label of its own.

## 8 · Evidence
- [+2: nvidia-comeback-trailer v7, v8] Larger-than-life metaphors lifted the trailer ("direction is correct", then "this is the level").
- [+1: nvidia v8] A metaphor timed to the exact spoken word (deep field on "ONE man") beats a montage under a whole sentence.
- [+3: ankush, ganimate, mnowak] Learn pass 1 (launch-trailer-vibe): rules 7–16 above; Nvidia v8 re-measured at 39 % metaphor time.
