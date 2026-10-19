# x-2111659324254900224

Source: https://x.com/Ankush_Visuals/status/2111659382689996896?s=20 · tags: Video3
11.58s · 1920×1080 (16:9) · 60.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 4.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 0.7% | 11% | ≤ 25% |
| Direction reversals /s | 0.0 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 1.81 | 2.32 | 2.0–4.0 |
| Still frames | 47.4% | — | low |
| Hard cuts | 31 | 0 | 0 |
| Content events /s | 2.16 | — | ≥ 0.67 |
| Longest gap between events | 1.63s | — | ≤ 1.5s |
| Average shot length | 0.36s | — | — |
| Net push-in (whole video) | -0.1%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 0.05s, 0.08s, 0.13s, 0.17s, 0.2s, 0.8s, 0.85s, 2.77s, 4.17s, 4.2s, 4.25s, 4.28s, 4.33s, 4.37s, 5.45s, 6.07s, 6.87s, 8.02s, 8.22s, 8.27s, 8.3s, 8.35s, 8.38s, 8.42s, 9.02s, 9.07s, 9.27s, 9.3s, 9.82s, 9.87s, 9.97s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Black slab glitch wipe** · 0.1s, 4.17–4.37s, 8.22–8.42s · engine: REQUEST: slab-wipe transition (an inverted black rectangle with the object recoloured purple slides across the outgoing shot in stepped jumps, ~5 frames at 60fps ≈ 0.1s, then the next slide is already in place) · F17 contradicts
- **Headline typed on the voice** · 0.05–0.8s, 8.3–9.0s · engine: EntityCard (letters anchor) for "The Cheaper you go", letters landing one by one, ~0.5s · F19 supports
- **Marker swipe under key words** · 8.22–8.5s · engine: HeadlineProof highlight (mint stroke drawn behind "you attract" in ~0.3s) · F23 supports
- **Torn-paper slot reveals object** · 3.0–4.0s · engine: REQUEST: torn-edge mask on PhotoHero (banknote eyes seen through a ragged slot between "most photo" and "videographers") · F2 new
- **Slide swap every 1–2s** · whole clip · engine: PhotoHero / HeroObject, one subject per slide, ~1.6s max gap between swaps · F16 supports

Fit: opening or structure beat that names a rule or a cost ("the cheaper you go..."), and a transition idea for two-facts; note this is a three-panel (3 x 9:16) carousel showcase in a 16:9 frame, so only single-panel moves transfer.
