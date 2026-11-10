# ig-DfTc6X5qyPJ

Source: https://www.instagram.com/reel/DfTc6X5qyPJ/?obrf=MWw1Y2hsZGUyNXhwNg==
6.73s · 720×1280 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 0.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 12.4% | 11% | ≤ 25% |
| Direction reversals /s | 0.45 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 5.0 | 2.32 | 2.0–4.0 |
| Still frames | 26.9% | — | low |
| Hard cuts | 5 | 0 | 0 |
| Content events /s | 2.52 | — | ≥ 0.67 |
| Longest gap between events | 0.87s | — | ≤ 1.5s |
| Average shot length | 1.12s | — | — |
| Net push-in (whole video) | 0.12%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 2.73s, 3.53s, 4.33s, 5.13s, 5.93s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Ground tinted from the palette** · 3.0–6.7s · engine: REQUEST: full-bleed two-stop soft gradient ground (hue = swatch 1, light pole at the top, saturated pole at the bottom edge) behind a StatCard/HeroObject · F2 new
- **Ground flips per beat, one hue each** · cuts at 2.73/3.53/4.33/5.13s · engine: per-shot `canvas` colour on HeroObject with a hard cut between shots (rose, mint, peach in 0.8s steps; same pastel value ~85% L) · F14 contradicts (5 hard cuts; our rule is 0)
- **Swatch row names the colour** · 3.0–6.0s · engine: EntityCard/StatCard with 5 pills (≈70x34px, radius h/2) at y≈17% above the hero, hue = ground; one hue family plus one neutral (white or black) and one skin/sand accent · F5 supports
- **Dark to light value jump as the hook** · 0–2.7s to 2.73s · engine: opener graded near-black (warm orange edge strip as sole accent, ~5% of frame) then cut to pastel; the contrast of value, not hue, is what stops the thumb · F1 new
- **Hero card carries the saturation** · slides 3.0–6.0s · engine: HeroObject on grounds at low saturation; the screenshot keeps full chroma and a soft drop shadow, so the saturated share is the object (~25% of frame) not the ground · F5 supports
- **Caption white on near-black, no plate** · 0–2.7s · engine: caption tier `primary` white, condensed face, upper third; text readable because ground luminance stays under ~8% · new
Fit: colour-per-beat hook or a chapter run (one hue per fact) for a product/price reveal; the pastel gradient ground suits a light-canvas reel.
