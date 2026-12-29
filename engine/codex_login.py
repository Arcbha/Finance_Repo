#!/usr/bin/env python3
"""engine/codex_login.py — is the Codex login alive, when does it end, and can a renewed one be saved? (E-617)

On 14 and on 29 December 2026 a build's own Codex renewed the login, the renewed one could not be saved, and the stored one was spent. Both
times the first sign was a dead login. Everything here is arithmetic on dates and one free GitHub request: no model is asked, and no value
of a login or a token is ever printed, returned or written; only its state and its dates.

  check             before a build: exit 0 = go, 3 = Codex can't sign in (what to do is printed), warnings never stop anything
  health <file>     the same as a small JSON, for the usage page (RM Inbox shows its note)
  state             the one word: ok | due | missing | invalid | expired
  due               exit 0 when the login should be renewed now, by the small usage job, days before a build would have to
  renew             in the usage job, when due and only when the new login can be saved: Codex renews its own login in CODEX_HOME through its own
                    app server (account/read with refreshToken, tested against codex-cli 0.180); this file never talks to OpenAI
  save <file>       the renewed login back into the secret: never over a login stored since this job began, three tries, then read back
  classify          reads an error text on stdin → login | limit | outage | other

The saving token is RM_SECRETS_TOKEN, or, with no end date and nothing to renew by hand, one a GitHub App makes for this one job: RM_APP_ID
and RM_APP_KEY (its private key) as secrets, "Secrets: read and write" its only permission. Reads CODEX_AUTH_JSON (or CODEX_HOME/auth.json), RM_SECRETS_TOKEN or RM_CAN_SAVE=true, GITHUB_REPOSITORY."""
from __future__ import annotations

import base64
import json
import os
import re
import subprocess
import sys
import tempfile
import time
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


# ---------------------------------------------------------------- a token with no end to look after
def app_jwt(app, key, now=None):
    """the App's own ten-minute pass, signed by openssl; the key is in a 0600 file for that moment only"""
    b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=").decode()  # noqa: E731
    now = int(now or time.time())
    body = b64(b'{"alg":"RS256","typ":"JWT"}') + "." + b64(json.dumps({"iat": now - 60, "exp": now + 540, "iss": app}).encode())
    with tempfile.NamedTemporaryFile("w", suffix=".pem") as f:           # NamedTemporaryFile is 0600
        f.write(key.replace("\\n", "\n").strip() + "\n")
        f.flush()
        got = subprocess.run(["openssl", "dgst", "-sha256", "-sign", f.name], input=body.encode(), capture_output=True)
    return body + "." + b64(got.stdout) if got.returncode == 0 and got.stdout else ""


