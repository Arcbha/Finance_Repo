---
id: A2-20261226-a-fact-about-another-company-without-its-name-was-added-to-t
title: A fact about another company, without its name, was added to the Jakson Powergen story
area: engine/fact_pack.py (top_up)
severity: P0
category: financial-accuracy
main_commit: 6d0095748ebc8e6bf8444a8e79a2872b961ed21c
status: open
created: 2026-12-26T10:07:21+00:00
updated: 2026-12-26T10:20:31+00:00
revision: 3
---
## Problem
midday-2026-12-26-v6 tells that Jakson Powergen filed IPO papers. Its fact list holds F07: "Under the OFS, promoter Navratanmal Jeetmal Ganna will sell shares worth up to ₹120 crore …". That is Baanganga Gold's offer, from a related article (S02). The sentence names no company, so any slide that tells it would give Jakson another company's promoters and share sale. Nothing was printed: the build stopped at the plan. It stopped with the instruction "F07 has no slide: tell one of those", so the engine was asking for the wrong fact.

## Evidence
Actual saved files: facts.json (F07, own_sentence true, source S02), sources/S02.md (headline: Baanganga Gold gets Sebi nod), sources.json (S01 is the story's own article).
Of the 9 sentences code has added this way so far, in 7 posts, 8 come from the story's own article and 1 is this one. No finished post is affected.

## Reproduction
Read the two files above. `python3 ownsent.py <repository copy>` lists, for all saved deep dives, which sentences may still be added.

## Root cause
When a deep dive is short of facts, `top_up` adds plain sentences of every fetched article (E-374). It checks that the sentence is true to its article, not that the article is about this company.

## Recommendation
**Pull request #763 (E-514) answers this for new sentences. Merge it before own-facts.patch**, which hands unused facts to slides by code. other-company.patch is then not needed.
#763 leaves one gap, on the actual saved files of midday-2026-12-26-v6: F07 is still in its facts.json.
1. If the facts stage is reused (its candidates did not change), nothing checks F07 again and the plan is asked for it once more.
2. If the facts are drafted again and come up short, `top_up` puts the saved F07 back, because rows of an earlier attempt skip the new test.
Take F07 out of facts.json and notes.md before the next attempt, and apply saved-fact.patch on top of #763: a sentence that code added earlier has to pass the same test.

## Expected improvement
Measured: on 10 saved deep dives with several articles, 119 sentences can no longer be added and 100 still can.
No token saving is claimed. A story that stays short stops at the facts, before the planner.

## Risks
Some true sentences are lost, for example one about Straive's offer that names only EQT. The post is then one fact shorter.
Facts the model itself drafts from a related article are not covered. I read the 13 saved ones that cite only another article and name nothing of the lead headline: only F07 is wrong. (Two of them are about the wider market or another bank and say so.)

## Offline test results
#763 and #762 merged together at this main commit: the whole suite passes (engine and tools/learnings; one module needed PyYAML and was run again with it).
Actual saved files, `python3 saved_fact.py <repository copy>`: #763 alone puts F07 back; with saved-fact.patch it does not.
`python3 other_articles.py <repository copy>`: on the saved deep dives with several articles, #763 lets no sentence through that names only the other article's company.
Earlier measurement for other-company.patch: a synthetic test fails without it and passes with it.

## Related
E-374, A2-20261226-a-plan-that-uses-one-fact-twice-is-settled-by-code-and-the-s
