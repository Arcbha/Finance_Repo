---
id: A2-20261227-a-headline-keeps-the-doubt-of-its-fact-with-a-figure-or-with
title: A headline keeps the doubt of its fact, with a figure or without (answers the assignment)
area: engine/claims.py
severity: P1
category: editorial
main_commit: 9363c00d4100eec7be9e5597ee8c4bd7a8a4c9a8
status: open
created: 2026-12-27T01:41:40+00:00
updated: 2026-12-27T01:41:40+00:00
revision: 1
related: A1-20261227-a-headline-states-as-fact-what-its-own-saved-fact-calls-an-e
---
## Problem
A headline told as happening or decided what its saved fact only estimates or proposes. Two paid builds stopped on this in one night.

Affected posts: evening-2026-12-26-v2 (slide 7), midday-2026-12-25-v2 (slides 2 and 5). Modules: engine/claims.py.

## Evidence
Inputs: actual saved words and facts, 1,799 slide versions of 110 posts since 5 December.
- Measured: 5 different headlines are named. Main names none of them.
- Measured: all five tell as settled what the fact does not. Four are the two posts above; the fifth is "Domestic cell capacity rises to 90 GW" (midday-2026-12-20), a JM Financial forecast.
- Measured: the reviews asked about slide 7 of gold loans and slide 5 of Sebi. No saved review asked about Sebi's slide 2 or the 90 GW line.
- Measured: no false alarm among the five. The 21 certified posts get no new finding.
- Synthetic: the doubt word was taken out of 36 saved headlines; 20 are named. Most of the other 16 are broken sentences or have no doubt in the saved fact.

## Root cause
`claims.forecast` looked only for a printed figure, and one hedge word anywhere on the slide cleared the whole slide.

## Reproduction
`pytest engine/test_unsettled_headline.py`.

## Recommendation
Merge pull request 805.
1. The headline answers for itself, part by part. A "weighs" about something else does not clear "as retail credit growth slows".
2. Its subject and move are matched with the clause of the fact that carries the doubt. A part the fact is sure of passes.
3. Code words it where it can ("may slow", "proposes"), with no call. Elsewhere the message names the source's word.
4. "predictable" no longer counts as a prediction, and "its proposed IPO" does not forbid the IPO's size in a headline.
It blocks, as the rule did before, because no certified post is named.

## Expected improvement
Estimated: neither build would have stopped on this point; both had other points in some of their reviews. Unknown: how often fresh stories do this. Five headlines in 110 posts is rare.

## Risks
A headline in quite other words than its fact is not seen. "faces slower growth" passes on purpose: no review objected to it. A wrong alarm at the plan would cost a second planner call; none was found.

## Offline test results
2,583 passed, 10 skipped, full suite; 34 tests in the two claims files. Replays: 306 cases and 17 faults pass. Sessions: 10 of 11. postmarket-2026-12-21-v2 (slide 6, 55 words, limit 50) fails the same way on main without this change.

## Related
A1-20261227-a-headline-states-as-fact-what-its-own-saved-fact-calls-an-e; pull request 805; E-593.
