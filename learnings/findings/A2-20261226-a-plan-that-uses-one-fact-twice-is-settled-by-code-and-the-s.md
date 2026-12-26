---
id: A2-20261226-a-plan-that-uses-one-fact-twice-is-settled-by-code-and-the-s
title: A plan that uses one fact twice is settled by code and the slide words call
area: engine/editorial_coordinator.py, engine/slide_build.py
severity: P1
category: token-efficiency
main_commit: cd4b916f
status: open
created: 2026-12-26T08:53:56+00:00
updated: 2026-12-26T10:31:29+00:00
revision: 2
related: A1-20261226-settle-a-plan-that-uses-one-fact-twice-and-leaves-another-ou
---
## Problem
In 8 of the 16 saved first plans that still buy a second Sol call on main b67dd8f6, one fact stands on two slides while another has none.

## Evidence
Each plan had at least as many usable facts as story slides, so no slide count was wrong. There are two causes.

| Plan | Slide | What happened | What code does now |
|---|---|---|---|
| midday-2026-12-19-v2 | 4 | "How it works" told again from slide 2's index-buying fact | F02, the day's close |
| evening-2026-12-25-v2 | 4 | Same: "no new shares", from the offer fact | F02, the two sellers |
| midday-2026-12-26-v2, first plan | 4 | Same: the record date, from the dividend fact | F01, Indian Oil's dividend |
| midday-2026-12-26-v3 | 4 | Same: what moves gold, which no fact says | F06, how much gold to hold |
| evening-2026-12-19-v2 | 7 | The closing looks back at the main fact | F10, when the new terms come |
| premarket-2026-12-22 | 7 | Same: Brent told twice | F09, the Nikkei |
| premarket-2026-12-23-v9 | 7 | Same: the trade deal told twice | F02, the buyback's record date |
| premarket-2026-12-23 | 6, 7 | Same, and one company on two slides | F09 and F02 |

1. **Slide 4 of a deep dive (4 plans).** The request gives slide 4 the role "how it works". When no fact explains that, Sol tells the main fact again. The rule against it is in the request already.
2. **The closing (4 plans).** The shared rule says the closing "may look back at any of them", while the check refuses exactly that.

What would have prevented it: for cause 2, a request that agrees with the check. For cause 1, nothing found in the wording: the rule is there and was not followed.

## Reproduction
`python3 replay_plan.py <repository copy>` and `python3 moved_words.py <slug>`. No calls; each post is restored afterwards.

## Root cause
See the two causes above. A repeated fact is also treated as the planner's fault, though the slide words call writes that slide next anyway.

## Recommendation
Apply own-facts.patch.
- Code gives the later slide the unused fact closest to its old lines. In a roundup, a story nobody tells comes first. A slide that cites no verified fact is treated the same way.
- Code writes no line. The body, picture plan and group go, and the slide words call writes the headline and dek from the new fact. The old headline or dek is refused if it comes back unchanged.
- This happens only when nothing else is left for the planner. Otherwise the plan goes back to Sol as today.
- A figure or a day that only the headline, or only the dek, adds to a right fact also goes to the slide words call. It is a separate rule and frees two of the nine plans below: midday-2026-12-26-v3 (with the move) and the second plan of midday-2026-12-26-v2.
- The request now says the closing takes a fact of its own while one is left.
- The case of fewer facts than slides did not occur in these plans. With no unused fact, nothing moves and today's behaviour stands. I did not build a shorter plan or an extra free stop for it.

## Expected improvement
Measured offline: saved first plans that need no second call go from 17 to 26 of 33. All 8 plans above are among them. Where the receipts give tokens, the second call of these posts cost 9,036 to 16,714.
Estimated: at the overnight median of 9,198 tokens, about 2,500 fewer a post on average.
The two calls of today: evening-2026-12-18-v2 (NSE and BSE fees) already needs no second call on main b67dd8f6. midday-2026-12-17-v3 (Siemens) still does, also with this patch: a table says "Wednesday's close", a day its source does not name, and the last slide has 25 words where 24 fit. I left both alone.

## Update, 26 December, 16:10 IST
- **Merge pull request #763 first; it replaces other-company.patch.** The fact list of midday-2026-12-26-v6 holds a share sale of another company, and this patch would put that unused fact on a slide.
- Rerun on main d9010738 with 37 saved first plans, now with today's builds: 15 need no second call on main, 25 with other-company, own-facts, invented-reader-groups and cut-with-repeat together. No plan is newly refused. midday-2026-12-26-v7 is among the ten. midday-2026-12-26-v6 is not: it has two other faults as well.
- All four patches apply in that order to main 040b018b, and the full engine tests pass there (2,144 passed, 27 skipped).

## Risks
- Only a new build can show that DeepSeek writes a good headline, dek and picture for the moved slide. If it fails its rounds, the words stage stops, after about the same tokens as the Sol call it replaces.
- The closest unused fact is not always the most interesting one. On midday-2026-12-19-v2 code takes the closing price, where Sol took the trading window.
- The post loses its "how it works" slide. In the four cases Sol's own correction dropped it too.
- `deep` notes that named the old line are taste rules and do not stop the post.
- Whether the new sentence in the request changes what Sol plans needs a new planner call.

## Offline test results
Inputs: 33 actual saved first plans with their actual facts. No writer's answer was made for the moved slides; moved_words.py only shows the request and that the old lines are refused. The unit tests are synthetic. Full suite in a partial copy: 2,044 passed and 11 failed. Ten of those are the known failures of this copy. The other, test_filing_is_an_event, fails on clean main as well (see file-noun).

## Related
A1-20261226-settle-a-plan-that-uses-one-fact-twice-and-leaves-another-ou. second-plan-call-after-748, E-236, E-310, E-367, E-504, E-521.
