# DeepSeek Flash cost audit — 2026-12-16 (written 2026-12-17)

Source: `studio/model-usage/2026-12.json` (relay totals + per-stage rows), `python3 engine/edition_budget.py report`,
git history of `engine/flash_agent.py`, `deepseek_proxy.py`, `edition_budget.py`, `planner_studio_run.sh`, `model-routing.json`.
Prices: input $0.20/M · cached input $0.02/M · output $0.30/M.

## 1. What it cost

| Day | Flash $ | Stage calls | Longest stage | Stages > 100 calls | Cached tokens / call |
|---|---|---|---|---|---|
| 12-12 | 0.26 | 367 | 25 | 0 | 8 k |
| 12-13 | 0.23 | 240 | 50 | 0 | 14 k |
| 12-14 | 0.60 | 641 | 50 | 0 | 17 k |
| 12-15 | 0.89 | 850 | 50 | 0 | 15 k |
| **12-16** | **7.95** | **5,088** | **646** | **16** | **43 k** |

Per post on 12-16: midday $2.78 · postmarket $1.66 · premarket $1.50 · evening $1.49 · flow $0.34 (menus $0.19).
Split: cached input $4.39 · new input $3.20 · output $0.36. Output (the actual work) was under 5 %.

The costliest stages:

| Post · run | Stage | Calls | $ |
|---|---|---|---|
| midday revise | fix-1 | 646 | 1.32 |
| premarket resume | slide-build | 312 | 0.53 |
| evening revise | art-build | 366 | 0.56 |
| midday revise | fix-2 | 314 | 0.47 |
| midday revise | freshness | 278 | 0.40 |
| postmarket revise | slides-5-8 | 227 | 0.37 |
| evening revise | fix-1 | 248 | 0.32 |
| premarket first build | facts | 203 | 0.23 |
| flow | topic-build | 178 | 0.21 |

$1.62 of the day has no stage row at all (relay total minus stage rows): a stage killed by HTTP 402 (balance ran out in
postmarket fix-visual) or a crash exits before it writes its row.

## 2. Why — what changed

