---
id: A2-20261226-a-planned-second-line-that-leaves-the-body-no-room-stops-the
title: A planned second line that leaves the body no room stops the post at its slide words (gold loan relief, slide 7)
area: engine/slide_build.py (plan, request, earlier_answers)
severity: P1
category: recovery
main_commit: a6a5606161e7075aaf8ae05ad7f7b9c78b100b9e
status: open
created: 2026-12-26T17:51:36+00:00
updated: 2026-12-26T17:51:36+00:00
revision: 1
---
## Problem
evening-2026-12-26-v2 (a milestone story) stopped at its slide words at 22:53 IST on 26 December with one slide left: slide 7 had 40 words where 38 fit. The other story slides had passed.

## Evidence
Actual saved inputs: carousel.json and .paid-calls.json of build-20261226-221102. The planned heading has 9 words and the planned second line 15, so the body had 14. The three paid answers had 22, 28 and 16 words. The writer is told to keep both lines, so it could shorten the body only.

## Root cause
A second line that leaves too little room was opened only above a list (E-442). Above a paragraph it stayed locked, and every later attempt would have met the same lock.

## Reproduction
`python3 -m pytest engine/test_closing_dek_room.py`. The heading, the planned second line and the three bodies are the saved ones. The shorter second line is synthetic.

## Recommendation
Pull request 785 (E-578). A slide refused twice for its length alone, under a planned second line that leaves the body under 18 words, has that line asked for again in the last correction. The next attempt starts that way when the saved answers were refused for length. The heading stays locked and no request is added. After the merge, start evening-2026-12-26-v2 again as it stands.

## Expected improvement
Measured offline: the restart asks for one slide in one request. Estimated: about a tenth of a cent for that request. Unknown: whether the writer's own shorter line passes the first time.

## Risks
The writer replaces a line that the planner's checks had passed; the slide checks read it again. Two of the finished slides (3 and 6) say in the body nearly what their second line says, so the reader may ask for more there.

## Offline test results
Full suite with the change on main cd727166: 2,484 passed, 3 skipped, 0 failed. Free rehearsal of the actual saved post with the synthetic line: copy, creative, layout, dry, options, pick, art and render pass. The cover clip was judged on a stand-in clip of another post, which was too still, so nothing is known about this cover's own clip.

## Related
E-442 (the same for lists), E-407 (earlier answers judged again).
