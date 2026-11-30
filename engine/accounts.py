#!/usr/bin/env python3
"""engine/accounts.py — which Claude account a GitHub run uses (editor, 2026-11-26: "2 Claude Code accounts to have more
tokens … if it falls with token exhaustion automatically switch to the next account").

Names (editor 2026-11-27): "main" (CLAUDE_CODE_OAUTH_TOKEN / ANTHROPIC_API_KEY) = **Account Google**;
"B" (CLAUDE_TOKEN_B / ANTHROPIC_API_KEY_2) = **Account Outlook**; "A" (CLAUDE_TOKEN_A) = Account A, if ever added.
Accounts are GitHub Actions secrets: CLAUDE_TOKEN_A, CLAUDE_TOKEN_B (each made with `claude setup-token` on that account),
plus the original CLAUDE_CODE_OAUTH_TOKEN / ANTHROPIC_API_KEY as "main". engine/claude_run.sh asks for an order, runs
Claude with the first token, and on a usage-limit message marks that account limited and continues the SAME task with the
next one (the files on disk carry the progress). State: studio/schedule/accounts.json (committed by the workflow).

    python3 engine/accounts.py order A B main     → the labels to try, best first: free accounts by weekly usage left (most first), then
                                                   limited ones, earliest reset first (a 5-hour window counts from the
                                                   session's start, so a reset can come sooner than expected — a limited
                                                   account is still tried last rather than skipped)
                                                   Free accounts are ordered by WEEKLY usage left, most first (editor
                                                   2026-11-29); a spent 5-hour window (< 5 % left) goes after; PREFER is ignored
    python3 engine/accounts.py limited <label> <log file>   → record the limit (reset time read from the message, else
                                                   retry in 60 min) and print the retry time (ISO)
    python3 engine/accounts.py ok <label>         → the account worked: clear its limit
    python3 engine/accounts.py is_auth <log> / bad <label>  → an expired or revoked token: recorded, and the run moves to the next account
    python3 engine/accounts.py failed <label> <reason>  → any other failure (crash, timeout, overload/5xx, exit 0 without the post):
                                                   recorded (last_fail_at, last_fail) and the run moves to the next account ONCE
                                                   (editor 2026-11-30: "if a post creation gets failed, it should trigger other account")
    AVOID=<label> … order …                       → that account goes last (build_now re-runs a failed request on another account)
    python3 engine/accounts.py wait_s             → seconds until the first account is free again (claude_run.sh waits ≤ 40 min)
    python3 engine/accounts.py retry_at           → the earliest time any account may be free again (ISO), or now
"""
import json, os, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "studio/schedule/accounts.json"
IST = ZoneInfo("Asia/Kolkata")
AUTH_RE = re.compile(r"oauth token has expired|invalid api key|please run /login|authentication_error|invalid (bearer|x-api-key)|token (was )?revoked|401\b.*(unauthori[sz]ed|authentication)", re.I)
NOTICE_RE = re.compile(r"^\W*(claude (ai )?usage limit reached|you'?ve (hit|reached) your (usage |session |weekly )?limit|you have (hit|reached) your|(5-hour|session|weekly|usage) limit (reached|hit)|.*limit reached\|\d{10})", re.I)   # the CLI's own notice line
LIMIT_RE = re.compile(r"hit your (usage )?limit|(usage|session|weekly|5-hour|five-hour) limit|limit reached|limit will reset|out of (extra )?usage|resets? (at )?\d", re.I)


def now():
    return datetime.now(timezone.utc)


def load():
    return json.loads(P.read_text()) if P.exists() else {"accounts": {}}


def save(d):
    P.parent.mkdir(parents=True, exist_ok=True)
    P.write_text(json.dumps(d, indent=1) + "\n")


def until(a):
    try:
        return datetime.fromisoformat(a.get("retry_at", ""))
    except ValueError:
        return None


def by_usage(labels, prefer=""):
    """order free accounts: the most WEEKLY usage left first, always (editor 2026-11-29: "For auto runs, place the account
    which has most weekly usage left use always that first"); ties → more 5-hour window left. An account whose 5-hour window
    is spent (< 5 % left) can't start now, so it goes after the ones that can. Readings from studio/usage.json
    (engine/claude_usage.py, read just before every run); an account without a reading counts as 50 % and keeps its place.
    `prefer` (the old per-post account plan) no longer decides anything."""
    try:
        u = {a["label"]: a for a in json.loads((ROOT / "studio/usage.json").read_text()).get("accounts", []) if a.get("ok")}
    except (OSError, ValueError):
        u = {}
    pct = lambda l, k: ((u.get(l) or {}).get(k) or {}).get("left")
    val = lambda l, k: pct(l, k) if pct(l, k) is not None else 50
    spent = lambda l: pct(l, "session") is not None and pct(l, "session") < 5
    return sorted(labels, key=lambda l: (spent(l), -val(l, "weekly"), -val(l, "session")))   # stable: ties keep the given order


