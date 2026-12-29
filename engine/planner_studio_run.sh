#!/usr/bin/env bash
# engine/planner_studio_run.sh — planner + Flash workers (editor 2026-12-09: "Claude/Codex should delegate jobs to Deepseek basically
# Sonnet to make sure its all good, while sonnet doing minimal actual code reading/token wastage, it just passes intention and plan
# with very well worded instructions to DS who actually does all the work … if sonnet is full > Sol can work and vice versa").
#
#   planner  = Claude Sonnet (accounts by weekly usage left) → Codex Sol if every Claude account is limited (order in
#              studio/model-routing.json primary.planner_order; "vice versa" = Sol limited → Sonnet). It reads the job, writes short
#              stage briefs and reviews Flash's reports and the copy (engine/copy_lines.py). It never reads playbooks itself.
#   workers  = DeepSeek Flash, one fresh small context per stage (engine/flash_agent.py) through engine/deepseek_proxy.py (key holder,
#              token counter). Opus roles, Seedream and Seedance stay on the role server (engine/studio_role.py).
#
# Exit 0 done · 76 a provider is missing on a hold-list post (waiting-provider, no migration) · 3 Flash unavailable (studio_run.sh hands the run to the old Sol coordinator) · 75 every planner limited (parked; the
# reset is in /tmp/codex_studio_reset and /tmp/planner_parked tells the Claude fallback step to stay out) · 1 failed.
set -uo pipefail
: "${RUNNER_TEMP:?GitHub runner temporary directory is missing}"
# who does the stages: studio/model-routing.json primary.workers (editor 2026-12-17: Claude Haiku in place of DeepSeek Flash)
# P0-B (2026-12-21): a trial post never migrates — a missing provider checkpoints the job as waiting-provider (exit 76), and
# studio_run.sh does not hand it to Sol or the Claude coordinator (engine/provider_ready.py)
unavailable() {
  if python3 engine/provider_ready.py hold "${SLUG:-}"; then
    python3 engine/provider_ready.py wait "$SLUG" "$1" | tee /tmp/claude.txt; touch /tmp/provider_wait; exit 76
  fi
  echo "$1 — the Sol coordinator runs this build." | tee /tmp/claude.txt; exit 3
}
workers=$(python3 -c 'import json;w=(json.load(open("studio/model-routing.json")).get("primary") or {}).get("workers") or {};print(w.get("provider","deepseek"))')
if [ "$workers" = claude ]; then
  [ -n "${CLAUDE_TOKEN_A:-}${CLAUDE_TOKEN_B:-}${OAUTH_SECRET:-}${KEY_SECRET:-}" ] || unavailable "No Claude token for the Haiku workers"
else
  [ -n "${DEEPSEEK_API_KEY:-}" ] || unavailable "DeepSeek is not configured (no DEEPSEEK_API_KEY)"
fi
tmp="$RUNNER_TEMP/planner"; mkdir -p "$tmp/claude"; umask 077
port=8787; role_server=; relay=; live=; snap=
cleanup() {
  for p in "$live" "$relay" "$role_server" "$snap"; do [ -z "$p" ] || kill "$p" 2>/dev/null || true; done
  [ -z "${RM_STUDIO_ROLE_SOCKET:-}" ] || rm -f -- "$RM_STUDIO_ROLE_SOCKET"
}
trap cleanup EXIT
python3 -c "import yaml" 2>/dev/null || python3 -m pip install --quiet PyYAML
rm -f /tmp/codex_studio_reset /tmp/codex_auth_failed /tmp/claude.txt /tmp/planner_parked /tmp/flash-stages.jsonl "$RUNNER_TEMP/studio-roles-result.json"
# 2026-12-23: Sol's own sessions (the planner, the controller's plan calls) were never in the run's receipt: every build from 19 Dec
# on this path said "Codex unavailable" and no tokens. codex_run.sh appends each one here; carousel_usage.record adds them up.
rm -f "$RUNNER_TEMP/codex-run-log.jsonl"
# spend lines go here, never into the run's error text: run 1 of test 11 failed after 4 requests and its error read "502 Flash
# calls · $0.25", the post's total since the morning (ChatGPT's audit, 2026-12-22)
rm -f "$RUNNER_TEMP/run-cost-note"
export RM_CODEX_USAGE_LOG="$RUNNER_TEMP/codex-run-log.jsonl"
export RM_FLASH_LOG=/tmp/flash-stages.jsonl RM_FLASH_RELAY="http://127.0.0.1:$port"

