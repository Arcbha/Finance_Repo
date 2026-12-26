---
id: A2-20261226-refuse-an-article-with-fewer-than-four-checkable-statements
title: Refuse an article with fewer than four checkable statements before any model call
area: engine/article.py, engine/fact_pack.py, engine/build_now.py
severity: P1
main_commit: 5d914cf6
status: open
created: 2026-12-26T07:20:08+00:00
updated: 2026-12-26T07:20:08+00:00
revision: 1
related: A1-20261226-refuse-an-article-that-is-too-thin-before-any-model-call
---
## Problem
A long article can hold almost nothing a slide can stand on. midday-2026-12-26-v3 (gold) had 480 words, passed the word count, paid for its facts and for two planner calls, and stopped.

## Evidence
Different checkable statements in the saved sources of each named example: midday-2026-12-25-v5 1, midday-2026-12-25-v6 1, midday-2026-12-25-v7 1, midday-2026-12-26-v3 3. The rest of the gold page is advice, forecasts, disclaimers and the same 30% told twice.

## Reproduction
`python3 -c "import sys; sys.path.insert(0, 'engine'); import article; print(article.too_thin(open('studio/carousels/midday-2026-12-26-v3/sources/S01.md').read()))"` with the patch applied.

## Root cause
The gates before the first call count words and look for one figure. Neither says how many different things the page tells.

## Recommendation
Apply thin-article.patch. `article.checkable` counts a sentence once when it brings a new figure, something that happened, or what somebody named said. Advice, hedged forecasts, disclaimers and repeats count for nothing. Fewer than four stops the build with one line, in the free look before a test build and again in the facts stage of a one-story post, where all fetched articles are counted together. Nothing is fetched or added to fill a thin story. Round-ups are not touched.

## Expected improvement
Measured on saved receipts: the three short examples already stop free on main by their word count (E-447), so this adds nothing there. It newly stops midday-2026-12-26-v3, whose two planner calls took 19,836 tokens, and its facts call.
Measured on saved articles: 58 of 342 inbox articles are refused, 54 of them with under 175 words, header included. refusals.csv lists every one.
Estimate: one such story in the last day of builds; how often it will happen again is unknown.

## Risks
- The margin is small. The gold page has 3, the lowest finished posts have 4, 5, 5, 6 and 6. No finished post with a readable article is refused. One finished post, evening-2026-12-04, is refused: its saved page has 26 words because of a paywall, and its facts came from elsewhere. Main refuses it today as well.
- Two longer refusals to judge: "extending-equity-market-hours-not" (unnamed sources arguing against longer hours, saved twice) and a ministry page in Hindi. The count reads English only.
- Four statements do not promise six good slides. The facts stage still decides.

## Offline test results
Inputs: actual saved articles and sources. Tests use the gold page shortened, and synthetic pages. Full suite in a partial copy: the same 10 failures as main, no new one. One existing test page grew from one sentence to four, because one sentence is thin under the new rule.

## Related
A1-20261226-refuse-an-article-that-is-too-thin-before-any-model-call. E-421, E-447, E-462.
