---
id: A2-20261226-one-unnamed-person-s-word-is-told-as-a-settled-rbi-plan
title: One unnamed person's word is told as a settled RBI plan
area: engine/clear_copy.py (one)
severity: P1
category: financial-accuracy
main_commit: 040b018b2d363b4dc52dd50080c5e3a8edbb9bc7
status: open
created: 2026-12-26T10:31:20+00:00
updated: 2026-12-26T10:31:20+00:00
revision: 1
---
## Problem
evening-2026-12-21-v5 slide 7 says "The RBI plans to favour these VRR loans over its other cash tools". The fact is what "a person familiar with the central bank's thinking said". Slide 3 rests on "three treasury officials" and does not say so either. The desk caught slide 7 only on its latest look, after eight attempts; the earlier looks passed it. The post is back to needs-repair, not published.

- **Affected posts:** evening-2026-12-21-v5 slides 3 and 7.
- **Affected modules:** `clear_copy.one`.
## Evidence
Actual saved facts F04 and F06, carousel.json, desk.md. Today's run cost 14,284 review tokens and three small repairs (1,226).
What happened: the one line the reader had asked about was reworded by hand under E-503. The reader then questioned the new wording twice, scored 3, and the desk asked for the attribution. Its own replacement line was refused by code ("will prioritise" where the fact says "plans to"), and the repair wrote 41 words where 38 fit. The new headline and dek went in; the body stayed.
## Reproduction
`python3 unnamed_posts.py <repository copy with the patch>`.
## Root cause
No free check compares who said it. The slide words call drops the source of a fact to save words, and nothing asks for it back.
## Recommendation
1. Apply unnamed-source.patch: advice, asked while the words are written, when a fact rests on unnamed people and the slide does not pass that on.
2. For this post, this body fits (36 words with headline and dek) and opens no new finding in the free checks: "A person familiar with the RBI's thinking said it plans to use these VRR loans before other cash tools."
3. Write a hand-made line for E-503 through the free checks before a paid look sees it.
## Expected improvement
Measured: on 35 saved posts it names these two slides and nothing else. If the line had been right at the writing stage, this look would have had one reason less to fail; whether it would have passed is unknown.
## Risks
Advice only. The words "reported", "said" or "officials told" silence it wherever they stand on the slide.
## Offline test results
New tests on the actual fact and lines pass with the patch; 979 related tests pass. 3 cover tests fail with and without the patch in my copy, which has no font files.
## Related
E-503, E-522, A2-20261226-what-the-minor-reader-question-rule-saves-and-the-check-it-m
