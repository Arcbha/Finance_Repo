# ig-DfTYeRAArfs

Source: https://www.instagram.com/reel/DfTYeRAArfs/?xtok=MWwzNnh2a3RiZnZsYg== · tags: color
18.53s · 540×960 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 4.5s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 0.0% | 11% | ≤ 25% |
| Direction reversals /s | 0.0 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 1.82 | 2.32 | 2.0–4.0 |
| Still frames | 2.9% | — | low |
| Hard cuts | 10 | 0 | 0 |
| Content events /s | 2.97 | — | ≥ 0.67 |
| Longest gap between events | 0.53s | — | ≤ 1.5s |
| Average shot length | 1.68s | — | — |
| Net push-in (whole video) | -0.01%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 0.73s, 2.5s, 4.47s, 6.63s, 8.4s, 8.87s, 10.87s, 13.93s, 14.1s, 14.8s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Type tinted by the colour spoken** · 3.0 (Discipline goes lime), 7.0 (orange swaps the portrait) · one word of the headline recoloured to the new chip while the rest stays white; engine: caption/Headline span tint with at=v.word(), tier accent · F9 supports
- **Duotone flip to accent** · 5-8 · B/W portrait panel becomes red-orange duotone on "flame orange", then cut to a pure white panel; engine: DuotoneImage keyframed colour A->B at the word, 0.25s · F12 supports
- **Dark panels hold white type, light panel flips type to ink** · 5-8 vs 9-13 · KONTUR black panel with white wordmark, then white panel with dark headline and a blue word tinted; value flips by whole panel, type tier flips with it; engine: shot theme noir/paper per beat + text-contrast plate · F9 supports
- **Collage recap at end** · 14-18 · all three panels shrink into a stacked tile pile top-right while the talker returns, closing the loop on colour; engine: REQUEST: Dock variant stacking prior shot thumbnails · V11 supports
Fit: results/end beat that recaps earlier proof cards.
