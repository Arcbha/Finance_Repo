# ig-DeUeBaQiYEl

Source: https://www.instagram.com/reel/DeUeBaQiYEl/?obrf=Z2YxMjF2bTI1MXJu
23.37s · 720×1280 (9:16) · 30.0 fps
Files: `sheet.jpg` (1 tile/s, CUT/PAN marks) · `clip.mp4` (5 s from 1.5s, the densest window) · `metrics.json`

## Numbers (mechanical — ingest v1)
| Metric | This | Golden v3 | Our target |
|---|---|---|---|
| Camera pan frames | 0.0% | 11% | ≤ 25% |
| Direction reversals /s | 0.04 | 0.66 | ≤ 1.0 |
| Mean frame-to-frame motion | 2.1 | 2.32 | 2.0–4.0 |
| Still frames | 0.4% | — | low |
| Hard cuts | 5 | 0 | 0 |
| Content events /s | 2.61 | — | ≥ 0.67 |
| Longest gap between events | 0.73s | — | ≤ 1.5s |
| Average shot length | 3.89s | — | — |
| Net push-in (whole video) | 0.07%/s | — | — (per-shot 2–5%/s is judged on the sheet) |

Cuts at: 3.4s, 8.07s, 9.17s, 13.7s, 18.37s

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · where (timestamp) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. Then set "studied": true in references/index.json. -->
- **BOLD: red slab, heavy grotesk, 2026** · 0.0-3.4s · engine: REQUEST: PosterHook(style=bold) / PhotoHero cut-out + giant OpeningFigure behind-text · F7 contradicts (grotesk display; our shots are Inter-only so use Inter 900 tight -0.04em). Ground #E41803 (flips from light grey #DCDCDC at 2.0s, ~0.2s snap); headline "NOT PAYING." grotesk-black, 2 lines, upper-left, cap width ~60% of poster width, white #FBF9F3; text sits BEHIND the subject (bust overlaps the "PAYING" G); giant "2026" black #110C01 across the bottom, ~100% poster width, cap height ~15% of poster height, IN FRONT of the bust base (slams in at ~3.0s, 0.3s); metadata = @handle tiny top-right (~3% width, white), small paragraph + circle-plus mark bottom-right. Build: grey poster with headline (0-2s) -> colour flip + handle (2.0) -> 2026 scale-in (3.0) -> hold 0.4s. Subject = yellow #E1A534. · new
- **MINIMAL: whitespace, split small text** · 3.4-8.07s · engine: REQUEST: PosterHook(style=minimal) / SplitFigure with two tiny words either side of PhotoHero · new. Ground #DFDFDF flat (no gradient); subject alone first (3.4-4.8s, lower body fades to ground via soft mask, bottom ~25% dissolves); then words "Notin" left / "Paying" right, regular-weight grotesk, ~9% of poster width each, near-black, text overlaps/IN FRONT of the face edge; metadata added last, one item per second: 2-line caption top-centre (~2% width), circle-plus bottom-left, handle bottom-right. Build: subject (0.0) -> split words (~1.5s) -> top caption (2.5s) -> corners (3.0-3.5s). Roughly 85% of the area stays empty.
- **BRUTALIST: B&W subject, repeated condensed word** · 9.17-13.7s · engine: REQUEST: PosterHook(style=brutalist) with kinetic repeat (T28) behind a desaturated PhotoHero · T28 supports. Ground #DCDCDC; subject greyscale (#646464 mids); "STUCK" red condensed bold #892323-#B9140E (reads ~#A81C1C), ~55% poster width, cropped by top edge, upper-left, BEHIND subject; repeated on second line at 12s (STUCK/STU...), stacked tight line-height 0.85, cut off at right by the subject; black starburst/spiky shapes + plus marks bottom-right, in front of the bust base; small multi-line metadata bottom-left, circle-plus mid-right. Build: grey subject (1.0s hold) -> STUCK #1 (1.9s) -> repeat line (2.9s) -> starburst + metadata (3.9s). Pairs desaturation with one red.
- **CINEMATIC: dark, red-tinted subject, split corners** · 13.7-18.37s · engine: REQUEST: PosterHook(style=cinematic) with SplitFigure corner anchors (top-left / bottom-right) + tinted PhotoHero · new. Ground near-black olive #141000 (gradient to #463820 at edges); subject recoloured red #B3201A-#E02A22, rim-lit; "TAPE" top-left and "CURE" bottom-right in condensed bold (~35% poster width each), white #F2F2F2 at 14s, then recoloured to yellow #F4C228 at 17s (accent swap, ~0.3s); text sits in front at the corners, subject centre; tiny credits: top nav strip of 5 micro-labels (1.5% width), "2026" bottom-left, 2-line credit line bottom-centre (appear 16.0-17.0s), crosshair mark left. Build: split words (0) -> year (2.0s) -> nav strip + credits (3.0s) -> yellow swap (3.3s).
- **EDITORIAL: cream, serif italic over heavy display** · 18.37-23s · engine: REQUEST: PosterHook(style=editorial) with serif-italic caption layer (P9 allows Instrument Serif in captions only) · P9 supports. Ground #F8E6C1 cream, subject full colour on green hill (landscape crop), bust bigger than other styles (~70% width); "In the void" serif italic light, brown #693808-#8B4513, top-centre ~65% width, 1 line; at 21s heavy condensed "STUCK" brown, ~40% width, centred BEHIND the bust (hidden by the head) in front of the italic line; small metadata: top nav 3 micro-labels, circle-plus right, tiny credit bottom-right. Build: subject + hill (0) -> serif italic (1.5s) -> STUCK behind subject (2.5s) -> plus mark + credits (3.5s).
- **Shared grammar: cut-out, depth, scale** · 0-23s · engine: REQUEST: PosterHook compositor = PhotoHero cut-out (alpha) + text layer z-index below it + metadata layer above · new. Same yellow-taped bust cut out across all 5 styles; the style change = ground colour + type class + one text move; headline always partially hidden by subject (depth); scale exaggeration: one word runs at 60-100% poster width while metadata sits at 1.5-3%; hierarchy ratio ~25:1; each poster hard-cuts (5 cuts, ~4s each) in the presenter's inset; one new element every ~0.7-1.0s. Pick rule: hook type -> style: number/shock = BOLD (red + giant figure), calm explainer = MINIMAL, contrarian/risk = BRUTALIST, fear/stakes = CINEMATIC, story/policy = EDITORIAL.

Fit: opening-frame hook (0-3s) for any beat; BOLD for a price/number hook, BRUTALIST/CINEMATIC for a risk or policy hook, EDITORIAL for a story hook.
