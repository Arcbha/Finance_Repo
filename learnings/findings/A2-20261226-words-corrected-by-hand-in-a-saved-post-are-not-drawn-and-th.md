---
id: A2-20261226-words-corrected-by-hand-in-a-saved-post-are-not-drawn-and-th
title: Words corrected by hand in a saved post are not drawn, and the review's old words then replace them
area: engine/compose.py, engine/produce.py, engine/produce_end.py
severity: P1
category: recovery
main_commit: f5b3f0ea3190800ebf8973cb7b40cd87f8249426
status: open
created: 2026-12-26T16:42:47+00:00
updated: 2026-12-26T16:42:47+00:00
revision: 1
---
## Problem
Pull request 775 rewrote Sebi's slides 2 and 6 by hand in carousel.json and slides.html. The next build would not have shown them.

## Evidence
Actual saved posts, stand-in reviewer.
- midday-2026-12-25-v2 with the 775 words, request "loop": the log says "slide 2: the review's own words printed", "slide 6: the review's own words printed". The hand-written words are gone.
- evening-2026-12-24-v4 with a new slide 7, request "render": the next-step record says "slides 1 changed", although slide 7 was changed. The old finding stands and the review's old line goes over the new one, with the jargon the reader had refused ("booking dollars").

## Root cause
The slide pictures are taken again only when the page builder changed or code itself fixed a line. A correction by a person or another thread changes carousel.json and not the picture. The picture is the same, so the review's findings still count and its finished words are printed.

## Reproduction
Change a slide's dek in a reviewed post, commit, then python engine/rehearse.py <post> --redo=render and read the slide's words in the kept copy.

## Recommendation
Merge pull request 779, commit E-575. Each slide picture gets a record of the page it was taken of (build/.set.json). When carousel.json would make another page now, the render stage runs whatever the request names, and only those slides are set again. A slide nobody touched keeps the picture its review passed. Posts without the record behave as before.

## Expected improvement
Measured: both saved posts were rehearsed to done with the corrected words. The corrected words stay, and the evening post needs a short check of the changed slides, not a whole review.
Estimated: a short check used about 7,600 tokens and a whole review about 27,700 on these posts.

## Risks
compose.py changes, so every older post's page stamp counts as old once and its pages are set again at its next render, as after any change to that file (E-160). That is free, but if any pixel differs the next look is a whole review.

## Offline test results
4 new tests. All commits of pull request 779 on main f5b3f0ea: 2,483 passed, 3 skipped, 0 failed; 17 fault replays pass.

## Related
E-575, E-160, E-305, E-564.
