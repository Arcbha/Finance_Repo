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
- [ ] S4 creative_director + cover_build on for the whole pre-market edition (switch, not slug), once the
      22 Dec trial lands READY
- [ ] S5 gates by construction: the top failing gates (Cover moves, Sameness, Follow accent, Script rulebook,
      Follow visible, Header contrast) checked by the builder before render, not discovered by the audit
- [ ] S6 deterministic slides/render: slide_build output rendered without a Flash loop
- [ ] S7 one combined review (cold_read.py) instead of desk-editor + cold-reader + freshness as separate agents
- [ ] S8 menus and the flow reel structured (one fetch in Python, one model call), no Flash shell loop
- [ ] S9 produce.py runs the edition end to end (Codex track); DeepSeek balance kept ≥ $5
- [ ] S10 packed role briefs ≤ 8 KB, run bare; per-call token rows for clock, chat, market-now, benches