def reset_from(text):
    """the reset time in a limit message: '…|1764158400', 'resets 3pm (Asia/Kolkata)', 'resets at 3:10 PM' (IST if no zone)"""
    m = re.search(r"limit reached\|(\d{10})", text)
    if m:
        return datetime.fromtimestamp(int(m.group(1)), timezone.utc)
    m = re.search(r"resets?\s+(?:at\s+)?(\d{1,2})(?::(\d{2}))?\s*([ap]m)?(?:\s*\(([\w/]+)\))?", text, re.I)
    if not m:
        return None
    h, mi, ap, tz = int(m.group(1)), int(m.group(2) or 0), (m.group(3) or "").lower(), m.group(4)
    if ap == "pm" and h < 12:
        h += 12
    if ap == "am" and h == 12:
        h = 0
    try:
        z = ZoneInfo(tz) if tz else IST
    except Exception:
        z = IST
    t = now().astimezone(z).replace(hour=h % 24, minute=mi, second=0, microsecond=0)
    if t < now():
        t += timedelta(days=1)
    return t.astimezone(timezone.utc)


def main():
    a = sys.argv[1:]
    d = load()
    acc = d.setdefault("accounts", {})
    if a[:1] == ["order"]:
        labels = a[1:]
        bad = lambda l: bool(acc.get(l, {}).get("bad_token_at"))       # expired/revoked token: try it last until it works again
        free = [l for l in labels if not bad(l) and (not until(acc.get(l, {})) or until(acc[l]) <= now())]
        free = by_usage(free, os.environ.get("PREFER", ""))
        lim = sorted((l for l in labels if l not in free and not bad(l)), key=lambda l: until(acc[l]))
        out = free + lim + [l for l in labels if bad(l)]
        avoid = os.environ.get("AVOID", "").strip()
        if avoid in out and len(out) > 1:            # the account a failed request just used goes last
            out = [l for l in out if l != avoid] + [avoid]
        print(" ".join(out))
    elif a[:1] == ["limited"] and len(a) >= 2:
        text = Path(a[2]).read_text(errors="ignore")[-4000:] if len(a) > 2 and Path(a[2]).exists() else ""
        r = reset_from(text)
        retry = (r + timedelta(minutes=2)) if r else now() + timedelta(minutes=60)
        acc[a[1]] = {"limited_at": now().isoformat(timespec="seconds"), "retry_at": retry.isoformat(timespec="seconds"),
                     "reset_read": bool(r)}
        save(d)
        print(retry.isoformat(timespec="seconds"))
    elif a[:1] == ["ok"] and len(a) == 2:
        acc[a[1]] = {"last_ok": now().isoformat(timespec="seconds")}
        save(d)
    elif a[:1] == ["failed"] and len(a) >= 2:        # a failed attempt that was not a limit or a bad token: keep any limit record
        acc.setdefault(a[1], {}).update(last_fail_at=now().isoformat(timespec="seconds"), last_fail=" ".join(a[2:])[:200] or "failed")
        save(d)
    elif a[:1] == ["wait_s"]:            # seconds until the first limited account is free again (0 = one is free now)
        ts = [until(v) for v in acc.values() if until(v)]
        print(max(0, int((min(ts) - now()).total_seconds())) if ts else 0)
    elif a[:1] == ["retry_at"]:
        ts = [until(v) for v in acc.values() if until(v)]
        print(min(ts).isoformat(timespec="seconds") if ts else now().isoformat(timespec="seconds"))
    elif a[:1] == ["is_auth"] and len(a) == 2:      # an expired / revoked token: skip to the next account (editor 2026-11-27 audit)
        sys.exit(0 if AUTH_RE.search(Path(a[1]).read_text(errors="ignore")[-1200:]) else 1)
    elif a[:1] == ["bad"] and len(a) == 2:
        acc[a[1]] = {"bad_token_at": now().isoformat(timespec="seconds"), "note": "expired or revoked — run `claude setup-token` on this account and update its secret"}
        save(d)
    elif a[:1] == ["is_limit"] and len(a) in (2, 3):
        # the limit notice is the last thing Claude prints. A run that exited 0 is limited only when its LAST line is the
        # notice itself: a finished post's summary may mention "usage limit" / "weekly limit" (the evening weekly guard,
        # build-now's own rules) and must not be re-run on the next account (audit 2026-11-27)
        txt = Path(a[1]).read_text(errors="ignore")
        rc = int(a[2]) if len(a) == 3 and a[2].lstrip("-").isdigit() else 1
        last = ([l for l in txt.strip().splitlines() if l.strip()] or [""])[-1]
        hit = LIMIT_RE.search(txt[-600:]) if rc != 0 else NOTICE_RE.search(last)
        sys.exit(0 if hit else 1)
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
