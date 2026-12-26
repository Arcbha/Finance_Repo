---
id: A2-20261226-the-india-eu-trade-deal-story-a-right-date-a-right-explanati
title: The India-EU trade deal story: a right date, a right explanation and a printed comparison were refused
area: engine/editorial_coordinator.py
severity: P1
category: false-refusal
main_commit: f5b3f0ea3190800ebf8973cb7b40cd87f8249426
status: open
created: 2026-12-26T16:42:52+00:00
updated: 2026-12-26T16:42:52+00:00
revision: 1
---
Post: midday-2026-12-26-v9 (milestone story 7). Modules: engine/editorial_coordinator.py, engine/clear_copy.py, engine/rehearse.py, studio/glossary.json. The patch sits on pull request 779 (951205f7).

## Problem
Rehearsed for free before its paid build, the story met four stops or extra calls although the answers were right.
1. Plan. "The Commission is aiming for provisional application around summer 2027" was read as an unsure figure, so the story's one key date could not be printed. Cost: a second Sol call, and the date is lost from the post.
2. Slide words. The plan's heading holds "import duty". The check wants it explained, but accepted only the words "tax on imported", and the writer was never told a meaning. "Import duty is a tax on goods entering a country" was refused. After three rounds the stage can stop.
3. Slide words. A slide with 144 in its heading and India's 102 in a row was told "the figure has nothing to size it: India made similar commitments in 102 subsectors". Cost: part of a second DeepSeek round.
4. Rehearsal only. Its stand-in reviewer was given the first three of the post's five measured look-alike pairs and the gate asks about all five, so a post that would pass was refused for free.

## Evidence
The article is the real one. Every model answer is synthetic, written by hand as the models would. The saved posts below are actual.
- Status words: of 36 saved one-call fact packs, only this story's has a row lowered by its own words, and none after the patch.
- Import duty: 2 saved posts use the term, both about the India-EU deal.
- Printed comparison: across the saved posts the old rule sends back 3 slides that already print the comparison's own figure (midday-2026-12-26-v5 slide 5, midday-2026-12-26-v9 slide 4, premarket-2026-12-18-v2 slide 7).
- Look-alike pairs: 15 of 18 finished posts from 21 to 26 December had more pairs than the review is shown, and in none was an unshown pair left unnamed (`pairs.py`). So no change to the live review is proposed.

## Reproduction
`stage.py` runs one stage with `answers/` in place of every paid call; paths in it point at a scratch folder. `python3 -m pytest engine/test_trade_deal_words.py` holds the first three cases. The rehearsal: `python3 engine/rehearse.py midday-2026-12-26-v9`.

## Root cause
1. `provisional()` and `fact_status()` read every note line for words such as "provisional", also the rows our own code had checked and marked OK.
2. `studio/glossary.json` had one accepted phrase for import duty and no meaning in `first_draft`.
3. `clear_copy.carry` writes the comparison into the fact's text as well, and `one()` then took the comparison's figure off the list of figures that count as a comparison.
4. `rehearse.SHARED` copies the review's limit of three pairs.

## Recommendation
Merge pull request 779, commit E-577. The rehearsal line is part of E-576. A note outside the pack's rows that calls a figure provisional still holds it back, and so does any row in notes that are not our one-call pack.

## Expected improvement
For this story, estimated: one Sol call saved (about 8,000 tokens, the gap between one and two plan calls in v5 and v7) and the slide words pass in two rounds. For other stories: small, only the third case has been seen before. Nothing is proven in a paid build.

## Risks
A pack row that code marked OK and whose words really mean an unsure figure ("provisional estimate of 6.5%") may now be printed. None exists in the 36 packs. The slide should then keep the word "provisional", which the desk reads.

## Offline test results
Pull request 779 (951205f7) plus the patch: 2,382 passed, 3 skipped. The rehearsal on the same commit passes all 12 steps from the slide words to done, with synthetic words and cover plan and stand-in pictures, clip and review. Before the patch's rehearsal line it stopped at review, certify and done.

## Related
Pull request 779 (E-571 lets the article in; E-573 is the same work for the gold loan story).
