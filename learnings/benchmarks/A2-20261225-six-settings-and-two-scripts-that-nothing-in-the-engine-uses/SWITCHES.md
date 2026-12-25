# Every switch in studio/model-routing.json on main c7e3bbcf

`note` texts are left out. "Validation" = a list the validation posts use, kept as the limits ask.

| Switch | Read at | Still used | Safe to delete |
|---|---|---|---|
| primary | engine/allocation.py:160, engine/deepseek_proxy.py:26 | yes | no |
| primary.mode | engine/studio_run.sh:34, whitepaper.py:221 | yes | no |
| primary.provider | engine/deepseek_proxy.py:26 (ROUTE) | yes | no |
| primary.model | engine/deepseek_proxy.py:31 | yes | no |
| primary.base_url | engine/deepseek_proxy.py:6, engine/deepseek_proxy.py:27 | yes | no |
| primary.workers | engine/flash_agent.py:389 | yes | no |
| primary.workers.provider | engine/planner_studio_run.sh:25, flash_run.sh:9 | yes | no |
| primary.workers.model | engine/flash_run.sh:9, flash_agent.py:391 | yes | no |
| primary.workers.account_policy | nothing | no | **yes, the shell sets it itself** |
| primary.workers.back_to_flash | nothing | no, it is a note under another name | keep, it holds the editor's words |
| primary.planner_order | engine/editorial_coordinator.py:148, engine/planner_studio_run.sh:153 | yes | no |
| primary.economics | engine/edition_budget.py:1, engine/edition_budget.py:14 | yes | no |
| primary.economics.target_post_usd | engine/edition_budget.py:72, engine/post_budget.py:33 | yes | no |
| primary.economics.low_balance_usd | engine/flash_balance.py:8, engine/flash_balance.py:28 | yes | no |
| primary.economics.min_balance_usd | engine/flash_balance.py:7, engine/flash_balance.py:28 | yes | no |
| primary.economics.handover_calls | engine/flash_agent.py:41 | yes | no |
| primary.economics.stage_safeguards | engine/flash_agent.py:49, engine/readiness.py:94 | yes | no |
| primary.economics.stage_safeguards.mode | engine/flash_agent.py:88, readiness.py:104 | yes | no |
| primary.economics.stage_safeguards.limits | engine/flash_agent.py SAFE | yes | no |
| primary.economics.stage_safeguards.limits.selection | engine/flash_agent.py, KINDS | yes | no |
| primary.economics.stage_safeguards.limits.facts | engine/flash_agent.py, KINDS | yes | no |
| primary.economics.stage_safeguards.limits.planning | engine/flash_agent.py, KINDS | yes | no |
| primary.economics.stage_safeguards.limits.slides | engine/flash_agent.py, KINDS | yes | no |
| primary.economics.stage_safeguards.limits.cover | engine/flash_agent.py, KINDS | yes | no |
| primary.economics.stage_safeguards.limits.repairs | engine/flash_agent.py, KINDS | yes | no |
| primary.economics.stage_safeguards.emergency_calls | engine/flash_agent.py:87, engine/readiness.py:95 | yes | no |
| primary.economics.stage_safeguards.idle_calls | engine/flash_agent.py:88, engine/flash_agent.py:814 | yes | no |
| primary.economics.stage_safeguards.max_rounds | engine/flash_agent.py:602, engine/flash_agent.py:603 | yes | no |
| primary.economics.budget | .github/workflows/copy-bench.yml:17, .github/workflows/copy-bench.yml:40 | yes | no |
| primary.economics.budget.enforce | engine/deepseek_proxy.py:102, engine/flash_agent.py:88 | yes | no |
| primary.economics.budget.ceiling_usd | engine/post_budget.py:33 | yes | no |
| primary.economics.budget.essential_from_usd | engine/post_budget.py:34 | yes | no |
| primary.economics.budget.next_call_margin | engine/post_budget.py:34 | yes | no |
| primary.economics.budget.phase_slugs | engine/clear_copy.py:2, engine/codex_lean.py:9 | yes | no |
| primary.economics.budget.phase_slugs.21_small_review | engine/small_review.py:13, engine/small_review.py:23 | yes | no |
| primary.economics.budget.phase_slugs.21_lean_plan | engine/codex_lean.py:9, engine/codex_lean.py:18 | yes | no |
| primary.economics.budget.phase_slugs.22_lean_opus | engine/creative_director.py:594 | yes | no |
| primary.economics.budget.phase_slugs.23_low_effort_opus | engine/creative_director.py:597, engine/creative_director.py:604 | yes | no |
| primary.economics.budget.phase_slugs.20_reviewer_words | engine/reviewer_words.py:8, engine/reviewer_words.py:14 | yes | no |
| primary.economics.budget.phase_slugs.18_free_motion | engine/soft_motion.py:2, engine/soft_motion.py:19 | yes | no |
| primary.economics.budget.phase_slugs.19_short_clip | engine/poster.py:628 | yes | no |
| primary.economics.budget.phase_slugs.16_flow_build | engine/flow_build.py:17, engine/flow_build.py:34 | no, the phase itself is on for every post | held: finished posts named in it, harmless |
| primary.economics.budget.phase_slugs.17_early_checks | engine/allocation.py:15, engine/dry_run.py:15 | yes | no |
| primary.economics.budget.phase_slugs.15_clear_copy | engine/clear_copy.py:2, engine/clear_copy.py:24 | yes | no |
| primary.economics.budget.phase_slugs.13_lean_creative | engine/creative_director.py:591 | yes | no |
| primary.economics.budget.phase_slugs.2_slide_build | engine/edition_flow.py:36, engine/editorial_coordinator.py:366 | no | **yes, an empty list** |
| primary.economics.budget.phase_slugs.12_reserve_stories | engine/rehearse_crash.py:290, engine/reserve_stories.py:7 | yes | no |
| primary.economics.budget.phase_slugs.11_inline_review | engine/cold_read.py:25, engine/cold_read.py:306 | yes | no |
| primary.economics.budget.phase_slugs.10_lean_roles | engine/studio_role.py:140 | yes | no |
| primary.economics.budget.phase_slugs.9_flow_facts | engine/flow_facts.py:13, engine/flow_facts.py:30 | no, the phase itself is on for every post | held: finished posts named in it, harmless |
| primary.economics.budget.phase_slugs.7_blind_review | engine/cold_read.py:18, engine/cold_read.py:295 | only for the past posts it names | held until those posts are closed |
| primary.economics.budget.phase_slugs.8_menu_one | engine/menu_one.py:12, engine/menu_one.py:27 | only for the past posts it names | held until those posts are closed |
| primary.economics.budget.phase_slugs.3_fact_pack | engine/edition_flow.py:36, engine/fact_pack.py:3 | yes | no |
| primary.economics.budget.phase_slugs.article_figures | engine/edition_flow.py:36, engine/route_report.py:50 | yes | no |
| primary.economics.budget.phases | engine/cold_read.py:18, engine/cold_read.py:25 | yes | no |
| primary.economics.budget.phases.21_small_review | engine/small_review.py:13, engine/small_review.py:23 | yes | no |
| primary.economics.budget.phases.23_low_effort_opus | engine/creative_director.py:597, engine/creative_director.py:604 | yes | no |
| primary.economics.budget.phases.22_lean_opus | engine/creative_director.py:594 | yes | no |
| primary.economics.budget.phases.21_lean_plan | engine/codex_lean.py:9, engine/codex_lean.py:18 | yes | no |
| primary.economics.budget.phases.20_reviewer_words | engine/reviewer_words.py:8, engine/reviewer_words.py:14 | yes | no |
| primary.economics.budget.phases.18_free_motion | engine/soft_motion.py:2, engine/soft_motion.py:19 | yes | no |
| primary.economics.budget.phases.19_short_clip | engine/poster.py:628 | yes | no |
| primary.economics.budget.phases.16_flow_build | engine/flow_build.py:17, engine/flow_build.py:34 | yes | no |
| primary.economics.budget.phases.0_budget | nothing | no | **yes** |
| primary.economics.budget.phases.1_repair_engine | nothing | no | **yes** |
| primary.economics.budget.phases.2_slide_build | engine/edition_flow.py:36, engine/editorial_coordinator.py:366 | yes | no |
| primary.economics.budget.phases.3_fact_pack | engine/edition_flow.py:36, engine/fact_pack.py:3 | yes | no |
| primary.economics.budget.phases.6_image_trial | engine/seedream.py:81, engine/slide_build.py:1271 | yes | no |
| primary.economics.budget.phases.4_cover_build | engine/build_now.py:70, engine/cover_build.py:3 | yes | no |
| primary.economics.budget.phases.7_blind_review | engine/cold_read.py:18, engine/cold_read.py:295 | yes | no |
| primary.economics.budget.phases.14_fast_cover_upscale | engine/cover_build.py:660 | yes | no |
| primary.economics.budget.phases.13_lean_creative | engine/creative_director.py:591 | yes | no |
| primary.economics.budget.phases.12_reserve_stories | engine/rehearse_crash.py:290, engine/reserve_stories.py:7 | yes | no |
| primary.economics.budget.phases.11_inline_review | engine/cold_read.py:25, engine/cold_read.py:306 | yes | no |
| primary.economics.budget.phases.10_lean_roles | engine/studio_role.py:140 | yes | no |
| primary.economics.budget.phases.9_flow_facts | engine/flow_facts.py:13, engine/flow_facts.py:30 | yes | no |
| primary.economics.budget.phases.8_menu_one | engine/menu_one.py:12, engine/menu_one.py:27 | yes | no |
| primary.price_per_m | engine/deepseek_proxy.py:29, engine/edition_budget.py:27 | yes | no |
| primary.price_per_m.input | engine/edition_budget.py:27 | yes | no |
| primary.price_per_m.cache_read | engine/edition_budget.py:27 | yes | no |
| primary.price_per_m.output | engine/edition_budget.py:27 | yes | no |
| words | engine/studio_models.py:33 | yes | no |
| words.provider | engine/studio_models.py:33 | yes | no |
| words.model | engine/studio_models.py:33 | yes | no |
| words.roles | engine/studio_models.py:33 | yes | no |
| editorial_coordinator | engine/allocation.py:38, engine/allocation.py:145 | yes | no |
| editorial_coordinator.enabled | engine/editorial_coordinator.py:149 | yes | no |
| editorial_coordinator.editions | engine/editorial_coordinator.py:149 | yes | no |
| editorial_coordinator.trial_slugs | engine/cold_read.py:295, engine/creative_director.py:97 | yes | no |
| editorial_coordinator.copy_rules | .github/workflows/coordinator-bench.yml:38, .github/workflows/coordinator-bench.yml:66 | yes | no |
| editorial_coordinator.copy_rule_slugs | engine/editorial_coordinator.py:120 | no | **yes, an empty list with one reader line** |
| editorial_coordinator.max_calls | engine/editorial_coordinator.py:149, 1126 | yes | no |
| editorial_coordinator.order | engine/editorial_coordinator.py:151 | yes | no |
| editorial_coordinator.claude_model | engine/editorial_coordinator.py:151, engine/editorial_coordinator.py:1079 | yes | no |
| creative_director | engine/creative_director.py:100, engine/provider_ready.py:6 | yes | no |
| creative_director.trial_slugs | engine/cold_read.py:295, engine/creative_director.py:97 | yes | no |
| coordinator | engine/codex_run.sh:8, codex_studio_run.sh:76, build_now.py:578 | yes | no |
| coordinator_fallback | engine/claude_studio_run.sh:43, readiness.py:106 | yes | no |
| coordinator_fallback.provider | only a test (test_studio_routing.py:294); the shell file is Claude only | no build path | held: says which provider the model belongs to |
| coordinator_fallback.model | engine/claude_studio_run.sh:43 | yes | no |
| coordinator_fallback.account_policy | nothing | no | **yes, the shell sets it itself; one test read it** |
| roles | engine/studio_models.py:33 | yes | no |
| roles.sonnet | engine/studio_models.py:33 | yes | no |
| roles.sonnet.provider | engine/studio_models.py:33 | yes | no |
| roles.sonnet.model | engine/studio_models.py:33 | yes | no |
| roles.sonnet.effort | engine/studio_models.py:33 | yes | no |
| roles.opus | engine/studio_models.py:33 | yes | no |
| roles.opus.provider | engine/studio_models.py:33 | yes | no |
| roles.opus.model | engine/studio_models.py:33 | yes | no |
| roles.opus.rate_limit_fallback | engine/studio_models.py:33 | yes | no |
| roles.haiku | engine/studio_models.py:33 | yes | no |
| roles.haiku.provider | engine/studio_models.py:33 | yes | no |
| roles.haiku.model | engine/studio_models.py:33 | yes | no |
| provider_readiness | engine/provider_ready.py:35 | yes | no |
| provider_readiness.hold_slugs | engine/flash_contain.py:3, engine/provider_ready.py:6 | yes | no |
| market_gate | engine/edition_clock.py:21, engine/edition_clock.py:22 | yes | no |
| market_gate.modes | engine/market_gate.py:38 | yes | no |
| market_gate.modes.postmarket | engine/market_gate.py:38 | yes | no |
| market_gate.modes.premarket | engine/market_gate.py:38 | yes | no |
| controller | engine/produce.py controller_on | yes | no |
| controller.enabled | engine/produce.py controller_on | yes | no |
| controller.editions | engine/edition_flow.py | yes | no |
| controller.carry_on | engine/enrol.py:9, engine/enrol.py:26 | yes | no |
| controller.carry_on.premarket | engine/enrol.py:26 | yes | no |
| controller.trial_slugs | engine/cold_read.py:295, engine/creative_director.py:97 | yes | no |
| validation | engine/validation_gate.py | yes | no |
| validation.slugs | engine/validation_gate.py | yes | no |
| validation.slugs.premarket | engine/validation_gate.py | yes | no |
| validation.slugs.edition | engine/validation_gate.py | yes | no |
| validation.lists | engine/validation_gate.py | yes | no |
| validation.lists.premarket | engine/validation_gate.py | yes | no |
| validation.lists.edition | engine/validation_gate.py | yes | no |