if [ "$workers" = deepseek ]; then
# DeepSeek balance before; the after-snapshot waits in a helper that keeps the key (planner and workers never get it)
python3 engine/provider_usage.py deepseek "$tmp/before.json" >/dev/null 2>&1 || echo '{}' > "$tmp/before.json"
( k="$DEEPSEEK_API_KEY"; while [ ! -f "$tmp/done" ]; do sleep 2; done
  DEEPSEEK_API_KEY="$k" python3 engine/provider_usage.py deepseek "$tmp/after.json" >/dev/null 2>&1; touch "$tmp/after.done" ) &
snap=$!
# Balance check before any work (E-106: on 2026-12-16 the balance ran out mid-build, HTTP 402 left postmarket half-built and
# forced another run). Below the floor → the Sol coordinator runs this build now; below the low mark → a warning in the run note.
bal=$(python3 engine/flash_balance.py "$tmp/before.json"); brc=$?
[ -n "$bal" ] && echo "$bal" | tee "$RUNNER_TEMP/flash-balance-note"
# editor 2026-12-17 (option 3): an empty DeepSeek balance never hands the build to the Claude coordinator — the Sol coordinator
# runs it, and if Sol is limited too, engine/claude_studio_run.sh parks it until Sol resets (or the balance is topped up)
[ "$brc" -eq 3 ] && { touch /tmp/flash_no_balance; unavailable "$bal"; }
fi

trial=0
if python3 engine/provider_ready.py hold "${SLUG:-}"; then trial=1; fi
# Only marked tests on the controller allowlist, any edition. A production request on the same slug is unchanged.
isolated=0
if [ "$trial" = 1 ]; then
  isolated=$(python3 - "$SLUG" "studio/schedule/build/$REQ.json" <<'PYTEST'
import json, sys
from pathlib import Path
slug = sys.argv[1]
request = json.loads(Path(sys.argv[2]).read_text())
controller = json.loads(Path("studio/model-routing.json").read_text()).get("controller") or {}
marked = request.get("controller_test") is True or str(request.get("why", "")).strip().upper().startswith("TEST BUILD")
print(int(marked and request.get("slug") == slug and slug in (controller.get("trial_slugs") or [])))
PYTEST
  ) || exit 1
fi
intake=
if [ "$trial" = 1 ] && [[ "${SLUG:-}" == premarket-* ]] && [ ! -s "studio/carousels/$SLUG/notes.md" ]; then
  intake="$tmp/intake.txt"
  python3 engine/trial_start.py "$SLUG" "$intake" >"$tmp/gather.log" 2>/tmp/claude.txt || {
    cat /tmp/claude.txt >&2
    exit 1
  }
fi

export RM_STUDIO_ROLE_SOCKET="$RUNNER_TEMP/studio-roles.sock"
rm -f -- "$RM_STUDIO_ROLE_SOCKET"
env -u GH_TOKEN python3 engine/studio_role.py serve "$RM_STUDIO_ROLE_SOCKET" "$SLUG" "studio/schedule/build/$REQ.json" &
role_server=$!
if [ "$workers" = deepseek ]; then
  env -u GH_TOKEN DEEPSEEK_API_KEY="$DEEPSEEK_API_KEY" python3 engine/deepseek_proxy.py "$port" "$tmp/usage.json" &
  relay=$!
fi
unset DEEPSEEK_API_KEY SEEDANCE_API_KEYS
for _ in $(seq 1 30); do [ -S "$RM_STUDIO_ROLE_SOCKET" ] && break; sleep 0.2; done
[ -S "$RM_STUDIO_ROLE_SOCKET" ] || unavailable 'Role server could not start.'
# No paid hello on isolated tests. Balance was checked above. Verify local relay readiness only.
if [ "$isolated" = 1 ] && [ "$workers" = deepseek ]; then
  python3 - "$port" <<'PYPORT' || unavailable "Flash relay did not start"
