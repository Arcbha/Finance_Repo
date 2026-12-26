---
id: A1-20261226-one-build-bought-four-looks-at-the-same-slide-each-with-a-ne
title: One build bought four looks at the same slide, each with a new question
area: engine/repair_round.py, engine/recheck.py, engine/post_state.py, studio/carousels/evening-2026-12-24-v4
severity: P1
main_commit: 9ae48b937c1942080c814b9bcfc18f6b90f5ede7
status: open
created: 2026-12-26T20:39:41+00:00
---
## Problem
evening-2026-12-24-v4 (rupee) stopped again on slide 7, after four paid looks in one build, 38,086 tokens. Each look asked something new about the reworded lines: the "gap", then "that extra", then why it is in the story, then "paying extra" said twice.

## Context
Two problems. The slide: its fact (the one-year dollar-rupee forward premium went below 4%) has now failed for a newcomer in several wordings, so the fact may be the fault, not the words. The process: after two looks that each raise a new question on the same slide, a third is unlikely to end it, and the build has no stop there.

## Acceptance
- Say from the saved records which rule allowed the third and the fourth look.
- A build stops buying looks at one slide after the second that still blocks it, writes what is open, and ends as needs-repair. A look at another slide, or the first look after a new picture, still goes ahead. Measure on all saved builds: how many looks it would have saved, in tokens, and which finished posts would have been stopped by it. If any post was finished by a third look, list it.
- Slide 7: prefer another fact of the post's own fact pack that a newcomer can follow, or take the slide out if the post still meets its format. Only if neither works, new words. Two sources and the slide's figure rules hold as usual.
- A free rehearsal of the post reaches done, with a short review left to buy.

## Limits
Offline only, no paid call. The checks on wrong figures, misleading claims and missing context stay as strict as they are.
