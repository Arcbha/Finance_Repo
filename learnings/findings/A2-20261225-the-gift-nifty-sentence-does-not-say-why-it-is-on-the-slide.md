---
id: A2-20261225-the-gift-nifty-sentence-does-not-say-why-it-is-on-the-slide
title: The GIFT Nifty sentence does not say why it is on the slide
area: engine/gift_nifty.py
severity: P2
category: editorial
main_commit: 43fa35e6
status: open
created: 2026-12-25T19:48:47+00:00
updated: 2026-12-25T19:48:47+00:00
revision: 1
---
## Problem
Code writes one GIFT Nifty sentence on slide 2 of every pre-market post. Readers cannot connect it with the slide's story. No repair may change it, so the point comes back at every review.

- **Affected posts:** premarket-2026-12-22, premarket-2026-12-23, premarket-2026-12-24, and the next pre-market post.
- **Affected modules:** `gift_nifty.slide_line`, `whose_close`, `fitting_line`.
## Evidence
Actual saved reviews. The sentence was quoted as unclear in all 14 distinct reviews of these three posts. All 4 reviews of premarket-2026-12-24 raised it, and they ran after the desk was told not to ask for a rewrite (E-180). One says: "It jumps from US growth to Nifty futures without saying whether the two are connected."

The ending has since changed from "in futures" to "for these futures". That may answer which close is meant. It does not answer why the figure is there. No review has seen it.
## Root cause
The sentence gives a name, a level, a move and a close, but no purpose.
## Reproduction
Search `steps.jsonl` of premarket-2026-12-24 for "GIFT".
## Recommendation
Say the purpose in the same sentence, for example by ending it ", an early guide to India's open." It must still start with "GIFT Nifty" and keep "vs previous close", because other checks look for both. Drop "for these futures" where there is no room.
## Expected improvement
None measured. **Estimated:** one reader point fewer in each pre-market review.
## Risks
The wording is untested. "Early guide" must not grow into a forecast of the open. Only a real review can show whether it helps. Slide 2 had between 1 and 16 words to spare on the eight saved posts, so the shorter form must stay as the fallback.
## Offline test results
None. No patch.
## Related
E-146, E-150, E-179, E-180.
