---
id: A2-20261226-urgent-the-running-karur-vysya-post-tells-last-year-s-low-as
title: A 52-week low of December 2025 is told as this December's
area: engine/event_words.py
severity: P0
category: financial-accuracy
main_commit: bb96dd6f97e37be2ec7f320abd03e3ddffaf8cce
status: open
created: 2026-12-26T10:43:49+00:00
updated: 2026-12-26T11:17:58+00:00
revision: 2
---
## Problem
midday-2026-12-26-v7 (Karur Vysya Bank) says on slide 5 "Karur Vysya Bank shares hit their December low" and "On 24 December, people buying Karur Vysya Bank shares could pay as little as ₹247.62". The fact is 24 December **2025**. Slide 2 gives the close of 24 December 2026 as ₹308.40. The reader is told the share hit its lowest price of the year this week, while the article says it rose 23.37% in a year.
**Affected post:** midday-2026-12-26-v7, second attempt running since 16:06 IST on 26 December. **Module:** `event_words.apply`.

## Evidence
Actual saved slides and facts. All free checks on main pass the slide: `python3 engine/event_words.py midday-2026-12-26-v7` reports 0 corrected, 0 for the writer, and `slide_build.check_all` and `clear_copy.read` name nothing about it.

## Root cause
A date on a slide seldom prints its year, and no check compares it with the year in its fact. For a 52-week high or low, or any figure a year old, the date without its year reads as the newest one.

## Reproduction
`python3 benchmarks/scan_posts.py` from the repository root with the patch applied. It writes missing facts.json files for old posts: run it in a disposable checkout.

## Recommendation
Apply patch/old-year-kept.patch. Code writes the year behind the first such day or month in a field: "On 24 December 2025", "their December 2025 low". It acts only when
- the slide's own fact gives the year,
- the day lies 350 days or more before the post's date, and
- no other fact of the slide gives the same day in another year.

A span ("3 December to 24 December") and a line that already prints the year stay as they are. It runs wherever `event_words.apply` runs: plan, slide words and repair. It costs no call.

## Expected improvement
**Measured:** the three wrong lines of midday-2026-12-26-v7 are put right, and its other checks give the same result before and after.
**Estimate:** one figure error a review might have caught late, or not at all.

## Risks
Scan of the 60 posts with saved facts: 3 lines changed, all in this one post, all right. The year adds one word to a headline, so a headline at its word limit would go back to the writer.

## Offline test results
- In the combined set of twelve on main ad6eb8c49cc41298870f62f57aa59d4c780345df: full suite 2,341 passed, 3 skipped, 0 failed; recorded cases 248 of 248.
- Newest main bb96dd6f with both drafts applied: full suite 2,217 passed, 0 failed, 10 skipped.
- Replay of saved sessions on main 01be52a2 with both drafts: 271 passed, 1 failed. The failure, postmarket-2026-12-21-v2, was already failing on main earlier the same day (E-505).
- The new unit test uses synthetic lines modelled on the saved one; the scan uses saved posts.
No paid call was made.

## Related
#762 (E-522, direction, base and month checks): it checks the month, not the year.
