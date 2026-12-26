---
id: A2-20261226-right-sentences-the-paid-review-wrote-were-refused-by-checks
title: Right sentences the paid review wrote were refused by checks that misread them
area: engine/repair_round.py
severity: P2
category: repeated-spend
main_commit: bc8f9aa2b3a488017782912a2e52e1e954bb0594
status: open
created: 2026-12-26T13:23:39+00:00
updated: 2026-12-26T13:23:39+00:00
revision: 1
---
## Problem
Affected posts: evening-2026-12-18-v2, evening-2026-12-21-v4, midday-2026-12-17-v3, evening-2026-12-25-v2, midday-2026-12-20-v2. Modules: carousel, editorial, repair, claims, repair_round.

153 slides carry finished words written by the review's desk since 25 December (21 posts, 46 looks). On main f3a3b66d with pull request 771, 13 of them are still refused in whole or in part. Five refusals are wrong and this patch ends them. The other eight are right, or a matter of length.

**What it is worth:** only one of the five (evening-2026-12-18-v2 slide 3) was followed at once by a look that asked about the old line. That look scored 4 with the desk's PASS and had only this line open, but the cover's question was still open too, so it is unknown whether a look would have been saved. Do not count a saving yet. So most of the wrong refusals had already been fixed: this vein is nearly worked out.

## Evidence
The 13 refusals.
"Asked again" means the next look asked about the same slide.

| Post, slide, look (UTC) | Check that refused it | Next look | Asked again | Judgement |
|---|---|---|---|---|
| evening-2026-12-18-v2, 3, 26 Dec 07:31 | "% of what?" on "gaining over 18%" | 2 min later | yes | **wrong, fixed** |
| evening-2026-12-21-v4, 7, 25 Dec 13:42 | sum given to another name: three + three IPOs "together seeking ₹4,089 crore" | yes | no | **wrong, fixed** |
| midday-2026-12-17-v3, 3, 26 Dec 07:58 | ends on "of that", one sum above it | none | | **wrong, fixed** |
| evening-2026-12-25-v2, 5, 25 Dec 23:35 (table only) | 2 rows for 3: the row of words moved to the line above | none | | **wrong, fixed** |
| midday-2026-12-20-v2, 2, 25 Dec 10:23 (second line only) | "adds a negation": "cash-free" said as "without its cash" | yes | no | **wrong, fixed** |
| evening-2026-12-24-v2, 3, 26 Dec 02:03 | "that part nearly doubled, to 18.45%": % of what | yes | yes | right |
| evening-2026-12-24-v4, 7, 26 Dec 05:29 (second line only) | "They pay extra for that." | yes | yes | right |
| midday-2026-12-19-v2, 3, 25 Dec 03:56 (second line only) | 33% since listing, the fact says this year | yes | no | right |
| midday-2026-12-19-v2, 5, 25 Dec 16:48 | a line that failed nine times is not explained again | none | | right |
| midday-2026-12-19-v3, 4, 26 Dec 00:17 | 0.3% in the headline and the body | yes | no | right |
| midday-2026-12-25-v4, 5, 26 Dec 01:49 | 29 words where 25 fit | yes | no | length |
| midday-2026-12-26-v7, 2, 26 Dec 10:49 | % of what, and the price in two lines | 2 min later | yes | right: the article gives no direction |
| midday-2026-12-26-v7, 2, 26 Dec 10:52 | 0.61% has no confirmed fact | 2 min later | yes | right since undirected-move |

## Root cause
Five checks each read one ordinary wording as a fault: a verb form, "of that", "-free", a joint sum and a moved table row.

## Recommendation
The patch.
patch/paid-words-kept.patch, five small changes:
1. `carousel.MOVED` knows "gaining, rising, falling, losing …" before a percentage, as it knows "gained".
2. `editorial.referent_issues`: "₹26,300 crore of that" stands when exactly one sum in that currency is told above it on the slide.
3. `repair.meaning_problem`: "cash-free" and "without its cash" are the same statement. Any other "without" or "not" beside a figure is still refused.
4. `claims.owner`: a sum of several, counted by the line itself ("three … IPOs …, together seeking"), is not the heading's company's.
5. `repair_round.rows_kept`: the review may leave out a table row without a figure when its term stands in the second line. No figure may go.

It fits with pull request 771 and applies without it.

## Inputs and limits
Actual saved reviews and slides. For each look the slides are the saved version, or the replayed version of the round before, that holds most of the lines the reader quoted. For four first looks no earlier version was committed (evening-2026-12-18-v2, midday-2026-12-17-v3, midday-2026-12-19-v3, midday-2026-12-24-v3), so the version after the round stands in, and the fields already corrected in it could not be tested again. 25 of the 153 slides were already as the desk wrote them. Two "empty answer" lines are of that kind and are not counted as refusals.

## Must stay refused
- engine/test_paid_words_kept.py holds the saved line and the lines each check must still refuse.
- 845 saved slides through the three changed page checks: 1,112 findings before and after, none different.
- 1,207 synthetic errors put into saved slides (right-figure-wrong-word/benchmarks/changed_slides.py): the same result for every one, before and after.

## Offline test results
Main f3a3b66d with pull request 771 and this patch: 2,308 passed, 0 failed, 10 skipped. The replay of saved sessions was not run. No paid call was made.

## Reproduction
In a disposable checkout: benchmarks/read_looks.py, then replay_desk_words.py out.json (it swaps post folders). It needs the history since 24 December.

## Expected improvement
Measured: 5 of 13 refusals end. No saved look or token is counted; whether a look would have been saved is unknown.

## Risks
Each check gives way in one more case. The neighbours that must stay refused are in the test.

## Related
E-505, E-543, E-547.

## Pull request
In https://github.com/Arcbha/Finance_Repo/pull/771 as E-548. Full suite with the whole pull request, on main bc8f9aa2: 2,411 passed, 3 skipped, 0 failed. Replays: cases 276 of 276, faults 17 of 17. The one saved session that fails (postmarket-2026-12-21-v2) also fails without it.