def app_token(app, key, repo, send=None):
    """an installation token for this repository's secrets alone, one hour long, "" when GitHub gives none"""
    pas = app_jwt(app, key)
    if not pas:
        return ""

    def post(path, token, payload=None):
        req = urllib.request.Request("https://api.github.com" + path, data=json.dumps(payload).encode() if payload is not None else None,
                                     headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "User-Agent": "studio-login-check"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except (OSError, ValueError):
            return {}
    send = send or post
    where = send(f"/repos/{repo}/installation", pas).get("id")
    return str(send(f"/app/installations/{where}/access_tokens", pas, {"repositories": [repo.split("/")[-1]], "permissions": {"secrets": "write"}}).get("token") or "") if where else ""


def saving_token(env=os.environ, make=app_token):
    if env.get("RM_APP_ID") and env.get("RM_APP_KEY"):
        if got := make(env["RM_APP_ID"].strip(), env["RM_APP_KEY"], env.get("GITHUB_REPOSITORY", "")):
            return got
    return env.get("RM_SECRETS_TOKEN", "").strip()


# ---------------------------------------------------------------- renewing and saving
def renew(home, run=("codex", "app-server"), wait=60):
    """Codex renews its own login → renewed | unchanged | refused | outage. Judged by the file it writes, never by its words alone"""
    path = Path(home) / "auth.json"
    before = path.read_text()
    env = {k: v for k, v in os.environ.items() if k not in (SECRET, "RM_SECRETS_TOKEN", "RM_APP_KEY")}
    calls = [{"id": 1, "method": "initialize", "params": {"clientInfo": {"name": "rm-inbox-usage", "version": "1.0.0"}}},
             {"method": "initialized"}, {"id": 2, "method": "account/read", "params": {"refreshToken": True}}]
    said = ""
    import threading
    log = tempfile.TemporaryFile("w+")                          # read once for its kind of trouble, never printed
    with subprocess.Popen([*run], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log, text=True, env={**env, "CODEX_HOME": str(home)}) as p:
        stop = threading.Timer(wait, p.kill)
        stop.start()
        try:
            for c in calls:
                p.stdin.write(json.dumps(c) + "\n")
                p.stdin.flush()
            for line in p.stdout:
                try:
                    m = json.loads(line)
                except ValueError:
                    continue
                if m.get("id") == 2:
                    said = json.dumps(m.get("error") or "")
                    break
        except OSError:
            said = "connection reset"
        finally:
            stop.cancel()
            p.terminate()
    try:
        after = json.loads(path.read_text())
        old = json.loads(before)
    except (OSError, ValueError):
        path.write_text(before)
        return "outage"
    if (after.get("tokens") or {}).get("access_token") not in (None, "", (old.get("tokens") or {}).get("access_token")):
        return "renewed"
    log.seek(0)
    kind = classify(said + "\n" + log.read()[-20_000:])
    return {"login": "refused", "outage": "outage", "limit": "outage"}.get(kind, "unchanged")


def job_began(env=os.environ):
    """when GitHub handed this job its secrets: the event file is written then"""
    try:
        return datetime.fromtimestamp(Path(env["GITHUB_EVENT_PATH"]).stat().st_mtime, timezone.utc)
    except (KeyError, OSError):
        return None


def write_secret(path, token, repo):
    got = subprocess.run(["gh", "secret", "set", SECRET, "--repo", repo], stdin=open(path), env={**os.environ, "GH_TOKEN": token}, capture_output=True)
    return got.returncode == 0


def save(path, token, repo, began=None, get=ask, put=write_secret, pause=time.sleep):
    """→ saved | newer-stored | no-token | token-refused | failed. A login stored after this job began is a person's new one: it stays"""
    if not token:
        return "no-token"
    before = saver(token, repo, get=get)
    if before["state"] == "token-refused" and before.get("http") != 404:              # 404: the secret isn't there yet, writing it may still work
        return "token-refused"
    stored_at = when(before.get("stored"))
    if began and stored_at and stored_at > began:
        return "newer-stored"
    for n in range(3):
        if put(path, token, repo):
            after = saver(token, repo, get=get)
            if after.get("stored") and after.get("stored") != before.get("stored"):
                return "saved"
            if after["state"] == "unknown" or after.get("stored") is None:
                pause(3)
                continue
            if stored_at is None or began is None or when(after["stored"]) >= stored_at:      # written twice in one second reads the same
                return "saved"
        pause(5 * (n + 1))
    return "failed"


SAVED = {
    "saved": "Codex login saved back to the CODEX_AUTH_JSON secret and read back.",
    "newer-stored": "A newer Codex login was stored while this job ran: that one stays.",
    "no-token": "::error::Codex renewed its login and it could not be saved, so the stored one stops working. " + HOW["no-token"] + ", then run `codex login` once more",
    "token-refused": "::error::Codex renewed its login and it could not be saved, so the stored one stops working. " + HOW["token-refused"] + ", then run `codex login` once more",
    "failed": "::error::Codex renewed its login and GitHub did not take it in three tries, so the stored one stops working: run `codex login` once more if the next usage check says so",
}


def temp(name):
    return Path(os.environ.get("RUNNER_TEMP") or "/tmp") / name


def rj(path):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {}


def publish(got, usage):
    """the state goes into the usage reading under "login"; what this job itself renewed and saved is newer than the secret it was handed"""
    here, saved = rj(temp("codex-login-state.json")), rj(temp("codex-login-saved.json")).get("result")
    if here.get("result") == "renewed" and saved in ("saved", "newer-stored"):
        got = {**got, "login": here["login"], "level": "ok" if got["saving"]["state"] in ("ok", "unknown") else "warn"}
    elif here.get("result") == "renewed":                       # the stored one is spent: said today, not when a build next needs it
        got = {**got, "level": "stop", "note": SAVED.get(saved, SAVED["failed"]).removeprefix("::error::")}
    elif here.get("result") == "refused":
        got = {**got, "level": "stop", "note": HOW["refused"]}
    elif here.get("result") in ("unchanged", "outage") and got["level"] == "ok":
        got = {**got, "level": "warn", "note": "the Codex login was due for renewal and wasn't renewed this time; the next check tries again"}
    row = rj(usage)
    row["login"] = got
    row.setdefault("updated", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    if got["level"] == "stop":
        row.update(unavailable=True, reason="login")                 # the page shows this one already
    usage.write_text(json.dumps(row, indent=2) + "\n")
    if os.environ.get("GITHUB_OUTPUT") and (row.get("windows") or got["level"] == "stop"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write("available=true\n")
    return got


def main(argv):
    cmd = argv[0] if argv else ""
    if cmd == "classify":
        print(classify(sys.stdin.read()))
        return 0
    if cmd == "state":
        print(login(stored())["state"])
        return 0
    if cmd == "due":
        return 0 if login(stored())["state"] == "due" else 1
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    if cmd == "renew":
        if os.environ.get("RM_CAN_SAVE") != "true":
            print("Codex login: not renewed here, a new one could not be saved")
            return 0
        got = login(stored())["state"]
        if got == "due":
            got = renew(os.environ["CODEX_HOME"])
            print(f"Codex login was due: {got}")
        temp("codex-login-state.json").write_text(json.dumps({"result": got, "login": login(stored())}) + "\n")
        return 3 if got == "refused" else 0
    if cmd == "save":
        got = save(argv[1], saving_token(), repo, job_began())
        print(SAVED[got])
        temp("codex-login-saved.json").write_text(json.dumps({"result": got}) + "\n")
        return 0 if got in ("saved", "newer-stored") else 1
    if cmd not in ("check", "health"):
        print(__doc__)
        return 2
    can = {"true": True, "false": False}.get(os.environ.get("RM_CAN_SAVE", ""))
    got = health(stored(), saving_token() if can is None else "", repo, can_save=can)
    if cmd == "health":
        got = publish(got, Path(argv[1]))
    a, b = got["login"], got["saving"]
    print(f"Codex login: {a['state']}" + (f", access until {a['ends']}" if a.get("ends") else "") + (f", last renewed {a['renewed']}" if a.get("renewed") else ""))
    print(f"Saving a renewed login: {b['state']}" + (f", its token until {b['ends']}" if b.get("ends") else ""))
    if got.get("note"):
        print(("::error::" if got["level"] == "stop" else "::warning::") + got["note"])
    return 3 if got["level"] == "stop" else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