import socket, sys, time
for _ in range(30):
    try:
        with socket.create_connection(("127.0.0.1", int(sys.argv[1])), timeout=.2):
            break
    except OSError:
        time.sleep(.2)
else:
    sys.exit(1)
PYPORT
else
ok=; [ "$workers" = claude ] && ok=1     # Haiku runs through the role server's Claude accounts: no relay to check
for _ in 1 2 3 4 5; do
  [ -n "$ok" ] && break
  code=$(curl -s -o "$tmp/preflight.json" -w '%{http_code}' -X POST "$RM_FLASH_RELAY/v1/messages" \
    -H 'content-type: application/json' -H 'anthropic-version: 2023-06-01' \
    -d '{"model":"deepseek-flash","max_tokens":8,"messages":[{"role":"user","content":"ok"}]}' || true)
  [ "$code" = 200 ] && ok=1 && break
  [ "$code" = 402 ] && break  # a balance failure cannot recover on a two-second retry
  sleep 2
done
[ -n "$ok" ] || unavailable "DeepSeek Flash did not answer (HTTP ${code:-none})"
[ "$workers" = claude ] || [ -z "${SLUG:-}" ] || python3 engine/step_result.py start-up "$SLUG" "$tmp/preflight.json" || true

fi

# 2026-12-22: a post with the 3_fact_pack phase on gets its facts from ONE structured DeepSeek call here, through the relay, before
# the planner (premarket-2026-12-22's Flash facts loop hit its 60-call cap); never blocks — the planner gets a note either way
# 2026-12-23: a post on the controller has one owner for its facts, the controller's facts stage. When this call came up short the
# controller made the same paid call again.
controller=$isolated
python3 -c 'import sys;sys.path.insert(0,"engine");import produce;sys.exit(0 if produce.controller_on(sys.argv[1]) else 1)' "${SLUG:-}" && controller=1
# 2026-12-23: the same holds for a post whose words come from code before the planner (produce.words_first, switch 2_slide_build)
words=0
[ "$controller" = 1 ] || { python3 -c 'import sys;sys.path.insert(0,"engine");import produce;sys.exit(0 if produce.words_first(sys.argv[1]) else 1)' "${SLUG:-}" && words=1; }
facts_note="$tmp/facts-note.txt"; rm -f "$facts_note"
[ "$controller$words" != 00 ] || python3 engine/trial_facts.py "${SLUG:-}" "$facts_note" || echo "Fact pack crashed — the planner runs the facts stage." | tee "$facts_note"
# 2026-12-22: pre-market slide 2 needs GIFT Nifty from market data (no article had it): NSE's feed → notes.md `F90`, zero model calls
if [[ "${SLUG:-}" == premarket-* ]] && [ -s "studio/carousels/$SLUG/notes.md" ]; then
  python3 engine/gift_nifty.py notes "$SLUG" || echo "::warning::GIFT Nifty not read from NSE market data"
fi
if [ "$isolated" != 1 ]; then
python3 engine/studio_prompt.py "$tmp/prompt.md" /dev/null planner || exit 1
[ -s "$facts_note" ] && printf '\n\nFACT PACK: %s\n' "$(cat "$facts_note")" >> "$tmp/prompt.md"
if [ -n "$intake" ]; then
  printf '\n\nCOMPLETED BEFORE DISPATCH: %s\n' "$(cat "$intake")" >> "$tmp/prompt.md"
fi
fi
( while sleep 40; do bash engine/live_push.sh "$REQ"; done ) &
live=$!
started=$(date -d "${RM_RUN_START:-now}" +%s 2>/dev/null || date +%s)
order=$(python3 -c 'import json;print(" ".join((json.load(open("studio/model-routing.json")).get("primary") or {}).get("planner_order",["sol","claude-sonnet"])))')

