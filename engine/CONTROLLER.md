# Production controller — the execution contract (Phase 8, GPT review 2026-12-19)

Why: evening-2026-12-19 planned well (coordinator: 2 calls, 5 %), then ran 1,029 DeepSeek calls, 59 Opus turns and two fix
loops that left 11 failing gates. Over the 7 days to 19 Dec only 13 % of recorded DeepSeek spend went to first builds that finished
(`spend_audit.py week`). The engine pieces that replace the loops were built on 18 Dec and are switched off; the planner still
improvises worker stages around them. The controller is Python: it owns sequence, checkpoints, retries and recovery. Each model
gets one defined task, returns a result and exits.

## The step contract (every step, every track)

```
step(post) -> StepResult
  inputs     declared paths; their content hash decides "unchanged"
  outputs    declared paths, written atomically (temp file, then rename)
  status     done | skipped (outputs current for these inputs) | failed | blocked (needs the editor)
  calls      [{post, step, role, provider, model, purpose, tokens, usd | session_pct, seconds, rc, error}]
  problems   validator lines still failing after the step
```

Rules (GPT's six, enforced here, not in prompts):
1. **No shell for models.** A model call is bare: a prompt in, JSON out. No tools, no repo access, no agent loop.
2. **No re-reading.** The controller packs only what a step needs (the fact rows, the plan, the failing fields), once.
3. **No regeneration.** A step whose outputs are newer than its inputs' hash is `skipped`. Approved art, a chosen cover, verified
   facts and passing slides are never rebuilt on a retry or a repair. Only changed slides are rebuilt.
4. **No repair that makes it worse.** Corrective steps snapshot first and roll back when the audit shows more failing gates or
   any new mandatory gate (flash_agent.guard_verdict, E-116).
5. **No repeat without progress.** A retry sends only the fields still failing; ≤ 2 attempts; an attempt whose problems read the
   same as the last one ends the step.
6. **Every call attributed** to post, step, role, provider and purpose (production · repair · testing), in the run ledger.

Checkpoint after every step with `jobs.py stage <slug> <step>`; a resumed run starts at the first step whose outputs are not
current. Paid steps (Seedream, Seedance) run only from the controller, never from a model.

## The steps

| # | step | engine module (state) | model call | target |
|---|---|---|---|---|
| 1 | picks | menu (deepdive menu / morning.py) | Sol, one structured call over the fetched feed | 1 call |
| 2 | facts | `fact_pack.py sources` + `draft` (built, off: 3_fact_pack) | Flash, one call; engine verifies every figure in ≥ 2 sources | 1–3 calls |
| 3 | plan | `editorial_coordinator.py` (trial) | Sol (Sonnet fallback), 1 bare call + 1 correction | 1–3 % Codex |
| 4 | creative | `creative_director.py` (built 2026-12-19; bench C3 PASS 8/8, first pass 6/8; cover dry run on saved assets PASS; off) | Opus, 1 bare call (+1 repair): cover-spec.json + color.json + cover-strategy.md | 2–5 % Claude |
| 5 | cover | `cover_build.py options` / `finish` (built, off: 4_cover_build) + Seedream | none | 0 Flash calls |
| 6 | slides | `slide_build.py plan` (built, off: 2_slide_build; bench 44/47 slides valid at ~$0.001 an edition) | Flash, 1 call + ≤ 2 re-asks | 1–3 calls |
| 7 | slide art | `slide_build.py art` + Seedream | none | images only |
| 8 | render + audit | `carousel.py` | none | — |
| 9 | repair | `repair.py` (on: autofix, then one bare call per failing slide's fields, ≤ 2) | Flash, failing fields only | ≤ 5 calls |
| 10 | review | cold-reader + desk-editor + freshness | Sonnet, one call on the slide images with all three criteria, one combined answer | 1–2 % Claude |
| 11 | deliver | `jobs.py done`, previews | none | — |

A step that cannot finish blocks with its problems; it never hands the post to an open-ended worker.

## Execution limits (PR 4, 2026-12-21)

`engine/call_limits.py` holds the Claude-track caps in code: plan ≤ 2 bare calls (one plan, one correction; Sol, Sonnet only when Sol is limited or has
no login), creative ≤ 2 Opus calls (one with the three sheets, one text-only repair; both cover options in the first), review
1 Sonnet call (Read only, on the exports: fresh read → freshness → desk final, the facts read last from desk-pack.md). Each call
has a turn cap (`--max-turns`) and no fail-retry on another account. Config may lower a cap, never raise it. A fallback is
allowed only where `ALLOWED_FALLBACKS` names it and is always recorded (`studio/model-usage/fallbacks.jsonl`, the step row's
`fallback`); a failed creative call never starts the poster-artist agent and a failed plan never starts storyteller stages:
the step fails and the planner blocks the post with the reason. Switches are unchanged: these paths run only for
`trial_slugs` until the end-to-end validation passes.

## Production quality on the Claude track (PR 5, 2026-12-21)

- Before any cover picture is bought, Opus's answer passes `engine/cover_quality.py`. That checks printing text as plain strings,
  a claim and a dek, the type ladder (via `carousel.ladder_problems`), stacking gaps of 32 px or more, and an ink contrast floor
  against the ground and plate. `cover_build.problems` and `preflight` run after it. The validators are shared: Codex owns the
  engines and this file only wires them in.
- A creative repair whose answer adds a problem the repaired answer didn't have is rejected, and the earlier answer stands.
- The combined review isn't called until `audit.txt` is a PASS written after the exports and carousel.json. Its desk final is a
  PASS only when the audit is fresh and `preflight.financial` is empty. Those engine verdicts are written beside the model's
  answer and are never overridden by it.

## Interfaces the tracks agree on before parallel work

- **StepResult** (above) and the ledger row format: `studio/model-usage/<YYYY-MM>.json` runs → measurements, plus one
  `steps` list per run: `{step, status, calls, usd_est, usd_billed, session_pct, problems}`.
- **creative → cover**: `studio/posters/<slug>-cover/cover-spec.json` exactly as `cover_build.py` documents it, validated by
  `cover_build.problems`, then `cover_build.preflight` (the type set in a browser with its fonts, the editor's picture or a
  neutral stand-in: line overflow, safe frame, overlap — free, before any purchase); `color.json` as the colorist writes it, validated by `color_gate.py`.
- **plan → slides**: carousel.json slides with `plannedBy: editorial-coordinator`; slide_build fills only open fields (layout,
  medium, picture prompt, block items) and never rewrites a coordinator line.
- **repair → anything**: only the failing fields of the named slides; figures locked to the fact rows.

## Who builds what

| Codex track | Claude track |
|---|---|
| the controller (`engine/produce.py`): sequence, skip-if-current, checkpoints, retries, rollback | `creative_director.py`: Opus as one structured creative spec |
| switching Flash to structured steps 2, 6, 9 (fact_pack, slide_build, repair) | the combined review call (step 10) |
| deterministic slide assembly and cover composition (steps 5, 7, 8) | Sol fallback diagnosis on the next live run (E-116 logging) |
| DeepSeek billing reconciliation (`spend_audit.py`, request-level ledger) | premium-role consumption instrumentation |

Shared files — one track at a time, announced in the PR title: `studio/model-routing.json`, `engine/build_now.py`,
`engine/studio_role.py`, `.github/workflows/build-now.yml`.

## Acceptance before any switch

A full-workflow bench on the 8 editions of 16–17 Dec, offline (shipped pictures reused, no Seedream): calls and $ per step,
first-pass audit, mandatory gates, cold-reader score. Then controlled live trials, one edition at a time (`trial_slugs`), with
both verdicts (coordinator and production). Targets per post: DeepSeek 10–30 calls and $0.05–0.10, Claude 3–7 % (Opus
included), Codex 1–3 %, first-pass audit ≥ 95 %. The $0.20 stays advisory; no new providers.

### Offline diagnostics and slide handoff

Run `python3 engine/produce.py <slug> [<slug> ...]` to inspect body fields and saved audit results.
A nonzero exit reports a blocker. This command never renders, calls a provider, updates jobs or certifies
publication. Run a fresh full audit for publication.

`produce.structured_slides(slug, ask)` is a trial adapter for a scratch edition with a coordinator plan,
notes and checked facts. Inject recorded answers for offline testing. The local .produce-slides.json
checkpoint prevents repeating unchanged work. Reconcile an interrupted request before clearing a running
checkpoint. The scheduler does not dispatch this adapter. Tests live in engine/test_produce.py.

Paid requests (2026-12-23, E-118): `.produce-<stage>.json` says a stage finished; `.paid-calls.json` beside it says what was asked
and holds the reply until the stage has used it (`engine/paid_calls.py`: sent → answered → kept or rejected). A crash after the
answer replays it. Pictures and clips keep `*-sent.json` beside the file. `controller_redo` buys a fresh answer once per build request.

Interrupted builds (2026-12-23, E-145): every paid answer, picture and finished stage is also pushed to the branch `run-save` while the
build runs (`engine/run_save.py`), so a machine that goes before "Save to main" loses at most the request it was waiting for. The next
run takes the files back only when main's copy of the post has not changed since. Offline proof, nothing bought:
`python3 engine/rehearse_crash.py <slug>` (killed at about 40 points, resumed each time) and the same with `--lost`.

No handover (2026-12-23): a post on the controller never moves to the planner, the Sol coordinator or the Claude coordinator. A failed
stage ends the run with "CONTROLLER STOPPED: <stage> …" and Retry goes on from it; an empty DeepSeek balance holds the post
(`provider_ready.hold`); Sol at its limit parks it. Only the editor's own change ("Fix slide 3 …") goes to the planner, because the
controller has no stage for it (`produce_end.takes`).

Words first (2026-12-23, off): `economics.budget.phase_slugs["2_slide_build"]` names a post that stays on the planner while facts, plan
and slide words come from `produce.py run <slug> copy` before the planner starts (`produce.words_first`). One switch, one post.

## P0 readiness and containment (2026-12-21)

- **Desk verdict** (`engine/desk_verdict.py`): `jobs.py done` and the scorecard read only an explicit `Verdict:` line in the last
  `## Final`; REVISE, FAIL, fixes, missing or ambiguous are not ready. The audit must be newer than carousel.json and every export.
- **Provider readiness** (`engine/provider_ready.py`): for `provider_readiness.hold_slugs` + creative trial slugs, a missing DeepSeek
  key or balance, Flash down, or HTTP 402 mid-stage → checkpoint, job blocked as `waiting-provider`, alert row; exit 76, never the Sol
  or Claude coordinator. Retry after a top-up continues from disk.
- **Market data** (`engine/market_gate.py`, first thing in `studio_run.sh`): post-market tries 16:00, 16:30, 17:30, 19:00 IST (parked
  between rungs, blocked after 19:00); pre-market observe-only. Zero model calls.
- **DeepSeek containment** (`engine/flash_contain.py`): on trial posts kind limits are enforced, ≤ 5 repair stages per edition,
  ≤ 2 attempts per slide, an identical repair brief is refused; ledger `studio/carousels/<slug>/flash-ledger.jsonl`.
- **Readiness report** (`engine/readiness.py`, `.github/workflows/readiness.yml` at 06:45 IST): commit, switches, routing and
  permitted fallbacks, providers, market data, limits, legacy paths, and "optimised" vs "partial optimisation trial".
- **Repair round** (`engine/repair_round.py`, 2026-12-23): when render, loop or review fails, code fixes run first (autofix, a currency
  sign from the slide's fact, unprinted row notes), then one DeepSeek call covers every slide whose words still fail (a refused answer gets one more try, told why), once per build
  request. Figures stay locked; Sol's headline and dek open only when a finding names, quotes or counts them. Changed slides are
  recomposed, the stage runs once more, and a repair that opens a gate is taken back. The cover's claim and dek ride in the same
  call (figures and picture unchanged, no longer than before): `cover_build.py finish` sets them and the saved clip is laid under
  them; if that clip no longer matches, the cover goes back and nothing is bought. A slide's own refused
  picture is bought again once, its brief naming what was refused, and a refused loop gets one new take told why
  (`poster.json` motion.avoid), both only when nothing else is left open. The cover's picture, facts, plan and engine findings
  start nothing: they are listed by owner in `.repair-round.json` and the run report. A second Sonnet review is bought only when
  nothing is left; the same request's automatic retry never buys it again.
  Desk wording is held against the slide's facts and word limit before the call. After a words-only round with findings still open,
  the freshness PASS it retired is put back; with any new picture, layout, colour or clip it stays "pending review" and blocks (E-174).
- **Which review** (`engine/post_state.py`, 2026-12-24): what a look settled holds across build requests. Same files and facts → the verdict is
  reused, no call. Findings of the last look still open → they are repaired first, no call. Then the changed slides only. A full review comes
  first, after another cover or story, or when most slides changed. `controller_redo` "review" always buys a full one.
- **Second review** (`engine/recheck.py`, 2026-12-23): after a repair round Sonnet gets the pictures of the changed slides and the
  printed words of the others; the first review stands for what did not change. More than half of the slides changed → the full review.
- **Provider outage** (`provider_ready.outage`, 2026-12-23): a paid stage the provider never answered is `waiting`, not failed. The
  request parks until the provider's reset time (or 10, 20, 40, 80, 160 min), then that stage alone runs again; saved answers are
  reused. After five waits it has failed. No planner takes the post over meanwhile.
- **Stage controller** (`engine/produce.py run <slug>`, P1): readiness → market → selection → facts → Sol plan → Opus creative →
  slide copy → layout preflight (cover + slides, no model) → art (only after the preflight) → render + audit → Sonnet review → done.
  Each stage lists its inputs, is validated by exit code + outputs, checkpoints, reuses finished work unless an earlier stage re-ran,
  and writes a `controller:<stage>` ledger row (model modules record their own calls). `routing.controller` is off: opt-in by CLI.
- **Midday, evening and post-market on the controller** (`engine/edition_flow.py` + `engine/edition_plan.py`, 2026-12-23): the same
  stages in the same order; only the start differs. Post-market reads the session's own stories, and its three index rows come from
  market data (fact `F91` → slide 2, by code). A deep dive takes the menu's pick or the editor's link, reads its sources in one
  DeepSeek call, and gives a too-thin subject's place to the next on the menu once, never the editor's own. Its shape, slide kinds,
  companies and rupee maths are asked for inside the one Sol plan; only what would block the audit buys a repair. **Off**:
  `controller.editions` is empty. Go-live: after a pre-market post finishes cleanly on the controller, list one edition, watch one
  post, then the next. A failed stage waits for Retry; no planner starts (see No handover).
  A subject in `studio/leaders.json` is built like any other: the cover call names the leader, `leaders.py record` fetches the photo.
- **Scorecard** after every build (`build_now.py finish`): measured (session %, provider tokens), estimated (USD) and unavailable
  readings kept apart, in the request record and the run summary.
- **Scorecard** (`engine/run_report.py <run> --card`, 2026-12-23): every carousel build, finished, failed or dead, saves it in its request as `card`
  (build_now.py `save_card`, no model asked): this build · the last build that started at the same stage · every attempt on the post · the
  targets · cost per finished post · one verdict. A stage is fresh, repaired, reused, failed, waiting, not reached or unknown, and cost is
  compared only over paid stages both builds ran, so stopping early or reusing pictures never counts as a saving. A free rehearsal
  (`engine/rehearse.py`) has no build request and gets no card.
- **Whole-post total** (`engine/post_cost.py <slug>`, 2026-12-23): every run, revision, cover pick and recovery of a post under one id,
  with calls, model requests, turns, tokens (new / cached / written) and session %; runs without a receipt and unread meters are
  named. Printed after every build and kept as `post_total` in the request. Its targets are for the report only.
- **Usage travels with the answer**: the role server returns tokens, turns and session % for each plan, creative and review call, and
  `codex_run.sh` logs Sol's own sessions (`RM_CODEX_USAGE_LOG`), so step rows and receipts carry them.
- **Inline review** (switch `11_inline_review`, `engine/claude_stream.py`): the slides go full size inside message 1; the last posts, the
  loop frames and the desk pack go in message 2, sent only after the blind reading is back. No tools: two model requests. All
  findings by slide → `<post>/review.json`; unchanged slides and facts reuse the saved answer (`paid_calls.py`).
- **Fresh sources**: a facts stage redone on request rebuilds `sources.json` from today's links; the last-posts and taste sheets are remade.
