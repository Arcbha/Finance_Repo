---
id: A2-20261225-the-failure-replay-stops-finished-posts-on-picture-names-it
title: The failure replay stops finished posts on picture names it made up
area: engine/replay_history.py
severity: P2
category: measurement
main_commit: c7e3bbcf
status: open
created: 2026-12-25T19:10:19+00:00
updated: 2026-12-25T19:10:19+00:00
revision: 1
---
## Problem
`replay_history.py` lets a stand-in reviewer name the pictures "rehearsal stand-in picture 1" to "6". The likeness check then asks the review to name what the post shares with older posts that measure close to it. Made-up names share nothing, so the review stage fails with "0 findings".

A second fault sits behind it. After a saved review is told, the replay asks again with the passing stand-in, to see whether the rest of the post would finish. The pages are the same, so `paid_calls` hands back the first answer and the stand-in is never read. The scorecard counts such a post as not finished.

- **Affected posts:** midday-2026-12-20-v2, midday-2026-12-17-v2, midday-2026-12-19-v2, postmarket-2026-12-21-v2, premarket-2026-12-23.
- **Affected modules:** `replay_history.one`, `replay_history.judge`.
## Evidence
Inputs: **actual saved** slides, pictures and cover of each build, and the names the **real reviewer** saved for the post in `sameness.json`. The passing review itself is a **stand-in**.

| Build (UTC) | Post | Before | After change 1 | After changes 1 and 3 |
|---|---|---|---|---|
| 25 Dec 153333 | midday-2026-12-20-v2 | review: names (replayed here) | done | not rerun |
| 25 Dec 163741 | midday-2026-12-20-v2 | not finished | done | not rerun |
| 25 Dec 171242 | midday-2026-12-20-v2 | not finished | done | not rerun |
| 25 Dec 171342 | midday-2026-12-17-v2 | not finished | done | not rerun |
| 25 Dec 183827 | midday-2026-12-19-v2 | not finished | done | not rerun |
| 25 Dec 100500 | postmarket-2026-12-21-v2 | not finished | done | not rerun |
| 25 Dec 100600 | midday-2026-12-17-v2 | not finished | done | not rerun |
| 25 Dec 091716 | midday-2026-12-17-v2 | not finished | review: the saved review came back again | done |
| 25 Dec 090243 | postmarket-2026-12-21-v2 | not finished | review: the saved review came back again | done |
| 24 Dec 022204 | premarket-2026-12-23 | not finished | review: the saved review came back again | done |
| 24 Dec 221946 | midday-2026-12-17-v2 | not finished | copy: a saved line is refused | not rerun |

"Not finished" is `completed: false` in the saved scorecard `history.json`. Only 153333 was also replayed here on the unpatched engine, so newer engine changes may explain part of the rest.

The stop line before: "Sameness review: FAIL · measured close to evening-2026-12-11 (top-3 0.782) but the review names nothing they share".
## Root cause
`rehearse.py` has passed the real reviewer's names since E-319 (`seen_before`). `replay_history.py` calls the same function without them.
## Reproduction
`python3 engine/replay_history.py one build-20261225-163741-midday-2026-12-20-v2`, before and after the patch. About three minutes each, no paid call.
## Recommendation
1. Pass `phrases=rh.seen_before(sb, slug)`, as `rehearse.py` does.
2. Tell `judge` whether the build's own saved review was read. Without this, change 1 would count these builds as "cleared". A stand-in's PASS does not show that a paid review's finding is gone, so they stay "review".
3. Take the told review out of the scratch copy's receipts before the second look (`unlooked`).
## Expected improvement
**Measured:** 10 of the 11 builds in the table run to done offline. All 11 were counted as unfinished. None becomes "cleared": each keeps its own review findings.

The replays of 163741, 171242, 171342 and 183827 ran before change 2 and printed "cleared". The final code reports them as "review", as it does for 100600.
It changes what is measured, not what a live build does. No saving is claimed.
## Risks
A post with no saved reviewer names still gets the made-up ones and may stop there as before.
"Runs to done" rests on a stand-in review, so it is not a sign that the post can be published.
## Offline test results
`test_replay_history.py` with two additions: 15 passed. The full suite passes with this patch, the saved-slides patch and the rehearsal patch together on c7e3bbcf: 1,829 passed, 3 skipped. The network was blocked.
## Related
E-319, E-325. A2-20261225-the-likeness-check-compares-posts-with-a-list-that-stopped-g is about the same check in live builds.
