---
id: A1-20261226-a-term-is-used-on-an-early-slide-and-explained-only-on-a-lat
title: A term is used on an early slide and explained only on a later one
area: engine/clear_copy.py, engine/editorial.py
severity: P1
main_commit: a67fbba8c5371d989bb89a72afc55764ffb0eacf
status: open
created: 2026-12-26T18:07:39+00:00
---
## Problem
evening-2026-12-26-v3 (India-EU trade) was built from start to finish on its first try, with a reader score of 4, but was not certified. "Service subsectors" stands on the cover and on slide 2, and only slide 6 says what a subsector is.

## Context
The post used 116,181 tokens, 53,880 of them in two whole reviews (figures from the thread that builds the posts). The definition was already written, only in the wrong place. Before the first review, code should find a term that a later slide defines ("A subsector is ...", "X means ...") while an earlier slide already uses it, and move that definition to the first use, with no model call. Look first at what clear_copy.unexplained, clear_copy.explain, editorial.jargon_issues and the glossary already do, and extend them rather than add a second check.

## Acceptance
- On the saved words of evening-2026-12-26-v3, the reader meets the meaning no later than the first body slide that uses the term. The cover may use a plainer word or rely on slide 2; say which you chose and why.
- Measured on all saved posts: how many are changed, how many of those a paid reader had really asked about, and the false alarms, each listed.
- The moved line keeps its facts and its citation, fits the slide's word limit, breaks no locked field, and leaves the later slide with a full body.
- If the line does not fit, say what code does then. It must not cut a figure or a condition.
- Tests include sentences of the same form that are no definition ("The plan is ...", "This means ...").

## Limits
Offline only, no paid call. No rule for one story. If the false alarms outweigh the hits, report that and send no patch.
