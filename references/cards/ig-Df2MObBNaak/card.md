# ig-Df2MObBNaak

Source: https://www.instagram.com/reel/Df2MObBNaak/?cplk=dW9sazZiZnFjOG42
45.98s · 540×960 (9:16) · 29.97 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 8.5s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 12.7% | 11% | ≤ 25% |
| Direction reversals /s | 0.61 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 5.99 | 2.32 | 2.0–4.0 |
| Still frames | 2.8% | — | low |
| Hard cuts | 17 | 0 | 0 |
| Content events /s | 2.89 | — | ≥ 0.67 |
| Longest gap between events | 0.73s | — | ≤ 1.5s |
| Average shot length | 2.55s | — | — |
| Net push-in (whole video) | -0.32%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 0.27s, 0.93s, 1.63s, 2.14s, 2.64s, 3.14s, 3.44s, 4.57s, 8.38s, 9.68s, 26.29s, 27.26s, 28.29s, 29.73s, 36.4s, 38.2s, 40.61s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Montage hook, 7 cuts in 4.6s** · 0–4.6s · engine: HeroObject cuts ~0.5s each under a fixed red banner "60+ FREE ... STYLES!" · hook new
- **Talking head, then proof cutaway** · 4.6–41s · engine: PhotoHero (person) alternating with HeadlineProof / Dock screens at 1.1–2.5s · pacing supports
- **Sticker label on each cutaway** · 11–21s · engine: captions theme variant, red plate label (ANIMATED BLUEPRINTS) pops in with each new sample, dims as it leaves · kinetic new
- **Three toggles stack** · 29–36s · engine: StatCard rows with arrow-icon labels COLOR / FONT / PACING, same card swapped 3 ways · data-beat new
- **Zoom-in CTA close** · 41–46s · engine: PhotoHero push 2-5%/s with "comment SKILL" plate · end supports
Fit: hook, product, end (rapid showreel opener, then explain-by-screen).
