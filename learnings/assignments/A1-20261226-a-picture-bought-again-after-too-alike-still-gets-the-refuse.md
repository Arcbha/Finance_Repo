---
id: A1-20261226-a-picture-bought-again-after-too-alike-still-gets-the-refuse
title: A picture bought again after "too alike" still gets the refused scene in its order
area: engine/repair_round.py (the new picture order), studio/carousels/midday-2026-12-25-v2
severity: P1
main_commit: b27739b3023bbcb347d223f438eb9efab03cd267
status: open
created: 2026-12-26T21:16:27+00:00
---
## Problem
midday-2026-12-25-v2 (Sebi) stopped at reader 4 of 5. The pictures on slides 5 and 7 were refused as too like recent posts, bought again and refused again. For both slides it is the second time.

## Context
The likely cause is in the saved orders (carousel.json, field art). The old scene stays whole at the front, and the change is added at the end:
- Slide 5: "An Indian company's listing day ... press down together on one large brass bell ... This replaces a picture that was refused: ... do not show hanging exchange bell in a trading hall; show A new office nameplate under wrapping ...".
- Slide 7: "Exterior of a modern government-style office building in Mumbai ... do not show pale modern institutional building facade in a top band; show A hand slipping a folded comment sheet into a slotted feedback box."
So the model is asked for the bell and for no bell. picture.subject keeps the old scene too.

## Acceptance
- When an order names a new scene, that scene replaces the old one in art and in picture.subject. The style, the setting in India and the "no text, no names, no logos" lines stay. A refusal without a new scene does not buy the same scene again; say what happens then.
- Check from the saved requests and pictures whether this really is the cause for both slides, and list every other saved post that bought a picture on such a double order, with the verdict of its next review.
- Before a picture is bought for likeness, code compares the new order with what recent posts show and with what was refused on this post.
- Slides 5 and 7 of this post have clean orders, and slide 5 has the review's own words (it stated a proposal as decided, and its start quarter was hard to follow). A free rehearsal reaches done, with two pictures and one short review left to buy.

## Limits
Offline only, no paid picture. The likeness rule itself stays as strict as it is.
