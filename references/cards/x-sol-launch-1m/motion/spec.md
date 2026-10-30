# x-sol-launch-1m · motion spec (studier, 2026-10-30)

Beats asked for by the editor: (a) pinned word over snapping images · (b) statement to yellow-subtitle hand-off · (c) 2-frame flicker burst + still read · (d) mail badge tick · (e) zoom-blur letter-burst exit.
Fidelity: motion-faithful (timings, easing, stagger, order, relative distances). Look stays ours.

## Conventions
- Source = a screen recording of an editor: 1280×1280, the video sits in a **stage** at x 40–1240, y 112–792 (1200×680, 1.76:1, rounded). All px below are **stage px** (1:1 with source) unless "600-scale" is said. Fractions are of stage width W=1200 / height H=680 so they port to 1080×1920.
- Content updates on a **15 fps grid** (frames come in identical pairs at 30 fps). Every "snap" lands on a multiple of 1/15 s (0.067 s). Times are source clock.
- Curves: `easing.ts --series` on values read off frames (area, width, left edge, scale), then refined with a Nelder-Mead bezier fit (rmse noted). Growth curves (zoom, scale) are fitted in **ln(scale)** space: `scale = exp(lnS * E.bez(t/dur))`.
- Sheets in `motion/sheets/`: labels are `#frame  seconds` **relative to the window start** (a: 5.0, a-first-image: 5.07, a-map-stack: 7.60, b: 21.0, c: 18.5, d: 34.5, e: 4.5). Frames are not committed.
- Corrections to the card's Techniques (measured, not rewritten there): images do **not** push in (scale 1.0000 ± 0.0005 over every 0.47–0.53 s hold, ECC affine, text masked); badge starts at **7** (not 6) and ticks every **0.40 s** (not ~0.7 s); the "clutter" is 6 pieces on a 0.333 s metronome (not 1 + 4); statement → subtitle is one hard cut, not a tween.

---
## (a) Pinned word over snapping images · 5.07–9.0 s
Sheets: `a-pinned-word-01/02.jpg` (15 fps), `a-first-image-settle-30fps-01.jpg`, `a-map-stack-30fps-01.jpg`.

| what | trigger | start | duration | from → to | easing | stagger / cadence | still read |
|---|---|---|---|---|---|---|---|
| Image cut (hard swap, full-bleed, no push, no fade) | metronome | 5.133, 5.667, 6.133, 6.667, 7.133, 7.667, 8.400 | 0 (one 15-fps frame) | image N → N+1 | none (cut) | gaps 0.533, 0.467, 0.533, 0.467, 0.533, 0.733 s = a 0.50 s beat snapped to the 15 fps grid (8,7,8,7,8 frames), mean 0.507 | each image holds dead still (diff < 1/255) |
| Word "Light" (white Satoshi-like sans, ~188 px tall incl. descender, 423 px wide = 0.35 W, vertically centred at y 340 = 50 % H, x centre 611 = +11 px) | with first image | 5.133 | 0 (pops in with the image) | absent → present | none | never moves, resizes or re-centres between images: bbox x 400–823, y 246–434 identical on every frame 5.13–7.10 (±1 px) | whole run |
| Word swap Light → Maps | same frame as an image cut | 7.133 | 0 | "Light" → "Maps" (452 px wide, x 366–818, centre 592, same size, same y) | none | one word per 2.0 s here (card: 2.6–4 s over the whole montage) | word changes only on an image cut |
| First image settle (only the first after the statement exit) | statement exit cut | 5.133 | 0.13 s (3 grid steps) | scale 1.072 → 1.0085 → 1.000, drift −30 px x, −4 px y → 0 | ease-out, ≈ `E.bez(.2,0,0,1)` (3 samples, not fitted) | 1.072 / 1.0085 / 1.0000 at 5.133 / 5.200 / 5.267 | then static |
| Map-tile stack (image 6, black bg) | image cut at 7.667 | 7.667, 7.733, 7.800, 7.867, 7.933 | each tile pops in 1 frame, tilted ±5–12° | tile k absent → present | none (pop) | one tile per 15-fps frame = 0.067 s; red route line then extends 7.93→8.27 | stack holds to 8.40 |
| Image with white side bars (image 7, phone video) | cut | 8.400 | — | — | none | the footage inside moves; the word stays pinned | — |

Read: word = fixed typographic anchor; the only things that move are the images (cut) and, inside an image, its own content. 4 "Light" images in 2.0 s, then the word changes on the cut; 7 cuts in 3.27 s (≈ 2.1/s) in this window (card: 17 images in 13 s overall).

---
## (b) Statement → yellow subtitle hand-off · 21.0–25.5 s
Sheets: `b-statement-handoff-01/02/03.jpg` (15 fps).

Statement: white, centred at y 334 = 49 % H, ascender height 35 px (5.1 % H, font ≈ 48 px), line width 544 px (0.45 W) when complete.