rc=1; who=; resets=()
# token plan S8 (2026-12-22): a deep-dive menu from ONE DeepSeek call (engine/menu_one.py) — Python gathers, excludes, fetches
# and validates; switch economics.budget.phases "8_menu_one". Exit 2 (off, or the menu not good enough) → the planner below.
if [ "${KIND:-}" = menu ]; then
  if python3 engine/menu_one.py run "${SLUG:-}" > "$tmp/result.txt" 2>&1; then
    cat "$tmp/result.txt"; rc=0; who=menu-one; order=
  else
    echo "menu_one: $(tail -n 1 "$tmp/result.txt")"
  fi
fi
# 2026-12-23: the flow chart reel from code (engine/flow_build.py, switch 16_flow_build): one words call, one desk look, no planner.
# Exit 2 (off, or no company's figures confirmed by its own filing) → the planner, with the subject + P&L pack of
# engine/flow_facts.py (token plan S8c). Any later stop keeps its files and its cause, and Retry goes on from there.
if [[ "${SLUG:-}" == flow-* && "${KIND:-}" =~ ^(flowviz|resume|continue)$ ]]; then
  python3 engine/flow_build.py run "$SLUG" > "$tmp/result.txt" 2>&1; flow_rc=$?
  cat "$tmp/result.txt"
  case "$flow_rc" in
    2) if [ "$KIND" = flowviz ]; then
         flow_note="$tmp/flow-note.txt"; rm -f "$flow_note"
         python3 engine/flow_facts.py run "$SLUG" "$flow_note" || true
         [ -s "$flow_note" ] && printf '\n\n%s\n' "$(cat "$flow_note")" >> "$tmp/prompt.md"
       fi ;;
    75) rc=75; who=flow-build; order=
        resets=("$(cat "$RUNNER_TEMP/controller-waiting")")
        tail -n 1 "$tmp/result.txt" > /tmp/provider_outage ;;
    *) rc=$flow_rc; who=flow-build; order= ;;
  esac
