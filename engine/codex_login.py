#!/usr/bin/env python3
"""engine/codex_login.py — is the Codex login alive, when does it end, and can a renewed one be saved? (E-617)

On 14 and on 29 December 2026 a build's own Codex renewed the login, the renewed one could not be saved, and the stored one was spent. Both
times the first sign was a dead login. Everything here is arithmetic on dates and one free GitHub request: no model is asked, and no value
of a login or a token is ever printed, returned or written; only its state and its dates.

  check             before a build: exit 0 = go, 3 = Codex can't sign in (what to do is printed), warnings never stop anything
  health <file>     the same as a small JSON, for the usage page (RM Inbox shows its note)
  due               exit 0 when the login should be renewed now, by the small usage job, days before a build would have to
  classify          reads an error text on stdin → login | limit | outage | other

Reads CODEX_AUTH_JSON (or CODEX_HOME/auth.json), RM_SECRETS_TOKEN or RM_CAN_SAVE=true, GITHUB_REPOSITORY."""
from __future__ import annotations

import base64
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

RENEW_DAYS = 4            # the usage job renews when the access has this many days left; it runs several times a day
OLD_DAYS = 6              # or when the login was last renewed this long ago (Codex itself renews at about eight)
WARN_DAYS = 21            # the saving token's own end is announced this early
SECRET = "CODEX_AUTH_JSON"
HOW = {
    "missing": "no Codex login is stored: run `codex login` on your computer and paste ~/.codex/auth.json into the repository secret CODEX_AUTH_JSON",
    "invalid": "the stored Codex login can't be read: run `codex login` on your computer and paste the whole ~/.codex/auth.json into the secret CODEX_AUTH_JSON",
    "expired": "the stored Codex login has ended and can't renew itself: run `codex login` on your computer and paste ~/.codex/auth.json into the secret CODEX_AUTH_JSON",
    "refused": "OpenAI refused the stored Codex login (it was renewed elsewhere, or signed out): run `codex login` on your computer and paste ~/.codex/auth.json into the secret CODEX_AUTH_JSON",
    "no-token": "a renewed Codex login can't be saved: add a fine-grained token (this repository, Secrets: read and write) as the secret RM_SECRETS_TOKEN",
    "token-refused": "GitHub refuses RM_SECRETS_TOKEN, so a renewed Codex login can't be saved: make a new fine-grained token (this repository, Secrets: read and write)",
    "token-ends": "RM_SECRETS_TOKEN ends soon: make a new fine-grained token (this repository, Secrets: read and write) before then",
}


def when(value):
    try:
        t = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return t if t.tzinfo else t.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def ends(jwt):
    """the end date written inside an access token, None when it says none"""
    try:
        body = jwt.split(".")[1]
        exp = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4))).get("exp")
        return datetime.fromtimestamp(int(exp), timezone.utc)
    except (IndexError, ValueError, TypeError, AttributeError, OSError):
        return None


def stored():
    text = os.environ.get(SECRET, "")
    home = os.environ.get("CODEX_HOME")
    if not text and home and (Path(home) / "auth.json").is_file():
        text = (Path(home) / "auth.json").read_text()
    return text


def login(text, now=None):
    """{state, ends, renewed}: state is ok | due | missing | invalid | expired"""
    now = now or datetime.now(timezone.utc)
    if not text.strip():
        return {"state": "missing"}
    try:
        auth = json.loads(text)
        tokens = auth.get("tokens") or {}
    except (ValueError, AttributeError):
        return {"state": "invalid"}
    if not isinstance(tokens, dict) or not (tokens.get("access_token") or tokens.get("refresh_token")):
        return {"state": "invalid"}
    end, last = ends(tokens.get("access_token") or ""), when(auth.get("last_refresh"))
    out = {k: v.isoformat(timespec="minutes") for k, v in (("ends", end), ("renewed", last)) if v}
    if not tokens.get("refresh_token"):
        return {**out, "state": "ok" if end and end > now else "expired"}
    due = (end and end - now < timedelta(days=RENEW_DAYS)) or (last and now - last > timedelta(days=OLD_DAYS))
    return {**out, "state": "due" if due else "ok"}


