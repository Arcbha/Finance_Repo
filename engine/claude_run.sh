#!/usr/bin/env bash
# engine/claude_run.sh <prompt file> <log file> [allowed tool …] — run Claude Code headless with account failover
# (editor 2026-11-26). Tries each account engine/accounts.py orders (secrets CLAUDE_TOKEN_A, CLAUDE_TOKEN_B, then the
# original CLAUDE_CODE_OAUTH_TOKEN / ANTHROPIC_API_KEY as "main"); on a usage-limit notice it records the limit and runs the
# same task again on the next account with a "continue from the files on disk" note. Writes the account in use to
# /tmp/claude_account and the outcome to /tmp/claude_status: ok | failed | limited (every account at its limit).
# Exit 0 ok · 1 failed · 75 limited.
set -u
PROMPT="$1"; LOG="$2"; shift 2
declare -A TOK=( [A]="${CLAUDE_TOKEN_A:-}" [B]="${CLAUDE_TOKEN_B:-}" [main]="${OAUTH_SECRET:-${KEY_SECRET:-}}" )
have=(); for l in main B A; do   # tie order only — accounts.py order puts the most weekly usage left first (editor 2026-11-29)
  t="$(printf '%s' "${TOK[$l]}" | tr -d '[:space:]')"; [ -n "$t" ] && TOK[$l]="$t" && have+=("$l"); done
python3 engine/claude_usage.py >/dev/null 2>&1 || true     # fresh usage left → accounts.py order: most WEEKLY usage left first (editor 2026-11-29)
unset CLAUDE_TOKEN_A CLAUDE_TOKEN_B OAUTH_SECRET KEY_SECRET
if [ ${#have[@]} -eq 0 ]; then echo "::error::no Claude token secret (CLAUDE_TOKEN_A / CLAUDE_TOKEN_B / CLAUDE_CODE_OAUTH_TOKEN / ANTHROPIC_API_KEY)"; echo failed > /tmp/claude_status; exit 1; fi
: > "$LOG"; cp "$PROMPT" /tmp/claude_prompt.md
limited=""; badtok=""
try_accounts() {   # one pass, best account first: 0 ok · 1 failed · 75 none could run (limits / bad tokens)
  for L in $(python3 engine/accounts.py order "${have[@]}"); do
    echo "$L" > /tmp/claude_account; echo "── account $L"
    T="${TOK[$L]}"
    if [[ "$T" == sk-ant-oat* ]]; then export CLAUDE_CODE_OAUTH_TOKEN="$T"; unset ANTHROPIC_API_KEY; else export ANTHROPIC_API_KEY="$T"; unset CLAUDE_CODE_OAUTH_TOKEN; fi
    claude -p "$(cat /tmp/claude_prompt.md)" --permission-mode acceptEdits --output-format text --allowedTools "$@" 2>&1 | tee /tmp/claude_attempt.txt
    rc=${PIPESTATUS[0]}; cat /tmp/claude_attempt.txt >> "$LOG"
    if python3 engine/accounts.py is_limit /tmp/claude_attempt.txt "$rc"; then
      limited=1
      echo "── account $L hit its usage limit; retry after $(python3 engine/accounts.py limited "$L" /tmp/claude_attempt.txt)"
      { cat "$PROMPT"; printf '\n\nNOTE: an earlier attempt of this exact task stopped at a usage limit on another account. Everything it wrote is on disk (see studio/jobs/ for the last stage). Continue from there; do not redo finished stages.\n'; } > /tmp/claude_prompt.md
      continue
    fi
    if [ "$rc" -ne 0 ] && python3 engine/accounts.py is_auth /tmp/claude_attempt.txt; then
      echo "::warning::Claude account $L: token expired or revoked — trying the next account (run claude setup-token on it and update its secret)"
      python3 engine/accounts.py bad "$L"; badtok=1; continue
    fi
    python3 engine/accounts.py ok "$L"
    [ "$rc" -eq 0 ] && return 0; return 1
  done
  return 75
}
try_accounts "$@"; rc=$?
# Smart switching (editor 2026-11-27): every account at its limit and the first one is free again within 40 min → wait for it
# here and go once more, instead of parking the request until a cron or the RM kick picks it up.
if [ $rc -eq 75 ] && [ -n "${limited:-}" ]; then
  wait_s=$(python3 engine/accounts.py wait_s 2>/dev/null || echo 99999)
  if [ "$wait_s" -le 2400 ] && [ $((SECONDS + wait_s)) -le 3000 ]; then   # leave ≥ 80 min of the 130-min step for the work
    echo "── every account at its limit; the first is free again in $((wait_s/60)) min — waiting, then continuing"
    sleep "$wait_s"; limited=""; try_accounts "$@"; rc=$?
  fi
fi
if [ $rc -eq 0 ]; then echo ok > /tmp/claude_status; exit 0; fi
if [ $rc -eq 1 ]; then echo failed > /tmp/claude_status; exit 1; fi
if [ -z "${limited:-}" ] && [ -n "${badtok:-}" ]; then echo "::error::every Claude token is expired or revoked"; echo failed > /tmp/claude_status; exit 1; fi
echo limited > /tmp/claude_status; exit 75
