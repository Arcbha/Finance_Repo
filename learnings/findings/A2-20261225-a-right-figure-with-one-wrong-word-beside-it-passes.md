---
id: A2-20261225-a-right-figure-with-one-wrong-word-beside-it-passes
title: A right figure with one wrong word beside it passes
area: engine/fact_pack.py
severity: P1
category: financial accuracy
main_commit: 7549b726
status: open
created: 2026-12-25T18:28:03+00:00
updated: 2026-12-25T18:28:03+00:00
revision: 1
---
## Problem
The fact check and the slide check compare figures. A line that keeps the figure and changes the word beside it often passes: "net profit" for "revenue", "October" for "November", "Monday" for "Tuesday", a "fourth" losing session for a "third", "₹3,400 lakh" for "₹3,400 crore".

- **Affected posts:** none known. No finished slide or saved fact I checked has such an error. P1 and not P0 for that reason. The gap is open for every news carousel.
- **Affected modules:** `fact_pack.check`, `claims.slide`.
## Evidence
**Inputs.** Actual saved facts, articles and finished slides. The errors are synthetic: one detail of a true line is changed and everything else is kept. A few changed lines are still true or odd, so read the counts as a comparison, not as an error rate.

Facts of 16 posts, checked against their own saved articles:

| Changed detail | Wrong lines | Accepted before | Accepted after |
|---|---|---|---|
| wrong direction | 79 | 33 | 24 |
| wrong measure | 30 | 28 | 19 |
| a plan or estimate told as settled | 25 | 20 | 12 |
| wrong year | 56 | 18 | 9 |
| wrong count in words | 22 | 18 | 9 |
| wrong month | 62 | 16 | 4 |
| wrong figure | 301 | 16 | 15 |
| wrong comparison base | 13 | 13 | 8 |
| wrong day of the month | 92 | 9 | 9 |
| wrong unit or currency | 112 | 9 | 3 |
| wrong weekday | 19 | 6 | 0 |
| wrong company | 13 | 5 | 5 |
| wrong financial year | 12 | 4 | 4 |
| wrong quarter | 2 | 1 | 1 |
| **Total** | 838 | 196 | 122 |

Slides (95 finished slides, through the whole of `slide_build.check_all`):

| Changed detail | Wrong lines | Accepted before | Accepted after |
|---|---|---|---|
| wrong direction | 103 | 75 | 55 |
| wrong month | 60 | 59 | 23 |
| a plan or estimate told as settled | 36 | 35 | 31 |
| wrong unit or currency | 88 | 33 | 2 |
| wrong count in words | 21 | 20 | 12 |
| wrong measure | 23 | 17 | 8 |
| wrong weekday | 16 | 16 | 6 |
| wrong figure | 199 | 2 | 2 |
| wrong day of the month | 41 | 2 | 1 |
| wrong year | 12 | 2 | 2 |
| wrong comparison base | 2 | 2 | 2 |
| wrong financial year | 2 | 0 | 0 |
| wrong quarter | 1 | 0 | 0 |
| **Total** | 604 | 263 | 144 |

Figures themselves are well guarded: 2 of 199 wrong figures passed on slides.
## Root cause
Each figure is matched by number, unit, sign and owner. The words that say what it measures, over which period, for which month, and how sure it is are not compared with the source.
## Reproduction
From this record's `benchmarks` folder: `python3 changed_facts.py <repo> facts.json`, then `python3 changed_slides.py <repo> slides.json`. About 80 seconds together, no paid call. The regression test is `test_a2_meaning_words.py`; copy it to `engine/` and run it with pytest.
## Recommendation
Add `engine/meaning_words.py` (in the patch) and call it from both checks. It holds short lists of opposites. It refuses a word only when the source says the opposite and never says the word itself. When a source has both words, or neither, it says nothing. A fact is compared with the sentences that print its figures. A slide is compared with the facts it cites. A sentence on a slide without a figure is not held to the lists of opposites, because it may explain something. It also checks that a weekday and its date agree.
## Expected improvement
**Measured offline:** changed facts accepted fall from 196 to 122 of 838. Changed slide lines accepted fall from 263 to 144 of 604. The clearest gains are units (33 to 2 on slides), months (59 to 23) and weekdays (16 to 6).
**Not measured:** how often a real writer makes these errors, and any token saving.
## Risks
- **A true line refused.** On true lines: 0 of 131 saved facts, 0 of 332 slide fields of posts with facts, and 1 of 342 fields of 17 older posts. That one names September, which its fact line does not give. The first version refused 18 of those 342. I corrected the general causes using them, so they are no longer an unseen sample. Watch the first live posts.
- A held fact can leave a thin story one fact short. The reason is stored as `word_not_in_source` with the two words, so it is easy to count.
- Still open after the patch: about half of the changed lines, mostly directions and "could" told as "will" where the source uses both words, and day and owner errors. Owner errors belong to the separate finding on capitalised words.
## Offline test results
With this patch and the "will still" patch together, all 155 existing test files and the two new ones pass: 1,722 tests. The new file cannot run without the patch, because it imports the new module. Its true and wrong lines are synthetic, in the shape of saved ones.
## Related
E-291, E-298, E-320, E-324. Separate from "The figure check takes a nearby capitalised word as the owner". The bond explanation finding is a different fault.
