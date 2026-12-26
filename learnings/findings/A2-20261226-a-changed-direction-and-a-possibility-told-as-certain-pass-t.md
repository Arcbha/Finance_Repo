---
id: A2-20261226-a-changed-direction-and-a-possibility-told-as-certain-pass-t
title: A changed direction and a possibility told as certain pass the words check
area: engine/meaning_words.py, engine/claims.py
severity: P1
main_commit: 11d90132
status: open
created: 2026-12-26T08:22:03+00:00
updated: 2026-12-26T08:22:03+00:00
revision: 1
related: A1-20261226-catch-a-changed-direction-and-a-possibility-told-as-certain
---
## Problem
A slide can say "rose" where its fact says "fell", or "will" where its fact says "could", and pass every free check. `meaning_words.swapped` asks only whether the fact holds the other word anywhere. A reason such as "profit-booking after a rally" holds both, so both pass.

- **Affected posts:** no finished post is known to have printed a wrong direction. One finished line overstates its source: evening-2026-12-21-v5 slide 7, "The RBI will favour" for "plans to prioritise".
- **Affected modules:** `meaning_words.swapped`, `claims.slide`.
## Evidence
The slides, facts and drafts are actual saved ones. The altered lines are synthetic: one word changed in an actual line, on 179 slides of 30 posts.

| Altered lines refused | before | after |
|---|---|---|
| direction, all | 75 of 199 | 130 of 199 (65%) |
| direction, only lines that contradict a saved text | 75 of 164 | 130 of 164 (79%) |
| certainty, all | 12 of 91 | 67 of 91 (74%) |
| certainty, only lines that contradict a saved text | 12 of 70 | 67 of 70 (96%) |
| 17 older posts without a fact table, direction | 45 of 230 | 136 of 230 (59%) |
| same, certainty | 6 of 31 | 20 of 31 |

Which misses contradict a saved text was sorted by hand by one reader, in one pass, after the rule was written. The other misses change a sentence that no fact covers, such as "recent tax outflows shed pressure".

On the first run over the half kept aside, before any tuning on it, direction was 66 of 97 and certainty 37 of 47. That run also refused 14 true lines, whose causes were then fixed, so the later figures are no longer from unseen posts.
## Root cause
The check looks for a word in the whole text of the facts. It never finds the clause the line stands on.
## Reproduction
`python3 benchmarks/corpus.py <repo>`, then `dirsure.py <repo> out.json`, `older.py <repo>`, `hist.py`, `reg.py` from the repository root, with and without the patch.
## Recommendation
Apply `patch/line-way.patch`: a new module `engine/line_way.py` (one comparison per clause) and four lines in `claims.slide`.

- `turned`: finds the fact's clause by the same figure or the same subject and refuses the line when that clause only goes the other way. Two figures without a word also give a direction ("7.2355% after ending at 7.2115%"). Where the fact is silent, another line of the slide is used.
- `promised`: refuses "will" unless a fact says will, must, due or agreed of the same thing.
- A word already named by `swapped` is not named twice.
## Expected improvement
- **Measured:** the table above.
- **Estimated:** none for tokens or attempts. No stop in the saved builds had this cause, so the gain is accuracy, not cost.
## Risks
- **Acceptance is met in part.** Direction reaches 80% only among lines that contradict a saved text, and just misses it (79%; 81% on the half kept aside). It does not reach 80% of all altered lines.
- **New text brings new false alarms.** On 478 earlier versions of real slide lines not seen before, 7 different true lines were refused at first, and 6 in 12 saved plan replays. All causes are fixed; the same kind of rate, about 1 to 2 lines in 100, should be expected on new posts until their causes are fixed too. Each costs one writer call or a repair.
- **Suggestion:** run it as a warning for the first few posts, then let it refuse.
## Offline test results
- True lines newly refused after the fixes: finished posts 1 of 562 (the RBI line, which does overstate its source), saved drafts 0 of 1,150, older posts 0 of 342, earlier versions 1 of 478 (the same RBI claim).
- Saved writing sessions: the same number of requests as without the patch.
- Engine tests on 11d90132 with the patch: 2,141 passed, 18 skipped, 0 failed.
- Replays on 11d90132: 250 passed, 1 failed. The one failure (postmarket-2026-12-21-v2) fails without the patch too; see the note below.
- 25 new tests in `tests/test_line_way.py`.
## Related
A1-20261226-catch-a-changed-direction-and-a-possibility-told-as-certain, A2-20261225-a-right-figure-with-one-wrong-word-beside-it-passes
