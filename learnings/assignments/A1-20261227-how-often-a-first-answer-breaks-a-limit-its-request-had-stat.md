---
id: A1-20261227-how-often-a-first-answer-breaks-a-limit-its-request-had-stat
title: How often a first answer breaks a limit its request had stated, and which wording would have prevented it
area: engine/slide_build.py, engine/edition_plan.py, engine/editorial_coordinator.py, engine/creative_director.py (the requests)
severity: P1
main_commit: 962d021336c8da0cf1a9739ffa0073512847f24d
status: open
created: 2026-12-27T08:03:03+00:00
---
## Problem
The second round of the five stories certified one of five (SpiceJet, 81,393 tokens in two builds, reader 5). Three of the four stops are answers that broke a limit the writer had been told. Each is a small fix after the event. The larger question is why the first answers break the limits, and how often.

## Context
Stops of round two: US stocks (v6), a cover repair of 17 words for 16; stock split (v3), slide 4 printed its headline's 1.98% again inside a numbered list, three answers in a row; dividend payers (v4), a planned headline of 13 words for 12 and a body of 44 for 38. Forex reserves (v2) stopped at the look check and the clip, which is another matter.

**These four stops are being fixed here, please build nothing for them**, and leave the five posts alone.

## Acceptance
- From the saved requests and answers (.paid-calls.json, steps.jsonl) of the last 20 builds: for the plan, the slide words and the cover call, how many first answers broke each kind of limit (words, a figure repeated, a figure not in the fact, a term unexplained, others), how many were settled by code, how many cost another call and how many tokens that was.
- For the three costliest kinds: how the request states that limit today (place, wording, whether an example or another line of the same request contradicts it), and one proposed wording or a change of the answer's form that makes the fault impossible (for example separate fields, or a limit given per field instead of for the slide).
- Requests get no longer: say the characters before and after. If a rule can be dropped because code settles it surely, name it.
- One pull request with the wording changes, behind a switch if they alter what is asked, and the list of what only a paid build can show. The measurement comes first; send it even if the pull request isn't ready.

## Limits
Offline only, no model calls and no paid builds. No quality or accuracy check is loosened. The saved-artwork patch stays held until these five are certified.
