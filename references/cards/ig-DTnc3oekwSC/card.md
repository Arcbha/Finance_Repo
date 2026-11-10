# ig-DTnc3oekwSC

Source: https://www.instagram.com/reel/DTnc3oekwSC/?exln=NHdsaGU5ODcxbWdu · tags: typography
40.17s · 720×1280 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 4.5s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 10.7% | 11% | ≤ 25% |
| Direction reversals /s | 1.0 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 3.9 | 2.32 | 2.0–4.0 |
| Still frames | 18.8% | — | low |
| Hard cuts | 17 | 0 | 0 |
| Content events /s | 2.34 | — | ≥ 0.67 |
| Longest gap between events | 2.57s | — | ≤ 1.5s |
| Average shot length | 2.23s | — | — |
| Net push-in (whole video) | 0.27%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 1.43s, 3.57s, 4.83s, 5.1s, 5.37s, 6.6s, 8.93s, 10.77s, 12.37s, 17.43s, 19.4s, 23.0s, 26.1s, 27.57s, 28.7s, 35.37s, 37.63s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Title over live b-roll, letter reveal** · 0-5s · engine: bigLabel low-opacity light serif, letters fading in 0.5s each, over PhotoHero loop (opacity 0.9, 3% push) · P supports
- **Name and tagline lockup on b-roll** · 5-19s · engine: StatCard-like lockup, 1 bold word (caps wide) + 1 small descriptor line, bottom-left in Safe · F supports
- **Specimen word set in its own style** · 7-19s · engine: bigLabel per beat with weight/italic/case/tracking changed (Inter only), one different treatment per word · P supports
- **Cut every 2-3s, same lower-left position** · 5-19s · engine: shots with fixed type anchor while the b-roll changes; the eye never re-searches · P new
- **Dusk/golden colour grade unifies b-roll** · 5-19s · engine: grade_vf on b-roll to one warm-cool pair · P supports colorist

Fit: list/chapter beats with b-roll plus a single named label; type position constant across cuts.
Tags: typography.
