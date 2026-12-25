---
id: A2-20261225-a-bought-cover-clip-can-invent-lettering-and-scenery-that-no
title: A bought cover clip can invent lettering and scenery that no check names
area: engine/poster.py
severity: P1
category: visual
main_commit: c7e3bbcf
status: open
created: 2026-12-25T19:03:13+00:00
updated: 2026-12-25T19:03:13+00:00
revision: 1
related: A1-20261225-name-invented-text-or-scenery-in-a-bought-cover-clip
---
## Problem
A bought cover clip can show things the approved picture never had. The motion checks measure movement only, so such a take is refused for the wrong reason, or accepted.

- **Affected posts:** evening-2026-12-21-v4 (Pernod). No other saved take has it.
- **Affected modules:** `poster.py` (`composite_clip`), `loop_cut.py`.
## Evidence
**Actual saved inputs:** all 35 saved posters that keep both the bought take and the picture it was bought for.

- Pernod is flagged for both. Lettering: "worrLiro!" and two similar readings. Scenery: 29% of the frame in colours the picture has nowhere.
- The other 34 are not flagged, including all 23 whose saved result passed the motion checks. (Two of those 23 finally used free movement, not the bought take.)

The assignment calls `loop.mp4` the bought take. It is the finished loop with our headline laid over it. The bought take is `assets/seedance/loop.mp4`, and the picture without words is `loop-plate.png`. The check compares those two, because our own words over the clip hide the invented ones and confuse the reading.

**Synthetic inventions** in the same 35 takes: a made-up word painted in was seen in 24. Another poster's picture pasted over the top 41% was seen in 15.
## Root cause
Nothing compares what is in the clip with what is in the approved picture.
## Reproduction
`python3 engine/clip_invention.py studio/posters/<post>-cover` after applying the patch. `python3 bench_takes.py <repo>` runs all 35 in about a minute. No model call.
## Recommendation
Add `engine/clip_invention.py` and print its result beside the motion checks. It is not wired in, as the assignment asks.

- **Scenery:** the share of the frame in colours found nowhere in the picture, or drawn on where the picture was empty. A moving subject brings its own colours along.
- **Lettering:** a word of five letters or more, read alike in the same place in two of eight frames. Texture is read as a different word each time.
## Expected improvement
**Measured:** 1 of 1 known case named, 0 of 34 others flagged. **Not measured:** money saved. It says why a take is wrong, which helps decide whether to buy another.
## Risks
- One real case is a small basis. The limits (8% new colour, 20% new drawing) were set after seeing these 35 takes.
- It misses scenery in the picture's own colours, short words, and lettering that is seen in only one of the eight frames. The synthetic results show how often. A clean result is not proof that nothing was invented.
- The nearest unflagged takes are premarket-2026-12-18-v2 (5% new colour, the coloured light that was asked for) and midday-2026-12-18 (14% new drawing, a stamp sheet that grew).
## Offline test results
6 new tests pass. One poster takes 2 to 6 seconds. No existing file is changed. It needs OpenCV, ffmpeg and Tesseract, which the engine already uses.
## Related
Assignment A1-20261225-name-invented-text-or-scenery-in-a-bought-cover-clip. PR 652.
