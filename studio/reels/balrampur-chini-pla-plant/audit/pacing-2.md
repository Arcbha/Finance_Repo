# Pacing 2 — Section 1 (0–11.05 s, estimated timing, structure only)

Verdict: PASS (0 fixes)

| metric | value | reference range |
|---|---|---|
| hits / 10 s | 21.7 | 19–25 ok |
| gap median / cv | 0.43 / 0.38 | 0.37–0.47 / 0.35–0.43 ok |
| metronome share | 0.20 | 0.14–0.29 ok (was 0.50) |
| longest gap | 0.8 s @2.33 | ≤1.07 ok |
| hook energy / contrast | 1.66 / 2.1 | ok, hook still densest |
| still share | 0.0 | ok |

Loop-1 fixes landed: the LevelRise run no longer ticks evenly, and the 4 % push plus ember flicker keep the 9.9–11.05 tail moving. No dead air or pile-up flagged by the numbers. Word sync is not judged here; re-check after the voice.