fi
# 2026-12-22 (test 3 of premarket-2026-12-22: the slide-assets and cover stages were Flash tool loops, 40 calls each): a post named
# in controller.trial_slugs runs the code controller (engine/produce.py) — saved facts / plan / creative adopted from disk, slide
# words from ONE DeepSeek call, layout checks in Python, art, compose, render, one Sonnet review. A stage it can't finish stops the
# run with the reason. The editor's own change request ("Fix slide 3 …") is no stage of it, so that one goes to the planner.
if [ "$isolated" = 1 ] || python3 engine/produce_end.py takes "${SLUG:-}" "$REQ"; then
  # a test replay names stages to redo / keep in its request (controller_redo, controller_keep: "plan,slides" …)
  cargs=$(python3 -c 'import json,sys;r=json.load(open(sys.argv[1]));print(" ".join(f"--{k}={r["controller_"+k]}" for k in ("redo","keep") if r.get("controller_"+k)))' "studio/schedule/build/$REQ.json" 2>/dev/null)
  # the cover pick (produce_end.py pick): the editor's tap arrives as a revise "Cover option <id>" (build-now's auto-pick after the
  # wait sends the studio's the same way); a marked test build takes the studio's pick and never waits
  RM_COVER_PICK=$(python3 engine/produce_end.py wanted "$REQ" 2>/dev/null)
  RM_CONTROLLER_TEST=0; [ "$isolated" = 1 ] && RM_CONTROLLER_TEST=1
  export RM_COVER_PICK RM_CONTROLLER_TEST
  # a provider outage inside a paid stage: the request waits and only that stage runs again (engine/produce.py, status "waiting").
  # No planner takes over: it would do the finished stages' neighbours again with an open-ended worker
  park_controller() {
    grep -Eq '^[a-z]+[[:space:]]+waiting' "$1" && [ -s "${RUNNER_TEMP:-/tmp}/controller-waiting" ] || return 1
    rc=75; order=; who=controller
    resets=("$(cat "${RUNNER_TEMP:-/tmp}/controller-waiting")")
    grep -E '^[a-z]+[[:space:]]+waiting' "$1" | tail -n 1 | tr -s ' ' > /tmp/provider_outage
  }
  rm -f "${RUNNER_TEMP:-/tmp}/controller-waiting" /tmp/provider_outage
  # Keep the common usage and quality reporting path even on failures.
  if [ "$isolated" = 1 ]; then
    order=
    who=controller
    # missing facts are the controller's own facts stage: one extraction, and it stops there when the pack comes up short
    # shellcheck disable=SC2086
    if python3 engine/produce.py run "$SLUG" $cargs > "$tmp/result.txt" 2>&1; then rc=0; else park_controller "$tmp/result.txt" || true; fi
    # A preview or a successful export can be the last log line even on audit FAIL.
    # Only diagnose the render that just ran. Never mark a visual review passed here.
    audit="studio/carousels/$SLUG/audit.txt"
    if [ "$rc" != 0 ] && grep -Eq '^render[[:space:]]+failed' "$tmp/result.txt" && [ -s "$audit" ]; then
      awk -F ' · ' '/^(✗|◌) / {print $1}' "$audit" >> "$tmp/result.txt"
    fi
    cat "$tmp/result.txt"
  # shellcheck disable=SC2086
  elif python3 engine/produce.py run "${SLUG:-}" $cargs > "$tmp/controller.txt" 2>&1; then
    cat "$tmp/controller.txt"; rc=0; who=controller; order=
  elif grep -Eq '^pick[[:space:]]+parked' "$tmp/controller.txt"; then
    # waiting for the editor's cover pick (jobs.py block COVER OPTIONS): the run ends here, no planner takes over
    cat "$tmp/controller.txt"; rc=0; who=controller; order=
  elif park_controller "$tmp/controller.txt"; then
    cat "$tmp/controller.txt"
  else
    # a stage failed: the run stops here with its reason, and Retry goes on from that stage. No planner takes over (coordinator,
    # 2026-12-23, after Archit's audit): one started here re-read the whole post (evening-2026-12-21: 22.4M Sol tokens, 81 tool calls; E-121)
    { cat "$tmp/controller.txt"
      printf '\nCONTROLLER STOPPED: %s. Finished stages are saved; Retry goes on from here.\n' \
        "$(grep -E '^[a-z]+[[:space:]]+(failed|blocked|waiting)' "$tmp/controller.txt" | tail -n 1 | tr -s ' ' | cut -c1-220)"
    } | tee "$tmp/result.txt"
    rc=1; who=controller; order=
  fi
elif [ "$words" = 1 ]; then
  # 2026-12-23: the planner keeps the cover, art and render, but facts, plan and slide words come first from the controller's own
  # stages (1-3 DeepSeek calls instead of a ~40-call copy loop). What does not pass goes to the planner as before.
  if python3 engine/produce.py run "$SLUG" copy > "$tmp/words.txt" 2>&1; then
    said='WORDS DONE BY CODE: facts, plan and every slide body are in notes.md and carousel.json and passed the copy checks. Do not run the editorial coordinator again and never brief a facts, plan, copy or slide-words stage; continue from the first unfinished stage after the words (the creative call on a new post).'
  else
    said='CODE STOPPED BEFORE THE WORDS WERE DONE: continue from the first stage not done, never redo a done one.'
  fi
  cat "$tmp/words.txt"
  printf '\n\n%s\n%s\n' "$said" "$(tail -n 12 "$tmp/words.txt")" >> "$tmp/prompt.md"
  [ -s "studio/carousels/$SLUG/notes.md" ] || [ ! -s "studio/carousels/$SLUG/facts.md" ] ||
    printf 'The one paid fact extraction is in studio/carousels/%s/facts.md: use its rows and the saved sources, never extract again.\n' "$SLUG" >> "$tmp/prompt.md"
