---
id: A2-20261225-a-post-that-was-never-rendered-can-be-rehearsed-to-the-end
title: A post that was never rendered can be rehearsed to the end
area: engine/rehearse.py
severity: P1
category: reliability and cost
main_commit: c7e3bbcf
status: open
created: 2026-12-25T19:10:17+00:00
updated: 2026-12-25T19:10:17+00:00
revision: 1
related: A1-20261225-rehearse-later-stages-for-a-post-that-was-never-rendered
---
## Problem
`rehearse.py <slug> --redo <stages>` is the free run of the next build request. For a post with no `out/` pictures it ended with "no exports in out/ — render first", so the later stages could not be rehearsed before money was spent. Behind that crash stood two more:

1. Nobody answered the slide writer, the fact writer or the planner, so the run stopped at the first of them.
2. A post without a cover plan borrows another post's. The borrowed cover printed that post's figures ("3.8%"), and the cover check refused them.

- **Affected posts:** every post stopped before its first render, such as postmarket-2026-12-16-v2.
- **Affected modules:** `same_machine`, `request`, `creative_answer`.
## Evidence
Posts as **actually saved** when their build stopped, none with pictures. Facts, plan and slide words are the post's **own saved answers**. Cover plan, pictures, clip and passing review are **stand-ins**, so nothing here says a post is ready to publish.

| Post | `--redo` | Before | After |
|---|---|---|---|
| evening-2026-12-21-v3 | slides | crash: no exports in out/ | done, 0 paid; the clip was refused, so it ended on the still cover as needs-repair |
| midday-2026-12-20-v2 | slides | not run before the patch | done, 0 paid |
| postmarket-2026-12-16-v2 | slides | not run before the patch in this test; it is the post the assignment names | first real stop, at slides: slide 3's saved words are refused |
| evening-2026-12-21-v3 | facts | not run before the patch | facts done; stops at plan, refused on F01 told twice and facts without a slide |
| midday-2026-12-20-v2 | facts | not run before the patch | facts done; stops at plan, refused on F01 told twice and F06 without a slide |
| midday-2026-12-17-v2 | facts | not run before the patch | facts done; stops at plan because no plan answer was saved (a limit of the rehearsal) |

The two plan stops come from replaying an old saved plan against newly read facts. They show the rehearsal reaches the plan check, not that a live planner would fail.
## Root cause
The carry-over of saved reviews renders the post first and hashes its pictures. It assumed that pictures exist. The other two stand-ins existed only in `edition_case.py`, or were written for posts that already had a cover.
## Reproduction
Check out a post's folder from a commit where it had no `out/`, for example cada854c for postmarket-2026-12-16-v2, then run `python3 engine/rehearse.py postmarket-2026-12-16-v2 --redo slides` with the network blocked.
## Recommendation
1. With no pictures there is no saved look to carry over: go on.
2. Answer the writers from the post's own `.paid-calls.json`: the newest build that asked, taken or refused, in its order. The articles come from its saved `sources/`.
3. Give a borrowed cover this post's own words: its first line that tells an event and fits, wrapped at the type ladder's sizes.
4. When a kind of answer was never saved, say so: a stop there is the rehearsal's, not the post's.
## Expected improvement
**Measured:** the rehearsal reaches done, or the post's first real stop, where it crashed before (the crash was reproduced on evening-2026-12-21-v3). It bought nothing.
**Estimated:** stops at later stages can now be seen before pictures are paid for. How many is not measured.
## Risks
- `--redo slides` replays words the engine may have refused before. A live writer may do better or worse.
- The report counts the DeepSeek answers under "asked". They are stand-ins.
- Stand-in pictures stay in the scratch copy, which is removed as before.
## Offline test results
Three new tests in `test_rehearse_redo.py` pass. The full suite passes with this patch, the saved-slides patch and the replay patch together on c7e3bbcf: 1,829 passed, 3 skipped. The network was blocked.
## Related
A1-20261225-rehearse-later-stages-for-a-post-that-was-never-rendered (this answers it).
