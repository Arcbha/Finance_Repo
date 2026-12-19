# x-2110086295242625024

Source: https://x.com/Varcyyyy/status/2110086369909584067 · note: “Motion fluidity”
10.7s · 1920×1080 (16:9) · 60.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 0.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 15.0% | 11% | ≤ 25% |
| Direction reversals /s | 0.37 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 7.27 | 2.32 | 2.0–4.0 |
| Still frames | 17.0% | — | low |
| Hard cuts | 1 | 0 | 0 |
| Content events /s | 2.24 | — | ≥ 0.67 |
| Longest gap between events | 1.32s | — | ≤ 1.5s |
| Average shot length | 5.35s | — | — |
| Net push-in (whole video) | -3.19%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 8.75s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Total splits into share chips** · 3.0–4.5s · the "$347" digits drift apart and four "$87.00" avatar chips pop in around them, one per beat · engine: REQUEST: SplitFigure (a figure that divides into N share chips — dividend per share, bonus/split ratio, per-holder payout) · new
- **Oversized figure overflows the frame** · 2.0–3.0s · "$347" set so large it bleeds off both edges, then settles to fit · engine: OpeningFigure — REQUEST: `oversize` prop (enter at ~140% and ease to 300px) · F22 supports, F8 new variant
- **Shape wipe carries the first word** · 0–1.5s · a blue X-shaped field rotates through and leaves "splitting" in place · engine: closest is the blue-field sweep (EndBrand/OpeningFigure); a shaped mask would be a REQUEST · F4 supports (blue only at the bookend)
- **Cursor taps a chip, not the screen** · 3.8–4.4s · cursor travels to one share chip and presses it · engine: cursor segments exist in SearchToChart/EndBrand; NumberStack/SplitFigure would need a tap target · V1 supports
- **Word rows race past** · 7.0–8.0s · rows of pill tokens slide in opposite directions while "fast", "simple" land in line · engine: none — too busy for house style · F13, F15 contradicts (motion 7.27 vs 2.0–4.0)
Fit: hook and results/payout beats — anything where one total becomes per-share numbers. Borrow the split and the oversize figure; skip the racing rows.
