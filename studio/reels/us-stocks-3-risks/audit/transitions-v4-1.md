# Transitions v4 · loop 1 · PASS

Gates (render): linear 6/55 (11%) ✓ · cuts outside kinetic 0 ✓ · duration CV 0.68 ✓ · classes ease-out 43 / in-out 26 / in 20 / linear 11 ✓ · library match 3/4 hand-offs ✓.

## What I saw (hand-off strips, 15 fps, from renders/us-stocks-3-risks.mp4)
- 2.33 RupeeSpine -> UsMontage: eased, matches ease-out family.
- 28.80 B-roll in (NYSE photo): about 3 frames (0.2 s) cross-dissolve with the spine scene, then holds still ~1.5 s. Overlapped, soft landing. Fitted curve reads near-linear, but it is a short fade; not flagged.
- 43.80 B-roll out (rupee coin to chart): about 0.27 s overlapped dissolve, chart builds under it, the % count-up then settles. Overlap, no stop-start.
- 47.37 RupeeSpine -> EndBrand sweep: in-out, 0.2 s, matches sine-in-out.
No 1-frame pops, no stop-then-start.

## Flagged rows (non-blocking)
| t | dur | class | note |
|---|---|---|---|
| 13.47 | 0.47 s | linear | slowest linear; the only one over 0.4 s |
| 17.70 | 0.30 s | linear | |
| 29.67 | 1.17 s | ease-out fitted near-linear | long glide (B-roll hold) |

## Fixes (optional polish, max 3)
- SHOT: RupeeSpine · studio/reels/us-stocks-3-risks/shots/RupeeSpine.js (the move at 13.47 s; find it by grep `P(t` near the beat) · linear/eIO-less lerp -> `E.bez(.2,0,0,1)` (entrance, TRANSITIONS.md), keep duration 0.4-0.47 s.
- SHOT: RupeeSpine · studio/reels/us-stocks-3-risks/shots/RupeeSpine.js (B-roll insert fade, ~28.8 s in / 43.8 s out) · current cross-fade reads linear -> in: `E.bez(.4,0,.2,1)` over 0.27 s with >=0.1 s overlap; out: `E.bez(.5,0,.8,.4)` 0.2 s (B-roll in/out rule).
- shotlist: no field change needed.
