# ig-DdO_RRLsvZg

Source: https://www.instagram.com/reel/DdO_RRLsvZg/?obrf=MWtuZHZ3anR6ZzJtcw==
10.08s · 540×960 (9:16) · 24.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 4.5s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 1.7% | 11% | ≤ 25% |
| Direction reversals /s | 0.1 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 5.08 | 2.32 | 2.0–4.0 |
| Still frames | 38.6% | — | low |
| Hard cuts | 38 | 0 | 0 |
| Content events /s | 2.18 | — | ≥ 0.67 |
| Longest gap between events | 0.96s | — | ≤ 1.5s |
| Average shot length | 0.26s | — | — |
| Net push-in (whole video) | 0.21%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 0.17s, 0.25s, 0.33s, 0.5s, 0.58s, 1.0s, 1.25s, 1.42s, 1.5s, 1.58s, 2.0s, 2.12s, 2.54s, 2.62s, 3.12s, 3.29s, 3.38s, 3.46s, 3.54s, 3.62s, 4.25s, 4.42s, 4.5s, 4.58s, 4.75s, 4.83s, 5.0s, 5.38s, 5.83s, 5.92s, 6.0s, 6.5s, 6.67s, 6.75s, 6.92s, 7.0s, 7.08s, 7.62s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Collage pile grows tile by tile** · 3.5-8.0s · engine: tiles appear at 0.08s steps (cuts 3.12-3.62), overlapped, slight rotation +-3deg, z-order by arrival; no tween, step opacity · new
- **Speaker tracked label** · 0.0-9.0s · engine: Inter 28-60px word, lands left of subject, scale 1.0->1.1 push over 1.2s; swaps per phrase · supports captions rule
- **Image grade per tile** · 4.0-7.0s · engine: SVG filter set (halftone threshold, blue duotone CRT glow via drop-shadow, magenta tint) on identical logo tiles · new
- **Pile clears to clean face** · 8.0s · engine: tiles fade 0.2s, text moves to top, speaker returns; reset to calm after burst · supports hold/read breather
Fit: hook with CEO face as base and logo pile bursting during the claim; breather on the number.
