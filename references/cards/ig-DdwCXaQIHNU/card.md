# ig-DdwCXaQIHNU

Source: https://www.instagram.com/reel/DdwCXaQIHNU/?psln=aWQ4M2syY3BmcjZp
15.0s · 1920×1080 (16:9) · 60.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 9.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 6.5% | 11% | ≤ 25% |
| Direction reversals /s | 0.33 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 9.03 | 2.32 | 2.0–4.0 |
| Still frames | 16.6% | — | low |
| Hard cuts | 6 | 0 | 0 |
| Content events /s | 2.73 | — | ≥ 0.67 |
| Longest gap between events | 1.23s | — | ≤ 1.5s |
| Average shot length | 2.14s | — | — |
| Net push-in (whole video) | 5.56%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 3.0s, 12.0s, 12.63s, 12.75s, 12.88s, 14.98s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Type morph glyph-to-glyph** · 4-6s · engine: bigLabel with letter-level transform (letters array) animating weight/slant/spacing over 0.8s while a dot grid beneath changes shape · P new
- **Pattern as ground, shape-swap cells** · 4-6s · engine: REQUEST: grid of dots that swap circle to diamond in a wave (0.04s per column) · P new
- **Hard colour-field cuts between beats** · 2-3s, 8s, 12-13s · engine: full-frame canvas colour change on the cut (orange, pale, black) with a single big word each · P supports one-canvas-per-beat
- **Giant tracking-out word with glossy 3D objects crash in** · 9-10s · engine: HeroObject spheres entering diagonally in front of a cropped bigLabel · P new
- **Dense UI-card collage as payoff** · 11s · engine: collage of StatCards (number +247%, ring 98%, toggle) tiled in a rounded grid · P supports data-density

Motion spec (hook): 0-1s black with one thin tick-line scanning; 1.5s first wordmark appears small and centred (calm), 2-3s a streak wipes in and turns the frame hot orange (the thumb-stop, within 3s, weaker than the others as the first 1s is nearly empty); 4-6s grid + morphing word; build is progressive-complexity: black, orange, pattern, 3D, UI collage. Type scale: from 3% (labels) to 60% (BOLD) of height. Cuts 12.0-12.9 are 4 hits in 0.9s (stutter montage).
Move families: leader = thin tick-line then wordmark; impact = colour-field wipe; ground = alternating canvases and pattern fields; exit = stutter cuts into end brand; type = morphing weight/italic word.
Fit: hook or end card variety; caution: first second near empty, our hook should land earlier. Landscape source.
