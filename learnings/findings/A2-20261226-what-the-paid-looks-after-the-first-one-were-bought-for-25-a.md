---
id: A2-20261226-what-the-paid-looks-after-the-first-one-were-bought-for-25-a
title: What the paid looks after the first one were bought for, 25 and 26 December
area: engine/cold_read.py
severity: P3
category: repeated-spend
main_commit: 4e46695e601298fb129f169a15f768bde400da22
status: open
created: 2026-12-26T11:42:40+00:00
updated: 2026-12-26T11:42:40+00:00
revision: 1
---
## Problem
A record, not a patch. No free check tested here qualifies. The largest single cause of a later look is new wording written by the review itself.

- **Affected posts:** 21 posts reviewed since 25 December.
- **Affected modules:** `cold_read`, `reader_accept`, the desk's request.

## Evidence
Actual saved replies in `.paid-calls.json` on main 30f035b8: 21 posts, first look from 00:00 IST on 25 December. Lines are matched by shared words (80%), so the counts by origin can be off by one or two. The kinds were labelled by hand by one reader. The combined set was read for its rules and word list; the slides as they stood before each review are not saved, so its checks could not be run on them.

### First looks: 153 questions, no first look passed
| Kind | Questions |
|---|---|
| A missing fact, period, base or "of what" | 38 |
| A term not explained | 30 |
| A sentence bent to name shareholders, buyers or watchers | 27 |
| Something referred to before it was told | 21 |
| Awkward wording | 18 |
| Jump from the slide before | 8 |
| Follow line out of nowhere | 5 |
| Two slides disagree | 5 |
| Picture | 1 |

With about eight questions a post over several kinds, closing one kind would not have made any of these first looks pass.

### Later looks: 26 bought, 273,368 tokens
These are rechecks after an earlier recheck of the same post; some came from a new build, not from an open question. The 42 reader questions in the rechecks came from:

| Origin of the questioned line | Questions |
|---|---|
| New wording written by the review's desk | 14 |
| Asked before and still open | 9 |
| Origin not found | 8 |
| Picture, or too short to match | 4 |
| New wording from the repair's second writer call | 3 |
| Cover words | 2 |
| First slide writer | 2 |

The desk's wording is good most of the time: of 136 slides it reworded, 14 (10%) were asked about at the next look. But 8 of the 26 later looks (80,670 tokens) were bought when only its own wording was open. All 8 had a desk PASS, and 7 had a score of 4. The approved minor-question rule (E-503) is aimed at exactly this case. Six of the 8 carry no desk answer to its question; in the other two the desk said "blocking".

### Free checks tried
| Check | Real questions found | Passed text it would send back | Verdict |
|---|---|---|---|
| Groups as onlookers ("shareholders can see …", "matters to investors") | 48 of 505 saved questions, some repeated between files | 13 of 250 sentences | No. E-516 already removes the cause in deep dives, and at most one later look hung on it |
| Fact gives a period, slide gives none | not scored; at most 5 of the 17 questions about time could be of this kind | 6 of 54 slides | No |
| Longer word list for terms | Each missing term was asked about in one post only | not scored | No: the next post brings another term |
| Percentage without "of what" | 2 later looks on PhonePe slide 3 | see its own draft | Already in the set (share-in-its-clause) |

## Reproduction
Run read_looks.py from the repository root, then the other scripts.

## Root cause
The desk writes new lines during a review, and the next look reads them for the first time.

## Recommendation
No patch. Watch three things on live posts:
1. E-516 on the next new plans: 27 of the 153 questions are of its kind. Every post counted here was planned before it was merged (16:08 IST on 26 December).
2. E-503 on the next review with one open question on the desk's own wording.
3. A line in the desk's request asking it to give the period, the "of what" and the plain meaning in its new wording might lower the 14. It cannot be tested without a paid call, so it is not proposed as a patch.

## Expected improvement
Measured: 8 later looks, 80,670 tokens, hung only on the desk's own wording. How many of them E-503 now prevents is unknown.

## Risks
None: a record. The labels come from one reader.

## Offline test results
No engine code changed, so no test run. Scripts in benchmarks/: run read_looks.py first, from the repository root; it writes /tmp/first.json, which the others read. lookers.py, terms.py and periods.py also need paths of this workspace. No paid call was made.

## Related
E-503, E-516.
