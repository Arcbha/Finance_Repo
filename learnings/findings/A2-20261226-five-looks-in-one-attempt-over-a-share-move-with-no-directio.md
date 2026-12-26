---
id: A2-20261226-five-looks-in-one-attempt-over-a-share-move-with-no-directio
title: Five looks in one attempt over a share move with no direction
area: engine/fact_pack.py
severity: P2
category: repeated-spend
main_commit: 30f035b87af8eba5a3a9474648ca83a956fb45ec
status: open
created: 2026-12-26T11:18:07+00:00
updated: 2026-12-26T11:18:07+00:00
revision: 1
related: A2-20261226-urgent-the-running-karur-vysya-post-tells-last-year-s-low-as
---
## Problem
midday-2026-12-26-v7 (Karur Vysya Bank), second attempt, ended at 16:28 IST on 26 December as needs-repair with a reader score of 3. It bought five looks in that one attempt. Slide 2 was open in all five. In four of them the reader asked whether the price rose or fell. In the other, the second, the repair had written "up 0.61%", which no source says, and the desk had it removed.
**Affected post:** midday-2026-12-26-v7. **Module:** `fact_pack.check`.

## Evidence
Actual saved replies in the post's receipts. The looks used 29,319 + 9,156 + 8,544 + 8,613 + 8,587 tokens, about 64,200, of which 34,900 were rechecks. Fact F04 says "shares closed 0.61% at ₹308.40". The article prints the same words, with no up or down.

## Root cause
The article left out the direction, so no rewording could answer the reader. The fact is still accepted, because its figures are in the article. `second_due` keeps allowing another look because the count of open findings kept falling and each answer supplied new words.

## Reproduction
`python3 benchmarks/scan_moves.py` from the repository root lists every saved fact and article sentence with a move and no direction.

## Recommendation
Apply patch/undirected-move.patch. When a fact gives a percentage between "closed, ended, settled, finished, opened, traded" and "at/to/on", and gives no direction anywhere, code takes the percentage out: "shares closed at ₹308.40". The price stays. The direction is not guessed.
A retry of v7 keeps its saved F04 unless the facts are read again, so that fact should be read again or corrected before v7 is retried.

## Expected improvement
**Measured:** 1 of 375 saved facts changes, the one above. The article scan finds the same single sentence in 647 article files.
**Estimate:** no such question on a story like this. Slide 2 was not the only open finding, so the looks it would have saved are unknown. This is rare: do not count it towards the average.

## Risks
A fact that gives its direction in a word the list lacks would lose its percentage. None did in the 375. A fact whose only figure was that percentage is then held for having no figure.

## Offline test results
- In the combined set of twelve on main ad6eb8c49cc41298870f62f57aa59d4c780345df: full suite 2,341 passed, 3 skipped, 0 failed; recorded cases 248 of 248.
- Main 30f035b8 with this patch, old-year-kept and desk-words-kept: full suite 2,218 passed, 0 failed, 10 skipped.
- The patch also applies alone. The replay of saved sessions was not run with it.
- The new unit test uses synthetic lines modelled on the saved one; the scan uses saved facts and articles.
No paid call was made.

## Related
old-year-kept (same post, slide 5): in this attempt the paid review itself added the year to slide 5's second line, but the small line above still says "December low".
**Measured, no patch proposed:** a stop after a slide has been open in three looks in a row (`benchmarks/stuck_slides.py`). The saved receipts hold 56 requests with 79 looks; only 5 requests have three or more. The stop would have acted on 3, saved 2 looks (17,200 tokens, both on v7) and ended no post that passed later. Two of the three had already ended at that point. A sharper signal is on file: in the fourth look the desk marked the question "blocking" and wrote "the pack does not say". Stopping there would have saved one look (8,587 tokens). The gain is small and the sample is five, so this is for Account 1 to weigh.
