---
id: A2-20261225-the-figure-check-takes-a-nearby-capitalised-word-as-the-owne
title: The figure check takes a nearby capitalised word as the owner
area: engine/fig_meaning.py
severity: P1
category: reliability and financial accuracy
main_commit: e9aec78e
status: open
created: 2026-12-25T18:04:38+00:00
updated: 2026-12-25T19:32:27+00:00
revision: 4
related: A1-20261225-company-owner-check-from-one-list-of-entities-per-article
---
**This is the finished answer, ready to judge.** The decision of 19:11 UTC waited for it, but the tested patch was already attached. Revision 4 adds the full suite on newer main. It answers the assignment A1-20261225-company-owner-check-from-one-list-of-entities-per-article.

## Problem
`fig_meaning` decides whose figure it is from nearby capitalised words. True facts are dropped, and some facts given to the wrong owner pass.

- **Affected posts (true facts refused):** postmarket-2026-12-16-v2 F08, F09, F19, F20, F21; midday-2026-12-19-v2 F08; evening-2026-12-21-v3 F03; premarket-2026-12-18-v2 F10; premarket-2026-12-24-v2 F02; premarket-2026-12-24 F11, F14; premarket-2026-12-23-v9 F07, F08 (a different check, see Risks).
- **Affected modules:** `fig_meaning.backs`, `fact_pack.check`.
## Evidence
**Inputs.** Actual saved facts and articles of 16 posts. The wrong owners are synthetic: the opening name of an accepted fact is replaced by another name from its own articles. I have seen no wrong owner in a saved post.

| On main e9aec78e | Before | After |
|---|---|---|
| True facts refused though one article prints every figure | 13 of 191 | 10 of 191 |
| Wrong owners accepted, cases used while writing | 18 of 88 | 5 of 91 |
| Wrong owners accepted, cases kept aside | 167 of 865 | 83 of 865 |

Three of the 5 name the same owner ("Anil Agarwal-led" for Vedanta Aluminium). Some of the 865 are harmless or odd swaps, so read them as a comparison, not an error rate.
## Root cause
1. **A plain bug, worth merging alone.** `subject_near` looks for `fig[2]`, the currency sign, where the number is `fig[3]`. For most facts it searches for nothing and always agrees. Changing that one index takes the 18 to 13 and refuses no true fact.
2. A capital letter is read as a name: "Profit after tax", "Further, the board".
3. One shared word is enough. India, Sebi or a partner lets a figure through under another name.
## Reproduction
From the repository root: `python3 true_facts_refused.py`, `python3 altered_owner.py`, `python3 altered_owner_unseen.py`. The regression test is `test_a2_figure_owner.py`; copy it to `engine/`. No paid call.
## Recommendation
Apply `4-figure-owner.diff`. The class `Entities` reads each article once:

- A capital counts as a name only where the sentence is already running, or where no article of the post writes the word small.
- A sentence that prints the fact's first figure must be about whoever the fact opens with. "The company" and "its" go back to the names just before, or to the one the article is mostly about.
- "HDFC Bank" is not "HDFC Life". "Vedanta" still matches "Vedanta Aluminium".
- An article that prints the figure nowhere readable falls back to today's answer.

It replaces `subject_near`. No ignore list was extended. It has one short list of places, whose names do not count as the owner when the fact names anyone else.
## Expected improvement
**Measured offline:** the table above. **Not measured:** tokens, and how often a live story stops for a fact refused this way.
## Risks
- **Two acceptance points are not met.** The target of 5 true facts refused is missed: 10 remain. And 5 of the 865 unseen altered facts pass that were refused before: a period for Honasa (twice), its brand Mamaearth, and two central banks for "Swiss". They are listed in `ownership_results.json`.
- Of the 10 left, 2 are held by the check for facts without figures, and evening-2026-12-21-v3 F03 may be right to refuse: the article gives the figure to the unit, the fact to its parent.
- In a very short article a person named just before "the company" can still pass as the owner.
- I tuned on the first two rows, so trust the third row most.
## Offline test results
13 new cases. Six fail on main and all pass with the patch. True facts newly refused: none. Full engine suite on e9aec78e: 1,754 passed, 3 skipped, 1 failed. The one failure, `test_cover_spacing_catches_overlap`, comes from linked folders in my copy and is there without the patch. In a second, separate copy on 43fa35e6, with `article-letters.patch` applied first, the full suite gives 1,858 passed, 3 skipped, no failure. The patch also applies alone to 43fa35e6.
## Related
E-220, E-236, E-237, E-262, E-322, E-370. Works beside "A right figure with one wrong word beside it passes"; both change `fact_pack.check` in different places. Apply after A2-20261225-a-true-fact-is-dropped-when-it-uses-an-article-s-abbreviatio when both are taken.