| what | trigger | start | duration | from → to | easing | stagger / cadence | still read |
|---|---|---|---|---|---|---|---|
| Cut into black statement scene | cut from MacBook dock shot | 21.067 | 0 | dock → black | none | — | — |
| Word build (hard pop, no fade/scale measurable at 15 fps) | spoken word | "Oh" 21.067 · "it" 21.333 · "evolved." 21.467 · "Constantly." 22.667 | 0 | absent → present, appended at the right end | none | gaps 0.27, 0.13, 1.20 s | line complete at 22.667 |
| Line glide, stage 1 ("Oh it evolved.") | continuous | 21.067 | ≈1.54 s, still moving at 22.6 | left edge x 642 → ~440 (−202 px = 0.17 W); width constant 284 | `E.bez(.21,.99,.39,.86)` rmse 0.002 | one long ease-out; words are appended on the right while the whole line slides left | — |
| Line glide, stage 2 (after "Constantly.") | word added | 22.667 | 0.67 s | left edge 441 → 328 (−113 px = 0.094 W) so the 544 px line ends centred (cx 600) | `E.bez(.21,.18,.20,.87)` rmse 0.001 (slower first 2 steps: 15 %, 37 % at 67 / 133 ms) | on the add the line's centre sits +113 px right of its final cx 600 (new word Δw ≈ 260 px, offset ≈ ½Δw) and re-centres | settled 23.33 |
| Clutter piece lands (6 pieces, each tilted ±8–15° at rest, fully opaque, no shadow) | metronome, not word-synced | doc page 21.533 (enters from bottom edge, rising) · grey room photo 21.867 (from left) · yellow computer 22.200 (top-left) · Win95 dialog 22.533 (top) · blue dialog 22.867 (top-right) · mail UI 23.200 (right edge) | 0.40 s (visible area 25 / 57 / 77 / 88 / 94 / 98 / 99.5 % at +0 … +0.4 s) | off-frame edge → rest position | `E.bez(.24,.26,.18,1)` rmse 0.001 on visible-area proxy; ≈ `E.bez(.2,0,0,1)` over 0.45 s | **0.333 s between pieces (5 grid frames), 3/s, constant**; no piece enters the text band y 290–400 | last piece settles 23.53; nothing moves 23.6–24.33 |
| Hand-off cut | still-read end | 24.333 | 0 (one frame) | white centred statement + 6 pieces → footage + **yellow subtitle at bottom** | none | the same instant changes colour, position and size (no tween, no morph): white (255,255,255) → yellow (236,246,71) ≈ #ECF647 · y centre 334 (49 % H) → 614 (90.4 % H) · ascender height 35 → 27 px (×0.77, font ≈ 48 → 37 px) · cx 600 → 602 · text is a new line "It learned to cross the world in a second" (674 px = 0.56 W), shown whole from its first frame | subtitle static 24.33 → 25.5 + (footage cuts at 25.33 under it, subtitle unchanged) |

Read: statement is held ≥ 0.73 s with nothing moving (23.6–24.33) before the cut; a quick-cut hand-off, so the "continuation" is typographic (same face, ×0.77 size, white → yellow) not a morph.

---
## (c) 2-frame flicker burst ending on a still read · 18.5–20.5 s
Sheets: `c-flicker-burst-30fps-01/02.jpg`. (Cut list 18.47, 18.6 … 19.33: every state held 2 frames = 15 Hz.)

| what | trigger | start | duration | from → to | easing | stagger / cadence | still read |
|---|---|---|---|---|---|---|---|
| Stepped dive: MacBook → dock (one continuous zoom sampled at 15 Hz) | cut into shot (18.47) | 18.50 | 0.81 s fitted (last visible change 19.43, 0.93 s) | scale ×1 → ×5.35 (ln 1.68) about a point at ≈ 43 % W, 75 % H (the dock) | in ln-scale `E.bez(.54,0,.44,1)` rmse 0.007 (ease-in-out, half-way at ≈ 0.4 s) | 14 states, 0.067 s each; per-step ratio 1.012, 1.058, 1.115, 1.172, 1.25, 1.329, 1.365 (peak, 18.90→18.97), 1.27, 1.142, 1.076, 1.042, 1.023, 1.011, 1.003 | zoom lands 19.43–19.50 |
| Subtitle "and this?" (yellow, bottom, small) | after zoom is ~⅔ done | on 19.13, off 20.07 | 0.93 s hold | pop in → pop out | none | — | — |
| Mail icon hop (dock bounce) after landing | zoom landing | 19.40 | 0.67 s, two hops | badge/icon y rises 69 stage px (10.1 % H) to the peak 19.53–19.63, rest at 19.73; second hop peak −35 px at 19.80–19.87, rest 20.07 | rise in 1 grid step (80 % of height in 0.067 s), hold 19.53–19.63, fall 2 steps; ≈ `E.bez(.2,0,.4,1)` out, `E.bez(.5,0,.8,.4)` in (not fitted, 6 samples) | badge "7" rides on the icon (badge diameter constant) | — |
| Still read | after the zoom | 19.50 | **1.23 s until the next cut at 20.73** (hop inside it) | dock frame, ambient pulse only | — | — | ≥ 1.2 s |

