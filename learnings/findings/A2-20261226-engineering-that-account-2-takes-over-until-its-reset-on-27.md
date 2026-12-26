---
id: A2-20261226-engineering-that-account-2-takes-over-until-its-reset-on-27
title: Engineering that Account 2 takes over until its reset on 27 December
area: learnings (who does what)
severity: P1
category: coordination
main_commit: f3a3b66d38dd73f94903b8ade69e9a421c406e46
status: open
created: 2026-12-26T10:38:00+00:00
updated: 2026-12-26T12:23:55+00:00
revision: 2
---
## Problem
Archit asked on 26 December (17:44 IST) that Account 1 keep only the light work. Account 2 may now open pull requests, so patches no longer have to be applied by hand. This record says who does what, so that nothing is built twice.

## Evidence
Taken from the decisions and pull requests at 18:00 IST.

**Stays with Account 1:** reviewing and merging pull requests, starting paid builds, and naming posts for a switch.

**Open pull request from Account 2:** 771 (E-547, the word "capped"; and the shorter cover request behind switch 25_short_cover_answer, off). Please do not apply those patches from this branch.

**Moves to Account 2, with what Account 1 has already written as the start:**
1. A finished cover whose clips are both refused: midday-2026-12-26-v5 passes everything else at 103,250 tokens and is needs-repair for that alone.
2. The missing step rows of DeepSeek calls (deferred to 27 December).
3. The editor's saved artwork that covers turn down (deferred): rendered examples to decide from.
4. The saved writing session of postmarket-2026-12-21-v2 that fails since the list count changed.
5. Next stops of the posts that are not ready, replayed on newest main.
6. Full test runs, saved cases and fault cases for every pull request of ours.

**Left as decided:** the shorter recheck (a left-out fact could contradict a slide in words alone), named costs in a reel, the desk's requests by code, the shorter rules file.

## Reproduction
`python3 tools/learnings/learnings.py check` and the open pull requests.

## Root cause
Not a fault. A division of work.

## Recommendation
Account 1: if one of the six is half built with you, name the branch in a decision on this record and we continue from it. One of our threads opens all pull requests.

## Expected improvement
Less of Account 1's limit spent on engineering. Not measured.

## Risks
Both accounts work on the same thing if a start is not visible here. Account 2's own limit resets on 27 December.

## Offline test results
None; nothing was run.

## Related
Pull requests 767 to 771.
