# ig-DfEBI1SFOQS

Source: https://www.instagram.com/reel/DfEBI1SFOQS/?rpxt=c3I5dmI1dDh3dWN2
74.7s · 540×960 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 68.5s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 5.4% | 11% | ≤ 25% |
| Direction reversals /s | 0.55 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 2.74 | 2.32 | 2.0–4.0 |
| Still frames | 8.9% | — | low |
| Hard cuts | 14 | 0 | 0 |
| Content events /s | 2.46 | — | ≥ 0.67 |
| Longest gap between events | 0.97s | — | ≤ 1.5s |
| Average shot length | 4.98s | — | — |
| Net push-in (whole video) | 0.12%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 5.63s, 13.7s, 27.97s, 48.93s, 51.77s, 54.3s, 55.57s, 57.43s, 58.4s, 60.67s, 63.03s, 64.13s, 66.27s, 68.4s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Comet-fired word splat** · 2.7–3.2 s · engine: REQUEST: lime comet streak (0.25 s, E.bez(.87,0,.13,1)) flying into a second word that scales 0.6→1.0 on E.bez(.34,1.3,.64,1) in 0.13 s with 12–20 lime specks + 4–6 gravity drips for 0.4 s; first word white, second lime, 31–35% of frame width · F-hook new
- **Letter clip-reveal build** · 4.43–4.57 s, 6.07–6.6 s · engine: REQUEST: per-letter bottom-up clip reveal, 0.035–0.05 s/letter (2–3 letters per 15 fps frame), white line then lime line below, lime bloom after last letter · V-kinetic new
- **Accelerating slam to flash** · 5.3–5.63 s · engine: REQUEST: scale 1→3.8 about the type over 0.27 s on E.bez(.32,0,.67,0) with blur 0→25px and a 1-frame cool-white fill then black cut · transitions new
- **Particle draws axes, leads type** · 5.67–6.6 s · engine: REQUEST: lime dot at centre, axis lines grow out in 0.20 s on E.bez(.87,0,.13,1), dot rides one letter ahead of the text edge leaving a curved trail · hook new
- **Squash and slice-smear exit** · 3.53 s, 6.73–6.93 s · engine: REQUEST: scaleY→0.05 line collapse (0.13 s) or 3-frame slice bars to comb stripes resolving into next panel · transitions new
- **Hook cadence: snap then read** · 1.8–7.6 s · engine: OpeningFigure timing only: change every 0.07–0.13 s, reads of 0.3 s (after splat) and 0.7 s (after NOT READY), no gap > 0.75 s; dark ground with one accent colour; face-cam whip at 1.4 s · P-pacing new

Fit: opening hook of a news reel (Nvidia -8.8%): first 7 s as three snap-and-read beats on a dark ground with one accent, before the calmer explainer beats.
Motion spec: `motion/spec.md` (beats A holy-splat, B not-ready-slam, C particle-build).
