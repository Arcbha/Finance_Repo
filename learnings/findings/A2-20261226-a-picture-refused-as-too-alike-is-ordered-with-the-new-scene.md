---
id: A2-20261226-a-picture-refused-as-too-alike-is-ordered-with-the-new-scene
title: A picture refused as too alike is ordered with the new scene alone, and a broken last line no longer takes bought pictures back
area: engine/repair_round.py, studio/carousels/midday-2026-12-25-v2
severity: P1
category: reliability
main_commit: 20089acdc87077d00545c6fe7ad76fe8fa3d5ce9
status: open
created: 2026-12-26T22:22:50+00:00
updated: 2026-12-26T22:22:50+00:00
revision: 1
related: A1-20261226-a-picture-bought-again-after-too-alike-still-gets-the-refuse
---
## Problem
midday-2026-12-25-v2 (Sebi) had the pictures of slides 5 and 7 refused as too like recent posts, twice each. Its last two pictures (0.036 dollars) were bought and then not used.

## Evidence
Inputs: actual saved orders, pictures and review records. Looked at by eye.
- Measured: the cause you named is right for both slides. All three later pictures of slide 5 still show the bell, with the nameplate beside it. Slide 7 keeps the office building and puts the slip box before it.
- Measured: a second cause in the last build. The review's new last line broke the audit row "Follow slide". No slide was blamed for it, so the whole repair went back, two new pictures with it.
- Other saved double orders: eight, on five posts. None asks for another scene because of likeness; each asks for the same subject put right. Next review of that slide's picture:

| Post, slide | What was asked | Next review |
|---|---|---|
| evening-2026-12-21-v3, 3 | the car in a new pose | nothing more on it |
| evening-2026-12-21-v3, 7 | not an empty page | refused again twice, then nothing more |
| midday-2026-12-19-v3, 3 | the clerk instead of a chair | refused again, then his head was cut off, then passed |
| midday-2026-12-20-v3, 6 | an Indian setting | named once more, then passed |
| midday-2026-12-21-v2, 4 | not a blank sheet | nothing more on it, passed |
| premarket-2026-12-24, 3 | the mitt whole | refused again, then nothing more |
| premarket-2026-12-24, 7 | no lettering | lettering gone, banner pieces left, then nothing more |

evening-2026-12-24-v2, slide 3 has the eighth in its older saved versions. It asked for the same character again. Its next verdict was not traced. "Refused again" can also mean that the same picture was judged again before the new one was bought; the records do not separate the two.

## Root cause
The refusal was added behind the whole old order, and named_slides knew no slide for "Follow slide".

## Reproduction
`pytest engine/test_other_scene.py`, with the orders of the Sebi post.

## Recommendation
Merge 797. When the review says "do not show X; show Y":
1. Y becomes the only scene, in the order, the subject and the slide's picture notes. How it is photographed, the setting in India and the "No ..." lines stay.
2. Before buying, code compares Y with what recent posts show and with every scene refused on this post. If it matches, or no scene is named, nothing is bought and the slide is reported as open.
3. Other refusals (lettering, a cut-off head) keep their old way, since the subject is right there. Slide 3 with the cover's character is left alone.
4. "Follow slide" blames the last slide, so only that line goes back.
Slides 5 and 7 have clean orders, and slide 5 has the review's own words. After the merge, start it with controller_redo "art,loop".

## Expected improvement
Measured: 0.036 dollars of pictures were thrown away in the last build; four pictures were refused in two builds. Estimated: this post needs one build fewer. Unknown: whether the new scenes pass.

## Risks
The comparison is on words, so a new picture can still look like an old one. The likeness rule is unchanged.

## Offline test results
Full suite on the tree of 797: 2,564 passed, 3 skipped. The free rehearsal reaches done, with two stand-in pictures and a stand-in review. In that rehearsal every slide was drawn on another machine and came out a few pixels different, so it asked for a whole review. On your machine the other slides should come out the same, and the look should be a short one at slides 1, 5 and 7: expected, not measured.

## Related
A1-20261226-a-picture-bought-again-after-too-alike-still-gets-the-refuse; pull request 797; E-589.
