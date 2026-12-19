# Pacing v4 · loop 2 · us-stocks-3-risks (visual preview, estimated timing: structure only)
Verdict: **PASS** · all gates ✓ · 0 fixes

| gate | loop 1 | loop 2 | want |
|---|---|---|---|
| hits | 82 (16.7/10 s) | 94 (19.1/10 s) | 17-25 ✓ |
| longest gap | 1.43 s @16.5 | 1.33 s @15.2 | <=1.5 ✓ |
| gap CV / metronome | 0.48 / 22 % | 0.4 / 22 % | CV>=0.31, <=26 % ✓ |
| hook energy | 17.9x | 14.57x | >=0.51x ✓ |
| energy contrast p80/p20 | 26.3 ✗ | 8.62 ✓ | 2.0-13.18 |
| still seconds | 28 %, run 4.0 s ✗ | 6 %, run 1.0 s ✓ | <=20 % |
| beats | CV 1.07 | CV 1.07 (1.75/2.34/24.76/15.08/3.59/1.70) | >=0.3 ✓ |
| word sync | 33 % | 34 % | judged after voice |

## Strips
- 8-11 s (tiles + coin): tiles fill one by one, coin and progress bar creep right, caption words arrive. Quiet but alive; no dead air.
- 46-49 s (hand-off + EndBrand): chart fades, brand card pushes in, Follow button animates through the hold. Not frozen.
- Lowest-energy seconds left (energy/s, median-relative): s15 (0.09), s49 (0.16), s9 (0.18). Each is a single second, inside the allowed <=1.5 s read-breather; reads at 9.0 s and 15.2 s.

## Fixes
None required. Carry to the voice pass: hook is still hot (14.6x vs rule 11 aim 2-4x) though contrast is in range; word sync (34 %) must be re-judged on the real take; only 2 calm reads, longest run without one 34 s, so re-check breather placement after the voice.
