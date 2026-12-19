# Pacing v4 · loop 1 · us-stocks-3-risks (visual preview, estimated timing: structure only)
Verdict: **FIX** · gates failed: energy contrast, stop-start

| gate | value | want |
|---|---|---|
| hits | 82 (16.7/10 s) | 17-25 (borderline) |
| longest gap | 1.43 s @16.5 | <=1.5 ✓ |
| gap CV / metronome | 0.48 / 22 % | ✓ |
| hook energy | 17.9x | ✓ (but see below) |
| energy contrast p80/p20 | 26.3 | 2.0-13.2 ✗ |
| still seconds | 28 %, longest run 4.0 s | <=20 % ✗ |
| beats | 1.75/2.34/24.76/15.08/3.59/1.70, CV 1.07 | ✓ |
| word sync | 33 % (estimate, not judged) | after voice |

## Where it freezes (energy/s ≈ 0 = "still")
Energy is three bursts (0-4 s hook, 28-32 s, 41-44 s) and deserts between them, i.e. "burst then freeze" (PACING rule 7/8).
- **5.5-13 s (shot 2, seg B, Google tiles + stack)**: s8-s12 energy 0.05-0.26. Strip: tiles + coin sit in place, only the stack grows slowly; caption changes are the only movement. Dead air ~4 s, the longest still run.
- **18.5-23 s (shot 2, "+16.7%" card, scale, stacks)**: s19-s22 0.10-0.19. +16.7 % sits on screen ~5 s while the voice explains; one idea > 3 s with no second move.
- **23.7-28 s (shot 2 tail, "well / but / shrank")**: s24-s27 0.13-0.67. Scale and two stacks static.
- **32.7-34 s and 36.5-39 s (shot 3, seg C)**: s33, s37-38 0.14-0.77: SELL tag + card stack parked while captions run.
- **46-49 s (shot 4 tail + EndBrand)**: s46-s49 1.5 then 0.13; end card holds ~1.7 s with nothing moving. Allowed once as the final shot (<=2.5 s) but needs an ambient push/glow.
Also: hook is 17.9x (too hot vs rule 11 aim 2-4x); a cooler hook would shrink the p80 and fix contrast too. Reads: only 9 calm reads, but longest stretch without one is 21.7 s, so the problem is not missing breathers, it is breathers with nothing under them (rule 10).

## Fixes (max 3)
- shot 2 (RupeeSpine) · SHOT: RupeeSpine seg B · from 7.3 s (tiles) to 13.5 s (pay) and from 18.5 s to 27.5 s add a continuous layer that never stops: a slow 0.8 %/s push on the whole content group, tile-fill ticking one tile per ~0.4 s with staggered 0.3/0.5/0.8 gaps during 'tiles' to 'rail', the +16.7 % numeral counting/shimmering, and a second visual move (a card swap or a stack-height tick) every ~1.2 s inside the 19-27 s explain · because still 28 % > 20 % (rules 8, 10, 15: >5 s one idea needs a second move). Layout is in studio/reels/us-stocks-3-risks/shots/RupeeSpine.js.
- moves[] (shotlist.json top-level `moves`) · append punches on words inside the empty stretches: `{"kind":"punch","at":"word:dollars#2+0.5","amt":0.03}`, `{"kind":"punch","at":"word:each","amt":0.03}`, `{"kind":"punch","at":"word:well","amt":0.03}`, `{"kind":"punch","at":"word:salary","amt":0.03}` (existing punch is only word:fewer 0.05) · because auto camera steps leave 8.7-10.9 s, 19.9-21.8 s, 25.5-28.8 s and 38.6-39.5 s with no move (rules 7, 9).
- shot 4 (RupeeSpine seg D) / shot 5 (EndBrand) · SHOT: RupeeSpine seg D · make the 44-47.5 s tail keep a 0.7-0.9 %/s push plus glint/ticker movement through the hand-off, and SHOT: EndBrand · add a slow push + glow drift on the card for its 1.7 s hold (one clean read, never frozen) · because still seconds 46-49 s (rules 9, 16).
Optional for director with the voice: temper the hook (0-4 s, 17.9x → ~4x) so contrast lands under 13; judge word sync after the voice.
