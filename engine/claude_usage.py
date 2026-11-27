#!/usr/bin/env python3
"""engine/claude_usage.py — how much Claude usage each account has left, and when it refills (editor 2026-11-27: "I want to
know usage left only … and when it refreshes back").

Claude plan accounts have no token balance: only a 5-hour window and a weekly limit, each a % used with a reset time (what
Claude Code's /usage shows). For every token secret (CLAUDE_TOKEN_A, CLAUDE_TOKEN_B, then CLAUDE_CODE_OAUTH_TOKEN /
ANTHROPIC_API_KEY as "main" — the labels engine/claude_run.sh uses) this asks Anthropic for the account's usage:
  1. GET api.anthropic.com/api/oauth/usage (what /usage reads; undocumented, costs no usage)
  2. else a 1-token Haiku call, reading the anthropic-ratelimit-unified-* response headers (costs a negligible sliver)
Writes studio/usage.json: {"updated", "accounts": [{label, ok, session:{left, resets_at}, weekly:{left, resets_at}, error}]}
— percentages left, never a token. engine/usage_push.sh puts it on the `usage` branch, which RM Inbox reads.

    python3 engine/claude_usage.py          (tokens from the environment, as in the workflows)
"""
import json, os, sys, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "studio/usage.json"
API = "https://api.anthropic.com"
BETA = "oauth-2025-04-20"


def iso(v):
    """ISO string, unix seconds or None → ISO UTC string or None"""
    if v in (None, ""):
        return None
    try:
        return datetime.fromtimestamp(float(v), timezone.utc).isoformat(timespec="seconds")
    except (TypeError, ValueError):
        try:
            return datetime.fromisoformat(str(v).replace("Z", "+00:00")).astimezone(timezone.utc).isoformat(timespec="seconds")
        except ValueError:
            return None


def left(used):
    """used as a percentage (0–100) → % left, rounded"""
    try:
        return max(0, min(100, round(100 - float(used))))
    except (TypeError, ValueError):
        return None


def req(url, tok, data=None):
    h = {"anthropic-beta": BETA, "anthropic-version": "2023-06-01", "content-type": "application/json",
         "user-agent": "claude-code/usage-check"}
    if tok.startswith("sk-ant-oat"):
        h["authorization"] = f"Bearer {tok}"
    else:
        h["x-api-key"] = tok
    r = urllib.request.Request(url, data=json.dumps(data).encode() if data else None, headers=h,
                               method="POST" if data else "GET")
    with urllib.request.urlopen(r, timeout=30) as resp:
        return resp.headers, json.loads(resp.read() or b"{}")


def by_endpoint(tok):
    _, j = req(f"{API}/api/oauth/usage", tok)
    win = lambda k: {"left": left((j.get(k) or {}).get("utilization")), "resets_at": iso((j.get(k) or {}).get("resets_at"))} \
        if j.get(k) else None
    s, w = win("five_hour"), win("seven_day")
    if not s and not w:
        raise ValueError("no usage windows in the reply")
    return s, w


def by_headers(tok):
    body = {"model": "claude-haiku-4-5", "max_tokens": 1, "messages": [{"role": "user", "content": "hi"}],
            "system": "You are Claude Code, Anthropic's official CLI for Claude."}
    try:
        h, _ = req(f"{API}/v1/messages", tok, body)
    except urllib.error.HTTPError as e:      # a 429 at the limit still carries the headers
        h = e.headers
    g = lambda k: h.get(f"anthropic-ratelimit-unified-{k}")
    frac = lambda v: None if v is None else float(v) * (100 if float(v) <= 1 else 1)
    s = {"left": left(frac(g("5h-utilization"))), "resets_at": iso(g("5h-reset"))} if g("5h-utilization") is not None else None
    w = {"left": left(frac(g("7d-utilization"))), "resets_at": iso(g("7d-reset"))} if g("7d-utilization") is not None else None
    if not s and not w:
        raise ValueError("no rate-limit headers in the reply")
    return s, w


def check(tok):
    errs = []
    for f in (by_endpoint, by_headers):
        try:
            return f(tok), None
        except urllib.error.HTTPError as e:
            errs.append(f"{f.__name__}: HTTP {e.code}")
        except Exception as e:  # noqa: BLE001 — report, never crash the workflow
            errs.append(f"{f.__name__}: {type(e).__name__}")
    return (None, None), "; ".join(errs)


def main():
    toks = {"main": os.environ.get("OAUTH_SECRET") or os.environ.get("KEY_SECRET", ""),     # Account Google — first
            "B": os.environ.get("CLAUDE_TOKEN_B", ""), "A": os.environ.get("CLAUDE_TOKEN_A", "")}  # Account Outlook, then A
    lim = {}
    try:
        lim = json.loads((ROOT / "studio/schedule/accounts.json").read_text()).get("accounts", {})
    except (OSError, ValueError):
        pass
    out = []
    for label, tok in toks.items():
        tok = "".join(tok.split())
        if not tok:
            continue
        (s, w), err = check(tok)
        a = {"label": label, "ok": err is None, "session": s, "weekly": w}
        if err:
            a["error"] = err
            if lim.get(label, {}).get("retry_at"):
                a["limited_until"] = lim[label]["retry_at"]
        out.append(a)
        print(f"{label}: " + (f"5-hour {s and s['left']}% left · weekly {w and w['left']}% left" if not err else err))
    OUT.write_text(json.dumps({"updated": datetime.now(timezone.utc).isoformat(timespec="seconds"), "accounts": out},
                              indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