fi
# 2026-12-23 (E-141): "Cover option a" is one engine command. A DeepSeek worker spent 40 calls looking for it, so it runs here and the
# planner starts after the cover. A post the engine did not build the covers for (exit 2) goes on as before.
if [ -n "$order" ]; then
  if python3 engine/produce_end.py apply "${SLUG:-}" "$REQ" > "$tmp/pick.txt" 2>&1; then
    printf '\n\nCOVER PICK APPLIED BY CODE: %s. Slide 1 (poster.html, poster.png, poster.json, carousel.json) carries it. Never brief a cover-select stage; continue with the slides, their pictures and the render.\n' "$(tail -n 1 "$tmp/pick.txt")" >> "$tmp/prompt.md"
  elif [ -s "$tmp/pick.txt" ]; then
    printf '\n\nCOVER PICK NOT APPLIED: %s\nThe command is `python3 engine/cover_build.py finish %s <option> --force`: fix what it names, then run it again.\n' "$(tail -n 6 "$tmp/pick.txt")" "$SLUG" >> "$tmp/prompt.md"
  fi
  cat "$tmp/pick.txt"
fi
for planner in $order; do
  left=$(( started + 125*60 - $(date +%s) )); [ "$left" -lt 900 ] && { echo "Too little time left for another planner."; break; }
  case "$planner" in
    claude-sonnet)
      [ -n "${CLAUDE_TOKEN_A:-}${CLAUDE_TOKEN_B:-}${OAUTH_SECRET:-}${KEY_SECRET:-}" ] || { echo "No Claude token — skipping Sonnet."; continue; }
      rc=0
      # Sol quota was captured in resets. Consume the signal before Sonnet starts so a later failure cannot
      # trigger a second Sonnet coordinator in the workflow. Dual quota still recreates it when parking.
      if [ "$trial" = 1 ] && [ "${#resets[@]}" -gt 0 ]; then rm -f /tmp/codex_studio_reset || exit 1; fi
      # stages run in the foreground (a 10-min Bash cap made the planner background and poll them: 2026-12-10, 12 % of a session)
      BASH_DEFAULT_TIMEOUT_MS=1800000 BASH_MAX_TIMEOUT_MS=1800000 CLAUDE_RUN_NO_FAIL_RETRY=1 \
      ACCOUNT_POLICY=weekly-left CLAUDE_MODEL=sonnet CLAUDE_RUN_TMP="$tmp/claude" CLAUDE_COST="$tmp/claude/cost.json" \
      CLAUDE_RUN_NOWAIT=1 CLAUDE_RUN_BUDGET_S=$(( left - 120 )) \
      CLAUDE_RUN_CHECK="python3 engine/build_now.py check $REQ || python3 engine/build_now.py checkpoint $SLUG" \
        bash engine/claude_run.sh "$tmp/prompt.md" "$tmp/result.txt" Read Write Edit Glob Grep WebSearch WebFetch Bash || rc=$?
      python3 - "$tmp/claude/cost.json" <<'PY' || echo 'Could not record the planner usage.'
import json, sys
from pathlib import Path
sys.path.insert(0, "engine")
from claude_cost import COST, close, rj
current = rj(Path(sys.argv[1]))
if current:
    for attempt in current["attempts"]:
        attempt["role"] = "planner"
    previous = rj(COST)
    if previous:
        current["started"] = previous["started"]
        current["attempts"] = previous["attempts"] + current["attempts"]
    failovers = current["failovers"] + (previous or {}).get("failovers", 0)
    COST.write_text(json.dumps(current) + "\n")
    total = close()
    COST.write_text(json.dumps({**total, "failovers": failovers}) + "\n")
