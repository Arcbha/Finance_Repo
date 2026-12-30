#!/usr/bin/env bash
# engine/claude_run.sh <prompt file> <log file> [allowed tool …] — run Claude Code headless with account failover
# (editor 2026-11-26). Tries each account engine/accounts.py orders (secrets CLAUDE_TOKEN_A, CLAUDE_TOKEN_B, then the
# original CLAUDE_CODE_OAUTH_TOKEN / ANTHROPIC_API_KEY as "main"); on a usage-limit notice it records the limit and runs the
# same task again on the next account with a "continue from the files on disk" note. Writes the account in use to
# $RT/claude_account and the outcome to $RT/claude_status: ok | failed | limited (every account at its limit).
# Exit 0 ok · 1 failed · 75 limited.
#
# Failed runs fail over too (editor 2026-11-30: "If a post creation gets failed, it should trigger other account to start"):
# a non-zero exit, a crash, an overload/5xx, a per-attempt timeout (CLAUDE_RUN_BUDGET_S) or an exit 0 whose check fails
# (CLAUDE_RUN_CHECK, a command: build-now asks build_now.py whether the post exists) is recorded (accounts.py failed) and the
# same task runs ONCE more on the next account with the continue note. Each account at most once per pass; one failure
# retry per run. Paid steps are never redone: the note tells the retry to `jobs.py block` instead.
#
# Session cost (editor 2026-11-30): before and after every attempt the account's 5-hour % used is read (claude_cost.py snap,
# the free usage endpoint) → $RT/claude_cost.json {session_pct, weekly_pct, tokens, minutes, by_account, attempts}.
# Claude runs with --output-format json (token totals); the log still gets the plain reply text (CLAUDE_RUN_TEXT=1 → old mode).
#
# Model + interactive mode (editor 2026-12-01, RM Inbox chat): CLAUDE_MODEL=<alias or id> runs every attempt with `--model`
# (unset = the CLI's default); CLAUDE_RUN_NOWAIT=1 never sleeps for a limited account (a chat reply is not worth a 40-min wait:
# it returns 75 at once). The reason each account was chosen is printed (accounts.py explain).
set -u
RT="${CLAUDE_RUN_TMP:-/tmp}"     # scratch files; the Sol fallback sets its own so the role server's Opus runs (default /tmp) never overwrite them
RT="$(cd "$RT" 2>/dev/null && pwd || printf '%s' "$RT")"
PROMPT="$1"; LOG="$2"; shift 2
MODEL_ARGS=(); [ -n "${CLAUDE_MODEL:-}" ] && MODEL_ARGS=(--model "$CLAUDE_MODEL")
# CLAUDE_RUN_BARE=1 (Phase 7 P1, the editorial coordinator): one structured answer — no tools, no settings, no MCP, run from an
# empty folder so neither CLAUDE.md nor AGENTS.md (57 KB) rides along; the prompt is the whole context
ALLOW=(); [ $# -gt 0 ] && ALLOW=(--allowedTools "$@")
CWD="$PWD"
if [ "${CLAUDE_RUN_BARE:-}" = 1 ]; then
  ALLOW=(--tools "" --strict-mcp-config --setting-sources "")
  CWD="$(mktemp -d "${RT:-/tmp}/claude-bare.XXXXXX")"
elif [ -n "${CLAUDE_RUN_LEAN:-}" ]; then
  # token plan S10a (engine/studio_role.py, switch 10_lean_roles): an Opus role keeps its tools and reaches the repository through
  # --add-dir, but runs from an empty folder with no settings: no CLAUDE.md / AGENTS.md (57 KB on every turn), no SessionStart
  # hooks (jobs brief + rules_check), no MCP. The role's own playbook carries its rules; the prompt says where the repository is.
  ALLOW+=(--strict-mcp-config --setting-sources "" --add-dir "$CLAUDE_RUN_LEAN")
  CWD="$(mktemp -d "${RT:-/tmp}/claude-lean.XXXXXX")"
elif [ -n "${CLAUDE_RUN_VISION:-}" ]; then
  # Phase 8A (engine/creative_director.py): one look at the contact sheets, then a JSON answer — the Read tool only, scoped to the
  # sheets' folder; no settings, no MCP, an empty working folder (no CLAUDE.md / AGENTS.md)
  ALLOW=(--tools Read --allowedTools Read --strict-mcp-config --setting-sources "" --add-dir "$CLAUDE_RUN_VISION")
  CWD="$(mktemp -d "${RT:-/tmp}/claude-vision.XXXXXX")"
elif [ -n "${CLAUDE_RUN_STREAM:-}" ]; then
  # 2026-12-23 (engine/claude_stream.py): a fixed list of messages with their pictures inside, no tools: one model request each
  ALLOW=(--system-prompt "You review finished Instagram slides for an Indian markets page. Answer only with the JSON asked for."
         --tools "" --strict-mcp-config --setting-sources "")
  CWD="$(mktemp -d "${RT:-/tmp}/claude-stream.XXXXXX")"
fi
# CLAUDE_RUN_MAX_TURNS (engine/call_limits.py, PR 4): a structured call has a hard turn cap, so it can never become an agent loop
[ -n "${CLAUDE_RUN_MAX_TURNS:-}" ] && ALLOW+=(--max-turns "$CLAUDE_RUN_MAX_TURNS")
# CLAUDE_RUN_EFFORT (plan step 8, E-216): claude --effort for one structured call (the lean Opus cover call sets medium)
[ -n "${CLAUDE_RUN_EFFORT:-}" ] && ALLOW+=(--effort "$CLAUDE_RUN_EFFORT")
STREAM_PY="$PWD/engine/claude_stream.py"
declare -A TOK=( [A]="${CLAUDE_TOKEN_A:-}" [B]="${CLAUDE_TOKEN_B:-}" [main]="${OAUTH_SECRET:-${KEY_SECRET:-}}" )
have=(); for l in main B A; do   # tie order only — accounts.py order puts the most weekly usage left first (editor 2026-11-29)
  t="$(printf '%s' "${TOK[$l]}" | tr -d '[:space:]')"; [ -n "$t" ] && TOK[$l]="$t" && have+=("$l"); done
python3 engine/claude_usage.py >/dev/null 2>&1 || true     # fresh usage left → accounts.py order: most WEEKLY usage left first (editor 2026-11-29)
unset CLAUDE_TOKEN_A CLAUDE_TOKEN_B OAUTH_SECRET KEY_SECRET
COST="${CLAUDE_COST:-$RT/claude_cost.json}"; export CLAUDE_COST="$COST"
python3 engine/claude_cost.py init
if [ ${#have[@]} -eq 0 ]; then echo "::error::no Claude token secret (CLAUDE_TOKEN_A / CLAUDE_TOKEN_B / CLAUDE_CODE_OAUTH_TOKEN / ANTHROPIC_API_KEY)"; echo failed > $RT/claude_status; exit 1; fi
: > "$LOG"; cp "$PROMPT" $RT/claude_prompt.md
limited=""; badtok=""; fail_retries=0
guarded() { [ -f studio/spend-guard.json ] || [ "${RM_SPEND_GUARD:-}" = 1 ]; }
BUDGET="${CLAUDE_RUN_BUDGET_S:-0}"            # whole-run seconds (0 = no per-attempt timeout)
if guarded && { [ "$BUDGET" -eq 0 ] || [ "$BUDGET" -gt 900 ]; }; then BUDGET=900; fi      # the 15 minutes the guard counts with
MIN_RETRY="${CLAUDE_RUN_MIN_RETRY_S:-900}"    # a failure retry needs at least this much budget left
continue_note() {   # $1 = why the earlier attempt stopped
  { cat "$PROMPT"; printf '\n\nNOTE: an earlier attempt of this exact task stopped (%s) on another Claude account. Everything it wrote is on disk (see studio/jobs/ for the last stage). Continue from there; do not redo finished stages. Never start or repeat a paid step (ElevenLabs voice/SFX, OpenRouter) on this retry (Seedream images via engine/seedream.py stay allowed; a finished Seedream asset is reused, never regenerated): if one is still needed, `python3 engine/jobs.py block <slug> "<what>"` and stop.\n' "$1"; } > $RT/claude_prompt.md
}
try_accounts() {   # one pass, best account first: 0 ok · 1 failed · 75 none could run (limits / bad tokens)
  local tried=" "
  echo "── account order: $(python3 engine/accounts.py explain "${have[@]}" 2>/dev/null)"
  for L in $(python3 engine/accounts.py order "${have[@]}"); do
    case "$tried" in *" $L "*) continue;; esac; tried="$tried$L "          # each account at most once per pass
    echo "$L" > $RT/claude_account; echo "── account $L"
    T="${TOK[$L]}"
    if [[ "$T" == sk-ant-oat* ]]; then export CLAUDE_CODE_OAUTH_TOKEN="$T"; unset ANTHROPIC_API_KEY; else export ANTHROPIC_API_KEY="$T"; unset CLAUDE_CODE_OAUTH_TOKEN; fi
    RM_USAGE_TOKEN="$T" python3 engine/claude_cost.py snap "$L" > $RT/claude_usage_before.json 2>/dev/null || echo '{}' > $RT/claude_usage_before.json
    tmo=(); if [ "$BUDGET" -gt 0 ]; then left=$((BUDGET - SECONDS)); [ "$left" -lt 60 ] && left=60; tmo=(timeout --kill-after=30 "$left"); fi
    gate=
    if guarded; then       # a guarded trial (engine/spend_guard.py): it must end in time, and each request it makes is approved by itself (engine/claude_gate.py)
      python3 engine/spend_guard.py launch 17 2> $RT/claude_guard.txt || { tee -a "$LOG" < $RT/claude_guard.txt; return 1; }
      rm -f $RT/claude_gate.port; python3 engine/claude_gate.py $RT/claude_gate.port 2>> $RT/claude_guard.txt & gate=$!
      for _ in $(seq 100); do [ -s $RT/claude_gate.port ] && break; sleep 0.1; done
      [ -s $RT/claude_gate.port ] || { echo "Not started: the check on each request did not come up" | tee -a "$LOG"; kill "$gate" 2>/dev/null; return 1; }
      export ANTHROPIC_BASE_URL="http://127.0.0.1:$(cat $RT/claude_gate.port)" CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 NO_PROXY="127.0.0.1,localhost${NO_PROXY:+,$NO_PROXY}"
    fi
    t0=$SECONDS
    if [ -n "${CLAUDE_RUN_TEXT:-}" ]; then
      (cd "$CWD" && "${tmo[@]}" claude -p "$(cat $RT/claude_prompt.md)" --permission-mode acceptEdits "${MODEL_ARGS[@]}" --output-format text "${ALLOW[@]}") > $RT/claude_out.json 2> $RT/claude_err.txt
      rc=$?; cat $RT/claude_out.json $RT/claude_err.txt > $RT/claude_attempt.txt
    elif [ -n "${CLAUDE_RUN_STREAM:-}" ]; then
      (cd "$CWD" && "${tmo[@]}" python3 "$STREAM_PY" "$CLAUDE_RUN_STREAM" --permission-mode acceptEdits "${MODEL_ARGS[@]}" "${ALLOW[@]}") > $RT/claude_out.json 2> $RT/claude_err.txt
      rc=$?; python3 engine/claude_cost.py text $RT/claude_out.json $RT/claude_err.txt > $RT/claude_attempt.txt
    else
      (cd "$CWD" && "${tmo[@]}" claude -p "$(cat $RT/claude_prompt.md)" --permission-mode acceptEdits "${MODEL_ARGS[@]}" --output-format json "${ALLOW[@]}") > $RT/claude_out.json 2> $RT/claude_err.txt
      rc=$?; python3 engine/claude_cost.py text $RT/claude_out.json $RT/claude_err.txt > $RT/claude_attempt.txt
    fi
    secs=$((SECONDS - t0))
    if [ -n "$gate" ]; then kill "$gate" 2>/dev/null; wait "$gate" 2>/dev/null; gate=; unset ANTHROPIC_BASE_URL; tee -a "$LOG" < $RT/claude_guard.txt; fi
    cat $RT/claude_attempt.txt; cat $RT/claude_attempt.txt >> "$LOG"
    RM_USAGE_TOKEN="$T" python3 engine/claude_cost.py snap "$L" > $RT/claude_usage_after.json 2>/dev/null || echo '{}' > $RT/claude_usage_after.json
    cost() { python3 engine/claude_cost.py attempt "$L" $RT/claude_usage_before.json $RT/claude_usage_after.json "$rc" "$1" "$secs" $RT/claude_out.json || true; }
    if python3 engine/accounts.py is_limit $RT/claude_attempt.txt "$rc"; then
      limited=1; cost limited
      echo "── account $L hit its usage limit; retry after $(python3 engine/accounts.py limited "$L" $RT/claude_attempt.txt)"
      continue_note "a usage limit"
      continue
    fi
    if [ "$rc" -ne 0 ] && python3 engine/accounts.py is_auth $RT/claude_attempt.txt; then
      cost bad_token
      echo "::warning::Claude account $L: token expired or revoked — trying the next account (run claude setup-token on it and update its secret)"
      python3 engine/accounts.py bad "$L"; badtok=1; continue
    fi
    why=""
    if [ "$rc" -eq 124 ] || [ "$rc" -eq 137 ]; then why="timed out after $((secs/60)) min"
    elif [ "$rc" -ne 0 ]; then why="exit $rc: $(tail -c 160 $RT/claude_attempt.txt | tr '\n' ' ')"
    elif python3 engine/claude_cost.py is_error $RT/claude_out.json; then why="error reply: $(tail -c 160 $RT/claude_attempt.txt | tr '\n' ' ')"
    elif [ -n "${CLAUDE_RUN_CHECK:-}" ] && ! bash -c "$CLAUDE_RUN_CHECK" >$RT/claude_check.txt 2>&1; then
      why="finished without the post: $(tail -c 160 $RT/claude_check.txt | tr '\n' ' ')"
    fi
    if [ -z "$why" ]; then cost ok; python3 engine/accounts.py ok "$L"; return 0; fi
    cost "failed"
    echo "── account $L: the run failed ($why)"
    python3 engine/accounts.py failed "$L" "$why"
    if [ "$fail_retries" -ge 1 ]; then echo "── already retried once on another account — giving up"; return 1; fi
    # the planner blocks a job on purpose (a stage that failed twice): another account would only repeat it (2026-12-10)
    if [ -n "${CLAUDE_RUN_NO_FAIL_RETRY:-}" ]; then echo "── no retry on another account for this run"; return 1; fi
    if [ "$BUDGET" -gt 0 ] && [ $((BUDGET - SECONDS)) -lt "$MIN_RETRY" ]; then echo "── no time left in this run for a retry"; return 1; fi
    fail_retries=1; echo "── retrying once on the next account"
    continue_note "it failed: $why"
  done
  [ -n "$limited" ] && return 75                  # the rest are at their limit: park it, it continues after the reset
  [ "$fail_retries" -ge 1 ] && return 1           # the retry found no other account to run on
  return 75
}
finish() { python3 engine/claude_cost.py close || true; }
try_accounts "$@"; rc=$?
# Smart switching (editor 2026-11-27): every account at its limit and the first one is free again within 40 min → wait for it
# here and go once more, instead of parking the request until a cron or the RM kick picks it up.
if [ $rc -eq 75 ] && [ -n "${limited:-}" ] && [ -z "${CLAUDE_RUN_NOWAIT:-}" ]; then
  wait_s=$(python3 engine/accounts.py wait_s 2>/dev/null || echo 99999)
  if [ "$wait_s" -le 2400 ] && [ $((SECONDS + wait_s)) -le 3000 ]; then   # leave ≥ 80 min of the 130-min step for the work
    echo "── every account at its limit; the first is free again in $((wait_s/60)) min — waiting, then continuing"
    sleep "$wait_s"; limited=""; try_accounts "$@"; rc=$?
  fi
fi
finish
if [ $rc -eq 0 ]; then echo ok > $RT/claude_status; exit 0; fi
if [ $rc -eq 1 ]; then echo failed > $RT/claude_status; exit 1; fi
if [ -z "${limited:-}" ] && [ -n "${badtok:-}" ]; then echo "::error::every Claude token is expired or revoked"; echo failed > $RT/claude_status; exit 1; fi
echo limited > $RT/claude_status; exit 75
