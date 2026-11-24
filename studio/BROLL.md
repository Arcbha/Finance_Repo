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
   different film.

## 3 · The Nvidia v8 map (the reference implementation)
| sentence | picture | layer | why it works |
|---|---|---|---|
| "In one day," | Orion Nebula, slam-zoom (NASA) | metaphor | value born out of nothing: a star nursery |
| "Nvidia added $951 billion." | 6-tile grid: coins, Times Square, Artemis launch, Earth at night, Cosmic Cliffs, ticker | both | the size of the number as a wall of worlds |
| "Not for a new chip." | Grace Hopper board | literal | the thing it was NOT about |
| "Not for a product." | grinder sparks (Coverr) | metaphor | making things: industry, heat |
| "For ONE man." | Webb deep field, slow drift | metaphor | one against a billion galaxies |
| (cut on "man") | the board he signed | literal | the man as a mark on the machine |
| "Earlier this month, Jensen Huang stepped down…" | archival Wall St, Huang B&W | literal | the past, drained |
| "your portfolio bled for weeks." | Earth at night (B&W) under the bleeding card | metaphor | the lights going out, at planet scale |
| "By the closing bell…" | data-centre cabling, the 3D chart | literal | the machine and the proof |
| "But zoom out," | a trader's screen, pulled back from ×1.7 | literal + move | the move IS the metaphor |
| "31% below its October peak." | Times Square tickers inside the letters | both | the street inside the number |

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

## 7 · Evidence
- [+2: nvidia-comeback-trailer v7, v8] Larger-than-life metaphors lifted the trailer ("direction is correct", then "this is the level").
- [+1: nvidia v8] A metaphor timed to the exact spoken word (deep field on "ONE man") beats a montage under a whole sentence.