PY
      [ "$rc" -eq 75 ] && resets+=("$(python3 engine/accounts.py retry_at 2>/dev/null)")
      ;;
    sol)
      [ -n "${CODEX_AUTH_JSON:-}" ] || { echo "No Codex login — skipping Sol."; continue; }
      rc=0
      if [ "${#resets[@]}" -gt 0 ] || [ -n "$who" ]; then
        { cat "$tmp/prompt.md"; printf '\n\nNOTE: the Claude planner stopped (usage limit). Its work is on disk: read studio/jobs/%s.json and continue from the last finished stage; never redo a finished stage or a finished Seedream asset.\n' "$SLUG"; } > "$tmp/prompt-sol.md"
      else cp "$tmp/prompt.md" "$tmp/prompt-sol.md"; fi
      RM_CODEX_ROLE=planner bash engine/codex_run.sh "$tmp/prompt-sol.md" "$tmp/result.txt" medium || rc=$?
      [ "$rc" -eq 75 ] && resets+=("$(cat /tmp/codex_studio_reset 2>/dev/null)")
      ;;
  esac
  who="$planner"
  [ "$rc" -eq 0 ] && break
  # Provider denials and editorial blocks cannot be fixed by switching planners.
  if [ -f "$RUNNER_TEMP/seedream-denied" ] ||
     { [ "studio/jobs/$SLUG.json" -nt "$tmp/prompt.md" ] && jq -e '.status == "blocked"' "studio/jobs/$SLUG.json" >/dev/null; }; then
    [ -f "$RUNNER_TEMP/seedream-denied" ] && cat "$RUNNER_TEMP/seedream-denied" > "$tmp/result.txt"
    echo "Blocked run — preserving the checkpoint and first failure."
    rc=1
    break
  fi
  [ "$rc" -eq 75 ] && echo "Planner $planner is at its usage limit — trying the next planner." && continue
  if [ "$trial" = 1 ]; then
    echo "Planner error $rc on trial; keeping checkpoints without a second planner session."
    rc=1  # status 3 is reserved for migration outside trials
    break
  fi
  echo "Planner $planner failed (exit $rc) — trying the next planner once."
done
tail -c 400 "$tmp/result.txt" > /tmp/claude.txt 2>/dev/null || true
[ -s "$RUNNER_TEMP/flash-balance-note" ] && { printf '\n'; cat "$RUNNER_TEMP/flash-balance-note"; } >> /tmp/claude.txt

