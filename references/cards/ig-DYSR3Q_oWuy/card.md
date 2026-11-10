# ig-DYSR3Q_oWuy

Source: https://www.instagram.com/reel/DYSR3Q_oWuy/?psln=ZXM5MDU0MmNuZnJ6 · tags: Instead of fruits we can use logos or face of ceos
3.8s · 720×1280 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 0.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 22.1% | 11% | ≤ 25% |
| Direction reversals /s | 0.26 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 11.73 | 2.32 | 2.0–4.0 |
| Still frames | 56.6% | — | low |
| Hard cuts | 43 | 0 | 0 |
| Content events /s | 2.37 | — | ≥ 0.67 |
| Longest gap between events | 1.27s | — | ≤ 1.5s |
| Average shot length | 0.09s | — | — |
| Net push-in (whole video) | 0.03%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 0.03s, 0.1s, 0.2s, 0.27s, 0.33s, 0.43s, 0.5s, 0.6s, 0.67s, 0.73s, 0.8s, 0.9s, 0.97s, 1.07s, 1.13s, 1.2s, 1.3s, 1.37s, 1.47s, 1.53s, 1.73s, 1.8s, 1.9s, 1.97s, 2.03s, 2.13s, 2.2s, 2.3s, 2.37s, 2.53s, 2.6s, 2.7s, 2.77s, 2.83s, 2.93s, 3.0s, 3.1s, 3.17s, 3.4s, 3.47s, 3.57s, 3.63s, 3.7s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Repeat grid of products, giant letters** · 0.0-1.0s · engine: tiled circular plates, each logo/face (our swap for fruit) in white circle, large Inter 900 letters behind spelling headline; CSS translate loop, f(t) · supports tile-wall
- **Conveyor slide, one plate centred** · 1.0-2.0s · engine: row translateX with ease-in-out 0.5s to centre one plate; neighbours clipped at edges · new
- **Dark/light swap at the hit** · 1.0s to 2.0s · engine: canvas colour hard cut with one 2-frame red/accent wipe plate sliding across (80ms) · supports flash-cut
- **Hairline grid and crosshair ticks** · 2.0-3.8s · engine: 1px lines opacity 20%, plus cross markers at intersections; drift 6px/s · supports ambient motion rule
- **Slow push on hero plate** · 2.0-3.8s · engine: scale 1->1.06 over 1.8s on plate, label text small red beside it · supports push-in rule
Fit: product/proof beat as logo or CEO face plates on a conveyor; hook with brand word cropped big behind the plates.
