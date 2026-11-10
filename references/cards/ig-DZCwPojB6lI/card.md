# ig-DZCwPojB6lI

Source: https://www.instagram.com/reel/DZCwPojB6lI/?xtok=c25xZG1yaGYzMXAz · tags: Remove the ae panel in the below and focus on main content
11.25s · 720×1280 (9:16) · 24.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 5.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 34.6% | 11% | ≤ 25% |
| Direction reversals /s | 0.36 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 15.57 | 2.32 | 2.0–4.0 |
| Still frames | 22.7% | — | low |
| Hard cuts | 9 | 0 | 0 |
| Content events /s | 2.93 | — | ≥ 0.67 |
| Longest gap between events | 0.67s | — | ≤ 1.5s |
| Average shot length | 1.12s | — | — |
| Net push-in (whole video) | -0.05%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 5.75s, 5.83s, 5.92s, 7.08s, 7.83s, 10.08s, 10.25s, 10.38s, 10.58s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Oversized slab type slides past footage** · 1-5s · engine: bigLabel at 70-90% frame width, 1 word per 0.8-1s, skewed 8-12deg, moving horizontally over a PhotoHero · P new
- **Alternating ink colour per word** · 1-8s · engine: bigLabel fill cycles through 3 high-contrast hues (orange, yellow, cyan, white) per cut, against dark or pale ground · P supports T-colour contrast
- **Motion-blur streak as the transition** · 4s · engine: REQUEST: directional blur (CSS filter blur on one axis via SVG feGaussianBlur) on a bigLabel for 6 frames at the cut · P new
- **Type masks the image behind** · 2-3s · engine: bigLabel with mix-blend/clip so the photo shows through letters, cropped faces in the gaps · P new
- **Cuts every 1s with continuous diagonal drift** · 5.7-10.6s · engine: shot cuts on beat, diagonal travel carries across cuts (camera.pan angle constant) · F supports

Note: the bottom 40% of the source is an After Effects timeline panel (editor: remove it). Learn only from the top 16:9 picture; ignore the panel entirely.
Motion spec (hook): 0-1s dark, quiet image of a person so the first word has contrast; 1s first word lands full-bleed in hot orange-red, 0.15s settle; 2-5s words arrive at ~1/s, each overscaled and cropped by the frame edge, one accent hue per word; 4-5s blur streak peak; 6s cut to pale ground, black+yellow type (palette inversion as exit/reset). Type scale: letter height 35-50% of frame. Stops a muted thumb through size + palette contrast.
Move families: leader = one giant word; impact = directional blur streak; ground = footage dimmed under type; exit = palette inversion cut dark to pale; type = skewed condensed slab.
Fit: hook or chapter cards with one-word claims (CRASH, RECORD) over a person photo.
