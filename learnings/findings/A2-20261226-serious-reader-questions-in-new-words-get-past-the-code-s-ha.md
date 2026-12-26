---
id: A2-20261226-serious-reader-questions-in-new-words-get-past-the-code-s-ha
title: Serious reader questions in new words get past the code's half of the minor-question rule
area: engine/cold_read.py
severity: P1
category: quality
main_commit: ceb7d5185672b05d2c08330085e7eb61beb2a059
status: open
created: 2026-12-26T08:22:34+00:00
updated: 2026-12-26T08:22:34+00:00
revision: 1
related: A2-20261226-what-the-minor-reader-question-rule-saves-and-the-check-it-m
---
## Problem
Since E-503 one minor reader question may stay on a ready post when the desk calls it minor and code finds no serious word in it. Code knows the wording of the saved questions, but not other wording.

## Evidence
- **Synthetic:** 24 serious questions made up in other words, such as "This figure differs from the one two slides earlier" and "I can't tell what this is a share of". Code stops 0 of 24, so only the desk's own answer protects the post.
- **Actual saved questions:** all 80 serious ones and all 6 about pictures are stopped. The word list was written with these at hand.
- **Not yet seen live:** none of the 88 saved reviews holds the desk's new answer.

## Reproduction
Run other_words.py and merged_rule.py from the repository root.

## Root cause
One slip: the pattern matches "couldn't" but not "can't". Words for figures that differ, sums that don't add up, missing periods and overstatement are missing.

## Recommendation
Apply reader-doubt-words.patch, and read the first live review that uses the rule by hand.

## Expected improvement
Fewer unclear posts called ready. The saving of the rule itself was put too high in the earlier finding: with the merged code it is at most 26,394 tokens on saved reviews, not 41,375, and nothing if the desk names the missing face value on midday-2026-12-19-v2.

## Risks
13 of 73 minor questions still pass, where 15 did, so two more looks could be bought.

## Offline test results
With the patch code stops 23 of the 24 synthetic questions, which were used to write it, and still all 80 serious ones. 35 tests of the two files pass.
