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
    python3 engine/accounts.py explain A B main   → the same order with the reason for each (rank(): weekly deadline first, equal →
                                                   balance, 5-hour windows staggered — editor 2026-11-30)
    python3 engine/accounts.py limited <label> <log file>   → record the limit (reset time read from the message, else
                                                   retry in 60 min) and print the retry time (ISO)
    python3 engine/accounts.py ok <label>         → the account worked: clear its limit
    python3 engine/accounts.py is_auth <log> / bad <label>  → an expired or revoked token: recorded, and the run moves to the next account
    python3 engine/accounts.py failed <label> <reason>  → any other failure (crash, timeout, overload/5xx, exit 0 without the post):
                                                   recorded (last_fail_at, last_fail) and the run moves to the next account ONCE
                                                   (editor 2026-11-30: "if a post creation gets failed, it should trigger other account")
    AVOID=<label> … order …                       → that account goes last (build_now re-runs a failed request on another account)
    ACCOUNT_POLICY=weekly-left … order …          → free accounts by weekly usage left, most first (no deadline/balance rules, no "Google
                                                   first"): used by the Sol → Claude Sonnet fallback (engine/claude_studio_run.sh)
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


def _readings():
    try:
        return {a["label"]: a for a in json.loads((ROOT / "studio/usage.json").read_text()).get("accounts", []) if a.get("ok")}
    except (OSError, ValueError):
        return {}


def _hours(iso, t):
    try:
        return max(0.0, (datetime.fromisoformat(iso) - t).total_seconds() / 3600)
    except (TypeError, ValueError):
        return None


SPENT, LOW = 5, 25        # 5-hour window % left: below SPENT it can't start a run; below LOW it is about to run dry
TIE = 0.8                 # weekly "burn pressure" within 20 % of the leader counts as equal → balance instead


def rank(labels, u=None, t=None):
    """Which free account to run on first (editor 2026-11-30, three rules — extends the 2026-11-29 "most weekly left first"):

    1. **Weekly deadline first.** A weekly allowance that refills soon is use-it-or-lose-it, so the account whose weekly
       usage left is largest *per hour until its weekly reset* goes first ("pressure" = weekly % left ÷ hours to reset).
       Plenty left + refilling tomorrow beats plenty left + refilling in 6 days.
    2. **Equal → balance.** Accounts whose pressure is within 20 % of the leader's are treated as equal: the one with more
       weekly usage left goes first, so both run dry together instead of one being drained while the other idles.
    3. **Stagger the 5-hour windows.** A window opens at an account's first use, so never open two together: an account
       whose window is already open (and not low) is preferred over one whose window is untouched; at < 25 % left it hands
       over to the other (if that one has ≥ 40 % in its window), and the second window then opens 4+ hours after the first.
       One account is therefore always fresh when the other runs out. A spent window (< 5 %) goes last.

    Returns (ordered labels, {label: why}). `u` = {label: reading} (default studio/usage.json); an account with no reading counts
    as 50 % left in both windows and keeps its place; `t` = now (tests)."""
    t = t or now()
    u = _readings() if u is None else u
    g = lambda l, k, f: ((u.get(l) or {}).get(k) or {}).get(f)
    sess = lambda l: g(l, "session", "left")
    week = lambda l: g(l, "weekly", "left") if g(l, "weekly", "left") is not None else 50
    s_left = lambda l: sess(l) if sess(l) is not None else 50
    wreset = lambda l: _hours(g(l, "weekly", "resets_at"), t)
    wk_h = lambda l: max(6.0, wreset(l) if wreset(l) is not None else 84.0)    # unknown reset → mid-week; ≥ 6 h so a reset in minutes doesn't dominate
    press = lambda l: week(l) / wk_h(l)
    open_win = lambda l: sess(l) is not None and (sess(l) < 100 or (_hours(g(l, "session", "resets_at"), t) or 0) > 0)
    why = {}
    spent = [l for l in labels if s_left(l) < SPENT]
    live = [l for l in labels if l not in spent]
    low = [l for l in live if s_left(l) < LOW]
    ok = [l for l in live if l not in low]
    if low and ok and max(s_left(l) for l in ok) >= 40:      # hand over: the other account has room in its window
        tier1, tier2 = ok, low
    else:
        tier1, tier2 = live, []                              # nobody else has room: keep going on the best
    lead = sorted(tier1, key=lambda l: (-press(l), -week(l), -s_left(l)))
    if lead:
        top = press(lead[0])
        band = [l for l in lead if press(l) >= TIE * top]
        if len(band) > 1:      # equal pressure → keep the open window going, then the one with more weekly left
            band.sort(key=lambda l: (not open_win(l), -week(l), -s_left(l)))
            for l in band:
                why[l] = "equal weekly pressure → " + ("window already open" if open_win(l) else "more weekly left")
            lead = band + [l for l in lead if l not in band]
        for l in lead:
            why.setdefault(l, f"weekly {week(l)}% left, refills in {wk_h(l):.0f} h (pressure {press(l):.2f} %/h)")
    out = lead + sorted(tier2, key=lambda l: (-week(l), -s_left(l))) + sorted(spent, key=lambda l: (-week(l), -s_left(l)))
    for l in tier2:
        why[l] = f"5-hour window low ({s_left(l)}% left) — the other account has room"
    for l in spent:
        why[l] = f"5-hour window spent ({s_left(l)}% left)"
    return out, why


def weekly_left_order(labels):
    """ACCOUNT_POLICY=weekly-left (editor 2026-12-07, Sol → Claude Sonnet fallback): the account with the MOST weekly usage left goes
    first, the next most after it, the least last; a spent 5-hour window (< 5 % left) goes after the accounts that can start now.
    An account with no reading counts as 50 %. Limited accounts are ordered after these by `order` (earliest reset first)."""
    u = _readings()
    g = lambda l, k: ((u.get(l) or {}).get(k) or {}).get("left")
    week = lambda l: g(l, "weekly") if g(l, "weekly") is not None else 50
    sess = lambda l: g(l, "session") if g(l, "session") is not None else 50
    labels = list(labels)
    return sorted(labels, key=lambda l: (sess(l) < SPENT, -week(l), -sess(l), labels.index(l)))   # a tie keeps the caller's order


def by_usage(labels, prefer=""):
    """order free accounts with rank() above (studio/usage.json, read just before every run); `prefer` (the old per-post
    account plan) decides nothing"""
    if os.environ.get("ACCOUNT_POLICY") == "weekly-left":
        return weekly_left_order(labels)
    order, why = rank(list(labels))
    # editor 2026-12-02: "use google account till it exhausts for all reels, then outlook" → Account Google ("main") first
    # while its 5-hour window has room; the existing limit handling still moves on to Outlook (B) once it is limited/spent
    if "main" in order and order[0] != "main" and (_readings().get("main", {}).get("session", {}).get("left") or 50) >= SPENT:
        order.remove("main"); order.insert(0, "main")
    return order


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
    elif a[:1] == ["explain"]:
        o, w = rank(a[1:])
        if os.environ.get("ACCOUNT_POLICY") == "weekly-left":
            o = weekly_left_order(a[1:])
            w = {l: f"policy weekly-left: {((_readings().get(l) or {}).get('weekly') or {}).get('left', 50)}% weekly left" for l in o}
        print("; ".join(f"{i + 1}. {l}: {w.get(l, '')}" for i, l in enumerate(o)))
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
