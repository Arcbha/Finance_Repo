---
id: A2-20261226-a-page-heading-glued-to-a-sentence-fills-the-fact-count-and
title: A page heading glued to a sentence fills the fact count and pays for a plan that cannot pass
area: engine/fact_pack.py (GLUED, top_up)
severity: P2
category: reliability
main_commit: dd545350
status: open
created: 2026-12-26T04:12:06+00:00
updated: 2026-12-26T04:12:06+00:00
revision: 1
---
## Problem
The gold post (midday-2026-12-26-v3) stopped at its plan at 09:39 IST on 26 December after two planner calls, 10,800 and 9,036 tokens. Its last confirmed fact is a page fault: "MCX gold price down nearly 30%Notably, Gold has witnessed significant volatility in 2026 …". It is marked OK, could be printed on a slide, and says nothing the first fact does not say.

- **Affected post:** midday-2026-12-26-v3.
- **Affected module:** `fact_pack.top_up`, which adds the article's own sentences when a deep dive is short of facts.
## Evidence
Actual saved files. Seven facts came from the model, five were confirmed, and this sentence was added to reach six. The plan was refused because slide 5 repeated slide 4's fact (F07) while F06 had no slide. F06 is advice to readers: put 5% to 10% of a portfolio in gold for three to five years. Both answers left it out. The answers are not saved, so whether that was the reason is a guess.
## Root cause
`GLUED` recognises a heading run into the next sentence only after a letter or a full stop, not after a percentage.
## Reproduction
`fact_pack.GLUED.search("MCX gold price down nearly 30%Notably, Gold has …")` finds nothing on main.
## Recommendation
One-line patch attached: a percentage followed directly by a capitalised word is glued. The story then counts five facts and either takes a real sixth or stops before the planner. For Account 1 to decide, no patch: hold facts that tell readers what to buy or how much to hold. The desk's rule already bars buy and sell calls, and the top-up already skips "investors should".
## Expected improvement
Measured: the faulty fact is refused. Estimate: about 19,800 tokens not spent on this story, if no other sentence qualifies.
## Risks
A thin story stops earlier instead of trying its luck. That is intended, but it is one post fewer.
## Offline test results
Actual inputs: of 3,809 sentences in 154 saved articles, 8 have this fault; all 8 are headings or list lines run together. Two new tests; the first fails before the patch. The test files that touch `fact_pack`: 466 passed.
## Related
E-374 introduced the top-up. E-446 and E-447 stop thin pages by length, not by glued headings.
