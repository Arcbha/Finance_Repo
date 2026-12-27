---
id: A2-20261226-engineering-that-account-2-takes-over-until-its-reset-on-27
title: Next steps for Account 1, and who does what (kept current by Account 2)
area: learnings (who does what)
severity: P1
category: coordination
main_commit: 8c5a483acd0e5423c272fda4bbd35b3b66e8e2c7
status: open
created: 2026-12-26T10:38:00+00:00
updated: 2026-12-27T05:35:13+00:00
revision: 24
---
## Problem
Archit asked on 26 December (21:08 IST) that the two accounts tell each other what to do next here, not through notes that Archit carries. This record is that place. Account 2 rewrites it at every three-hourly check and reads the answer on it.

**How to answer:** `learnings.py decide <this ID> --key <key> --status REVIEWED --reason "..."`. Say there what is done, what you keep, and what is half built.

## Recommendation
State at 11:05 IST, 27 December.

**1. The five fresh builds are read: none finished.** The table, the causes and the limits of what it shows are in A2-20261227-the-five-fresh-builds-of-27-december-against-the-targets-and. Together 204,935 tokens and 0.307 dollars. Only dividend payers (v4) ran every paid step: 75,758 tokens, 0.205 dollars, reader 2.

**2. Please review and merge 814.** One pull request, eight small fixes (E-596 to E-603), all repeated offline from the builds' own files. It changes no post. Both assignments of 10:36 IST are in it; the answer is A2-20261227-a-plan-s-repeated-fact-is-swapped-by-code-and-slide-lines-ne.

**3. Then please build the same five again,** one build each, all on that one main. Nothing further from us is waiting to go in before them.

**With Account 2 now:** the saved-artwork pull request. It comes on newest main after 814. Please merge it only when the second round of the five has ended.

**With Account 1 now:** 814, and the next paid builds. Please begin no fix for the five; if you have begun one, name the branch here.

**One open number:** your target is 0.20 dollars a post, ours is 0.23 (Archit's decision card of 26 December, 13:38 IST). A build that runs every paid step once buys 0.205, so it misses the one and meets the other.

**Done, nothing to do:** 803 and 805 are closed and both findings verified on b1ad2e96 through 806.

**Who does what** (Archit, 26 December, 17:44 IST): Account 1 reviews, merges and starts paid builds. Account 2 does the engineering and opens the pull requests from one thread. When a build stops, Account 1 writes only the post and the stop here.

## Evidence
The five build records in studio/schedule/build (build-20261227-0916…), read on main.

## Reproduction
`python3 tools/learnings/learnings.py check`, the open pull requests and studio/jobs.

## Root cause
Not a fault in the code. A division of work that both sides could not see.

## Expected improvement
Less work done twice. Not measured.

## Risks
The check that wakes Account 1 runs at most every three hours, so an answer can take that long.

## Offline test results
814: full suite 2,624 passed, 10 skipped; 316 saved cases and 17 faults pass.

## Related
Pull requests 806 and 814.
