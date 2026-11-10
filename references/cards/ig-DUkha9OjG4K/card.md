# ig-DUkha9OjG4K

Source: https://www.instagram.com/reel/DUkha9OjG4K/?srtk=MXBzYjkyajFhaDhtdQ==
8.92s · 540×960 (9:16) · 12.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 3.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 8.5% | 11% | ≤ 25% |
| Direction reversals /s | 0.67 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 42.38 | 2.32 | 2.0–4.0 |
| Still frames | 0.0% | — | low |
| Hard cuts | 0 | 0 | 0 |
| Content events /s | 1.79 | — | ≥ 0.67 |
| Longest gap between events | 1.08s | — | ≤ 1.5s |
| Average shot length | 8.92s | — | — |
| Net push-in (whole video) | -0.47%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: none

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Words ride a physical prop** · 4.0-6.0s · engine: REQUEST: PropCarrier shot (SVG/PNG prop, e.g. object-with-text sitting on it; word swaps per beat, prop slides in 0.3s with overshoot) · P-rules new
- **Extruded stacked type, overlap** · 1.0-5.0s · engine: TextStack with 3-layer text-shadow offset (hard colour steps, no blur), words overlap by ~15% and replace in 0.25s on each spoken word · new
- **Sticker sparkle on beat** · 2.0s, 7.0s · engine: SVG 4-point star, scale 0->1->0.8 over 0.3s, rotate 45deg, on stressed word · new
- **Bright flat ground swaps per phrase** · 3.0s, 6.0s, 7.0s · engine: full-bleed rect/shape wipe (circle clip-path grows 0.4s) changing canvas colour at phrase change; every frame f(t) · supports F-motion rules on constant motion
- **Grain/paper texture over all** · whole · engine: SVG feTurbulence noise overlay at 8-12% multiply, seed fixed per frame index · supports ambient-motion rule
Fit: hook or end beat where a lyric-like punchline needs personality; for us a company logo as the prop carrying the claim word.
