# ig-DfGEE7DIvjU

Source: https://www.instagram.com/reel/DfGEE7DIvjU/?vrfl=ZW91ZzZvZWJkYXph · tags: color
16.27s · 720×1280 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 5.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 1.2% | 11% | ≤ 25% |
| Direction reversals /s | 0.06 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 2.16 | 2.32 | 2.0–4.0 |
| Still frames | 1.0% | — | low |
| Hard cuts | 11 | 0 | 0 |
| Content events /s | 2.52 | — | ≥ 0.67 |
| Longest gap between events | 0.73s | — | ≤ 1.5s |
| Average shot length | 1.36s | — | — |
| Net push-in (whole video) | -0.17%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 0.07s, 1.9s, 3.6s, 3.7s, 4.27s, 6.1s, 7.7s, 8.27s, 9.83s, 11.77s, 15.63s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Swatch card names then proves** · 1-3, 4-6, 8-11 · chip stack top-right grows one colour per spoken name, screenshot below re-tints on the same word ("hot pink" smears blue UI to pink 2.0s); engine: StatCard chip column + EntityCard crossfade colour-grade filter hue-rotate over 0.3s · F16, F18 supports
- **Black as a beat reset** · 4.0 · UI drops to near-black with only the headline, then a blue glow rises from the bottom edge over ~1s (5.0); light as a gradient rising from the base, never a flat fill; engine: radial-gradient layer animated by translateY + opacity, ground #000 · F4 contradicts (light canvas), P8 supports (noir)
- **Dark -> flat deep blue -> white-bright** · 8.0-9.5 · empty deep-blue panel then content appears with a white-to-blue gradient bloom at the bottom; value flips dark/light inside the same card frame; engine: HeroObject gradient bg keyframed · V11 supports
- **Accent colour lands as the last chip** · 2.0, 7.0, 10.0 (hot pink, orange, pink) · warm accent chip arrives third, always smallest, saturated against two calm cools; 60/30/10 told in order; engine: colour.json 3 tiers · P8 supports
Fit: product/proof beats where a palette or tone change is the story (before/after sentiment).
