# ig-DdEjvN9OvjX

Source: https://www.instagram.com/reel/DdEjvN9OvjX/?exln=MTd0YW93a3RzOTFqaA==
7.67s · 1080×608 (16:9) · 59.94 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 0.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 0.0% | 11% | ≤ 25% |
| Direction reversals /s | 0.0 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 2.09 | 2.32 | 2.0–4.0 |
| Still frames | 73.2% | — | low |
| Hard cuts | 42 | 0 | 0 |
| Content events /s | 2.22 | — | ≥ 0.67 |
| Longest gap between events | 1.15s | — | ≤ 1.5s |
| Average shot length | 0.18s | — | — |
| Net push-in (whole video) | -0.1%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 0.35s, 0.42s, 0.48s, 0.68s, 1.03s, 1.38s, 1.45s, 1.52s, 1.58s, 1.65s, 1.72s, 2.22s, 2.4s, 2.47s, 2.5s, 2.57s, 2.64s, 3.15s, 3.4s, 3.47s, 3.54s, 3.67s, 3.74s, 4.14s, 4.37s, 4.44s, 4.5s, 4.57s, 4.64s, 4.7s, 5.19s, 5.39s, 5.46s, 5.52s, 5.59s, 5.72s, 6.24s, 6.49s, 6.56s, 6.69s, 6.76s, 7.17s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Talking head with collage cut-in** · 1.0-7.5s · engine: video base layer, overlay stack of 6-9 image tiles that appear in 2-frame steps at 0.07s intervals (cut list 1.38-1.72), staggered scatter positions (fixed seeds) · new
- **Label names the treatment** · every ~1s · engine: Inter bold 40px white text, one word per treatment, slides 20px with 0.15s ease, lands as collage begins · supports caption-on-word rule
- **One look per image batch** · 1.0s CRT, 3.0 depth, 5.0 datamosh, 6.0 dither · engine: CSS/SVG filter presets (feColorMatrix, feDisplacementMap, threshold 1-bit via feComponentTransfer, duotone) applied to same logo set · new
- **Hold 0.5s, fire burst in 0.35s** · cuts cluster 1.38-1.72, 2.4-2.64 · engine: stepped tile appearance on word onset, hold for read · supports pacing hold rule
Fit: proof/two-facts beat: each fact gets a burst of 6 logo/CEO tiles in a different filter grade.
