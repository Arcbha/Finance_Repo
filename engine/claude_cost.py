#!/usr/bin/env python3
"""engine/claude_cost.py — how much of a Claude session a backend post used (editor 2026-11-30: "a session consumption marker
… so you can tell me 54% of Claude session was consumed to do this").

Plan accounts have no token balance, only a 5-hour window and a weekly limit as % used (engine/claude_usage.py). So the cost of
a run is the change in the account's 5-hour % used across each attempt: engine/claude_run.sh snapshots the account before and
after every attempt and this file adds the attempts up (per account, then in total).

    RM_USAGE_TOKEN=<tok> claude_cost.py snap <label>        → one reading as JSON {session:{left,resets_at}, weekly:{…}} (free:
                                                             the /api/oauth/usage endpoint; RM_USAGE_FAKE=<cmd> replaces it in tests)
    claude_cost.py init                                     → a fresh run record ($CLAUDE_COST, default /tmp/claude_cost.json)
    claude_cost.py text <stdout> <stderr>                   → the plain text of a `claude -p --output-format json` reply (the log)
    claude_cost.py attempt <label> <before> <after> <rc> <outcome> <secs> [<claude stdout>]   → add one attempt
    claude_cost.py is_error <claude stdout>                 → exit 0 when the JSON reply is an error (overload, API error)
    claude_cost.py close                                    → totals: session_pct, weekly_pct, tokens, minutes, by_account
    claude_cost.py record <kind> <slug>                     → append the run to studio/usage-runs.jsonl (the ledger)

% for one attempt = used_after − used_before (used = 100 − left). A 5-hour window that reset during the attempt (resets_at moved
on) counts as used_after + (100 − used_before): the old window's remainder is taken as spent, so it is an upper bound and the
attempt carries "window_reset": true. Other runs on the same account at the same time inflate the figure (it is the account's
change, not this run's alone).
"""
import json, os, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COST = Path(os.environ.get("CLAUDE_COST", "/tmp/claude_cost.json"))
LEDGER = ROOT / "studio/usage-runs.jsonl"


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def rj(p, d=None):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return d


def snap(label):
    fake = os.environ.get("RM_USAGE_FAKE")
    try:
        if fake:
            out = subprocess.run(fake.split() + [label], capture_output=True, text=True, timeout=60).stdout
            return json.loads(out)
        sys.path.insert(0, str(ROOT / "engine"))
        import claude_usage
        tok = "".join(os.environ.get("RM_USAGE_TOKEN", "").split())
        if not tok:
            return {}
        try:                                   # the free endpoint only: never spend a sliver per snapshot
            s, w = claude_usage.by_endpoint(tok)
        except Exception:                      # noqa: BLE001
            (s, w), err = claude_usage.check(tok)
            if err:
                return {"error": err}
        return {"session": s, "weekly": w, "at": now()}
    except Exception as e:                     # noqa: BLE001 — a missing reading never stops a post
        return {"error": type(e).__name__}


def used(w):
    return None if not w or w.get("left") is None else 100 - float(w["left"])


def delta(b, a, key):
    """(% of the window used by the attempt, window reset?) or (None, False) without both readings"""
    wb, wa = (b or {}).get(key), (a or {}).get(key)
    ub, ua = used(wb), used(wa)
    if ub is None or ua is None:
        return None, False
    rb, ra = wb.get("resets_at"), wa.get("resets_at")
    reset = False
    if rb and ra:
        try:
            reset = (datetime.fromisoformat(ra) - datetime.fromisoformat(rb)).total_seconds() > 600
        except ValueError:
            reset = False
    if not reset and ub >= 99.5:
        # a window already full reads 100 before and after: the attempt's share cannot be seen (C3 bench, 2026-12-19: eight Opus
        # calls "measured" 0 % with session_left_after 0). Not measured, never zero.
        return None, False
    d = ua + (100 - ub) if reset else ua - ub
    return round(max(0.0, d), 1), reset


def model_usage_of(stdout_path):
    from carousel_usage import token_count

    reply = rj(stdout_path, {})
    models = reply.get("modelUsage") if isinstance(reply, dict) else None
    return {
        name: {
            "tokens": token_count(row, "inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens"),
            "weight": row.get("costUSD") or 0,
            # 7A (2026-12-19): keep the split, so a planner's millions read as re-sent cache vs new work
            "detail": {"input": int(row.get("inputTokens") or 0), "cache_read": int(row.get("cacheReadInputTokens") or 0),
                       "cache_write": int(row.get("cacheCreationInputTokens") or 0), "output": int(row.get("outputTokens") or 0)},
        }
        for name, row in (models or {}).items()
    }


def tokens_of(stdout_path):
    """token totals from the JSON reply (modelUsage covers sub-agents; else usage) — {} when not available"""
    j = None
    try:
        txt = Path(stdout_path).read_text(errors="ignore").strip()
        j = json.loads(txt) if txt.startswith("{") else None
    except OSError:
        pass
    if not isinstance(j, dict):
        return {}, None
    t = {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0}
    mu = j.get("modelUsage") or {}
    rows = list(mu.values()) if mu else [j.get("usage") or {}]
    for u in rows:
        t["input"] += int(u.get("inputTokens", u.get("input_tokens", 0)) or 0)
        t["output"] += int(u.get("outputTokens", u.get("output_tokens", 0)) or 0)
        t["cache_read"] += int(u.get("cacheReadInputTokens", u.get("cache_read_input_tokens", 0)) or 0)
        t["cache_write"] += int(u.get("cacheCreationInputTokens", u.get("cache_creation_input_tokens", 0)) or 0)
    t["total"] = sum(t.values())
    return (t if t["total"] else {}), j.get("num_turns")


