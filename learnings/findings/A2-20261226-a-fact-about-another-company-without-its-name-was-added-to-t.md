---
id: A2-20261226-a-fact-about-another-company-without-its-name-was-added-to-t
title: A fact about another company, without its name, was added to the Jakson Powergen story
area: engine/fact_pack.py (top_up)
severity: P0
category: financial-accuracy
main_commit: d90107383b02995d72b005fb41fec989b1f70558
status: open
created: 2026-12-26T10:07:21+00:00
updated: 2026-12-26T10:07:21+00:00
revision: 1
---
## Problem
midday-2026-12-26-v6 tells that Jakson Powergen filed IPO papers. Its fact list holds F07: "Under the OFS, promoter Navratanmal Jeetmal Ganna will sell shares worth up to ₹120 crore …". That is Baanganga Gold's offer, from a related article (S02). The sentence names no company, so any slide that tells it would give Jakson another company's promoters and share sale. Nothing was printed: the build stopped at the plan. It stopped with the instruction "F07 has no slide: tell one of those", so the engine was asking for the wrong fact.

## Evidence
Actual saved files: facts.json (F07, own_sentence true, source S02), sources/S02.md (headline: Baanganga Gold gets Sebi nod), sources.json (S01 is the story's own article).
Of the 10 sentences code has added this way so far, in 7 posts, 9 come from the story's own article and 1 is this one. No finished post is affected.

## Reproduction
Read the two files above. `python3 ownsent.py <repository copy>` lists, for all saved deep dives, which sentences may still be added.

## Root cause
When a deep dive is short of facts, `top_up` adds plain sentences of every fetched article (E-374). It checks that the sentence is true to its article, not that the article is about this company.

## Recommendation
Apply other-company.patch before own-facts.patch (A2-20261226-a-plan-that-uses-one-fact-twice-is-settled-by-code-and-the-s): that patch gives unused facts to slides by code and would have used F07.
A sentence from the story's own article may be added as today. One from another article has to name the story's company itself. Words such as Sebi, NSE or IPO do not count as that name.
Take F07 out of midday-2026-12-26-v6 before its next attempt; saved facts are not checked again by this patch.

## Expected improvement
Measured: on 10 saved deep dives with several articles, 119 sentences can no longer be added and 100 still can.
No token saving is claimed. A story that stays short stops at the facts, before the planner.

## Risks
Some true sentences are lost, for example one about Straive's offer that names only EQT. The post is then one fact shorter.
Facts the model itself drafts from a related article are not covered. I read the 13 saved ones that cite only another article and name nothing of the lead headline: only F07 is wrong. (Two of them are about the wider market or another bank and say so.)

## Offline test results
New test with synthetic articles: fails on main by design of the case, passes with the patch. The other 12 tests of the file pass. Measurement on actual saved articles.

## Related
E-374, A2-20261226-a-plan-that-uses-one-fact-twice-is-settled-by-code-and-the-s
