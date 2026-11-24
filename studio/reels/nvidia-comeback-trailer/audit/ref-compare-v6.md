# nvidia-comeback-trailer v6 — 2026-11-24 (editor: "text comes and it shifts to the next screen · colour-zap the Jensen photo ·
# USD only · refine pacing · more visually striking scenes")

## Words hold until they're read (word track separate from the picture track)
| line | on screen v5 → v6 | readable after full reveal v5 → v6 |
|---|---|---|
| Nvidia added / $951 billion / in one day. | 0.61 + 0.23 + 0.47 s (three cards) → **2.49 s (one stacked card)** | 0.29 / ~0 / 0.09 s → **1.17 s** |
| It came down to one name. | 0.94 → 0.94 s | 0.38 → 0.51 s |
| Then its CEO stepped down. | 0.94 → **1.17 s** (carried over the WALL ST. sign → Huang) | 0.44 → 0.79 s |
| −48% from its October peak. | 0.94 → 0.94 s (carried over ticker → crowd) | 0.14 → 0.44 s |
| +31% | 0.78 → 0.98 s | 0.37 → 0.65 s |
| The board voted | 0.47 → **1.41 s** (carried over GTC → Huang) | 0.09 → 1.12 s |
| Unanimously. | 0.47 → 0.94 s (cabling → Grace Hopper) | 0.21 → 0.74 s |
| He's back. | 0.58 → 0.70 s | 0.26 → 0.46 s |
Reveals 25 % faster (word stagger 45 ms / 0.2 s; number characters 16 ms / 0.28 s).

## New striking moments
- **Grid montage** under the opening card: six tiles fly in and keep swapping footage on the 8th notes.
- **Colour zap** on Huang: B&W hold → colour with a red/cyan channel split → white flash → B&W → wide split → inverted blink → colour
  settles (frame-scripted, 30 fps), with a hit and two glitch SFX on the zap frames.
- **31 % with footage inside the letters**: Times Square's red tickers play through the figure, which pushes and tilts.
- USD only (the ₹ line is gone).

## Pacing gates (engine/pacing_check.py · transition_check.py)
| | v5 | v6 first render | v6 final | house gate |
|---|---|---|---|---|
| hits per 10 s | 17.3 | 17.3 | **20.7** | — (refs 17.8–23.3) |
| still seconds | 7 % | 27 % ✗ | **7 %** (camera drift after the chart lands, push + pan in the 31 %, city drift, wider chip turn) | ≤ 20 % ✓ |
| metronome share | 15 % | 50 % ✗ (after adding motion) | **19 %** (four cuts a 16th off the beat) | ≤ 26 % ✓ |
| energy contrast | 4.97 | 6.67 | **3.35** | 2–15 ✓ |
| longest gap | 1.17 s | 1.17 s | **0.90 s** | ≤ 1.5 s ✓ |
| hook energy | 1.63 | 1.23 | **1.39** | ≥ 0.51 ✓ |

## Structure vs the category blueprint (audit/labels.json, audit/stats.json)
18 scenes in 15 s (36 per 30 s; the opener grid holds six tiles inside one scene) · B-roll 8 · A-roll 6 · kinetic 2 · other 2 ·
words on every scene. Music: −14.0 LUFS, re-timed cue (dip from 12.63, hits on the zap and on the giant 31 %).

## Open
- Voice-over (paid, ask first) · the editor's listen test.
