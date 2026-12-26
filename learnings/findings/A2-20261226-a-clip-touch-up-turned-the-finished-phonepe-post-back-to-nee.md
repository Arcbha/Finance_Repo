---
id: A2-20261226-a-clip-touch-up-turned-the-finished-phonepe-post-back-to-nee
title: A cover clip set again gets no look of its own, and the words that passed are opened again instead
area: engine/post_state.py, engine/recheck.py, engine/cold_read.py, engine/carousel.py
severity: P1
category: repeated-spend
main_commit: 2fd5182c281e9b26dd935502ef50f5ca208693e0
status: open
created: 2026-12-26T10:07:26+00:00
updated: 2026-12-26T10:31:34+00:00
revision: 2
---
## Problem
Answers A2-20261226-a-clip-touch-up-turned-the-finished-phonepe-post-back-to-nee, which had no patch. When a finished post's cover clip is set again, the paid second look asks a new reader about the cover's words, which passed and have not changed. It asks nothing about the clip, the only new thing.

## Evidence
Actual saved files of evening-2026-12-24-v2 (PhonePe), the build of 15:13 IST on 26 December.
- The look cost 9,106 tokens and two small rewrites 808 (measured receipts). It turned a post with reader 5 of 5 back to needs-repair over a line it had passed.
- Rebuilt on main, that look's message holds slide 1, the slides sheet and the fact pack. It has no question about the loop.
- poster.json names the clip that was passed (832d3114ac45624d). The clip shown now is 81f90541ad0d1126. "Cover motion reviewed" still said pass.

Of 41 saved covers with a review of their clip, 19 record which clip was seen. In 2 of those 19 the clip was changed afterwards: PhonePe, and midday-2026-12-17-v2 (Manappuram), which is ready. On that one the earring's tip rises to the foot of the word "to" in the dek; a person should look at it.

## Root cause
1. recheck.motion_open and the audit read "pass" in poster.json without asking which clip it was given to.
2. post_state.decide sees only that slide 1's file changed, so the whole slide is asked about again.
3. The desk is normally told "it saw and passed the rest, open that again only for a wrong figure, date or name". That sentence is left out when no repair round recorded a fix, which is the case for a clip set again.

## Reproduction
`replay_phonepe.py <repo>` prints the decision and the message on main and with the patch. `replay_run.py <repo>` runs the whole review step with a stand-in reply. Both use the actual saved files and restore them. One field is added to the saved review, the cover's id, which the patched engine would have written (cover-spec.json is identical in both builds).

## Recommendation
clip-only-look.patch:
- A pass counts only for the clip it was given to. Records without that note (22 covers) count as before.
- When the post had passed, only slide 1 changed, and its words, layout, picture and facts are the ones that passed, the reviewer gets one frame and the clip's strip and judges the clip alone. The approval of the words stands, as it already does for a slide that did not change.
- If other slides changed too, the look runs as today, and the desk is told that slide 1's words passed.
- If the saved review cannot prove the words are the same, the look runs as today.

It changes no rule on what blocks, so it needs no choice from the editor. The finding's second suggestion, keeping the ready version when a touch-up ends worse, is left out: a clip that fails should stop the post.

## Expected improvement
- Measured offline: with a stand-in pass, PhonePe ends at exit 0 with nothing open, after one call. With a stand-in fail, the post stops on the clip and on nothing else.
- Estimated by the engine's own counter: about 2,600 tokens instead of 7,550 for this look. The real one cost 9,106, so the true saving is probably larger.
- Unknown: how often it happens. Two other saved looks (midday-2026-12-17-v2 at 14:56 UTC and midday-2026-12-24-v3 at 03:29 UTC, 7,854 and 8,517 tokens) looked at slide 1 alone, but nothing saved proves that their words were the same.

## Risks
- A cover word fault that the first look missed is not found by the clip look.
- The PhonePe and Manappuram posts will ask for one clip look the next time they are built, and an audit run alone shows "Cover motion reviewed" as pending for them.
- This does not by itself bring PhonePe back to ready: its saved review is now the later one, with the open question. Account 1 can put back the review files of 9e5484a7 or name the profit's period on the cover (April to September 2026). The period is a fair point.
- The live reviewer has not been asked with the new short message.

## Offline test results
Full suite on main 1787092e with the patch: 2,178 passed, 10 skipped. On newest main the patch applies and the eight related test files pass. New: test_clip_look.py, 6 tests. The patch also applies to PR 763.

## Related
A2-20261226-a-clip-touch-up-turned-the-finished-phonepe-post-back-to-nee, E-506, E-200, E-455
