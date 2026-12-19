# Transitions v4 · loop 2 · ESCALATE

Gates (render, 52 moves): linear 10 (19%) ✗ want ≤15% · cuts outside kinetic 0 ✓ · duration CV 0.70 ✓ · classes ease-out 41 / in-out 22 / in 16 / linear 20 / overshoot 2 ✓ · library match 3/3 ✓.

## Loop-1 fixes verified
- 13.47 readout count-up: now E.bez(.2,0,0,1). Still fitted "linear" (0.33 s, fast rise then flat tail), so the fit is an artefact of a settle that stops abruptly. Strip is fine.
- B-roll in 28.85 (NYSE): 3-frame dissolve at 15 fps, overlaps the spine scene, then holds. Eased, no pop. Fitted as ease-in-out 0.37 s.
- B-roll out 43.77 (coin to chart): about 3-frame dissolve under the chart build, then count-up settles. Eased, overlapped. Fitted ease-in.
- B-roll in at 41.73 reads ease-out; no stop-start at either hand-off.

## New pacer micro-moves
- Ticks use `bump` (eOut hop-and-settle) and pushes use `PUSH` (soft ends): none are raw linear lerps or pops.
- Strips at 11.45 (stack build) and 22.9 (coin stack build): the stack rises at near-constant speed for about 0.6 s before settling. These are what the checker fits as linear.

## Flagged rows (linear, remaining)
| t | dur | note |
|---|---|---|
| 7.83 | 0.33 s | |
| 11.53 | 0.60 s | stack build, near-constant rise |
| 11.77 | 0.37 s | |
| 13.47 | 0.33 s | count-up settle (fit artefact) |
| 17.73 | 0.27 s | |
| 22.97 / 23.30 | 0.23 / 0.37 s | coin stack build |
| 27.57 | 0.20 s | |
| 43.83 / 44.33 | 0.10 / 0.40 s | chart/count-up after B-roll out |

Blocker: linear share 19% vs 15% gate. No further loop allowed.

## Fixes (max 3)
- SHOT: RupeeSpine · shots/RupeeSpine.js (stack build ~11.5 s and ~23 s: the rising-stack heights) · near-constant rise -> `E.bez(.2,0,0,1)` (entrance), 0.5-0.6 s, so the rise leaves fast and lands soft.
- SHOT: RupeeSpine · shots/RupeeSpine.js (chart build / count-up at 43.8-44.7 s) · linear-reading build -> `E.bez(.2,0,0,1)` per segment, durations 0.4 s and 0.3 s (vary).
- Director decision: either accept the remaining linear share as long constant-speed pushes/builds (T32 targets robotic slides, none seen in strips) or apply the two fixes above.
