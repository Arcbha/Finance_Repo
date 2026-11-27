# golden-reel-v3

Source: `golden/golden-reel-v3.mp4` · note: “house reference — the look every card is compared against” · tags: golden
28.9s · 1080×1920 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 11.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 11.5% | 11% | ≤ 25% |
| Direction reversals /s | 0.66 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 2.32 | 2.32 | 2.0–4.0 |
| Still frames | 25.8% | — | low |
| Hard cuts | 0 | 0 | 0 |
| Content events /s | 2.08 | — | ≥ 0.67 |
| Longest gap between events | 1.4s | — | ≤ 1.5s |
| Average shot length | 28.9s | — | — |
| Net push-in (whole video) | 0.17%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: none

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Blue open, paper body, blue close** · 0–3.5s, 28–28.9s · engine: OpeningFigure + EndBrand (blue canvas bookends, light body) · F1 supports
- **Number grows through the hook** · 1–3s · engine: OpeningFigure prop: count -1.9% → -3.9% while the name sits still, sub-line fades in at 3s · F-hook new
- **Stat card hands off to entity card** · 4–7s · engine: StatCard → EntityCard with LinkLine ("SAME WEEK") drawn between them; the first card shrinks up as the second types in · V-continuity supports
- **Search typed to chart bars** · 16–24s · engine: SearchToChart (query "MU vs Nasda", bar fills red, second bar joins at "0.4 off", toggle flips) · data-beat new
- **Chip pill row squeezes in** · 25–27s · engine: Dock (4 logo pills, CXMT outlined last) then a margin bar fills · proof supports
- **Caption lower band constant** · whole · engine: captions theme, one accent word per cue (blue/red by sign) · F-caption supports
Fit: hook, two-facts, proof, end (the house yardstick: every beat is a single data object in motion, zero hard cuts).
