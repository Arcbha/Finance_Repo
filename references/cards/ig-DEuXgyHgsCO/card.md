# ig-DEuXgyHgsCO

Source: https://www.instagram.com/reel/DEuXgyHgsCO/?rpxt=M3p2azFqcGFlZmFj · tags: Instead of flower any other item related to story
11.0s · 416×740 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 3.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 0.0% | 11% | ≤ 25% |
| Direction reversals /s | 0.0 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 5.64 | 2.32 | 2.0–4.0 |
| Still frames | 11.9% | — | low |
| Hard cuts | 0 | 0 | 0 |
| Content events /s | 2.73 | — | ≥ 0.67 |
| Longest gap between events | 0.77s | — | ≤ 1.5s |
| Average shot length | 11.0s | — | — |
| Net push-in (whole video) | 0.01%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: none

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Occluded giant serif word** · 0-4s · engine: HeroObject (cutout prop) over a bigLabel at 40% of frame height; label sits BEHIND the object layer, object drifts/rotates across it · P new
- **Mosaic-block posterised cutout** · 0-10s · engine: REQUEST: pixelate/blockify filter on a HeroObject (CSS image-rendering + canvas downsample 24-48 px cells, stepped) · P new
- **Stepped colour flood (blocky blobs)** · 4-6s · engine: REQUEST: background layer of threshold-blob shapes that wipe from cool to hot colour in ~2s, edges quantised to the same pixel grid · P new
- **Object as sole anchor, hand-held sway** · 0-4s · engine: HeroObject + camera sway (rotate ±6deg, 1.5s period), story object replaces the flower (editor: any item related to the story, e.g. a coin, a share certificate, a phone) · F supports (motion every frame)
- **Word dies under the flood** · 4-5.5s · engine: bigLabel at z below the flood layer, flood covers it as the exit (no fade) · P new

Motion spec (hook): 0-0.3s object and word already on frame, no build-in, so a muted thumb reads at frame 1. Build 0-4s: calm sway on flat saturated single colour, word huge (width ~90% of frame, italic high-contrast serif, white on cool blue). Peak 4-6s: blocky colour flood changes the whole palette cool to hot while the object stays fixed. Exit 6-11s: held on the hot palette, object centred, word gone. Stop reason: one saturated colour field + one clear object + one oversized word, a colour event inside 4s.
Move families: leader = the oversized word behind the object; impact = palette flood; ground = flat saturated field; exit = word swallowed by flood; type = giant italic serif as an object-occluded layer; style = pixel mosaic.
Fit: opening hook where one story object (rupee note, stock cert, chip) sits in front of a one-word title, then the palette flips at the turn.
