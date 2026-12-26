---
id: A2-20261226-what-the-paid-looks-after-the-first-one-were-bought-for-25-a
title: What the paid looks after the first one were bought for, 25 and 26 December
area: engine/cold_read.py
severity: P3
category: repeated-spend
main_commit: 39064728826f7e48fae7db5dff5478a8976106a8
status: open
created: 2026-12-26T11:42:40+00:00
updated: 2026-12-26T12:23:51+00:00
revision: 2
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

The desk's wording is good most of the time: of 136 slides it reworded, 14 (10%) were asked about at the next look. But 8 of the 26 later looks (80,670 tokens) were bought when only its own wording was open. All 8 had a desk PASS, and 7 had a score of 4. The approved minor-question rule (E-503) would accept none of the 8 on main 39064728; see the last section.

### Free checks tried
| Check | Real questions found | Passed text it would send back | Verdict |
|---|---|---|---|
| Groups as onlookers ("shareholders can see …", "matters to investors") | 48 of 505 saved questions, some repeated between files | 13 of 250 sentences | No. E-516 already removes the cause in deep dives, and at most one later look hung on it |
| Fact gives a period, slide gives none | not scored; at most 5 of the 17 questions about time could be of this kind | 6 of 54 slides | No |
| Longer word list for terms | Each missing term was asked about in one post only | not scored | No: the next post brings another term |
| Percentage without "of what" | 2 later looks on PhonePe slide 3 | see its own draft | Already in the set (share-in-its-clause) |

### Would E-503 accept the 8 looks today? No, none (main 39064728)
Replayed with the saved replies through `cold_read.minor_question`, the only part of `reader_accept` that can clear a reader's question. The exports of those moments are not in this checkout, so the audit, picture and export checks of `reader_accept` were not replayed. They could only refuse more.

| Look (UTC) | Desk's answer | Accepted if the desk had answered "minor"? | Word that refuses it |
|---|---|---|---|
| evening-2026-12-24-v2, 26 Dec 04:48 | none | no | "whether" |
| evening-2026-12-24-v4, 26 Dec 08:09 | blocking: base of the 4% missing | no | "does not say" |
| midday-2026-12-19-v3, 26 Dec 04:15 ("brief") | none | **yes** | none |
| midday-2026-12-20-v3, 25 Dec 23:52 | none | no | "does not say" |
| midday-2026-12-25-v4, 26 Dec 01:49 | none | no | "No year or period is" |
| midday-2026-12-26-v7, 26 Dec 10:55 | blocking: direction missing | no, and the score is 3 | "does not say" |
| postmarket-2026-12-16-v2, 25 Dec 22:25 | none | no | "does not say" |
| postmarket-2026-12-16-v2, 25 Dec 22:26 | none | no | "does not say" |

The six missing answers are history: those reviews ran before the desk was asked. All five later reviews with exactly one open question have an answer.

By hand, two of the 8 are minor under Archit's wording: "brief", and the line about what shareholders can see. The other six leave out a base, a period, a direction, a cause or a date. So the most the rule could save here is 2 looks, 19,412 tokens of 80,670, and that needs the desk to answer "minor" and one doubt word to be dropped.

**Can code decide without the desk? No.** With the doubt words alone:
- Labelled set: 0 of 80 serious questions get through, and 14 of 73 minor ones. The word list was tuned on this set.
- 122 questions not in that set: 18 get through, and by my reading 4 of them are serious. They are a "gross profit margin" given in rupees, a rate's fall with no day, level or cause, "sooner" with no comparison, and a "that" with three possible meanings.
Serious questions get through, so there is no draft. The desk's answer has to stay a condition.

**One saved look outside the 8 would be accepted today:** evening-2026-12-18-v2, 26 December 07:33 UTC, "The run lasted nine sessions". The desk called it minor and understood, which matches the fact. The post still bought another look 90 seconds later. That build had the rule. It did not apply because the cover's question from the first review was still open, so two questions stood (E-508 now prevents that cover). The second look was bought on half a correction: the review's new body was refused for the word "capped" and the old line stayed (E-547, pull request 771). That look scored 3, and its desk called the same line blocking, so the desk's answer on one line can change from look to look.

## Reproduction
Run read_looks.py from the repository root, then the other scripts.

## Root cause
The desk writes new lines during a review, and the next look reads them for the first time.

## Recommendation
No patch, and no more work on E-503. Watch on live posts:
1. E-516 on the next new plans: 27 of the 153 questions are of its kind. Every post counted here was planned before it was merged (16:08 IST on 26 December).
2. E-503 on the next review with one open question. Do not count on it for these cases.
3. A line in the desk's request asking it to give the period, the "of what" and the plain meaning in its new wording might lower the 14. It cannot be tested without a paid call, so it is not proposed as a patch.

## Expected improvement
Measured: E-503 accepts none of the 8 later looks. With a desk answer to each it could save 2 at most, 19,412 of 80,670 tokens.

## Risks
None: a record. The labels come from one reader.

## Offline test results
No engine code changed, so no test run. Scripts in benchmarks/: run read_looks.py first, from the repository root; it writes /tmp/first.json, which the others read. lookers.py, terms.py and periods.py also need paths of this workspace. No paid call was made.

## Related
E-503, E-516.
