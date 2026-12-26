---
id: A2-20261226-a-finished-carousel-never-says-why-its-story-happened-though
title: A finished carousel never says why its story happened, though its own fact does
area: engine/clear_copy.py (read)
severity: P1
category: editorial-quality
main_commit: 6d0095748ebc8e6bf8444a8e79a2872b961ed21c
status: open
created: 2026-12-26T10:20:28+00:00
updated: 2026-12-26T10:20:28+00:00
revision: 1
---
## Problem
evening-2026-12-19-v2 (Patanjali Foods pauses its ₹965-crore buyback) finished with PASS today. None of its eight slides says why the buyback was paused. The cover's own confirmed fact gives the reason: "citing volatility and a decline in the share price". The first desk review asked for the confirmed reasons in place of "weakness"; the later repairs left no reason at all.

- **Affected posts:** evening-2026-12-19-v2.
- **Affected modules:** `clear_copy.read`; the review in `cold_read.py` accepts it.
## Evidence
Actual saved files: carousel.json, facts.json F01, desk.md and cold-read.json. The last reader wrote under "why": "The slides say only that the company will revisit the buyback's terms, and give no reason for doing so", and scored 4 of 5. Every figure on the slides agrees with its fact.
## Reproduction
`python3 saved_posts.py <repository copy with the patch>`. `lead_reason.py` is the same question with a wider list of reason words and needs no patch.
## Root cause
No free check compares the reason inside a fact with what the slides tell, so a repair can remove it unnoticed. The reader's "why" answer is saved but not judged.
## Recommendation
Apply reason-lost.patch: when the cover's fact gives a reason and no slide carries any of its words, slide 2 gets one line of advice in the fact's words. Do not fail a post on the reader's "why" answer alone: 16 of 37 saved reads say a reason is missing, and most of those stories have none in their lead fact.
For the finished post, one line on slide 2 is enough: the company cited volatility and a fall in its share price.
## Expected improvement
Measured: of 35 saved posts, 3 have a cover fact with a reason; the check names this one and stays silent on the other 34. No token saving is claimed. How often it will fire on new posts is unknown.
## Risks
It is advice, so it can add one line to a repair request. A slide that uses one of the reason's words for something else silences it. A reason that stands only in another fact is not covered.
## Offline test results
New tests on shortened actual words: they pass with the patch, and 965 related tests pass. The patch also applies on #762 and #763 together.
## Related
E-503, A2-20261226-what-the-minor-reader-question-rule-saves-and-the-check-it-m
