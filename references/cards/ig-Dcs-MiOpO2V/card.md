# ig-Dcs-MiOpO2V

Source: https://www.instagram.com/reel/Dcs-MiOpO2V/?vrfl=MXBkMXY1d3p5cmN0MA==
6.7s · 1920×1080 (16:9) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 1.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 11.5% | 11% | ≤ 25% |
| Direction reversals /s | 0.6 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 23.99 | 2.32 | 2.0–4.0 |
| Still frames | 2.5% | — | low |
| Hard cuts | 11 | 0 | 0 |
| Content events /s | 2.24 | — | ≥ 0.67 |
| Longest gap between events | 0.77s | — | ≤ 1.5s |
| Average shot length | 0.56s | — | — |
| Net push-in (whole video) | 14.98%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 0.57s, 0.63s, 1.47s, 1.53s, 1.7s, 3.93s, 4.33s, 4.83s, 5.33s, 5.4s, 5.57s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Hero object tight macro, then snap-out** · 0.0-1.5s · engine: ZoomSlam on PhotoHero, scale 1->3.2 in 0.5s ease-out; hard cut to macro · supports zoom-slam family
- **Annotation boxes and labels over cutouts** · 2.0-3.5s · engine: REQUEST: BBoxCallout object (1px white rect with 4 corner handles, mono-ish Inter label 14px, draws 0.25s via stroke-dashoffset) · new
- **Flat saturated field with cutout windows** · 2.0-3.0s · engine: full-bleed red div, clip-path polygons stepping in staggered 60ms · supports tile-wall
- **Giant type crops the subject, letters drop out** · 4.0-6.5s · engine: wide-tracking headline oversized, per-letter opacity gated by t (letters vanish like BL_ _M) with object centred between; stagger 80ms · new
- **Cut cadence 0.5s, then 0.07s doubles** · cuts 0.57/0.63, 1.47/1.53 · engine: shot list with 2-frame flash inserts on the beat · supports flash-cut
Fit: hook or product beat showing one object from several angles; for us one company mark examined with annotation boxes.
