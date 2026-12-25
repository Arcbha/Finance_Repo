---
id: A2-20261225-keeping-the-planner-s-own-slide-words-no-longer-saves-tokens
title: Keeping the planner's own slide words no longer saves tokens worth a switch
area: engine/slide_build.py
severity: P3
category: efficiency
main_commit: 0943d09f
status: open
created: 2026-12-25T18:28:21+00:00
updated: 2026-12-25T18:28:21+00:00
revision: 1
---
Category: efficiency. New evidence on a held recommendation, to close it.

## Problem
The under-75K model counts 1,500 tokens for sending DeepSeek only the slides whose planned words fail (step 5, `slide-words.patch`, held).

## Evidence
The patch was refitted to 2a83f27f and run on the four plans of 25 December. **Inputs: actual saved Sol and DeepSeek answers.** It kept 2 of 24 slides. The first request shrank by 800 to 873 characters on two posts and by nothing on the other two. On 24 December it kept 20 of 47 slides on older plans.

## Root cause
Newer checks (plain terms, "% of what", causes, repeats) refuse most planned bodies, so DeepSeek is asked for them anyway.

## Reproduction
Refit the patch, turn on `23_planner_words`, and run `words_after.py` from the second-planner-call finding.

## Recommendation
Do not build it for tokens. Set step 5 of the under-75K model to zero: about 62,500 for a clean pass after the other steps, not 61,000. One part is worth keeping in mind: when three rounds failed on postmarket-2026-12-16-v2 slide 3, code finished the slide from the fact, and the stage would have passed instead of stopping. That is one case, so it is a lead for the recovery work, not a claim.

## Expected improvement
None. It removes a planned change.

## Risks
None: nothing changes in the engine.

## Offline test results
101 passed, 2 failed in the refitted copy. The two failures are this patch's own tests, which newer checks have overtaken. The patch is not proposed.

## Related
Supersedes step 5 of UNDER-75K. The faster `voice.copied` in `crash-fixes.patch` is closed too: the same replay took 61 seconds with it and 62 without.
