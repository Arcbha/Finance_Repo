# ig-DfTr86vkwrr

Source: upload
carousel · 8 slides (8 image, 0 video) · 1:1
Files: `sheet.jpg` (every slide in swipe order; video slides as 3 frames) · `thumb.jpg` · `metrics.json` · slides in `references/inbox/ig-DfTr86vkwrr/`

## Slides (mechanical — ingest v1)
Light = mean luminance 0–100 · Busy = edge pixels (text/graphic density) · Empty = negative space around the dominant colour.

| # | Type | Size | Aspect | Palette (top 3) | Light | Busy | Empty | Video |
|---|---|---|---|---|---|---|---|---|
| 01 | image | 1080×1080 | 1:1 | `#fefefe` 70% `#7a5d5a` 21% `#fefefc` 6% | 83.4 | 3.9% | 77.4% | — |
| 02 | image | 1080×1080 | 1:1 | `#fefefe` 37% `#9c4c1d` 26% `#f8f7f6` 20% | 79.5 | 7.4% | 58.0% | — |
| 03 | image | 1080×1080 | 1:1 | `#fefefe` 43% `#852011` 27% `#fbfbfa` 19% | 76.7 | 7.7% | 62.2% | — |
| 04 | image | 1080×1080 | 1:1 | `#fefefe` 45% `#4b4242` 23% `#e5e3e2` 19% | 79.1 | 7.6% | 64.8% | — |
| 05 | image | 1080×1080 | 1:1 | `#fefefe` 43% `#f2f2f3` 21% `#666e8a` 19% | 85.0 | 7.5% | 74.0% | — |
| 06 | image | 1080×1080 | 1:1 | `#fefefe` 44% `#29315e` 23% `#f6f6f6` 21% | 77.6 | 8.5% | 64.6% | — |
| 07 | image | 1080×1080 | 1:1 | `#fefefe` 41% `#384355` 29% `#f8f7f8` 20% | 75.4 | 8.6% | 60.9% | — |
| 08 | image | 1080×1080 | 1:1 | `#fefefe` 63% `#919191` 16% `#fefefd` 14% | 86.1 | 5.1% | 82.1% | — |

## Techniques
<!-- studier fills this via /study: 3–6 bullets. Each = technique · slide n (and timestamp for a video slide) · how our engine would do it (shot type / prop / new request) · PLAYBOOK rule it supports or contradicts. For still slides read: the slide-1 hook, layout grid, type scale and weight, colour, the one data form, how slide n hands off to n+1, the last slide. Then set "studied": true in references/index.json. -->
- **Cutout on white hook** · slide 1 · engine: poster recipe cutout: B/W figure bottom-right, one red block as focal point, two-tone headline top-left at ~11% of the width (dark, then grey) · hook
- **Fixed three-part grid** · slides 2–7 · engine: REQUEST: recipe "title / two-line lesson / before-after pair": title 8% of width, grey then black body, two cards from y 55% · carousel
- **Before-after pair as the one data form** · slides 2–7 · engine: SplitFigure, plain left card vs upgraded right card, same object, tiny Before/After pills · carousel
- **Grey-to-black weight step in title** · slides 2–8 · engine: poster type: line 1 black, line 2 mid-grey, same size · poster
- **Closing recap icon row + save/follow bar** · slide 8 · engine: six icons in a row, save line, black pill CTA with arrow · end
Poster move: second headline line fades to grey
Fit: structure, results (one rule per slide with proof pair; maps to one fact + visual per slide).
