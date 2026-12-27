---
id: A1-20261227-a-headline-states-as-fact-what-its-own-saved-fact-calls-an-e
title: A headline states as fact what its own saved fact calls an estimate or a proposal
area: engine/claims.py (forecast), engine/repair_round.py
severity: P1
main_commit: edb482d36857c94d4e78ca5f9addbd1a9a66e7c6
status: open
created: 2026-12-27T01:07:42+00:00
---
## Problem
A slide's headline can say that something is happening or decided when the saved fact behind it says "estimates", "could" or "proposed". Two paid builds stopped on this within one night.

## Context
- evening-2026-12-26-v2, eighth try, slide 7, reader 3. Headline: "RBI weighs gold loan relief as retail credit growth slows". Saved fact F06: Jefferies *estimates* that gold loan growth *could* moderate to 25% to 30%, which *could* reduce overall retail credit growth. See commit 1cd2e4e3. This post is being corrected here; please do not change it.
- midday-2026-12-25-v2, slide 5, before its last correction: "Sebi gives newly listed companies a later start", where the fact says Sebi *proposed* it. The corrected headline is "Sebi proposes a later start for new listings", and the post is now certified (reader 5).

Read on main: `claims.forecast` already holds this rule, but it looks only for a printed figure of the estimate, so a headline without a figure is not seen. It also passes the whole slide as soon as one hedge word stands anywhere on it, so a plain "would" or "sees" in the body clears a headline that states the thing as fact.

## Acceptance
- The headline is judged by its own words, and the second line and body by theirs. A hedge elsewhere on the slide does not clear a headline that states the estimated or proposed event as happening.
- It works without a figure: the headline's verb and subject are matched with the clause of the saved fact that carries the hedge, not with any hedge in the fact. A fact can hold one certain part and one estimated part; a headline about the certain part passes.
- The message names the hedge word of the source and a wording that fits the headline's length, so that the repair can use it.
- Both headlines above are named, and Sebi's corrected headline passes. Questions, "plans", "proposes", "may", "sees", "weighs" and an attributed "Jefferies expects" pass.
- Measured on all saved posts: how many headlines it names, how many a paid review had asked about, how many are false alarms, and what it says about certified posts.
- Regression tests for each of these.

## Limits
Offline only, no model calls and no paid builds. Extend `claims.forecast`, no new module. Do not loosen what it catches today. If the match without a figure gives false alarms on certified posts, ship that part as a hint to the words stage, not as a block, and say so.
