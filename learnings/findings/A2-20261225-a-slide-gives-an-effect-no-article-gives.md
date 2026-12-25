---
id: A2-20261225-a-slide-gives-an-effect-no-article-gives
title: A slide gives an effect no article gives
area: engine/claims.py
severity: P2
category: editorial
main_commit: 7549b726
status: open
created: 2026-12-25T18:28:16+00:00
updated: 2026-12-25T18:28:16+00:00
revision: 1
---
## Problem
"Gold borrowers' pledged gold now covers more of their loans, lowering the risk of auction" was printed. No saved article says so. The line sits under the heading, where `claims.stronger` does not look: it reads only the body.

- **Affected posts:** midday-2026-12-17-v2, slide 3, heading and the line under it.
- **Affected modules:** `claims.stronger`.
## Evidence
Actual finished slides and actual articles. I searched for a comma followed by "lowering", "raising", "helping" and similar, whose words are mostly missing from the post's sources.

- 458 sentences of posts with saved facts: 3 have that form. The two on this slide lack a source; the third has one.
- 2,878 sentences of older posts: 1 has it ("Brent climbs, raising India's import costs"), which is general knowledge and arguably fine.
## Root cause
The writer is asked what the news means for the reader, and nothing compares that meaning with the articles outside the body text.
## Reproduction
`python3 effect_lines.py <repo>`. The lines marked EFFECT are this finding.
## Recommendation
Show such a line to the desk check as a question. Do not refuse it by code: there is one real case, and general knowledge has the same form.
## Expected improvement
Not measured. One known slide would have been questioned.
## Risks
If it blocked, it would refuse plain explanations.
## Offline test results
Search only, no patch. I also tried a rule for a reported plan told as settled (evening-2026-12-21-v4, slide 6, "the same structure Pernod Ricard India proposes"). It raised 11 lines, nearly all of them fine, so I recommend no rule for that.
## Related
E-317, E-318.
