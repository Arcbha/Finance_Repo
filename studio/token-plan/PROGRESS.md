# Token plan S1–S10: work queue (editor 2026-12-22: "we will go with S1 to S10 right now")

Plan and evidence: Claude Doc "Token consumption: why it isn't falling, and the action plan"
(https://claude.ai/artifact/FFTyL4X6QULtCrLFQiYGzS). This file is the live queue. Whoever continues
(the chat session or its 2-hourly auto-continue task) takes the first unchecked item, finishes it with a PR
merged into main, ticks it here in the same PR, and moves on.

Rules while working:
- Whole edition switched, never half a post (editor: "Half bad post worse than one full bad post").
- Codex track owns: controller/produce.py, fact_pack, slide_build, repair, flash_agent.py, planner_studio_run.sh,
  trial_start.py (PR #400). Don't edit those files while a Codex PR on them is open; build next to them.
- Shared files (studio/model-routing.json, engine/build_now.py, engine/studio_role.py, build-now.yml): one track
  at a time; name the file in the PR title.
- No paid calls from a chat (ElevenLabs/OpenRouter/DeepSeek/Seedream) without the editor. Offline tests only.
- Run `python3 engine/rules_check.py` before every merge.

## Queue
- [x] S1 clock on Haiku: six kicks on session_016sHFEGrb4TffXd9h6enRt7, old Opus kicks paused (PR #401)
- [x] S2/S3 per-post switch: `post_budget.phase_on(name, slug)` turns 2_slide_build, 3_fact_pack and
      4_cover_build on for a post in `controller.trial_slugs`, so `produce.py run <slug>` runs that one edition
      whole without --force and without the phase on for everyone. No post listed yet: nothing changes live.
- [ ] S9a route a controller trial post to `produce.py run` in build-now instead of the planner session
      (Codex track, shared file engine/build_now.py: after CONTROLLER.md's offline bench, then one midday trial)
- [x] S2-live article texts prefetched in the pre-market intake: premarket-2026-12-22 died at facts (Flash wrote its
      own curl scrapers for ET/Mint, 60 calls, 913k tokens, no notes.md, no post). trial_start.prepare now fetches the
      top 8 stories' texts in Python (9/9 in 1 s on 22 Dec's list) into the fact_pack layout, and the facts brief points
      at the files: no fetching by the model; a second source is one `fact_pack.py sources --urls` command.
- [ ] S4 creative_director + cover_build on for the whole pre-market edition (switch, not slug), once the
      22 Dec trial lands READY
- [x] S5a end-stage gates pending, not ✗: "Cover moves" (still cover) and "Sameness review" (no review yet) print
      as ◌ pending in draft audits; the verdict still counts them, autofix and the audit ledger skip them. Since 19 Dec
      101 carousel audits on 7 posts, none PASS: Sameness review 97, Cover moves 92, all by design of the order.
- [x] S5b copy gates stop the full render: measured on the 7 posts from 18–21 Dec, preflight never flagged a copy
      gate the final audit passed (Edition copy 4 both/0 preflight-only, Follow on slide 3 2/0, Script rulebook 3/0),
      so carousel.py now refuses a full render past them as it does past a figure problem; "couldn't be checked"
      never blocks; CAROUSEL_COPY_GATE=off renders anyway. Merged (PR #406) after premarket-2026-12-22 finished (not mid-trial).
- [x] S5c Type ladder: every "Type ladder" fail from 19 Dec was slide 1, the cover (88/100/112/34 px), set by the
      poster-artist but checked only by the carousel audit, where slide workers can't fix it (postmarket-2026-12-18: 33
      audit runs). poster.py's audit now runs the same ladder on carousel covers from 2026-12-22, so the artist clears it
      in its own render loop. On the last 8 covers it flags exactly the 6 the carousel audit failed.
- [x] S5d cover Spacing: 66 of the 67 carousel "Spacing" fails from 19 Dec were slide 1-only. poster.py's audit now
      runs the carousel's own spacing check on a new carousel cover's page (spacing.page_problems); on the last 8 covers
      it reproduces the carousel's slide-1 fails on 6 (overlaps, tag→heading 22 px, text past the safe area).
- [x] S5e Headline + dek: 66 of its lines from 19 Dec were a dek sentence over the child-length limit, a spec fact
      found only after a full render. preflight now runs grammar.dek_problems (the audit's own check, without the
      rendered words) on the same slides, and it is a copy gate: the full render stops until the deks fit (S5b).
- [ ] S6 deterministic slides/render: slide_build output rendered without a Flash loop
- [x] S7a combined review widened: cold_read.combined() now honours phase_slugs; 7_blind_review on for evening-2026-12-22
      and all of 23 Dec (premarket via trial_slugs). build-now.md: a combined review replaces the freshness agent and the
      desk-editor final; "Review held" = audit not PASS → no review of any kind before it passes.
- [ ] S7b after 23 Dec: if the combined desk.md finals pass jobs.py done, 7_blind_review on for every post
- [x] S8a deep-dive menu from one DeepSeek call: engine/menu_one.py (Python gathers, excludes, fetches 10 texts in 4 s,
      one tool-free call ~4k tokens, validates figures/sources/lenses) replaces a Sonnet storyteller + Sol desk-editor
      (menu-evening-2026-12-21: 3.8M tokens, 7 % of a Claude session). Switch 8_menu_one, on for menu-evening-2026-12-22
      only; any failed check → the planner makes the menu as before.
- [ ] S8b after the first menu_one menu: compare with the planner menus; if usable, phases 8_menu_one on for all menus.
      Waiting: the editor turned midday, evening and post-market off in RM Inbox (21 Dec 23:00), so no menu ran on 22 Dec.
- [x] S8c flow reel facts in Python: engine/flow_facts.py picks the subject (studio/flowviz/recall.json, 30-day rest,
      headlines first) and builds the quarterly P&L per ₹100 from Screener (source 1; reproduces flow-2026-12-21's
      Maruti figures exactly); the planner commissions only a confirm-against-filing stage (--max-turns 15) instead of
      topic + research facts stages (122–236 turns on 12-18/20/21; 150 + failed on 12-22). Switch 9_flow_facts, on for
      flow-2026-12-23 only.
- [x] S8d flow-2026-12-23 PASS (Tata Consumer, look A) on the Python pack: Flash 149 requests, 1.83M tokens, $0.03
      (12-21: 283 / 4.57M / $0.15; 12-22: failed after 168). No topic stage; the confirm stage stopped at its 15-call cap
      and the filing still went in as the primary source. 9_flow_facts on for every flow reel from 2026-12-23. Still
      heavy: build 70 turns, desk 35 (failed) + review 5, flow-refine 15; Sol planner 5.3M tokens (Codex plan).
- [ ] S9 produce.py runs the edition end to end (Codex track); DeepSeek balance kept ≥ $5
- [x] S10a Opus roles lean: since 18 Dec the Opus poster-artist used 24.5M tokens over 8 runs (141k a turn, 88 % of a
      session) while the bare creative-director call used 8k a turn. Each artist turn also carried CLAUDE.md + AGENTS.md
      (57 KB) and the SessionStart hooks (jobs brief + rules_check, which can time out at 20 s). claude_run.sh
      CLAUDE_RUN_LEAN runs the role from an empty folder with --add-dir <repo>, --setting-sources "" and no MCP; tools
      unchanged, and the role's own playbook already carries its rules. A lean run that fails (not a limit) reruns once
      in the normal mode. Switch 10_lean_roles, on for premarket-2026-12-24 (keeps 23 Dec's trial clean); `--bare` is
      not usable (it reads only an API key, never the OAuth logins).
- [ ] S10b after premarket-2026-12-24: compare the artist's tokens a turn with 141k; if lower and the cover passed, on for all
- [x] S10c handed over, no duplicate code: per-call token rows and one total per post are draft PR #439 (the editor's
      project thread: claude_cost.py, post_cost.py, studio_role.py). Packed artist briefs are the creative_director path
      (one structured Opus call, about 8k tokens a turn; S4) plus S10a's lean mode. Chat and Top 5 have not run since
      5–8 Dec; the clock is Haiku in a claude.ai session the repo cannot meter. Benches already measure tokens in report.json.
- [x] S10d checked after #439 merged (23 Dec 02:20 IST): bench reports stay on the coordinator-bench branch, not the
      monthly ledger. Measured there: 13 runs this month, about 0.6M tokens and 2 % of one session in all (the planner
      alone: 31M since 18 Dec). Not worth a bench workflow pushing to main beside the builds; left as is.