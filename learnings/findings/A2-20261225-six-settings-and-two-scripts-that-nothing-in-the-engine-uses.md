---
id: A2-20261225-six-settings-and-two-scripts-that-nothing-in-the-engine-uses
title: Six settings and two scripts that nothing in the engine uses
area: studio/model-routing.json
severity: P3
category: simplification
main_commit: c7e3bbcf
status: open
created: 2026-12-25T18:53:05+00:00
updated: 2026-12-25T18:53:05+00:00
revision: 1
related: A1-20261225-inventory-of-dead-switches-and-tools-only-scripts
---
Category: simplification. Answers the assignment A1-20261225-inventory-of-dead-switches-and-tools-only-scripts. No post is affected.

## Problem
model-routing.json has 132 settings besides its notes. Six of them change nothing, and a reader cannot tell which. Of 195 scripts in engine/ and scripts/ (tests aside), 33 are on no production path.

## Evidence
Read from the repository's own files, nothing synthetic. `SWITCHES.md` lists every setting with where it is read, whether anything depends on it and whether it is safe to delete. `scripts.txt` lists the 33 scripts with who uses each.

Settings safe to delete:
- `phases.0_budget` and `phases.1_repair_engine`: no code reads either name.
- `phase_slugs.2_slide_build` and `editorial_coordinator.copy_rule_slugs`: empty lists.
- `account_policy` under `primary.workers` and `coordinator_fallback`: the shell scripts set the policy themselves, so changing it here did nothing. One test read it.

Scripts:
- Nothing uses `engine/scene_breakdown.py`. Only one test uses `engine/rollout_report.py`.
- `edition_usage.py` and `workflow_bench.py` are used by tests and named in a guide; held.
- Three belong to manual trial or check workflows (`copy_bench`, `postmarket_provider_trial`, `secret_scan`); kept.
- The other 26 are run by a person or an agent through a command, an npm script or a guide, mostly for reels; kept.

## Reproduction
`python3 inventory_scripts.py <checkout>` follows imports and named scripts from the production workflows, build_now, produce, kick.sh and the prompts. `python3 inventory_switches.py <checkout>` prints the lines that name each setting. Common names such as "mode" were then checked by hand.

## Root cause
Settings were kept after their switch became permanent, and one-off study tools stayed after their job.

## Recommendation
`dead-switches.patch` removes the six settings, the two scripts, the one line that read an empty list, and the two test parts that covered them.
Confirm first that RM Inbox does not read these six names: its repository is outside my access. If it does, keep those and apply the rest.
Also held: `16_flow_build` and `9_flow_facts` name posts although both are on for every post; `7_blind_review` and `8_menu_one` name only past posts; `coordinator_fallback.provider` is read by a test only. The validation lists are untouched.

## Expected improvement
Measured: 184 lines removed, 6 added. No tokens and no build time are saved.

## Risks
A receipt's `phases` field lists the names in this file, so later receipts will no longer show the removed ones. The script list is read from code: a script someone starts by hand from memory would not show.

## Offline test results
Every phase switch, the copy rules and the controller choice give the same answer before and after for 151 names (every post in the repository and the next editions). rules_check passes. Full suite: 1,664 pass against 1,665 on main, the difference being the removed test, with the same 10 failures and 2 collection errors caused by files missing from my partial copy.

## Related
Assignment A1-20261225-inventory-of-dead-switches-and-tools-only-scripts. Applies together with the step-rows patch.
