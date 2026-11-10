# Motion spec — ig-DfEBI1SFOQS opening hook (reel 1.8–7.6 s)
Measured from 15 fps frames (66 ms steps; filmstrips in `sheets/A|B|C`). Source is a phone filming a monitor in a dark room, so the screen is ~full frame width, all type sits in the top third (y 12–22 % of frame h), the rest is black desk. Palette: ground near-black navy (#05070d) with a faint white dot grid (~4 % opacity, ~6 % frame-w pitch); type white (#fff, cool-blue tint on entry frames); ONE accent neon lime (~#b6f41a) with a soft bloom (glow radius ~1.5x cap height at ~35 % opacity). Type: heavy condensed grotesque caps, tight tracking, line gap ~ 0.1 cap height. Times t = seconds from beat start; the beat window is absolute in the source.

## Beat A "holy-splat" (1.8–3.7 s)
| Element / property | Trigger | Start | Dur | From → to | Easing | Stagger / cadence | Still read |
|---|---|---|---|---|---|---|---|
| Whole screen settle (camera whip landing) | cut from face-cam | 0.00 | 0.20 | y +9 % / scale 1.06 → 0 / 1 | E.bez(0.16,1,0.3,1) | - | HOLY static 0.2–0.73 |
| "HOLY" white, width 31 % of frame w, cap height ~10 % of w | present at cut | 0 | - | opacity 1 | - | - | held 0.7 s unchanged |
| Lime particle (dot, ~1.5 % w) right of HOLY | static idle | 0.2 | to 0.67 | - | - | pulse only | tiny dot; only moving thing |
| Particle fires: dot → comet streak (length 6 → 14 % w) travelling down-left to the SH*T slot | 0.67 | 0.67 | 0.25 | pos → under HOLY centre, trail grows | E.bez(0.87,0,0.13,1) (fit: easeInOutExpo, good) | - | streak 2 frames |
| Blue-cyan flash on HOLY (impact) | particle lands | 0.87 | 0.07 | HOLY tint white → cyan, ground brightens ~15 % | step, 1 frame | - | 1 frame |
| "SH*T" lime, width 35 % of w (4 % wider than HOLY), splats in | impact | 0.93 | 0.13 | scale 0.6 → 1.02 → 1.0, opacity 0 → 1 | E.bez(0.34,1.3,0.64,1) (fit easeOutBack, 2 % overshoot) | whole word at once, no letter stagger | full word lit on first frame it exists |
| Spray / drip under SH*T | same frame as SH*T | 0.93 | 0.40 | 12–20 lime specks (1–4 px at 540 w) burst out radially from the "*", then 4–6 thin drips fall 6–10 % w and fade | specks: ease-out (0.2,0.8,0.3,1) over 0.25 s; drips gravity (ease-in 0.4,0,1,1) | spawn all in 1–2 frames | gone by 1.40 |
| Hold HOLY / SH*T | - | 1.40 | 0.33 | nothing moves but bloom flicker ±10 % and dot grid drift | - | - | ~0.3 s read |
| Exit: both words squash to a horizontal lime/white line (scaleY 1 → 0.05, scaleX 1 → 1.3) + diagonal lime streak from top-left | cut to next sentence | 1.73 | 0.13 | as stated, opacity → 0 | E.bez(0.32,0,0.67,0) | - | 2 frames |

## Beat B "not-ready-slam" (3.7–5.7 s)
| Element / property | Trigger | Start | Dur | From → to | Easing | Stagger / cadence | Still read |
|---|---|---|---|---|---|---|---|
| Lime particle parks top-left in a caption chip ("You are not…" small mono, lime highlight on last word) | previous exit | 0 | 0.4 | streak → dot 1.5 % w | E.bez(0.87,0,0.13,1) | - | chip stays whole beat (second, tiny type layer) |
| "NO" white, enters dim blue, then "T" lands | 0.27 | 0.27 | 0.07 | opacity 0 → 1 (blue 60 % → white), glitch slice: top half offset x +4 % w for 1 frame | step | "NO" 0.33, "T" 0.40 = 1 frame apart | NOT 0.40–0.70 held |
| "NOT" width 25 % of w, cap h ~9 % of w, white | - | 0.40 | - | static | - | - | 0.33 s |
| "READY" lime, width 41 % of w, second line | NOT held | 0.73 | 0.14 | each letter: clip-from-bottom reveal (height 0 → 100 %, y +30 % → 0) with 1-frame vertical blur | linear-ish, ~E.bez(0.25,0.1,0.25,1) per letter (3-sample fit, rmse 0.004) | R 0.73, "REA" 0.80, "READY" 0.87 → ~0.035 s/letter, 2–3 letters per frame | word whole from 0.87 |
| Lime bloom on READY | READY whole | 0.87 | 0.2 | glow 0 → 100 % | ease-out | - | - |
| Hold NOT READY | - | 0.87 | 0.73 | slow push scale 1.00 → 1.04 (≈ 5 %/s), chip loading bar under READY creeps | linear | - | 0.7 s read, the only still beat |
| Slam: camera pushes into the words | particle diagonal crosses at 1.60 | 1.60 | 0.27 | scale 1 → 1.04 → 1.3 → 2.4 → 3.8 (≥ frame-fill by 1.87) about centre-top of NOT | E.bez(0.32,0,0.67,0) (fit easeInCubic; accelerating) | - | none |
| Motion blur during slam | slam | 1.67 | 0.2 | horizontal+radial blur 0 → ~25 px at 540 w, ghost double of READY, skew −6° | linear | - | - |
| Fill + flash | text covers frame | 1.87 | 0.07 | frame becomes cool white (#cfeaff) with black counter of the "O" in the centre; then cut to black | hard cut at 1.93 (source cut 5.63 s) | - | 1 frame white, 1 frame black |

## Beat C "particle-build" (5.6–7.6 s)
| Element / property | Trigger | Start | Dur | From → to | Easing | Stagger / cadence | Still read |
|---|---|---|---|---|---|---|---|
| White frame with black O (carry-over) | slam fill | 0 | 0.07 | hold then cut | - | - | - |
| Lime particle appears at screen centre | cut | 0.07 | 0.06 | 0 → 1.5 % w dot with glow | step | - | - |
| Horizontal axis line draws out both ways from the dot | particle | 0.07 | 0.20 | length 2 → 100 % of screen w (ends capped by dots), thin 0.4 % w, lime then fades to blue-grey | E.bez(0.87,0,0.13,1) (fit easeInOutExpo, good, 0.24 s) | - | - |
| Vertical axis line draws up and down from the crossing at x ≈ 27 % w | line done | 0.20 | 0.15 | length 0 → 18 % w up / 8 % w down | E.bez(0.16,1,0.3,1) | up/down together | - |
| Particle hops to the top of the vertical, leaves a curved trail, then "leads" each letter | axis done | 0.40 | to 1.07 | rides ~1 letter ahead of the text edge, trail arc 8 % w | follows letter cadence | - | - |
| "MOTION" white (enters cyan-white glow), width 40 % of w, cap h ~7 % of w | particle | 0.47 | 0.20 | per letter: opacity 0 → 1, y −15 % → 0 with cyan flash 1 frame | ease-out (0.2,0.8,0.3,1) | M .47, O .53, T+I .60, O+N .67 → ~0.05 s/letter, 1–2 letters per frame | - |
| "GRAPHICS" lime, width 48 % of w, second line | follows MOTION | 0.67 | 0.33 | per letter same clip reveal as READY | as B | G .67, R .73, A+P .80, H .87, I+C .93, S 1.00 → 0.05 s/letter | complete 1.00–1.10 |
| Lime bloom + trail tail flick | S lands | 1.00 | 0.1 | trail curls into the S | - | - | 0.13 s read only |
| Exit by glitch smear | next scene | 1.13 | 0.20 | text → horizontal slice bars (rows offset x ±6 % w) at 1.20, vertical comb stripes at 1.27, resolves into the next UI panel at 1.33 | step, 1 frame each | 3 frames | - |

## Cadence summary (what motion_check will see)
A: change every 0.07–0.13 s through 1.0 s then 0.33 s read. B: a snap every 0.07 s for 0.2 s, 0.33 s read, 0.7 s read hold (slow push), 0.27 s slam. C: a change every frame from 0.07 to 1.33 s, no read. Whole 5.8 s hook has 0 s gap > 0.73 s. Beats are hard-cut or smear-cut together (flash frames 5.63 s and 3.7 s dark).
