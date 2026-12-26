---
id: A2-20261226-the-planner-still-hears-two-rules-about-the-affected-group-a
title: The planner still hears two rules about the affected group, and invents "valuation watchers"
area: engine/editorial_coordinator.py, engine/edition.py, engine/slide_build.py, engine/repair_round.py, engine/reviewer_words.py, engine/recheck.py, engine/cold_read.py
severity: P2
category: editorial-quality
main_commit: 040b018b2d363b4dc52dd50080c5e3a8edbb9bc7
status: open
created: 2026-12-26T10:31:24+00:00
updated: 2026-12-26T10:31:24+00:00
revision: 1
---
## Problem
A deep dive has to name the people the news affects once (E-437). The planner's request still holds the older rule that says every slide names its group "WORD FOR WORD inside its heading or dek", and it still asks every slide to fill the `who` field. The planner answers with one invented group a slide, and the lines make no sense to the reader.

## Evidence
All from actual saved plans and actual saved first reviews.
- All three plans bought after E-437 was merged do it (midday-2026-12-17-v3, evening-2026-12-18-v2, midday-2026-12-26-v2). Siemens has "Siemens Limited traders", "order watchers", "production teams", "sales teams", "chart watchers", "valuation watchers" and "readers", one a slide.
- What the reader said: "Siemens Limited valuation watchers pay about that many rupees" gave "People who watch a valuation are not the ones paying". "The reported peak at NSE put its shareholders at a new high" gave "does not make sense". "Its shareholders went from a net loss to a net profit" gave "the company made the loss".
- In the 16 first reviews saved since 25 December that could be read, 37 of 136 questions stand on a line that carries the group. By my reading, the forced group itself is the cause of 16 of the 136, on 11 posts. In the three plans after E-437 it is 5 of 27.
- Against the idea: lines with the group are not questioned more often than lines without it (35 against 43 percent of deks). So this removes one kind of question. It will not make a first review pass by itself.
- The group also reached later steps. The desk pack prints `who:` for slides that E-437 excused, and the desk and repair requests tell the model to keep it.

## Reproduction
From a repository copy: `python3 group_lines.py 2026-12-17` prints the counts and every questioned line (group_lines.txt). The request itself: `editorial_coordinator.prompt_for("midday-…")` on main holds both "WORD FOR WORD inside its heading or dek" and "One slide, the one where the news reaches those people".

## Root cause
E-437 replaced one of the two sentences about the group. The other stands about 15 lines higher in the same request. "Never the same shareholders on slide after slide" then pushes towards a new name each time.

## Recommendation
Apply invented-reader-groups.patch. No new switch.
- A deep dive's request no longer holds the "word for word" rule. One slide fills `who`, the others leave it empty.
- Code fills an empty `who` from the slide that names the group, so every later check has its value and nothing new can be refused as missing.
- The slide words, repair and desk requests get the group only for the slide that has to name it.
- Pre-market and post-market posts are unchanged: there each slide is its own story.

## Expected improvement
Estimated, not measured: about one question less in a first review (16 over 16 reviews). Tokens cannot be told offline, since most first reviews have eight or more questions. The deep-dive request gets slightly shorter.

## Risks
- Only a new plan can show what the planner writes once the rule is gone.
- A post open at the moment of the merge may ask one words or repair request again, since its text changes.
- If the planner fills no group at all, the plan is asked for one, as today.

## Offline test results
Actual inputs: 33 saved first plans, 15 pass without a second call before and after, same reasons. The same plans with the group emptied on the other slides (a simulation of the new answer): also 15 of 33. The earlier count on b67dd8f6 was 17; the two that differ now echo follow lines of posts made after them, so that is an effect of replaying old plans.
Synthetic inputs: four new tests in test_group_told_once.py. Full engine tests on 040b018b together with other-company, own-facts and cut-with-repeat: 2,144 passed, 27 skipped, none failed. It applies on its own and after those patches.

## Related
E-437, E-468. own-facts.
