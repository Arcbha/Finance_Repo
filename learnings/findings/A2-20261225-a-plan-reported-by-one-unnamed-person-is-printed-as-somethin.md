---
id: A2-20261225-a-plan-reported-by-one-unnamed-person-is-printed-as-somethin
title: A plan reported by one unnamed person is printed as something that will happen
area: engine/meaning_words.py, engine/slide_build.py
severity: P2
category: financial-accuracy
main_commit: 43d4b52c
status: open
created: 2026-12-25T22:03:13+00:00
updated: 2026-12-25T22:03:13+00:00
revision: 1
---
## Problem
A slide says the RBI "will" do something. The verified fact says it "plans to", according to one person familiar with its thinking. A reader may take a reported intention for an announced decision.

- **Affected post:** evening-2026-12-21-v5, slide 7. The headline says "RBI plans to favour …", and the line under it says "The RBI will favour these VRR loans over its other cash tools."
- **Affected modules:** the meaning checks on finished slides, and the review's own words printed by code.
## Evidence
Actual saved files. Fact F06: "The RBI plans to prioritise VRRs of varying maturities over other tools to manage upcoming CD redemptions, a person familiar with the central bank's thinking said." The post ended on 26 December at 02:33 IST. Its only open point is another slide; no paid look and no check named this line.
## Root cause
`meaning_words.swapped` already refuses "will" for "plans to", but only when the slide uses the source's own verb. "Will prioritise" is refused; "will favour" passes, because the source says "prioritise". The slide also drops where the claim comes from.
## Reproduction
On main 43d4b52c call `meaning_words.swapped` with slide 7's saved line and the text of F06: nothing is reported. Change "favour" to "prioritise" and it is reported.
## Recommendation
Compare the actor too: "The RBI will …" is refused when the source says "The RBI plans to …" (or may, could, aims to, is expected to) and never says "will". The patch does this. Separately, consider "is reported to plan" when a fact rests on one unnamed person; that would not name the source.
## Expected improvement
One wrong certainty in 138 slides. No token saving claimed.
## Risks
"Readers will see", "will help" and similar lines about the reader are fine and must stay allowed. The check only looks at a named actor that stands in the source with a plan.
## Offline test results
Actual saved inputs: 476 printed lines on 138 slides of 22 posts, against their own facts. Only this line is newly refused. Three new tests pass, and 265 tests of the meaning, fact, claim and repair checks pass together. The whole suite was not run with this second patch.
## Related
The "will still" promise finding, already verified, covers another wording.
