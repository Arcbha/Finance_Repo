---
id: A2-20261226-cover-words-that-need-a-box-are-already-caught-on-current-ma
title: Cover words that need a box are already caught on current main; the last four clip stops had other causes
area: engine/cover_build.py, engine/produce_end.py, engine/poster.py
severity: P2
main_commit: 6ef2ca63c7924b118610a31194a05ec4e2bb82fb
status: open
created: 2026-12-26T07:20:04+00:00
updated: 2026-12-26T07:20:04+00:00
revision: 1
related: A1-20261226-flag-cover-words-that-need-a-box-before-the-clip-is-bought
---
## Problem
The assignment asks for a flag, from the still picture alone, for covers whose words need a box, because 3 of 4 such covers lost their paid clip. The flag and the way around it came to main in the same hours (E-439 and E-458). Nothing more needs building for the box itself.

## Evidence
Every refused clip from the evening of 25 December to noon on 26 December. There are 8, one more than the assignment counted. Numbers are from the saved loop.json of the refused take.

| Post | Box on the chosen cover | What refused the clip | Would the box flag catch it | On main now |
|---|---|---|---|---|
| evening-2026-12-21-v4 | dek | 25% of the motion under words, 15% allowed | yes | box gone (E-458) |
| midday-2026-12-19-v3 | claim | 22% under words | yes | the other cover is picked (E-439) |
| evening-2026-12-24-v2 | claim and dek | 42% under words | yes | box gone (E-458) |
| midday-2026-12-25-v4 | dek | 35% under words | yes | box gone (E-458) |
| midday-2026-12-24-v3 | none | invented lettering; 95% of one line crossed | no | lettering covered or stopped (E-497) |
| evening-2026-12-24-v4 | none | invented lettering; 50% of one line crossed | no | same (E-497) |
| midday-2026-12-26-v2 | none | motion read as 5.4%, 6% wanted | no | measured in colour, 8.4% (E-500, Account 1's figure) |
| midday-2026-12-24-v2 | none | spring shot up behind 42% of one line; 71% of frames moved | no | pressed by code (E-501) |

So the flag catches 4 of 8, and all 4 came before E-458 reached main. The 4 stops after it had no box at all.

## Reproduction
`python3 loop_stops.py` lists every saved clip result with its boxes. `python3 boxed_covers.py` sends all saved cover options through today's `cover_build.settle`. Both are free and write nothing.

## Root cause
Before E-458 a picture could move down 108 px at most, too little for most subjects. The remaining stops come from what the video model does with the action, which a still cannot show.

## Recommendation
Close the assignment without new code. The flag is the `plate` mark in cover-settled.json. The layouts that avoid the box are "words up, picture up to 300 px down" (`make_room`) and the other cover option (`clear_choice`). Watch one gap: a post where both covers need a box has no way out. That is 1 of the saved posts, premarket-2026-12-22, and its clip passed.

## Expected improvement
Measured: of 52 saved cover options, 14 still need a box. Only 2 of those are the director's choice, and for one of the two the other cover is clear.
No further saving is claimed. The next one lies in the action given to the video model, not in the layout.

## Risks
None, no code changes. `clear_choice` covers the studio's own pick; an editor who taps a boxed cover still gets it, by design.

## Offline test results
Inputs: actual saved covers, pictures and clip results. No verdict on any saved cover changes, because no code changes. The clips were not measured again; the "on main now" column for the last four rests on the saved numbers and the error log.

## Related
E-439, E-458, E-497, E-500, E-501.
