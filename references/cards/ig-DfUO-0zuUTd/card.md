# ig-DfUO-0zuUTd

Source: https://www.instagram.com/reel/DfUO-0zuUTd/?mdxt=Nmh1dDQ0Z3RoYWZu
12.43s · 540×960 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 7.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 0.0% | 11% | ≤ 25% |
| Direction reversals /s | 0.0 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 3.85 | 2.32 | 2.0–4.0 |
| Still frames | 7.5% | — | low |
| Hard cuts | 17 | 0 | 0 |
| Content events /s | 2.82 | — | ≥ 0.67 |
| Longest gap between events | 0.67s | — | ≤ 1.5s |
| Average shot length | 0.69s | — | — |
| Net push-in (whole video) | 0.02%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 0.13s, 0.87s, 1.77s, 1.9s, 3.73s, 3.87s, 4.73s, 5.97s, 6.1s, 7.1s, 7.17s, 7.23s, 8.23s, 8.3s, 8.37s, 9.5s, 9.57s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Word-synced cutout pile-up** · 1.8-12s (every ~0.9s) · engine: CutoutStack/collage shot: 3-5 PNG tiles at mixed scales/rotations pop in over the 4-5 frames after the label word, hold ~0.9s, hard-cut out with the next label · T38 supports
- **Label swaps in place, one hero word** · 0-11s · engine: one display-type prop (yellow, ~9% height, same x/y anchor) replaced on each cut so the eye never travels; stays under the speaker's chin · T29 supports
- **Style-named imagery proves each term** · 1.8-10s · engine: asset query per beat, each tile graded in the style it names (data-driven look swap, not a filter on all) · T25 supports
- **Static talking head, motion all in overlays** · 0-12s · engine: base plate held still (<=2%/s push), overlays carry the 2.8 events/s · V7-V9 supports
- **Tile count escalates then collapses to CTA** · 8-12s (3 -> 5 tiles, then none) · engine: stack density as a ramp; final two beats strip tiles and show a quoted-word CTA with a pointing gesture · V11 new
Fit: list/roundup hooks and "N things" chapters where each named term (a regime, an index, a filing type) needs an image proof in under 1s.
