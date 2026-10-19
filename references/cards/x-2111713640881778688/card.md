# x-2111713640881778688

Source: https://x.com/isaacedits_/status/2111714173701013900?s=20
2.77s · 1920×1080 (16:9) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 0.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 1.2% | 11% | ≤ 25% |
| Direction reversals /s | 0.0 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 0.78 | 2.32 | 2.0–4.0 |
| Still frames | 8.5% | — | low |
| Hard cuts | 0 | 0 | 0 |
| Content events /s | 0.36 | — | ≥ 0.67 |
| Longest gap between events | 2.2s | — | ≤ 1.5s |
| Average shot length | 2.77s | — | — |
| Net push-in (whole video) | 3.47%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: none

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Label pair splits around icon** · 0.4–0.55s · engine: REQUEST: flanking labels (mark centred and alone for 0.4s, then two text blocks, right- and left-aligned, appear either side of it within ~0.15s) · F2 new
- **Hairline frame with plus marks** · 0–2.77s · engine: REQUEST: ambient hairline rectangle with + corner marks that scales out slowly (~3.5%/s, the push-in) behind the content · F13 supports
- **Dot-glyph field over glow floor** · 0–2.77s · engine: REQUEST: dark canvas with drifting dot-glyph field and a violet glow rising from the bottom edge (same dark-blue family as our inside-object look) · V3 supports
- **Alone, then text, then hold** · 0–2.77s · engine: HeroObject (chip) with in anchor, caption on the word; after 0.55s nothing new for 2.2s, only ambient drift · F16 contradicts

Fit: product beat, a tech name plus what it does (mark centred, two-line descriptor either side); dark canvas works for the inside-object dive; monospace type in the reference does not transfer (Inter only).
