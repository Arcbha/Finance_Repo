# ig-DfQL7QTzb23

Source: https://www.instagram.com/reel/DfQL7QTzb23/?vrfl=MTNuNHNoZ2NqNjMwbw==
18.87s · 540×960 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 1.5s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 0.5% | 11% | ≤ 25% |
| Direction reversals /s | 0.05 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 1.25 | 2.32 | 2.0–4.0 |
| Still frames | 23.2% | — | low |
| Hard cuts | 10 | 0 | 0 |
| Content events /s | 1.17 | — | ≥ 0.67 |
| Longest gap between events | 2.93s | — | ≤ 1.5s |
| Average shot length | 1.72s | — | — |
| Net push-in (whole video) | 0.06%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 0.07s, 0.73s, 1.13s, 2.0s, 5.6s, 9.47s, 10.3s, 12.77s, 15.17s, 18.4s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Colour name changes the whole hero** · 1-4, 5-9, 10-15 · crimson-to-yellow gradient blur-glow drifts in the UI (2.0-3.0), then sky-blue flat field (5.0) before the layout appears; engine: HeroObject w/ animated conic/radial gradient layer, flat flood 0.5s then content · F18 supports
- **Glow bloom + motion blur on the accent** · 6.0-9.0 · hot-pink chip arrives and pink streaks bloom in the motion-blurred figure; accent confined to the blur, type stays white; engine: pink drop-shadow/blur layer behind the cutout, type tier pos/hero · F20 supports
- **Black field with a lit subject** · 10.0-12.0 · near-black empty panel, then lavender/violet cloud glow reveals content and a green accent flares on the third chip at 13.0; engine: noir theme + radial glow layer opacity 0->0.8 over 0.6s · P8 supports
- **Chip order = value order** · whole · warm red/yellow -> cool blue/white/pink -> black/lavender/lime: each set shifts temperature so no two neighbours share a hue family; engine: colorist rotation check across beats · P11 supports
Fit: hook/structure beats; the 1.5 s empty-panel moment is a template for a flood before a reveal.