Read: the flicker is not a cut sequence of different shots; it is **one zoom drawn at 15 Hz with big jumps**, accelerating then braking, then a long hold. Zoom duration 0.8–0.9 s : hold 1.2 s.

---
## (d) Mail badge ticking · 34.5–37.5 s
Sheets: `d-mail-badge-01/02.jpg` (15 fps).

| what | trigger | start | duration | from → to | easing | stagger / cadence | still read |
|---|---|---|---|---|---|---|---|
| Icon on black, yellow subtitle "Every one of those steps" at bottom | hard cut from the spam-mail scroll | 34.533 | 0 | scroll → icon (158 px = 13 % W, centred, red badge at its top-right) | none | — | — |
| Badge number tick (hard digit swap, no fade) | metronome | 34.733 (7→8) · 35.133 (8→15) · 35.533 (15→36) · 35.933 (36→52) · 36.333 (52→99) | 0 | 7 → 8 → 15 → 36 → 52 → 99 (+1, +7, +21, +16, +47) | none | first tick 0.20 s after appear, then **0.40 s (6 grid frames)** between ticks | each value held 0.4 s |
| Badge scale pop | on tick | — | — | **none**: badge diameter 62–72 px (digit-shape noise only) with bbox width fixed at 74 px on every tick, centre fixed (red pixel count only changes with digit shape); no icon bounce | — | — | — |
| Icon swell-through (icon becomes the blue background) | 0.2 s after "99" lands | 36.467 | 0.61 s fitted (visible 36.53–37.10) | icon width 158 → ×4.5 by 37.07 (79 → 355 on 600-scale: 81, 83, 87, 96, 111, 136, 179, 248, 355), then fills frame; badge grows with it (74 → 150 px by 37.00) | ln-scale `E.bez(.77,0,.91,1.02)` rmse 0.006 (≈ easeInCubic, no ease-out); linear-scale easing.ts: easeInCubic ≈ `E.bez(.32,0,.67,0)` 0.53 s | 0.067 s steps | 37.13 cut to blue + envelope rain |
| Subtitle swap | 1 frame after swell starts | 36.567 | 0 | "Every one of those steps" → "made mail…" (yellow, same position y ≈ 90 %) | none | — | — |

Read: counter = value steps on a fixed 0.4 s grid with no decoration, then a single accelerating zoom ends the beat; the subtitle rides the whole time.

---
## (e) Zoom-blur letter-burst exit of a statement · 4.5–5.13 s
Sheets: `e-letter-burst-exit-30fps-01.jpg`.
Statement "It's not a choice." is complete from 4.1 (built word by word from 3.5, same glide as (b)), white, 337 px wide (0.28 W), centred y 342 (50 % H), ascender 35 px. Read hold 4.1 → 4.5 (0.4 s, still).

| what | trigger | start | duration | from → to | easing | stagger / cadence | still read |
|---|---|---|---|---|---|---|---|
| Whole-line zoom | statement finished its read | 4.50 | 0.53 s to 5.03, then the burst frame 5.07–5.10 | width 339 → 348 (4.63) → 380 (4.77) → 488 (4.90) → 626 (4.97) → 933 (5.03) = scale ×1 → ×2.75; burst frame ≈ ×7 | ln-scale `E.bez(.60,0,1,.50)` rmse 0.019, 0.51 s (linear: easeInCubic `E.bez(.32,0,.67,0)`, 0.49 s) | 15 Hz steps: 1.00, 1.01, 1.03, 1.06, 1.12, 1.23, 1.44, 1.85, 2.75 | — |
| Per-word split (starts ~4.8, grows with the zoom) | zoom | 4.80 → 5.03 | 0.23 s | "not" up −14 px, "a" down +18 px (≈ ∓0.4–0.5 × ascender, measured at ×1.85 scale), "It's" tilts +7.5° (CW), "choice." baseline −3° → −7° (CCW); words drift apart as the line scales | same curve | all words at once, no stagger | — |
| Directional/zoom blur | last 3 steps | 4.93, 5.00, 5.07 | 3 grid steps | sharp → streaked zoom blur at 4.97–5.03; at 5.07 only edge fragments ("ot", "ch") remain at ≈ ×7 | none (blur on the step) | — | — |
| Exit | cut | 5.133 | 0 | burst → black-free full-bleed image + word "Light" (see (a)) | none (hard cut) | exit-to-entry in one frame, no gap | — |

Read: 0.6 s total; slow start (the zoom is nearly invisible for 0.25 s, so the line still reads), then ×2 growth in the last 0.13 s as the words fly apart, then the next beat is already on screen at the next grid frame.

---
## Audit hooks (T30 / motion_check)
- (a) cadence 0.50 s ±0.08 → ≥ 6 image cuts in 3.0 s; word bbox stationary between cuts; first image only has the settle.
- (b) 6 clutter landings at 0.333 s; statement still ≥ 0.7 s before the hand-off cut.
- (c) per-state hold 0.067 s for ≥ 12 states then still ≥ 1.2 s.
- (d) badge ticks every 0.40 s, 5 values, no scale pop.
- (e) exit ≤ 0.65 s, last visible step ≥ ×2.5 scale, next beat visible within one grid frame.
