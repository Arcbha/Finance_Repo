# ig-DTuwsd6DuuV

Source: upload
60.03s · 720×1280 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 0.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 0.1% | 11% | ≤ 25% |
| Direction reversals /s | 0.0 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 1.29 | 2.32 | 2.0–4.0 |
| Still frames | 90.1% | — | low |
| Hard cuts | 54 | 0 | 0 |
| Content events /s | 0.88 | — | ≥ 0.67 |
| Longest gap between events | 3.87s | — | ≤ 1.5s |
| Average shot length | 1.09s | — | — |
| Net push-in (whole video) | -0.01%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 1.2s, 2.1s, 3.03s, 4.07s, 4.93s, 5.73s, 6.77s, 7.8s, 8.73s, 9.67s, 10.63s, 11.6s, 12.77s, 13.7s, 15.23s, 16.43s, 17.37s, 18.1s, 19.07s, 20.27s, 21.33s, 22.53s, 23.47s, 24.47s, 25.37s, 26.53s, 27.57s, 28.7s, 29.63s, 31.0s, 32.17s, 33.33s, 34.67s, 35.77s, 36.87s, 37.97s, 39.2s, 40.2s, 41.2s, 42.33s, 43.53s, 44.77s, 46.1s, 47.1s, 48.17s, 49.03s, 50.03s, 51.0s, 52.07s, 52.9s, 53.7s, 54.63s, 55.47s, 56.47s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Numbered poster per cut** · 4.5–56s, one cut every ~1.1s · engine: PhotoHero or HeadlineProof, one framed poster + numbered label ("1 Swiss") hard-cut · pacing: new, contradicts 0-hard-cuts for list reels
- **Fixed title and face stack** · 0–4.5s · engine: OpeningFigure with title top-left, talking-head inset under it · hook new
- **Label above, tile centred** · all list cuts · engine: EntityCard (name 5% width-high above a 40%-wide tile, same position every cut so only the art changes) · layout supports V-consistency
- **Style-matched sample per item** · e.g. 17 Synthwave, 22 Web 1.0 · engine: REQUEST: per-item sample art generated in the named style · new
- **Repeat the CTA end frame** · 58.5–60s · engine: EndBrand, "Follow for more" serif headline plus face · end supports
Fit: structure (fast listicle, 50 items at 1.1s, a rhythm for a Top-5 beat if cut to ~1.8s).
