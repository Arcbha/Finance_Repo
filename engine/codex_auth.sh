#!/usr/bin/env bash
# engine/codex_auth.sh — keep the Codex login alive across GitHub runs (2026-12-18: the saved login died on 14 Dec).
#
# The renewal itself belongs to the small usage job, days before a build would need it (engine/codex_login.py renew, E-617).
#
# Why: every hosted run wrote the CODEX_AUTH_JSON secret into a throw-away CODEX_HOME. Codex refreshes an old access token with the
# refresh token, and OpenAI ROTATES the refresh token: the new login lived only in that folder and was deleted with it, so the
# secret's refresh token was spent and every later run failed ("Codex could not authenticate", read as a usage limit; RM Inbox's
# Codex panel stopped refreshing on 14 Dec).
#
#   source engine/codex_auth.sh
#   codex_auth_write <codex home>   auth.json from the newest login this job has (a refreshed one if an earlier step kept it,
#                                   else the secret), and remembers its hash
#   codex_auth_keep <codex home>    a login Codex refreshed → $RUNNER_TEMP/codex-auth-out.json (0600), for the save step
#   bash engine/codex_auth.sh save  (its own workflow step, the only one with RM_SECRETS_TOKEN or the GitHub App's key: this
#                                   repository, Secrets read+write) writes it back to the CODEX_AUTH_JSON secret. The coordinator
#                                   steps never hold that token.
OUT="${RUNNER_TEMP:-/tmp}/codex-auth-out.json"

codex_auth_write() {
  local home=$1
  ( umask 077
    if [ -s "$OUT" ]; then cp "$OUT" "$home/auth.json"
    else : "${CODEX_AUTH_JSON:?Codex login secret is missing}"; printf '%s' "$CODEX_AUTH_JSON" > "$home/auth.json"; fi
    sha256sum "$home/auth.json" | cut -c1-64 > "$home/.auth-sha" )
  # an unreadable or ended login is told apart here, before a turn is spent finding out (build_now.py finish names it)
  case "$(CODEX_AUTH_JSON='' CODEX_HOME="$home" python3 engine/codex_login.py state)" in
    missing|invalid|expired) echo 1 > /tmp/codex_auth_failed; echo "Codex could not authenticate with the stored login (renew CODEX_AUTH_JSON)." >&2;; esac
  return 0
}

codex_auth_keep() {
  local home=$1
  [ -s "$home/auth.json" ] || return 0
  [ "$(sha256sum "$home/auth.json" | cut -c1-64)" = "$(cat "$home/.auth-sha" 2>/dev/null)" ] && return 0
  python3 -c 'import json,sys; t=json.load(open(sys.argv[1])).get("tokens") or {}; sys.exit(not (t.get("access_token") and t.get("refresh_token")))' \
    "$home/auth.json" 2>/dev/null || return 0
  ( umask 077; cp "$home/auth.json" "$OUT" )
  echo "Codex refreshed its login — kept for the save step."
}

codex_auth_save() {
  [ -s "$OUT" ] || { echo "Codex login unchanged."; return 0; }
  local rc=0
  # tries three times, reads the secret's date back, and never writes over a login stored since this job began (engine/codex_login.py)
  python3 engine/codex_login.py save "$OUT" || rc=$?
  shred -u "$OUT" 2>/dev/null || rm -f "$OUT"
  return "$rc"
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then
  case "${1:-}" in save) codex_auth_save ;; *) echo "usage: bash engine/codex_auth.sh save"; exit 2 ;; esac
fi
