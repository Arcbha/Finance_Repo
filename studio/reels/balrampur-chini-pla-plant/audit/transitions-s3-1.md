# transitions s3 · S2->S3 hand-off (about 11.17 s) · loop 1 · PASS

Gates: linear [8.83, 9.13, 23.2] and cuts_outside_kinetic [4.2, 15.3]. All five flagged rows are waived with reasons below. 0 fixes.

## Flagged rows
| t | class | reading | verdict |
|---|---|---|---|
| 4.20 | cut | S1->S2 designed clip-path split (waived in v2) | waive |
| 8.83, 9.13 | linear | print-head cruise, mechanical constant speed | waive |
| 15.30 | cut | caption cue swap ("the company" -> "already makes."), a 1-frame text cross-over. It is not a scene cut. The plant, checkmark badge and PLA mark keep moving through it. | waive |
| 23.20 | linear (1.57 s) | slow drift or push on the finished plant under the Cr stamp, ambient. Linear is right for ambient. Content does not arrive or leave. | waive |

## S2->S3 (11.17 s)
- Curve reading: the bed tips edge-on in about 4 frames (0.13 to 0.27 s), fitted ease-in (0.825,0.3,0.4,0.5). It gathers and leaves fast, as a physical tip should.
- It does not stop-start. The line is already dropping to the floor before the print bed has fully left, and the plant cutaway fades up behind the line over about 0.6 s while the line is still settling (ease-out, soft landing). Overlap is above 0.1 s.
- The bright-to-dark luminance jump (white top view to the near-black section) is hidden in the edge-on frames. It never reads as a pop.
- The settle is slow and the cutaway focuses in after the line lands. The beat order is clean: tip, line becomes floor, plant arrives.
- Optional polish, not a fix: if the tip ever feels abrupt, move it to E.bez(0.45,0,0.2,1) over 0.3 s. Not required.

Ledger: `python3 engine/ledger.py check` passes with 0 repeats inside cooldown.
