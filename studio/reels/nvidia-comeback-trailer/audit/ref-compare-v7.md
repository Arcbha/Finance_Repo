# v7 audit (2026-11-24): 30 s narrated trailer

## House gates (measured off renders/nvidia-comeback-trailer.mp4)
| gate | target | v7 |
|---|---|---|
| colour provenance (`engine/color_gate.py`) | colorist chose every colour | ✓ 28 tokens, `chosen_by: colorist` |
| still seconds | ≤ 20 % | ✓ 13 % (longest still run 1 s; the black card before the drop is the one breath) |
| metronome share | ≤ 26 % | ✓ 25 % |
| longest gap between hits | ≤ 1.5 s | ✓ 1.07 s |
| contrast (energy p80 ÷ p20) | 2–15 | ✓ 5.5 |
| hits | — | 22 per 10 s |
| linear moves | ≤ 15 % | ✓ 6 % (2 of 31) |
| loudness / true peak | −14 LUFS / ≤ −1 dBFS | ✓ −14.2 LUFS / −1.5 dBFS |

## Blueprint (studio/categories/launch-trailer-vibe) vs v7, per 30 s
| | category mean | v7 |
|---|---|---|
| scenes | ~33 | 26 (the narration holds each line until it is read, so fewer, longer looks) |
| B-roll | 52 % | 50 % (13: nebula, deep field, aurora, grid, launch, sparks, Wall St, crowd, ticker, trader, Earth at night, cabling, rise screen) |
| A-roll (product UI counts) | 22 % | 35 % (9: arena, Grace Hopper, signed board, Huang, GTC, Huang zap, three app screens) |
| kinetic type | 14 % | 8 % of scenes (black card, giant 31 %) + the narration on every scene |
| data | — | 1 (3D chart) |
| text on scene | 82 % | 100 % |

## Editor's v7 asks
- mnowak transitions: ✓ one per cut, from the measured kit (bar wipe + tint, negative blink, halftone ring → flash, datamosh smear, light-leak, defocus-in, shockwave, UI push).
- Epidemic transition SFX: ✓ 32 cues, one family per transition type, aligned on each file's transient peak.
- Text at an easy speed, separate from the pictures: ✓ 11 narration lines at ~8 words/s, each held until read and carried across cuts.
- Larger-than-life B-roll: ✓ Orion Nebula, Webb deep field and Cosmic Cliffs, aurora and Earth at night from orbit, Artemis II launch, grinder sparks.
- Colour journey: ✓ cold cosmic blue → B&W past → colour floods back at the drop → premium midnight-indigo glass UI with one mint thread (by the colorist).
- More script, narrated like a great event: ✓ ~60 words (v6 had 15).
- Colourful portfolio-app end screens with NVDA high and the portfolio higher: ✓ three screens, illustrative portfolio labelled.
