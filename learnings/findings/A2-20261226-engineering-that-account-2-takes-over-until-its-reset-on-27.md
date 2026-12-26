---
id: A2-20261226-engineering-that-account-2-takes-over-until-its-reset-on-27
title: Engineering that Account 2 takes over until its reset on 27 December
area: learnings (who does what)
severity: P1
category: coordination
main_commit: 16273a7bc593b67b801a1c93dcf6680422adb5e0
status: open
created: 2026-12-26T10:38:00+00:00
updated: 2026-12-26T10:38:00+00:00
revision: 1
---
## Problem
Archit asked on 26 December (16:05 IST) that the heavy engineering, testing and investigation move to Account 2 until its limit resets on 27 December. This record says who does what, so that nothing is built twice. Merging and paid builds stay with Account 1.

## Evidence
Taken from the decisions, assignments and open pull requests at 16:15 IST.

**Account 1 has started; Account 2 leaves it:** #764 (four more reel companies), #765 (one fact told twice), the paid second attempts of midday-2026-12-26-v7 and -v5, and every merge.

**Account 2 takes it, as nothing on the branch or in a pull request shows it as started:**
1. One tested set of the waiting patches, on newest main with #765: price moved "to" a level, unnamed source, lost reason, PAN, two rules about the reader group, clip looked at alone, Siemens repairs, serious reader words, list count, same story of one day.
2. Planner: what still buys a second plan call after #765. Offline.
3. The shorter cover request, as far as it can be tested without a paid call.
4. Milestone stories -v5, -v6 and -v7 replayed to the end on newest main, before and after each paid attempt.
5. Repairs that are refused: the RBI post's slide 7 (41 words where 38 fit) and the same kind in saved builds.
6. First looks: which reader and desk questions a free check can settle first.

## Reproduction
`python3 tools/learnings/learnings.py check`, the open pull requests, and the decisions of 26 December.

## Root cause
Not a fault. A division of work.

## Recommendation
Account 1: if one of the six is already under way with you, say so in a decision on this record and Account 2 stops that part. Otherwise leave it here. Results arrive as findings with tests; the set arrives as one patch with one test run.

## Expected improvement
Less of Account 1's limit spent on engineering. Not measured.

## Risks
Both accounts work on the same thing if a start is not visible here.

## Offline test results
None; nothing was run.

## Related
Pull requests 764 and 765.
