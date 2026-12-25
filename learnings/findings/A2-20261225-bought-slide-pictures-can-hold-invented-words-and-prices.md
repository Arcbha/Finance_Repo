---
id: A2-20261225-bought-slide-pictures-can-hold-invented-words-and-prices
title: Bought slide pictures can hold invented words and prices
area: engine/carousel.py
severity: P1
category: financial accuracy and visual
main_commit: 43fa35e6
status: open
created: 2026-12-25T19:48:44+00:00
updated: 2026-12-25T19:48:44+00:00
revision: 1
---
## Problem
The picture order asks for no text, but nothing reads the picture that comes back. Invented words, a bank name or market prices reach the paid review, or the post.

- **Affected posts:** premarket-2026-12-18-v2 slide 4, premarket-2026-12-22 slide 3, premarket-2026-12-24 slides 2 and 7. Older: evening-2026-12-10 slide 7, midday-2026-12-08 slide 2, midday-2026-12-07 slide 8, and a rejected picture of evening-2026-12-11.
- **Affected modules:** the step that buys slide pictures. `slide_build.asks_for_text` reads the order only.
## Evidence
399 actual saved pictures from 51 December posts, read with Tesseract. 9 were flagged. I looked at all 9: 8 hold real lettering, 1 is a false alarm on engraved lines.

The worst shows "NIFTY 50 22,478.65" with share prices, in a post that says 25,660.25. The paid review refused that one and "FEDERAL BANAL BANK". It did not mention "BUILD A STRONGER TOMORROW" or "THE METAL PRICED ABROAD…". Some saved pictures were never used in a final slide.
## Root cause
The model does not always follow "no text", and the engine trusts the order.
## Reproduction
`python3 read_saved_pictures.py <repo>`. About two minutes, no paid call. Tesseract is already installed on the build machine.
## Recommendation
Read each picture when it arrives. Report first. If the reports hold up, buy one replacement for a picture that shows a number or a word of four letters or more, before the slide is rendered. Skip slides whose picture is meant to be a real document.
## Expected improvement
**Measured, offline:** 8 pictures named for 1 false alarm. **Estimated:** a refused review avoided for each such picture, against the price of one more picture.
## Risks
Small or warped lettering is missed, so this does not replace the review. The 390 pictures not flagged were not all checked by eye.
## Offline test results
Counting only. No patch.
## Related
A1-20261225-name-invented-text-or-scenery-in-a-bought-cover-clip, PR 690 (the same idea for cover clips).
