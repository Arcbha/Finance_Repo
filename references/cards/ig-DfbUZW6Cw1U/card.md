# ig-DfbUZW6Cw1U

Source: https://www.instagram.com/reel/DfbUZW6Cw1U/?vrfl=ZWdmNHQ4YzJ2NWRy
69.93s · 540×960 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 63.0s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 4.2% | 11% | ≤ 25% |
| Direction reversals /s | 0.43 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 4.34 | 2.32 | 2.0–4.0 |
| Still frames | 3.7% | — | low |
| Hard cuts | 25 | 0 | 0 |
| Content events /s | 2.69 | — | ≥ 0.67 |
| Longest gap between events | 0.87s | — | ≤ 1.5s |
| Average shot length | 2.69s | — | — |
| Net push-in (whole video) | 0.92%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 2.37s, 4.7s, 5.7s, 6.0s, 10.1s, 11.3s, 13.3s, 15.83s, 17.0s, 22.3s, 24.73s, 25.9s, 27.1s, 30.7s, 34.9s, 38.3s, 42.83s, 44.53s, 46.2s, 55.7s, 58.5s, 59.8s, 60.33s, 64.4s, 66.83s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **PiP poster card caps replace** · 0.27–2.40s (15 fps: swaps at 0.27, 0.67, 1.20, 1.47, 1.73, 2.07, 2.40; gaps 0.26–0.53s) · engine: REQUEST: PosterCard (deep-green #133126 rounded card ~40% frame width at x 4%/y 15%, video or photo inside, stacked heavy-condensed caps lines that swap word by word) · new
- **Serif-italic gold payoff swap** · 2.07–2.40s · engine: REQUEST: PosterCard `payoff` word (caps grotesk lines clear, card re-sets in cream serif italic "Claude" ~0.33s, then gold "did." lands on the next beat; sampled green #133126, gold read ~#B08D4F by eye (video-contaminated median #b28161), cream #FBFAF6 card / #C9CCC4 text) · new
- **Receipt card with price strike** · 4.27–5.40s, exits 6.0 · engine: REQUEST: ReceiptCard (cream #FBFAF6 card over the poster card, serif "$97" + mono micro-line; fade+small scale 4 frames in; strike line draws across $97 at 5.20–5.27, "free" overprints at 5.33–5.40; ~1.1s total) · V6 supports
- **Text-behind-subject reveal** · 6.0–8.7s (segmentation at 8.7, checkerboard, gold scan, mono label) · engine: REQUEST: SubjectMatte (already open, ig-DfSrDF-Riau) · text sits under the head, serif italic over condensed caps · new
- **Subtitle: white bold plus gold serif word** · 3.5–66s, one accent word per line (e.g. "warm look", "yt-dlp", "storyboard") · engine: captions style with `*accent*` mapped to serif italic gold · V9 supports
- **Receding card stack, wipe, giant serif counter** · stack 33.2s, slider wipe 28.0s, "0 -> 20" 1:04.7-1:06.4, "GROW" 1:08.2 · engine: REQUEST: CardStack (3 offset cards scaling down ~8% each) + CompareWipe; NumberStack with serif count (counter ~11% frame height) lands at word end · F19 supports

Fit: hook (0-9s of a reel: poster card + payoff + strike on one beat), price (struck figure to "free"), results (giant serif counter), end (single serif word).