def ask(path, token, opener=urllib.request.urlopen):
    """one GET at GitHub → (status, headers, body)"""
    req = urllib.request.Request("https://api.github.com" + path, headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "User-Agent": "studio-login-check"})
    try:
        with opener(req, timeout=20) as r:
            return r.status, r.headers, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, e.headers or {}, {}
    except (OSError, ValueError):
        return 0, {}, {}


def saver(token, repo, now=None, get=ask):
    """can a renewed login be saved? {state, ends, stored}: state is ok | ends-soon | no-token | token-refused | unknown.
    stored = when the secret was last written, which a save compares before it writes"""
    now = now or datetime.now(timezone.utc)
    if not token:
        return {"state": "no-token"}
    code, head, body = get(f"/repos/{repo}/actions/secrets/{SECRET}", token)
    if code in (401, 403, 404):
        return {"state": "token-refused", "http": code}
    if code != 200:
        return {"state": "unknown", "http": code}
    out = {"state": "ok", **({"stored": body["updated_at"]} if body.get("updated_at") else {})}
    raw = str(head.get("github-authentication-token-expiration") or "").strip()
    m = re.match(r"(\d{4}-\d\d-\d\d) (\d\d:\d\d:\d\d) ?(UTC|[+-]\d{4})?", raw)
    if m:
        end = datetime.fromisoformat(f"{m[1]}T{m[2]}+00:00") if m[3] in (None, "UTC") else datetime.strptime(f"{m[1]} {m[2]} {m[3]}", "%Y-%m-%d %H:%M:%S %z")
        out["ends"] = end.isoformat(timespec="minutes")
        if end - now < timedelta(days=WARN_DAYS):
            out["state"] = "ends-soon"
    return out


LOGIN = re.compile(r"(?i)\b401\b|unauthori[sz]ed|not logged in|login needs renewal|could not authenticate|refresh token (?:was|has|is)|token (?:has )?(?:expired|revoked)|invalid_grant|refresh_token_reused|please (?:log|sign) in|authentication (?:failed|required)")
LIMIT = re.compile(r"(?i)usage limit|rate.?limit|\b429\b|quota|limit (?:until|reached)|too many requests|insufficient balance|\b402\b")
OUTAGE = re.compile(r"(?i)\b5\d\d\b(?! words)|timed? ?out|could not be reached|connection (?:refused|reset|aborted)|stream disconnected|service unavailable|overloaded|bad gateway|temporarily")


def classify(text):
    """login beats limit beats outage: a 401 inside a retry storm is still a login"""
    for name, pat in (("login", LOGIN), ("limit", LIMIT), ("outage", OUTAGE)):
        if pat.search(text or ""):
            return name
    return "other"


def health(text, token, repo, now=None, get=ask, can_save=None):
    one = login(text, now)
    two = saver(token, repo, now, get) if token or can_save is None else {"state": "ok" if can_save else "no-token"}
    notes = [HOW[one["state"]]] if one["state"] in HOW else []
    notes += [HOW[k] for k, s in (("no-token", "no-token"), ("token-refused", "token-refused"), ("token-ends", "ends-soon")) if two["state"] == s]
    level = "stop" if one["state"] in ("missing", "invalid", "expired") else "warn" if notes else "ok"
    return {"level": level, "login": one, "saving": two, **({"note": " · ".join(notes)} if notes else {})}


def main(argv):
    cmd = argv[0] if argv else ""
    if cmd == "classify":
        print(classify(sys.stdin.read()))
        return 0
    if cmd == "due":
        return 0 if login(stored())["state"] == "due" else 1
    if cmd not in ("check", "health"):
        print(__doc__)
        return 2
    can = {"true": True, "false": False}.get(os.environ.get("RM_CAN_SAVE", ""))
    got = health(stored(), os.environ.get("RM_SECRETS_TOKEN", "").strip(), os.environ.get("GITHUB_REPOSITORY", ""), can_save=can)
    if cmd == "health":
        Path(argv[1]).write_text(json.dumps(got) + "\n")
    a, b = got["login"], got["saving"]
    print(f"Codex login: {a['state']}" + (f", access until {a['ends']}" if a.get("ends") else "") + (f", last renewed {a['renewed']}" if a.get("renewed") else ""))
    print(f"Saving a renewed login: {b['state']}" + (f", its token until {b['ends']}" if b.get("ends") else ""))
    if got.get("note"):
        print(("::error::" if got["level"] == "stop" else "::warning::") + got["note"])
    return 3 if got["level"] == "stop" else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
