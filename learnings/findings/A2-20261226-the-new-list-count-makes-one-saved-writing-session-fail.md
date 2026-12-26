---
id: A2-20261226-the-new-list-count-makes-one-saved-writing-session-fail
title: The new list count makes one saved writing session fail
area: engine/slide_build.py
severity: P2
main_commit: 11d90132
status: open
created: 2026-12-26T08:22:08+00:00
updated: 2026-12-26T08:22:08+00:00
revision: 1
---
## Problem
Since E-505 the words stage counts a list before pictures are bought. One saved session that finished before now ends with a slide over its word limit.

- **Affected posts:** postmarket-2026-12-21-v2, slide 6, in the saved session.
- **Affected modules:** `slide_build.list_count`, `slide_build.fill_list`, `slide_build.own_checks`.
## Evidence
Actual saved DeepSeek replies, replayed free. Commit b8d0aaaf: 11 of 11 sessions pass. The next commit, e140b975: 10 of 11, "slide 6: 55 words on the slide (≤ 50)". Newest main 11d90132 fails the same way.
## Root cause
Shown: e140b975 is the commit that changes the result. Not yet traced: whether the filled list or the extra request makes the slide too long. The saved replies were written for the old rule, so a live writer might answer the new complaint within the limit.
## Reproduction
`python3 engine/carousel_replay.py --only sessions` on b8d0aaaf and on e140b975.
## Recommendation
Whoever owns E-505 decides: either the code trims the slide after completing its list, or the saved session is marked as left with this reason. Main's own replay run stays red until then.
## Expected improvement
Not measured. A replay run that is always red hides the next real fault.
## Risks
None from the finding. No patch is attached, because E-505 is Account 1's current work.
## Offline test results
See Evidence. 0 paid calls, 0 external calls.
## Related
E-505
