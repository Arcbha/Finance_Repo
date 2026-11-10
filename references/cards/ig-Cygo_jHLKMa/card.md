# ig-Cygo_jHLKMa

Source: https://www.instagram.com/reel/Cygo_jHLKMa/?rpxt=MWo5b2Rhc2hyMnMzaw==
13.5s · 1080×608 (16:9) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 4.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 14.4% | 11% | ≤ 25% |
| Direction reversals /s | 1.63 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 26.54 | 2.32 | 2.0–4.0 |
| Still frames | 6.4% | — | low |
| Hard cuts | 19 | 0 | 0 |
| Content events /s | 2.44 | — | ≥ 0.67 |
| Longest gap between events | 1.0s | — | ≤ 1.5s |
| Average shot length | 0.68s | — | — |
| Net push-in (whole video) | -10.02%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 0.47s, 0.73s, 2.03s, 2.33s, 2.7s, 4.63s, 5.0s, 5.3s, 6.03s, 6.53s, 7.87s, 8.33s, 8.63s, 9.7s, 11.0s, 11.3s, 11.73s, 12.47s, 13.07s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Type warped in perspective** · 1.0s, 7.0s, 12.0s · engine: CSS 3D rotateX/rotateY(+-25deg) with perspective 800px plus skew, tilting back to flat over 0.5s · new
- **Motion-blur smear on entry** · 11.0s, 8.0s · engine: stack 6 ghost copies at t-k*16ms offsets decaying opacity, or feGaussianBlur stdDeviation X 40->0 over 0.3s · new
- **Image card scales out of letter slot** · 0.0s, 3.0s · engine: text with inline card, card clip-path rounded-rect, scales from 0 to 1 in 0.4s overshoot 1.08 pushing neighbouring words apart · new
- **Fast type loop bold vs light** · 5.0-6.0s · engine: font-weight steps 300/500/800 on word swap every 0.3s Inter variable · supports Inter-only rule
- **Tiles tilt in 3D, then fill frame** · 6.0-9.0s · engine: card rotateY -18->0 + scale to 1.0; next section starts as 'l' letter fills viewport (scale 12x of a glyph as transition mask) · new
Fit: end card or chapter cards: brand word with logo inside a letter slot, glyph-scale transition to next beat.
