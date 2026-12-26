---
id: A2-20261226-the-gold-loan-story-midday-2026-12-26-v8-tried-for-free-righ
title: The gold loan story (midday-2026-12-26-v8), tried for free: right facts, words and cover headlines our checks refuse
area: engine/creative_director.py
severity: P1
category: failed-build
main_commit: 88147218c667f72c8a05c60346a536fa1a7d4570
status: open
created: 2026-12-26T16:20:22+00:00
updated: 2026-12-26T16:20:22+00:00
revision: 1
---
## Problem
With the actual Mint article and stand-in answers, v8 passes facts, plan, slide words, creative, layout, options, pick, art, render and review once this patch is on. Without it, the seven places below refuse right wording or give the writer a wrong meaning. This does not make the story ready: every model answer, picture and clip below was a stand-in.

## Evidence
### The paid build of 26 Dec, 21:39 IST (actual)
v8 stopped at the facts stage: "0 source(s) (1 refused); the editor's link could not be read". PR 779 was not merged yet. No model call, no purchase, but the first attempt is used. The actual saved folder of that failed attempt was run again on main plus PR 779 and this patch, with the paid facts call stubbed: the link is read (547 words) and the stage goes on (`tests/retry_from_failed_state.py`). So v8 can be retried after PR 779 is merged, better with this patch as well.

### What would have stopped or cost v8
| Stage | On main (plus PR 779) | With the patch |
|---|---|---|
| Facts | "Slower gold loan growth could reduce retail credit growth by 250-300 basis points" is dropped: "Slower" is read as a company. "250-300 bps" is dropped as well, because the article spells the unit out | both OK |
| Facts | "The RBI has not committed to introducing any of these changes so far" is held, so the post loses the line that says nothing is decided | OK |
| Plan prompt | "margin" is given to the planner as "profit as a share of sales". Here it is the value of the pledged gold | margin call, margin requirement, NBFC, NPA, Tier I capital and capital adequacy have their own words |
| Slide words | "No change is promised yet" is refused as a promise | OK |
| Slide words | IIFL Finance is asked to explain the letters of its own name; "pledged jewellery" is not accepted as an explanation of a gold loan | OK |
| Cover | 11 of 17 natural headlines are refused as "no event" or "nothing to check", among them "RBI weighs relief for gold loan lenders", "Gold loan lenders ask the RBI for relief" and "IIFL Finance suspends gold auctions". Each refusal asks Opus again | 4 of 17 refused |
| Audit, after all pictures are bought | "A sharp fall in gold prices" on the cover fails "Voice not copied": the phrase is in a saved newspaper page. It is also in the story's own article | OK |

The free rehearsal had its own fault: a `--fresh` run dropped `whoTold`, so slides that rightly leave the group to another slide failed at copy and render. `rehearse.py` now keeps it.

### Checks on saved posts (measured)
- 381 saved fact rows checked again: no other row changes.
- 109 saved posts, unexplained terms: 3 findings go, none is added (IIFL Finance, TVS and SPI, each inside a company name).
- 114 saved cover headlines: the two that were rightly refused (Manappuram, Belrise) stay refused, no other result changes. So the wider list of verbs saved nothing in the past; it matters for stories where a regulator is only weighing something.
- 109 saved posts against the newspaper pages: 4 real overlaps are still found.

## Root cause
The checks knew steps that were taken, not steps that are weighed, asked for or refused. "Slower" was read as a company, the letters in "IIFL Finance" as an abbreviation, and a fixed market phrase as a newspaper's own words.

## Reproduction
tests/retry_from_failed_state.py and tests/try_cover_headlines.py from the repository root; the three benchmarks check the saved posts.

## Recommendation
Merge pull request 779, commit E-573.

## Risks
A wider list of event verbs may let a dull headline through; none of 114 saved ones changes. The words for "margin call" are general, so they fit a stock broker too.

## Related
E-571 (the late article), E-573, pull request 779.

## Offline test results
All four commits of 779 on main f5b3f0ea: 2,463 passed, 0 failed, 3 skipped; 17 fault replays pass. The author's own run:
Main 88147218 plus PR 779 with this patch: 2,458 passed, 0 failed, 3 skipped (`engine` and `tools`). The rehearsal ran before three small later edits (cover verbs, the article's own unit, one comment); those are covered by tests, not by a second rehearsal.
New tests: `engine/test_gold_loan_facts.py`, `engine/test_gold_loan_words.py`. The patch also applies to main without PR 779, but v8's article is only read with E-571. 

## Still open for v8
- One source only: Mint, which cites Business Standard and Jefferies. No second article was found. The one-article rule allows it.
- The article gives no reason for the October slowdown (101% to 67%) and no date for an RBI decision. A reader may ask both, and code cannot answer them.
- 61% (whole portfolio, September quarter) and 67% (retail, October) measure different things. If the post does not say so, a reader can take them for one series.
- The rehearsal's loop, certify and done stages failed only because the borrowed clip hardly moves (4% at the peak, 6% wanted). How v8's own clip moves is unknown.

## Seen, not fixed
An effect turned round passes the facts check, on main as well: "Gold loan growth could increase retail credit growth by 250-300 basis points" is OK although the article says "reduce". "Reduce", "lift" and "boost" are in no direction list, and "basis points" is not read as a unit there. Synthetic; no saved fact has this error. Reading "basis points" as a unit was tried: it refused the right sentence with "cut" and still let "lift" pass, so it was dropped.

## Expected improvement
Estimated:
One planner, writer or Opus correction fewer when a live answer uses one of these wordings, and one finished post not stopped at the audit if its cover says "sharp fall in gold prices". How likely a live model is to use them is a guess.
