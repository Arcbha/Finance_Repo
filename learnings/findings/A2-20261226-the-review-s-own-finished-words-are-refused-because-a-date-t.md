---
id: A2-20261226-the-review-s-own-finished-words-are-refused-because-a-date-t
title: The review's own finished words are refused, because a date told twice on one slide had to vanish
area: engine/repair_round.py, engine/clear_copy.py, engine/editorial.py, studio/glossary.json
severity: P1
category: repeated-spend
main_commit: 8616de87d55a6e2db592abb26aa82e418586e616
status: open
created: 2026-12-26T15:45:56+00:00
updated: 2026-12-26T15:45:56+00:00
revision: 1
---
## Problem
midday-2026-12-25-v2 (Sebi's trading curbs) failed its first paid review, reader 2 of 5. The review wrote finished words for slides 2 to 6. Code printed those for 3, 4 and 5 and refused 2 and 6. The writer model was then asked for both: its slide 2 lost the start date and kept the jargon, its slide 6 was refused twice.

## Evidence
Actual saved slides, review and answers of build-20261226-173006.
- Slides 2 and 6 told one date twice on the same slide. The finding said "remove it here", so any answer that kept the date once was refused with "the figure is still there: 1, 2027".
- Two orders about pictures ("Replace the dusk glass towers with …", "Replace the foreign-looking bell ceremony and flags with …") do not contain the word picture. They went to the writer. The one for slide 5 was then struck off as done when the words changed.
- Slide 2's jargon came from our own free check. The writer's first line was "The window closures for other unpublished price-sensitive information would trigger the block." Code asked for a cause and quoted "Sebi proposed a phased rollout of the extended framework after index constituents", which is the news again and no cause. The second line is the one the reader could not follow.
- Slide 6 first said "The next 1,000 companies". Code refused it as the figure of slide 2, "1,000 companies", which is another group. The writer changed it to "the next batch", and the reader asked who is in it.

## Root cause
A repeat inside one slide was handled like a repeat across two. A date was read as the figures "1" and "2027". Picture orders were recognised only by the word picture. A why that opens with "X proposed, announced, approved or declared" counted as a cause. A count was compared without the word next before it.

## Reproduction
From the repository root: benchmarks/replay_review_words.py for the review round, benchmarks/replay_slide_words.py for the slide words. Both need commit 2c746de3c fetched and restore the files they change.

## Recommendation
Apply the patch.
1. A figure told twice on one slide keeps one telling. "start on October 1, 2027" under a headline with that date becomes "start on that date". An answer that tells it twice is still refused.
2. A headline's count leaves the dek when both speak of the same group.
3. An order to swap something that stands in the slide's picture brief, and not in its words, goes to the picture.
4. An announcement without a purpose is background, not a cause.
5. "The next 1,000" is not the figure of "the top 1,000".
6. Five terms get plain words: UPSI, trading window, benchmark indices, index constituents, designated persons. "The clock runs" and "wider net" join the figures of speech.

## Expected improvement
Measured on the saved review: all five rewrites are printed with no writer call (the paid round made two, 2,132 tokens). Both picture orders reach the picture step.
Measured on the saved first answers: in the replay slides 2 and 6 keep their clearer first lines. A live writer would now be asked other questions about them, so its answer is unknown.
Measured on 146 saved causes: 10 are announcements and become background. All 10 were read; none explains its fact.
Not measured: whether the reader would pass the post. A new review has to be paid for that.

## Could a free check have caught it before the review?
Partly. Code flagged UPSI before the review, but this check does not stop a post. It did not know the other terms. With the patch it also flags benchmark indices and both figures of speech in the first answers. It still cannot see "the block" or "the circular" used before they are introduced, or slide 5's tangled quarter rule.
A stricter rule was tried on the saved reviews and is not in the patch: refuse a rewrite that still prints the term the reader named. In four cases with a later review, the reader raised the term again once and let it stand three times. That is too little to refuse on.

## What the saved slides say now
- Slides 3, 4 and 5 answer the lines the reader quoted.
- Slide 2 does not. It prints "extended framework", "benchmark indices", "PANs at the securities level" and "UPSI events", and no start date. Put the review's words back before the next paid run: dek "These are the top listed companies outside benchmark indices, meaning the main market indices." body "Sebi proposes wider trading pauses for their covered staff and relatives from July 1, 2027."
- Slide 6 does not. The review's words fit with this patch, but they still do not say who the next batch is. F05 does: the next 1,000 companies.
- The post is also held by its cover clip: the subject passes behind 34% of the words, where 18% is allowed.

## Risks
A picture order now buys a new picture where it bought two writer calls before. An announcement that does explain something, without a purpose word, is no longer asked for on the slide; it stays in the fact's background.

## Offline test results
9 new tests pass. One existing test (test_a_figure_only_the_headline_prints_stays_there) asked for the old finding and now asks that one telling stays. Full suite on main 7446ee91b with the commits of pull request 773: 2,422 passed, 3 skipped, 0 failed.

## Related
E-375, E-399, E-201, E-316.

## Pull request
https://github.com/Arcbha/Finance_Repo/pull/779 as E-564, on main 8616de87. 2,443 passed, 3 skipped, 0 failed; cases 279 of 279 and faults 17 of 17 were run just before main took 775 and 776.
