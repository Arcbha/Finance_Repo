# x-sol-launch-1m

Source: rishabh - Our Sol product launch video did 1M views across socials.mp4 · note: “Editor (2026-10-30): kinetic motion/energy with repeatable assets; count of assets introduced (make it a check); new things introduced through the video; font-size play — typography on signature shots matches, then the text continues as the subtitle — harmony between typography, subtitle and visual assets” · tags: Kinetic 1, Type-subtitle harmony
104.13s · 1280×1280 (1:1) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 42.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 5.2% | 11% | ≤ 25% |
| Direction reversals /s | 0.13 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 2.0 | 2.32 | 2.0–4.0 |
| Still frames | 51.0% | — | low |
| Hard cuts | 165 | 0 | 0 |
| Content events /s | 1.83 | — | ≥ 0.67 |
| Longest gap between events | 3.5s | — | ≤ 1.5s |
| Average shot length | 0.63s | — | — |
| Net push-in (whole video) | 0.71%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 0.27s, 0.33s, 0.4s, 0.47s, 0.53s, 0.6s, 0.67s, 0.73s, 0.8s, 0.87s, 5.0s, 5.07s, 5.13s, 5.2s, 5.67s, 6.13s, 6.67s, 7.13s, 7.67s, 7.8s, 7.87s, 7.93s, 8.4s, 8.53s, 8.67s, 8.73s, 8.8s, 8.87s, 9.13s, 9.67s, 10.13s, 11.2s, 11.27s, 11.33s, 11.47s, 11.53s, 11.73s, 11.8s, 11.87s, 11.93s, 12.0s, 12.07s, 12.13s, 12.2s, 12.27s, 12.33s, 12.4s, 12.47s, 12.53s, 13.27s, 13.73s, 14.2s, 14.73s, 15.2s, 15.67s, 16.13s, 16.6s, 17.13s, 17.67s, 18.13s, 18.47s, 18.6s, 18.67s, 18.73s, 18.8s, 18.87s, 18.93s, 19.0s, 19.07s, 19.13s, 19.2s, 19.27s, 19.33s, 20.73s, 20.8s, 20.87s, 20.93s, 21.0s, 21.07s, 22.87s, 22.93s, 23.0s, 24.33s, 25.33s, 25.4s, 25.47s, 25.6s, 26.47s, 26.67s, 26.8s, 27.2s, 27.53s, 27.87s, 28.87s, 29.13s, 31.07s, 31.8s, 31.93s, 32.73s, 33.47s, 33.53s, 33.6s, 33.67s, 33.73s, 34.53s, 36.93s, 37.0s, 37.07s, 37.13s, 37.2s, 37.27s, 37.33s, 37.4s, 37.47s, 37.53s, 39.67s, 44.8s, 48.67s, 48.73s, 48.8s, 48.87s, 48.93s, 49.0s, 49.07s, 49.13s, 49.2s, 49.27s, 49.33s, 49.4s, 49.47s, 49.53s, 49.6s, 49.67s, 49.73s, 49.8s, 49.87s, 49.93s, 50.0s, 50.07s, 50.13s, 50.2s, 50.27s, 50.33s, 50.4s, 50.47s, 50.53s, 50.6s, 50.67s, 53.67s, 53.73s, 53.87s, 53.93s, 54.0s, 54.07s, 54.13s, 54.2s, 54.27s, 54.33s, 54.4s, 54.47s, 54.53s, 54.6s, 57.2s, 71.57s, 98.2s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **Pinned word, swapping images** · 5.0–18.5s · Word (Light/Maps/Money/Computers, white, ~200px font, 140px cap height, centred) never moves or resizes while 3–6 full-bleed images swap under it on a 0.47–0.53s metronome (cuts 13.27, 13.73, 14.2, 14.73 … 18.13); Light 4, Maps 4, Money 3, Computers 6 = 17 images in 13s (1.3/s), a new word every 2.6–4s · engine: REQUEST: WordMontage (one word + N images, fixed 0.5s cadence, 1.0→1.04 push per image; stand-in PhotoHero + HeroWord) · F16 supports (events every 0.5s vs our ≤1.5s; but these are hard cuts, F17 contradicts)
- **Three-step type ladder** · 7s, 3s, 44s, 57.8s · Headline word ~200px (188px tall with descender) → "Until" ~80px (60px) → statement/subtitle ~36px (34px tall); ratio 5.5 : 2.2 : 1. Opener "Everything we make evolves." (3.0s, white, centre) and the subtitle at 44s (yellow, bottom, y 713–747) are the same size, 34px = 5% of frame height · engine: OpeningFigure text at 36px + captions.style play at the same size (REQUEST: one `subSize` token shared by opener line and captions) · F3 supports
- **Centred statement drops to subtitle** · 21.0–25.3s · "Oh" (21.0) → "Oh it evolved." (21.5) → "…Constantly." (22.5): phrase grows on word steps of 0.5–1s while 5 clutter windows/notes land around it (1 at 22.0, 4 at 22.5); at 24.33 and 25.33 (two cuts, 1s) the same white line is replaced by a yellow bottom subtitle on footage and stays there for the rest of the Problem beat, key word highlighted (e.g. "attached") · engine: captions.style play, start centred at 36px then settle to the caption band over 1s (REQUEST: caption `from: centre` hand-off) · P9 supports
- **2-frame flicker bursts** · 11.2–12.5, 18.5–19.3, 48.7–50.7, 53.7–54.6 · Cuts every 0.067s (2 frames, ~15/s) for 0.8–2s: Charmeleon silhouette→sprite→battle box (13 states in 1.3s), MacBook zoom into dock (13 in 0.8s), long email scroll (31 in 2s); each burst ends on a 1–3.5s still read · engine: Dock + dive (V2) for the zoom; REQUEST: StepFlicker (object states swapped every 2 frames, then hold ≥1s) · V2 supports
- **Asset returns as transformed prop** · 20.5s, 34.5–38.5s, 1:31, 1:39 · Mail icon: dock tile badge 7 (20.5) → hero with badge ticking 6→15→36→52→99 (~0.7s a step, 34.5–37.5) → envelope pile (38.5) → pedestal icon (1:31) → recoloured to the orange Sol icon in the same spot (1:39). Charmeleon 11–13s returns on a pedestal at 1:28; Sol mark goes 3D glyph (59.9) → flat (1:02.5) → app header (1:05) → end icon. COUNT: ~47 distinct assets (stills/clips/UIs), 0.45/s overall; new per 10s = 11 (0–21s), 4.6 (21–60s), 1.4 (60–104s); re-entries per 10s = 0, 0.3, 1.1. ~7 returns in all, 6 after 34s · engine: PhotoHero/EntityCard tile reused by `ref` id + morph (REQUEST: asset-count audit, see requests.md) · V11 supports
- **One long dolly, assets as exhibits** · 1:28–1:38 · Only 2 cuts in 60–104s: energy comes from inside the frame. Gallery room, one camera move ~10s past 6 plinths holding earlier assets (Charmeleon, gramophone, phone, speakers, mail icon) with yellow subtitle ~36px at the bottom; before it, aura ring pulses while doc cards swap ~1 per second (1:13–1:21) · engine: REQUEST: PedestalRoom (row of plinths, assets from the reel's earlier shots, one slow dolly); stand-in InsideObject · F13 supports

Fit: Hook/structure for a "how X evolved" opener (0–21s word montage, 11 new assets per 10s) and an end recap where earlier assets return as exhibits and become the product mark (product, end).
