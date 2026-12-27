---
id: A2-20261227-the-five-fresh-builds-of-27-december-against-the-targets-and
title: The five fresh builds of 27 December against the targets, and the fault behind each stop (answers the assignment)
area: engine/cover_build.py, engine/fact_pack.py, engine/fig_meaning.py, engine/slide_build.py, engine/creative_director.py
severity: P1
category: reliability
main_commit: 8c5a483acd0e5423c272fda4bbd35b3b66e8e2c7
status: open
created: 2026-12-27T05:12:19+00:00
updated: 2026-12-27T05:12:19+00:00
revision: 1
related: A1-20261227-read-the-five-fresh-stories-as-they-land-and-hold-engine-cha
---
## Problem
None of the five fresh stories finished on its one build. The target is not met. The averages below describe unfinished posts and can't be read as the cost of a post.

Affected posts: evening-2026-12-27-v2, -v3, -v4, -v6, -v7. Modules: the five named above.

## Evidence
Inputs: actual saved builds, one each, on the same engine. All figures here are measured, from the build records; dollars are the engine's own estimate of the purchases.

| Post | Stopped at | Tokens | Bought | Minutes | Reader |
|---|---|---|---|---|---|
| v2, RBI reserves | cover options | 41,172 | 0.050 dollars, 2 pictures | 6.4 | not reached |
| v3, Stylam split | plan | 22,031 | nothing | 2.5 | not reached |
| v4, dividend payers | cover clip and review | 75,758 | 0.205, 8 pictures and 1 clip | 14.0 | 2 of 5 |
| v6, US markets | slide words | 23,570 | nothing | 2.9 | not reached |
| v7, SpiceJet | cover options | 42,404 | 0.050, 2 pictures | 5.8 | not reached |
| Together | 0 of 5 finished | 204,935 | 0.307 | 31.6 | |
| Target, per finished post | 1.5 builds | 110,000 | 0.20 here, 0.23 by Archit's card of 26 December | | at least 4 |

Tokens by stage:

| Post | Facts | Plan | Slides | Cover design | Review | Repair |
|---|---|---|---|---|---|---|
| v2 | 2,015 | 10,729 | 6,746 | 21,682 | | |
| v3 | 1,880 | 20,151 | | | | |
| v4 | 2,680 | 11,054 | 7,875 | 22,918 | 29,044 | 2,187 |
| v6 | 2,073 | 10,586 | 10,911 | | | |
| v7 | 1,509 | 10,868 | 7,728 | 22,299 | | |

## Root cause
Ranked by the tokens of the build that each one ended:
1. **v4, 75,758.** Three of ten true facts were lost: the page's sub-headings are glued to the next sentence ("TCSTCS shares", "trendShares of HCLTech"), so the figure belonged to a name nobody has. 66 of 173 saved articles have such places. The cover also used a layout on the resting list. The director was never told: its prompt reads fresh-brief.md, which no step writes any more. The clip was refused too (picture moved by 9.2; one line lay 56% over the movement, 35% allowed). The clip has no fix here.
2. **v7, 42,404.** The free check measured the headline as a block (420 px). The paid gate measures the letters (about 449 px, 432 allowed).
3. **v2, 41,172.** One word of the second line stood over a palm trunk. The free step measured whole blocks.
4. **v6, 23,570.** Three paid answers for two slides, each judged only whole. A good dek stood in one and a good body in another.
5. **v3, 22,031.** Three of nine facts were lost. "The stock" was taken for a thing apart from the company, because the title begins "Stock split". A moved record date told in two sentences was wanted in one.

## Reproduction
`pytest engine/test_step_in.py engine/test_moved_day.py engine/test_fresh_five.py`. Each stop was also repeated from the build's own saved files: facts through `fact_pack.check`, v6's three saved answers through `slide_build.plan`, both covers through `poster.py concepts`.

## Recommendation
1. Merge pull request 814 (E-596 to E-601).
2. Build the same five again, one build each, on that main. They stay counted as second builds.
3. Your two new assignments (plans that repeat a fact, slides that point at nothing) are begun here. If you prefer one more change of the engine before the second round, wait for them.

## Expected improvement
- Measured: the fault behind each stop is gone offline. Of 430 saved facts of 48 posts, nine change, all from lost or held to confirmed.
- Estimated: a first build that finishes costs about 75,000 tokens and 0.205 dollars. That is v4's build, which ran every paid step once.
- Unknown: whether the five now finish. v3 and v6 stopped before their cover, so later faults there have not been seen.

## Risks
- A slide put together from whole sentences can be plainer than a written one. It is used only where the build would have stopped, and every check still has to pass.
- A name written as one word in only one place, whose halves are both words of the article, would be split ("EconomicTimes" is, in two articles). It changes how the text is read, never what is printed.

## Offline test results
Full suite: 2,617 passed, 10 skipped, 1 failed. The failure was a test that expected the old headline height (620 px, now 646); it is corrected and its file passes. 315 cases and 17 faults pass. Sessions: 10 of 11; postmarket-2026-12-21-v2 fails the same way on main.

## Related
Pull request 814; A1-20261227-a-plan-with-a-story-of-six-facts-stops-on-repeats-that-code; A1-20261227-slides-point-at-things-they-never-name-or-give-dividend-paye.