# Flash usage (relay totals + per-stage log) → deepseek-measurements.jsonl, so the run's analytics show it (role "flash-workers").
# Haiku workers are Claude attempts (role "worker:<stage>") in the run's Claude record; their stage rows are summarised below.
touch "$tmp/done"; for _ in $(seq 1 20); do [ "$workers" = claude ] || [ -f "$tmp/after.done" ] && break; sleep 1; done
if [ "$workers" = claude ]; then
python3 - <<'PY' || true
import json
from pathlib import Path
f = Path("/tmp/flash-stages.jsonl")
rows = [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.is_file() else []
for r in rows:
    flag = "  ← long stage, split it next time" if (r.get("turns") or 0) > 120 or (r.get("minutes") or 0) > 20 else ""
    print(f"Haiku stage {r.get('stage')}: {r.get('status')} · {r.get('turns')} turns · {r.get('minutes')} min{flag}")
print(f"Haiku workers: {len(rows)} stages · {sum(r.get('input', 0) + r.get('cache_read', 0) + r.get('cache_write', 0) for r in rows):,} input tokens"
      f" · {sum(r.get('output', 0) for r in rows):,} output (Claude plan usage, recorded per account)")
PY
else
python3 - "$tmp" "$RUNNER_TEMP/deepseek-measurements.jsonl" <<'PY' || echo 'Could not record the Flash usage.'
import json, sys
from pathlib import Path
sys.path.insert(0, "engine")
from carousel_usage import deepseek_measurement
tmp = Path(sys.argv[1])
read = lambda n: json.loads((tmp / n).read_text()) if (tmp / n).is_file() else {}
u = read("usage.json")
stages = [json.loads(l) for l in Path("/tmp/flash-stages.jsonl").read_text().splitlines() if l.strip()] \
    if Path("/tmp/flash-stages.jsonl").is_file() else []
row = {**deepseek_measurement(read("before.json"), read("after.json"),
                              sum(int(u.get(k) or 0) for k in ("input", "output", "cache_read", "cache_write")) or None),
       "role": "flash-workers", "requests": u.get("requests"), **({"failed": u["failed"]} if u.get("failed") else {}), "stages": len(stages),
       "refused": u.get("refused", 0), "budget_tier": u.get("budget_tier"),
       "detail": {k: u.get(k) for k in ("input", "output", "cache_read", "cache_write")},
       # one compact row per stage (2026-12-10: only run totals were kept, so nobody could see which stage burned the tokens)
       "per_stage": [{k: s.get(k) for k in ("stage", "role", "status", "turns", "requests_attempted", "tools", "est_usd", "input", "cache_read", "output", "thinking_chars",
                                           "pack_chars", "think_calls", "pointers", "compacted_chars", "trims", "handovers", "sent_back", "blocked", "repeats",
                                           "last_calls")} for s in stages]}
with open(sys.argv[2], "a") as f:
    f.write(json.dumps(row) + "\n")
sys.path.insert(0, "engine")
import edition_budget
post = edition_budget.cost(u)
print(f"Flash this run: ${post:.3f} (target ${edition_budget.target():.2f} a post — a yardstick, not a stop)")
print(f"Flash workers: {len(stages)} stages · {row['requests']} calls{f" ({sum(u['failed'].values())} ended in an error)" if u.get('failed') else ''} · {row['tokens']} tokens · spend {row['spend']} {row['currency'] or ''}")
# visibility only, never a stop (E-106): long stages and Flash spend no stage row accounts for
for s in stages:
    if (s.get("turns") or 0) > 120 or (s.get("est_usd") or 0) > 0.15:
        print(f"Long Flash stage: {s.get('stage')} · {s.get('turns')} calls · ${s.get('est_usd') or 0:.3f} — split it next time")
gap = post - sum(s.get("est_usd") or 0 for s in stages)
if gap > 0.02:
    print(f"Flash spend outside stage rows: ${gap:.3f} (edition.py drafts, killed stages or relay-only calls)")
# 2026-12-17: the post keeps its own stage rows across runs (engine/stage_report.py), committed with the post
import os
slug = os.environ.get("SLUG", "")
for base in ("studio/carousels", "studio/flowviz"):
    d = Path(base) / slug
    if slug and d.is_dir():
        with open(d / "stages.jsonl", "a") as f:
            for s in row["per_stage"]:
                f.write(json.dumps({**s, "run": os.environ.get("REQ", "")}) + "\n")
        break
PY
fi
[ -n "${SLUG:-}" ] && python3 engine/stage_report.py "$SLUG" --note "$RUNNER_TEMP/run-cost-note" 2>/dev/null | tail -12 || true
# the post's DeepSeek budget across all its runs (editor 2026-12-18, engine/post_budget.py) + the price factor re-measured from the bills
if [ -n "${SLUG:-}" ] && [ "$workers" = deepseek ]; then
  python3 engine/post_budget.py calibrate >/dev/null 2>&1 || true
  python3 engine/post_budget.py status "$SLUG" --live "$tmp/usage.json" 2>/dev/null | tee -a "$RUNNER_TEMP/run-cost-note" || true
fi

if [ "$rc" -eq 75 ]; then
  python3 - "${resets[@]}" > /tmp/codex_studio_reset <<'PY'
import sys
from datetime import datetime, timedelta, timezone
times = [datetime.fromisoformat(x) for x in sys.argv[1:] if x.strip()]
print(min(times).isoformat() if times else (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat())
PY
  touch /tmp/planner_parked /tmp/coordinator_limits
  if [ -s /tmp/provider_outage ]; then
    echo "Provider out: $(cat /tmp/provider_outage). Parked until $(cat /tmp/codex_studio_reset); only this stage runs again." | tee /tmp/claude.txt
  else
    echo "Every planner (Claude Sonnet and Sol) is at its limit; parked until $(cat /tmp/codex_studio_reset)." | tee /tmp/claude.txt
  fi
  exit 75
fi
if [ "$rc" -eq 0 ]; then
  python3 engine/studio_models.py /tmp --verify-roles "$RUNNER_TEMP" "$REQ" "$KIND" || rc=1
fi
[ "$rc" -eq 0 ] && echo "Planner $who directed the run; $([ "$workers" = claude ] && echo 'Claude Haiku' || echo 'DeepSeek Flash') did the work." | tee /tmp/coordinator_used_planner
exit "$rc"
