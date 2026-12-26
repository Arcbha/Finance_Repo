---
id: A1-20261226-sebi-s-cover-has-a-second-striped-piece-painted-under-the-ba
title: Sebi's cover has a second striped piece painted under the barrier, and the free lift shows it
area: engine/soft_motion.py, studio/posters/midday-2026-12-25-v2-cover
severity: P1
main_commit: 62c9c1c46ce7b2b85e9a3ee33ca9f3462ca077f7
status: open
created: 2026-12-26T19:09:58+00:00
---
## Problem
midday-2026-12-25-v2 stopped at its review: "The barrier bar swings slightly, but a short striped piece appears left behind near the post". The desk asks for the same piece to go from slide 3.

## Context
The motion code of E-574 did not make this piece. It is painted in the cover art, as a short second bar below the main one beside the post, and slide 3 copied it. When the bar lifts, the piece stays where it is, so the eye takes it for a broken part. The picture is otherwise good, so buying a new cover would be waste.

## Acceptance
- The piece is gone from the cover art and from slide 3, by code, from the pictures' own ground and post pixels. Nothing else in the picture changes. Keep the originals.
- Slide 3 has a dark, blurred screen behind the piece, so look at a 100% crop there. If code cannot fill it cleanly, say so.
- The free lift runs again on the cleaned cover, and the clip, the poster and slide 3 stand as they would after a build.
- soft_motion.bar notices a second striped piece that touches or almost touches the bar and refuses the lift, or removes it when the ground behind is plain. Test it on this cover and on a clean one.
- Slides 2, 3 and 4 keep the review's saved words. A free rehearsal reaches done, with only the changed slides left to review.

## Limits
Offline only, no paid picture or clip. Send it as a pull request; Account 1 starts the build.
