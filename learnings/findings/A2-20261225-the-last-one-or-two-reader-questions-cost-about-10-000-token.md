---
id: A2-20261225-the-last-one-or-two-reader-questions-cost-about-10-000-token
title: The last one or two reader questions cost about 10,000 tokens a look and rarely end
area: engine/cold_read.py, engine/recheck.py, engine/repair_round.py
severity: P1
category: repeated-spend
main_commit: 5d63fd31
status: open
created: 2026-12-25T22:46:33+00:00
updated: 2026-12-25T22:46:33+00:00
revision: 1
---
## Problem
When a review leaves only one or two reader questions, code prints a repaired sentence and buys a new look. The new look usually finds another question, often on the sentence just printed. The post goes round until its attempts run out, and then ends needs-repair with a line that is true and mostly clear.

- **Affected posts:** evening-2026-12-19-v2, evening-2026-12-21-v5, midday-2026-12-17-v2, midday-2026-12-19-v2, midday-2026-12-20-v2, postmarket-2026-12-16-v2.
- **Affected modules:** the reader's part of the review, the recheck, and the rule that any open reader question blocks.
## Evidence
Actual saved ledgers since 25 December, 00:00 IST. I took each paid look that left only one or two reader questions, with a reader score of 4 or 5 and no point from the desk. The next paid look of the same post followed 13 times:

- 129,588 tokens in all, about 10,000 each
- 2 of the 13 passed

Slide 4 of postmarket-2026-12-16-v2 alone has had seven looks after the first, each with another question on it. Its post has used 193,797 tokens in Account 1's count.

Many of these questions say what the reader took the line to mean, and that meaning is right: "I had to guess that 'first half' means the first half of the buyback's running period", "I had to guess it meant demand for Indian bonds", "I had to work out that it simply means Lupin is selling Medquimica".
## Root cause
The reader is asked for everything it had to work out, and every entry blocks alike. "I understood it after a second reading" counts the same as "I cannot tell what this means". A careful reader of a short slide can nearly always find one more such line.
## Reproduction
Read the `review` rows with calls in each post's `steps.jsonl` and apply the filter above. The script is attached.
## Recommendation
Do not skip the review and do not set a fixed number of retries. Split the question by its effect:

1. The reader gives, for each question, the meaning it took, and says whether it was left unable to tell.
2. The desk part of the same call has the verified facts. It marks that meaning right or wrong.
3. A wrong meaning, or none, blocks as today. A right meaning is repaired by code for free and noted, but it does not block and buys no look by itself.

A figure, a date, a company or a misleading line always blocks. First try the rule on the saved reviews, then on two or three normal builds. The owner should decide whether a line that needs a second reading may be published.
## Expected improvement
Upper bound, measured: these 13 looks and 129,588 tokens. Estimate: a part of it, since some questions are real, such as "face value is not explained".
## Risks
- A slide that needs a second reading could be published. This lowers the present standard slightly and is a decision, not a bug fix.
- The same model judges its own guess. A reader can guess right because it knows the subject.
- The filter counts looks by their recorded points. A look bought for other reasons may be among the 13.
## Offline test results
Counting only, on actual saved ledgers. No patch, because the new question needs a paid answer to test.
## Related
E-347, E-394, E-399, E-404, E-405.