1. **The call cap was removed (E-102, #318, 12-15 18:44).** Until then every stage stopped at 25 → 50 calls / $0.04 → $0.06.
   From 12-16 a stage runs until it decides it is done. Fix and build stages ran 200–650 calls.
2. **Cost per call grows with the stage's length, so cost grows with the square of the calls.** Every call re-sends the
   whole stage history. `trim()` only shortens old *tool results* (to 160 chars each); the worker's own messages and
   commands are never shortened, so the history keeps a floor of ~160 tokens per call. Past ~100 calls that floor alone
   is over `CONTEXT_CHARS` (100 k chars), so:
   - the history reaches ~70 k tokens by call 400 (measured: 43 k cached tokens per call on 12-16, vs 15 k on 12-15);
   - the "one rare trim" fires on **every** call (simulated: 299 of 400 calls), each time cutting a result ten turns back,
     which breaks DeepSeek's prefix cache there and re-sends ~7 k tokens at full price. Measured: 3.0–3.4 k new input
     tokens a call on long stages vs ~1 k on short ones. This is the $3.20 of new input.
   With the 50-call cap these stages never got far enough for either effect to show.
3. **Fix loops have no end.** The prompt says "at most 3 rounds", nothing enforces it. With ~20 failing gates (the new
   slide-grammar gates of 12-15, E-101, and the writing gates of E-105) a fix stage re-renders and re-audits until the
   gates pass or it gives up: midday fix-1 = 646 calls.
4. **Each post ran 3–4 times.** First build failed (E-103 HTTP 400 in the morning; the Flash copy draft `copy-v2` failed on
   its first call in premarket and postmarket), then resume, then revise. Every re-run starts discovery again
   (facts, folder, gates).
5. **Freshness and facts stages read like builders.** Freshness took 278 calls ($0.40) on midday; facts 126–203 calls.

## 3. Was $0.10–0.20 a post real?

Partly not. The cheap days (12-12, 12-13) were cheap because stages were stopped at the cap: E-098 records 42 of 54 stages
stopped there, posts stalled, and Sonnet redid the work (Claude 75–95 % of a run's tokens). On 12-15 the 750 k-token caps
stopped all four posts. So the true cost of a *finished* post on Flash was never measured below ~$0.36 (10–12 Dec finished
posts: $0.36–0.81). 12-16 was the first day posts finished on Flash alone, and the context bug made it 4–7× that.

## 4. Changes made since the $0.10 point (for the record)

| Date (UTC) | Change | Cost effect |
|---|---|---|
| 12-10 #301 | Hard $0.20 relay cap a run, 10 k-token worker context, 25 calls a stage, stop on repeated call, audit digest | Cost fell to $0.02–0.11 a run; most stages stopped unfinished |
| 12-10 E-096 | Context pack at the top of each brief (`flash_pack.py`), parallel tool calls, per-stage cost log | Fewer discovery calls |
| 12-12 E-098 | Caps raised to 50 calls / $0.06 a stage, $0.40 a run; capped stage hands over (`-cont`) | Fewer Sonnet redo passes |
| 12-13 E-099 | Trim once at 100 k chars down to 55 k, keep last 10 results whole; stalled GitHub jobs auto-retry (≤ 3) | Worker kept its memory; retries add runs |
| 12-14 #309/#310 | Edition V2 copy, usage controls, wallet feeds | — |
| 12-15 #317 | Dollars not raw tokens; post/day ceilings that pause and resume | Short-lived |
| **12-15 #318 E-102** | **Every Flash budget, ceiling and call cap removed** (editor: "remove all gates/budget"); reasoning on first call only, old reasoning dropped, re-read pointers, edits return changed lines, one rare trim | **Unbounded stages → 12-16 bill** |
| 12-16 #319 E-103 | Never re-enable reasoning mid-loop (all morning posts were failing with HTTP 400) | Removed the 400 failures that caused re-runs |
| 12-16 E-105 | Copy draft moves to Claude Sonnet (Flash only as fallback); new writing gates; fresh reader | Less Flash copy, more fix work against new gates |
| 12-17 #323/#325 | Dead Codex login → Claude Sonnet coordinator; Sol fallback coordinator = Claude Haiku | Claude side, not Flash |

## 5. How to cut it and keep the quality (no budget gates)

None of these stops work; they keep each call small and stop repeat work.

1. **Fresh context every ~60 calls (auto hand-over, not a cap).** At 60 calls the worker writes a 10-line hand-over
   (done, files, next step); the same stage continues in a new context = context pack + brief + hand-over. Work never stops;
   the history never passes ~25 k tokens. Biggest single saving: on 12-16 roughly $7.95 → ~$3 for the same 5,088 calls; items 3–5 cut the calls themselves.
2. **Make the trim real.** Also shorten the worker's own old messages (commands, text) and collapse everything older than
   the last 20 turns into one "work so far" block, trimming down to ~40 k so the next trim is ~60 calls away. One cache
   break per trim, not one per call.
3. **Fix stages per gate family.** The planner splits fixes (header/contrast · spacing · words · art) into small stages,
   each re-rendering only its slides (`carousel.py --only N`) and reading `audit_digest.py`. A gate failing 3 rounds goes
   back to the planner with the reason (the prompt's rule, now enforced by the loop guard: same gate 3× = hand back).
4. **Never redo discovery on a re-run.** facts/notes.md, picks and the context pack are reused by resume and revise when
   they exist; a re-run starts at the failed stage.
5. **Freshness and desk as readers, not builders.** Give them the contact sheet + `sameness.py brief` output in the brief;
   they read and write one verdict (target ≤ 20 calls, as desk already does).
6. **Log every dollar.** Write the stage row in a `finally` block so 402s and crashes are still counted (the missing
   $1.62); print a one-line warning in the run note for any stage over 120 calls or $0.15 (visibility only).
7. **Top up DeepSeek before it hits zero.** The 402 on 12-16 left postmarket half-built and forced another run.

Expected: ~$0.25–0.40 per finished carousel (the honest finished-post figure), $0.10–0.20 for menus/flow, with no stage
stopped and the same gates.

## 6. Fixes implemented (2026-12-17, E-106) and whether they deliver

| # | Fix | Where |
|---|---|---|
| 1 | Fresh context every 50 calls: the worker writes a hand-over, the same stage continues on pack + brief + note (+ files it changed). Never a stop. | `engine/flash_agent.py` (`HANDOVER_CALLS`, `economics.handover_calls`) |
| 2 | Deep, rare trim (90 k → 36 k chars) that also shortens the worker's own old commands and notes; a history it cannot trim hands over instead of trimming every call | `flash_agent.trim()` |
| 3 | Gate loop guard: a gate (+ its failing slides) failing 3 audits in a row is sent back ("SEND BACK: <gate>"); the planner splits fixes by gate family and re-plans a sent-back gate | `flash_agent.py`, `engine/studio_prompt.py` |
| 4 | "Already done on disk" in every context pack; the planner never re-runs facts/picks when notes.md exists | `engine/flash_pack.py`, `studio_prompt.py` |
| 5 | Reader roles (freshness, desk, critic, voice-coach) told they are readers; the pack hands them their material (desk: every printed line; freshness: the measured sameness checks, never decoded image bytes) | `flash_pack.py`, `flash_agent.role_text()` |
| 6 | Stage row always written (402, crash, SIGTERM); run log prints long stages and spend outside stage rows; 402 says "top up" | `flash_agent.py`, `engine/planner_studio_run.sh` |
| 7 | Balance check before a build: < $1 → the Sol coordinator runs it (no mid-build 402); < $5 → "top up" in the run note | `engine/flash_balance.py`, `planner_studio_run.sh`, `economics.min/low_balance_usd` |

### Verification: does it match production?

Method: the real old and new `flash_agent.py` replayed against a fake DeepSeek that bills by prefix cache (cached = the prefix shared
with earlier requests, 64-token blocks), with tool outputs sized like 12-16's. Calibration of the replay on the OLD code against 12-16:

| Calls in a stage | Replay (old code) | Real 12-16 |
|---|---|---|
| 83 (slides-2-4) | $0.056 | $0.055 |
| 312 (slide-build) | $0.58 | $0.53 |
| 646 (fix-1) | $1.91 | $1.32 (replay is conservative on very long stages) |

Same replay, NEW code:

| Calls | Old | New | Hand-overs |
|---|---|---|---|
| 15 | $0.005 | $0.005 | 0 |
| 83 | $0.056 | $0.039 | 1 |
| 312 | $0.58 | $0.16 | 6 |
| 646 | $1.91 | $0.33 | 12 |

Cost per call is now flat at ~$0.0005 however long a stage runs (was $0.0007 → $0.003). Hand-over every 30 calls: $0.13 for 312;
every 80: $0.18 — 50 is the middle, fewer re-orientations.

Projected on 12-16's real stages, same number of calls: **$7.95 → ~$4.5** (with 8 extra re-reading calls per hand-over, and the
$1.61 that had no stage row counted unchanged; if that part shrinks the same way, ~$3.2).

### Honest verdict

- **Fixes 1, 2, 6, 7 are mechanical and proven**: per-call cost and the 402 behaviour are what the replay and tests show; they do not
  depend on the model behaving differently.
- **$0.10–0.20 a finished post is reachable only with fewer calls.** At ~$0.0005 a call, $0.20 = ~400 calls a post. 12-16's
  carousels took 760–1,760 calls. Fixes 3–5 cut calls (endless fix loops, re-run discovery, 278-call reviews), but how much depends
  on the model; it can only be measured on the next runs. Realistic expectation: **$0.30–0.50 a finished carousel** at first, falling
  as first renders fail fewer gates. Watch `python3 engine/edition_budget.py report` and the run log's "Long Flash stage" lines.
- **Quality**: no gate, check or reviewer was removed. Risks: (a) after a hand-over the worker may re-read a few files (counted
  above) or miss a detail its note did not carry — the fresh pack re-reads the current files and failing gates, which limits this;
  (b) a sent-back gate returns to the planner sooner, so a post may block for the planner more often instead of looping.
- **Found during the audit (not fixed here):** DeepSeek Flash cannot see images, yet the freshness review is a picture review. On Flash it
  can only use the measured checks. For a true visual review, run freshness on a vision model (Sonnet via the role server).
- Unrelated: `engine/test_studio_routing.py::test_fallback_is_claude_sonnet` fails on main since #325 (Haiku fallback); it expects Sonnet.
