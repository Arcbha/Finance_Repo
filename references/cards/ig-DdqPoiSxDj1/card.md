# ig-DdqPoiSxDj1

Source: https://www.instagram.com/reel/DdqPoiSxDj1/?cplk=cW12NDFhbHN5eGkz · tags: color
15.3s · 720×1280 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 4.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 0.9% | 11% | ≤ 25% |
| Direction reversals /s | 0.2 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 2.2 | 2.32 | 2.0–4.0 |
| Still frames | 3.5% | — | low |
| Hard cuts | 4 | 0 | 0 |
| Content events /s | 2.55 | — | ≥ 0.67 |
| Longest gap between events | 0.93s | — | ≤ 1.5s |
| Average shot length | 3.06s | — | — |
| Net push-in (whole video) | 0.07%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 3.87s, 7.07s, 10.7s, 14.37s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Swatch chip precedes the scene** · 0.0-3.0, 5-9, 11-14 · empty colour field fills the frame on the colour word ("blue"), then the artwork builds on it; engine: REQUEST: FieldFigure prop `flood` (full-bleed colour slab held 0.4s, then content enters over it) · P10 supports, F4 contradicts (blue only at bookends)
- **Light paper as neutral ground** · 4.0-5.5, 10.5-11.5 · off-white sheet with tiny chip stack top-right resets between palettes, so each new colour reads against the same neutral; engine: FieldFigure `bg:#f1f0e8` + palette chip column at right (x>887 gutter) · F4 supports
- **Palette accrues one chip per spoken colour** · 1.0, 2.0, 3.0 (blue, red, butter) · chips stack top-right 1 per word, artwork gains the matching colour at the same instant; engine: StatCard rows with at=v.word() · F16 supports
- **Value flip between palettes** · 3.9, 7.1, 10.7, 14.4 · each hard cut also flips hue family (cool blue -> warm oat -> aubergine -> brick): colour change IS the pattern break; engine: transition_check colour-field wipe in the next palette's dominant · F17 contradicts (hard cuts), P10 supports
- **Warm presenter as constant light** · whole · warm amber talking head never changes while the top panel swaps; engine: HeroObject over a fixed ember ground · P8 supports
Fit: price/structure beats that need one colour-coded comparison per fact (e.g. sector A vs B).
