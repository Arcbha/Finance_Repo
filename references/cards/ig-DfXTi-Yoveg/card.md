# ig-DfXTi-Yoveg

Source: https://www.instagram.com/reel/DfXTi-Yoveg/?xtok=eHVtd3g2Mzdob2Zy · tags: color
17.27s · 720×1280 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 1.5s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 0.4% | 11% | ≤ 25% |
| Direction reversals /s | 0.0 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 1.94 | 2.32 | 2.0–4.0 |
| Still frames | 19.7% | — | low |
| Hard cuts | 18 | 0 | 0 |
| Content events /s | 2.55 | — | ≥ 0.67 |
| Longest gap between events | 0.97s | — | ≤ 1.5s |
| Average shot length | 0.91s | — | — |
| Net push-in (whole video) | 0.14%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 0.03s, 0.83s, 1.47s, 2.6s, 3.33s, 4.4s, 4.63s, 5.1s, 5.33s, 6.07s, 8.17s, 9.63s, 10.63s, 12.2s, 13.0s, 14.2s, 14.27s, 16.7s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Near-white scene with colour as the only subject** · 1-4 · blue-dark card, then tone shifts to scarlet red splashes: red enters as spatter on the existing artwork at 3.0, not a new scene; engine: HeroObject + overlay SVG splash prop enter at the word · F18 supports
- **Palette chip colours become the type** · 6-9 · olive "EVERYBODY KNOWS" headline type in the same tone as the mocha chip, pink script overlay in the watermelon chip colour; type tint comes from the chips; engine: tier colours read from colour.json palette · F9 supports
- **Monochrome pink ground** · 10-14 · empty pink field first (10.0), then subject on tone-on-tone plum/pink, blue appears only as a small button at 13.0 as the 10% accent; engine: field flood + accent button pop at the word · F2 supports, F4 contradicts
- **Cut rate follows colour rate** · 0.9s ASL, 18 cuts, each chip = 1 cut; engine: transition_check with chips as beat markers · F16 supports, F17 contradicts
Fit: policy/results beats with 2-3 colours of one story (gain/loss/neutral).