def text(out_p, err_p):
    """what `--output-format text` would have printed: the reply's result (or the raw output), then stderr"""
    raw = Path(out_p).read_text(errors="ignore") if Path(out_p).exists() else ""
    s = raw.strip()
    body = raw
    if s.startswith("{"):
        try:
            j = json.loads(s)
            body = str(j.get("result") or (j.get("error") if isinstance(j.get("error"), str) else "") or "") + "\n"
        except ValueError:
            pass
    err = Path(err_p).read_text(errors="ignore") if err_p and Path(err_p).exists() else ""
    sys.stdout.write(body + err)


def attempt(label, before, after, rc, outcome, secs, out_p=None):
    d = rj(COST) or {"started": now(), "attempts": []}
    b, a = rj(before, {}), rj(after, {})
    sp, sr = delta(b, a, "session")
    wp, wr = delta(b, a, "weekly")
    tok, turns = tokens_of(out_p) if out_p else ({}, None)
    reply = rj(out_p, {}) if out_p else {}          # engine/claude_stream.py counts the model requests really made
    requests = reply.get("requests") if isinstance(reply, dict) else None
    row = {"account": label, "outcome": outcome, "rc": int(rc), "minutes": round(float(secs) / 60, 1),
           "session_pct": sp, "weekly_pct": wp, **({"window_reset": True} if sr else {}),
           **({"tokens": tok} if tok else {}), **({"turns": turns} if turns else {}),
           **({"requests": requests} if requests else {}),
           "session_left_after": (a.get("session") or {}).get("left"),
           **({"saturated": True} if sp is None and used((b or {}).get("session")) is not None
              and used((b or {}).get("session")) >= 99.5 else {})}
    models = model_usage_of(out_p) if out_p else {}
    if models:
        row["models"] = models
    d["attempts"].append(row)
    COST.write_text(json.dumps(d, indent=1) + "\n")


def close():
    d = rj(COST) or {"started": now(), "attempts": []}
    by = {}
    for r in d["attempts"]:
        x = by.setdefault(r["account"], {"session_pct": None, "weekly_pct": None, "minutes": 0})
        for k in ("session_pct", "weekly_pct"):
            if r.get(k) is not None:
                x[k] = round((x[k] or 0) + r[k], 1)
        x["minutes"] = round(x["minutes"] + r["minutes"], 1)
    tot = lambda k: round(sum(v[k] for v in by.values() if v[k] is not None), 1) if any(v[k] is not None for v in by.values()) else None
    toks = {}
    for r in d["attempts"]:
        for k, v in (r.get("tokens") or {}).items():
            toks[k] = toks.get(k, 0) + v
    ok = [r for r in d["attempts"] if r["outcome"] == "ok"]
    d.update(finished=now(), account=(ok[-1] if ok else (d["attempts"] or [{}])[-1]).get("account"),
             accounts=list(by), by_account=by, session_pct=tot("session_pct"), weekly_pct=tot("weekly_pct"),
             tokens=toks or None, minutes=round(sum(r["minutes"] for r in d["attempts"]), 1),
             failovers=max(0, len(d["attempts"]) - 1), window_reset=any(r.get("window_reset") for r in d["attempts"]))
    COST.write_text(json.dumps(d, indent=1) + "\n")
    print(f"── Claude cost: {d['session_pct'] if d['session_pct'] is not None else '?'}% of a 5-hour session"
          f" · weekly {d['weekly_pct'] if d['weekly_pct'] is not None else '?'}% · {d['minutes']} min · {' + '.join(by) or '-'}")
    return d


def summary(d=None):
    """the compact form stored with the post and the job (None without a run record)"""
    d = d if d is not None else rj(COST)
    if not d or not d.get("attempts"):
        return None
    keys = ("session_pct", "weekly_pct", "account", "accounts", "by_account", "tokens", "minutes", "failovers", "window_reset", "finished")
    return {k: d[k] for k in keys if d.get(k) is not None and d[k] is not False and d[k] != [] and d[k] != {}}


def record(kind, slug, extra=None):
    s = summary()
    if not s:
        return None
    row = {"at": s.get("finished") or now(), "kind": kind, "slug": slug, "account": s.get("account"),
           "accounts": s.get("accounts"), "session_pct": s.get("session_pct"), "weekly_pct": s.get("weekly_pct"),
           "tokens": (s.get("tokens") or {}).get("total"), "minutes": s.get("minutes"), **(extra or {})}
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def total_for(slug):
    """% of a session across every recorded run of this post (build + fixes)"""
    t, n = 0.0, 0
    if LEDGER.exists():
        for line in LEDGER.read_text().splitlines():
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("slug") == slug and r.get("session_pct") is not None:
                t += r["session_pct"]; n += 1
    return (round(t, 1), n)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["snap"] and len(a) == 2:
        print(json.dumps(snap(a[1])))
    elif a[:1] == ["init"]:
        COST.write_text(json.dumps({"started": now(), "attempts": []}, indent=1) + "\n")
    elif a[:1] == ["text"] and len(a) >= 2:
        text(a[1], a[2] if len(a) > 2 else None)
    elif a[:1] == ["attempt"] and len(a) in (7, 8):
        attempt(*a[1:])
    elif a[:1] == ["is_error"] and len(a) == 2:      # exit 0 when the JSON reply says is_error (an API error / overload at exit 0)
        j = rj(a[1])
        sys.exit(0 if isinstance(j, dict) and j.get("is_error") else 1)
    elif a[:1] == ["close"]:
        close()
    elif a[:1] == ["record"] and len(a) == 3:
        print(json.dumps(record(a[1], a[2])))
    else:
        print(__doc__)
        sys.exit(2)
