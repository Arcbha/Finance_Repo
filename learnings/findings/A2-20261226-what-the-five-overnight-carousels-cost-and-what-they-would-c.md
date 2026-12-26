---
id: A2-20261226-what-the-five-overnight-carousels-cost-and-what-they-would-c
title: What the five overnight carousels cost, and what they would cost today
area: engine/produce.py
severity: P1
category: measurement
main_commit: 9a825cc6b
status: open
created: 2026-12-26T08:21:54+00:00
updated: 2026-12-26T08:21:54+00:00
revision: 1
---
## Problem
The target is five fresh certified carousels averaging at most 110,000 tokens, 1.5 attempts and $0.20 (raised to $0.23 later on 26 December). The five finished by 09:58 IST on 26 December took 25 attempts, 704,488 tokens and $1.1723: 5.0 attempts, 140,898 tokens and $0.234 each.

## Evidence
Every attempt is in `attempts.csv` (measured, from studio/post-tokens.json). 20 of the 25 were not the last one: 17 failed and 3 ended needing repair.

### What today's engine does with the first answers
Frozen main commit 9a825cc6. Two offline replays, both on actual saved inputs. The review is a stand-in that passes, so neither proves anything about readers.

1. From the first saved facts, plan, slide words and cover answer, with the pictures and clip of the finished post.
2. The first clip each story bought, on its own failed attempt (`builds.csv`).

| Story | Attempts taken | Tokens taken | First answers with the finished pictures and clip | First clip bought | Fewest attempts today |
|---|---|---|---|---|---|
| 14 crore investors | 6 | 118,354 | Runs to the end | Accepted | 1 |
| Scripbox | 2 | 110,025 | Runs to the end | Still refused: 16% of the motion under words, and stray lettering | 2 |
| Pay Commission | 4 | 167,743 | Runs to the end | Refused then for 22% under words; that rule still stands. Not replayed | 2 |
| Baanganga Gold | 4 | 102,614 | Runs to the clip. The finished clip then shows 6% movement against a 6% floor and is refused, just under; the live check had accepted it, so this may come from the replay | Still refused: 35% under words | 2 |
| 16 December close | 9 | 205,752 | Its saved words stop at the slides, before any purchase, on a newer rule: "investors finish below" gives the group the index's own move | Not reached | 2 |

Fewest attempts together: 9, an average of 1.8 against the target of 1.5. If cover words over the moving part are caught before the clip is bought (the learnings thread's open assignment), the three clip stops would be free ones.

### Measured, estimated, unknown
- Measured: the calls each stage needed above, and the receipts of those calls. Up to and including the first paid review the five add up to 392,645 tokens, 78,529 each (74,377 to 83,605).
- Estimated: with a second round of slide words for the 16 December close and one recheck each (about 10,600), 92,000 tokens a story; with two rechecks, 102,000. Three rechecks reach about 113,000.
- Estimated purchases: eight pictures $0.158 and one clip $0.045 is $0.203 a story, and $0.230 on average with a second clip for three of them.
- Unknown: what a live reader would say, whether a new clip is accepted, and whether new slide words pass the newer rule. Since 25 December every first paid look had findings, so 1.8 attempts is a floor and not a forecast.

## Root cause
See `builds.csv` for each of the 17 failed attempts on the frozen commit.

## Reproduction
`replay_story.py <story> <first failed commit> <main commit> out.json good facts` in an offline copy; each failed attempt with `engine/replay_history.py one <build id>`.

## Recommendation
1. Eight pictures and one clip cost $0.203 before any repeat, so the $0.20 average could not be met. The editor raised the target to $0.23 on 26 December; pictures and clip stay as they are.
2. The attempts that remain are decided at the first paid review and at the clip, so effort belongs there.

## Expected improvement
Estimated only: attempts 5.0 to 1.8 at best, upper end unknown; tokens 140,898 to about 92,000 to 102,000; purchases $0.234 to about $0.230, or $0.203 if no clip is bought twice.

## Risks
Saved answers are one sample of what the models say. A fresh answer can be better or worse.

## Offline test results
The 17 failed attempts replayed one by one on the frozen commit (`builds.csv`):
- 5 original stops are gone; two of those builds then run to the end.
- 2 still stop on their own bought clip (Baanganga Gold, Scripbox).
- 2 now stop on another or an earlier words rule, because the old saved words break it.
- 7 stopped at a paid review. Everything else in them runs to the end, but only a new paid look can say whether a reader would still object.
- 1 cannot be tested (a bookkeeping stop, settled by PR 691).

The cover checks changed again after the frozen commit (main 240f8b63), so the two clip results should be read again there.

16 of the 17 agree with Account 1's card at engine d61537ab5; build 002826 is cleared here and "other" there. A runs-to-the-end result uses a stand-in review and is not a statement that a post is ready.

## Related
A1-20261226-catch-paid-stops-with-a-free-check-before-anything-is-bought
