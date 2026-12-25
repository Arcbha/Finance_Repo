---
id: A2-20261225-a-busy-cover-can-never-pass-because-its-swipe-word-has-no-wa
title: A busy cover can never pass because its Swipe word has no way out
area: engine/autofix.py
severity: P1
category: preventable production failure
main_commit: d17e0411
status: open
created: 2026-12-25T19:56:41+00:00
updated: 2026-12-25T19:56:41+00:00
revision: 1
---
## Problem
The word "Swipe" is printed on the cover's picture, bottom right. When the picture there is busy, no approved ink can be read. A plate or scrim is banned (E-092). The repair picks the best ink, fails the same gate, picks the same ink again and stops the build. A resumed build would meet the same picture and stop again.

- **Affected posts:** midday-2026-12-20-v3 (14 crore investors), stopped at render on 26 December at 01:02 IST.
- **Affected modules:** `autofix.main`. Exposed: `slide_fields.fill_chrome`, which also takes the best ink without saying that it fails.
## Evidence
**Inputs: the actual saved post, pictures and audit.** It was the only failing gate: "Swipe" at 1.4:1 against a needed 3:1. The saved repair round lists the same fix twice. By then the build had used 21,751 Opus tokens, two cover pictures and six slide pictures.

Across 63 saved December covers, 4 have no allowed ink that reaches 3:1 at that spot. midday-2026-12-20-v3 is the only one I know to have stopped for it.
## Root cause
1. The repair has only one move, and no answer when that move cannot work.
2. It measures the whole footer row, though the cover prints one word at its right end.
3. The spot can be measured as soon as the cover is bought. It is first judged at render, after the slide pictures are bought.
## Reproduction
`python3 cover_footer_contrast.py` for the exposure. For the fix: with the saved post, run `autofix.py midday-2026-12-20-v3 --no-audit`, then `carousel.py midday-2026-12-20-v3 --no-preview`. No paid call.
## Recommendation
Apply `9-cover-swipe.diff`. It measures the spot where the word sits. When no approved ink reaches 3:1 there, it sets the existing `swipe: false`, and the cover goes without the word. Later, make the same measurement right after the cover is bought.
## Expected improvement
**Measured, offline:** the saved post goes from one refused gate to none. Only the cover loop and the review are left, which come later. **Estimated:** one stopped build avoided for each such cover. No tokens are claimed.
## Risks
That cover has no "Swipe" cue. The editor's rules ask for a calm corner and a readable ink, and do not say what to do when neither exists, so Account 1 may prefer another way. The rule applies only when the gate names "Swipe".
## Offline test results
Three new tests, on synthetic pictures, pass. The full engine suite on d17e0411 with the patch: 1,766 passed, 3 skipped, 2 failed. The two need a git checkout, which my copy is not, and fail there without the patch too (`test_shared_json_parses`, `test_a_receipt_says_which_engine_made_it`).
## Related
E-092, E-182.
