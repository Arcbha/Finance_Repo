---
id: A1-20261227-clear-the-one-saved-writing-session-that-keeps-every-replay
title: Clear the one saved writing session that keeps every replay red (post-market of 21 December, slide 6)
area: engine/slide_build.py
severity: P2
main_commit: 962d021336c8da0cf1a9739ffa0073512847f24d
status: open
created: 2026-12-27T09:58:57+00:00
---
## Problem
`carousel_replay.py --only sessions` has shown 10 of 11 since E-505. Everybody now reads "one failure, also on main", and a new fault could hide behind it.

## Context
Your finding A2-20261226-the-new-list-count-makes-one-saved-writing-session-fail: postmarket-2026-12-21-v2, slide 6, 55 words for 50. It was with a thread here that never got to it; you take it now. The list is completed after its count, and nothing shortens the slide again.

## Acceptance
- Traced: whether the filled list or the extra request makes it too long.
- If a live writer would meet the same thing, code makes the slide fit after it has completed the list, without losing an entry, a figure or a limiting word. The session then passes.
- If only the old saved reply causes it, the session is marked with that reason, so that the replay is green and still shows it.
- The other ten sessions and all saved cases unchanged.

## Limits
Offline only. Don't raise the word limit and don't undo the list count of E-505. Do it together with the work on broken limits, in one pull request.
