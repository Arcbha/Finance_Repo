---
id: A2-20261226-a-share-told-below-its-last-close-is-refused-as-lower-becaus
title: A share told below its last close is refused as lower because the reason mentions a rally
area: engine/meaning_words.py (swapped)
severity: P1
category: reliability
main_commit: 89bb182b
status: open
created: 2026-12-26T04:10:42+00:00
updated: 2026-12-26T04:10:42+00:00
revision: 1
---
## Problem
The Bosch post (midday-2026-12-24-v2) stopped at its plan at 09:32 IST on 26 December on one correct headline: "Bosch Limited shares open lower at ₹3,075". The refusal reads: “lower” where its source says “rally”.

- **Affected post:** midday-2026-12-24-v2, slide 6.
- **Affected module:** `meaning_words.swapped`, the check that compares directions with the source.
## Evidence
Actual saved files. Fact F01 says the shares "opened with a downside gap at ₹3,075 … over 9% below the previous day's close of ₹3,270". Its reason says "profit-booking after a post-adjustment rally". Two planner calls, 11,334 and 7,583 tokens, ended on this single line.
## Root cause
The check knows "fell", "down" and "lower" as words for a fall, but not "below the previous close" or "downside gap". The only direction word it found was "rally", in the reason, so it took the source for a rise.
## Reproduction
Run `swapped` with that heading, F01 and its reason, `slide=True, head=True`: it returns the refusal. The attached test holds the saved text.
## Recommendation
Patch attached: "below the previous (prior, last) close", "downside gap" and "gap down" count as a fall; "above …", "upside gap" and "gap up" count as a rise. A level that is no close ("below ₹3,400") still tells no direction.
## Expected improvement
Measured: the saved plan's only blocking problem is gone. Estimate: a repeat plan of about 11,000 to 19,000 tokens avoided for this post.
## Risks
Small. A fact holding both directions accepts either word, as it does today. That older gap stays open: with "rally" in the reason, "Bosch rose" passes this check now and would still pass.
## Offline test results
Actual inputs: 704 lines of 27 saved posts against the facts they cite: 6 refused before, 5 after; the one change is the Bosch headline. Three new tests: saved fact plus synthetic opposites, which stay refused. Whole suite in a copy of main da8966ae with this and the other patch of this hour: 2,045 passed, 3 failed; two need git history, which the copy lacks, and the third, a cover-spacing test, fails there without the patches too.
## Related
None found for this check on the branch.
