# ig-De3FtvaIx4u

Source: https://www.instagram.com/reel/De3FtvaIx4u/?mdxt=d3A3OHJqaHd3czlw
11.9s · 540×960 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 0.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 0.0% | 11% | ≤ 25% |
| Direction reversals /s | 0.0 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 3.31 | 2.32 | 2.0–4.0 |
| Still frames | 0.0% | — | low |
| Hard cuts | 1 | 0 | 0 |
| Content events /s | 2.44 | — | ≥ 0.67 |
| Longest gap between events | 0.87s | — | ≤ 1.5s |
| Average shot length | 5.95s | — | — |
| Net push-in (whole video) | -0.09%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 11.57s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Mono-hue ember glow as the screen** · 0–11.9s · engine: REQUEST: radial blob ground (orange-red core on near-black, offset to the bottom edge) that shifts position per phrase in ~0.4s while hue stays fixed · F1 new
- **Words and objects on one glow** · 0–2.0s · engine: HeroObject label centred over the glow; the glow centre follows the label (left 0.1s, middle 1.0s, hot core 2.0s) so type and light move together · F2 supports
- **Camera-in-tunnel dive between slides** · 5.0–7.0s · engine: dive/InsideObject with the next UI card flying past the lens; scale 1.0 to ~1.4 over ~1s · V1–V6 supports
- **Fast data tick as the closer** · 8.0–9.5s · engine: NumberStack countUp 7% to 98% in a pill, with motion-blurred streak and rainbow arcs as the one multi-hue moment · F8 supports
- **Brand mark on a red dot to end** · 11.0–11.9s · engine: EndBrand on near-black with one small coloured core glow · F1 new
Fit: a one-line hero object on dark ground; the glow-as-light device suits a product/result beat; lower-third caption is a proof-of-effort label, not for us.
