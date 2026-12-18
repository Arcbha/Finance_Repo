#!/usr/bin/env bash
# engine/codex_auth.sh — keep the Codex login alive across GitHub runs (2026-12-18: the saved login died on 14 Dec).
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
#   bash engine/codex_auth.sh save  (its own workflow step, the only one with RM_SECRETS_TOKEN: a fine-grained token, this
#                                   repository, Secrets read+write) writes it back to the CODEX_AUTH_JSON secret. The coordinator
#                                   steps never hold that token.
OUT="${RUNNER_TEMP:-/tmp}/codex-auth-out.json"

codex_auth_write() {
  local home=$1
  ( umask 077
    if [ -s "$OUT" ]; then cp "$OUT" "$home/auth.json"
    else : "${CODEX_AUTH_JSON:?Codex login secret is missing}"; printf '%s' "$CODEX_AUTH_JSON" > "$home/auth.json"; fi
    sha256sum "$home/auth.json" | cut -c1-64 > "$home/.auth-sha" )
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
  if [ -z "${RM_SECRETS_TOKEN:-}" ]; then
    echo "::warning::Codex refreshed its login but RM_SECRETS_TOKEN is not set, so the CODEX_AUTH_JSON secret was not updated and will stop working. Add a fine-grained token (this repository, Secrets: read and write) as the RM_SECRETS_TOKEN secret."
  elif GH_TOKEN="$RM_SECRETS_TOKEN" gh secret set CODEX_AUTH_JSON --repo "${GITHUB_REPOSITORY:?}" < "$OUT"; then
    echo "Codex login saved back to the CODEX_AUTH_JSON secret."
  else
    echo "::warning::Could not save the refreshed Codex login (check RM_SECRETS_TOKEN's Secrets permission)."
  fi
  shred -u "$OUT" 2>/dev/null || rm -f "$OUT"
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then
  case "${1:-}" in save) codex_auth_save ;; *) echo "usage: bash engine/codex_auth.sh save"; exit 2 ;; esac
fi
