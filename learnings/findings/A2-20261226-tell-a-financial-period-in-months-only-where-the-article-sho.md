---
id: A2-20261226-tell-a-financial-period-in-months-only-where-the-article-sho
title: Tell a financial period in months, only where the article shows the year ends in March
area: engine/period_words.py (new), engine/fact_pack.py, engine/slide_build.py
severity: P2
main_commit: 61358e94
status: open
created: 2026-12-26T07:36:05+00:00
updated: 2026-12-26T07:36:05+00:00
revision: 1
related: A1-20261226-write-financial-periods-in-months-a-newcomer-can-read
---
## Problem
Slides print "H1FY27", "Q3 FY27", "FY20". Newcomers stop on them, and each question can cost a paid recheck.

## Evidence
Saved reviews name the code as a question on midday-2026-12-17-v2 slide 7 ("'Q3 FY27' is not explained in months"), midday-2026-12-20-v3 slides 3 and 6 (FY20, end-FY21) and premarket-2026-12-24 slide 6 (FY15). Of 30 saved posts with a fact table, 39 confirmed facts carry a code. A median recheck costs 10,717 tokens, but these reviews had other questions too, so no whole recheck is claimed as saved.

## Reproduction
`python3 months_replay.py` in a copy of the repository. It makes no calls and writes nothing.

## Root cause
The code stands in the fact, so the planner and the slide writer copy it. If they write months on their own, the year is refused as a figure outside the facts.

## Recommendation
Apply periods-in-months.patch. When facts are checked, code writes the months behind the code: "in H1FY27 (April to September 2026)". Every writer and figure check then reads the same months. A slide that still prints the code gets the fact's months, line by line.
A company may use another year; some Indian arms of foreign groups close in September. So the months are written only when an article the fact itself cites shows a March year end, or dates the same quarter or half. Lenders called NBFCs, Indian GDP, the fiscal deficit and the NSE's investor count are taken as March by rule. No company is named in the code.

## Expected improvement
Measured offline: 18 of 39 facts get their months, and five slide lines change. Not measured: how many rechecks this avoids.
The five lines (old code, new words):
- evening-2026-12-25-v2 slide 5, two rows: "EBITDA margin, FY26" to "EBITDA margin, year to March 2026"
- evening-2026-12-25-v2 slide 6, row: "Revenue from operations, FY26" to "Revenue from operations, year to March 2026"
- midday-2026-12-19-v3 slide 4: "over FY2028-29" to "over the year to March 2029"
- premarket-2026-12-24-v2 slide 3, row: "PhonePe net profit, H1FY27" to "PhonePe net profit, April to September 2026"
The two cases you named already read in months in their saved, repaired form. Their facts now carry the months, so a new build would start with them.

## Risks
- 21 facts keep the code, because no cited article dates the year or the code names only part of one. The dividends "for FY27" are the largest group. results.txt lists the facts without evidence.
- An article about two companies with different years could lend one company's evidence to the other. A conflicting year end in the article stops the change.
- Whole years accept half-year accounts to September as evidence of a March year end.
- Headlines are left alone, and so is "FY26 profit", where the months do not fit before the noun.
- A noted fact is about 25 characters longer in the planner's request.

## Offline test results
Inputs: actual saved facts, articles and slides. The unit tests use synthetic sentences. The replay opens no new finding on any slide, and no figure changes. Full suite in a partial copy: 2,036 passed and the same 10 failures as clean main.

## Related
A1-20261226-write-financial-periods-in-months-a-newcomer-can-read. E-454, E-309, E-298.
