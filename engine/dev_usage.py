#!/usr/bin/env python3
"""engine/dev_usage.py add <readings.json|-> · report [--json] — what building the studio itself takes, apart from what the posts take.

Archit 2026-12-24 (outside audit, point 8): "Track your own development-session consumption separately." The project's Claude threads and
its coordinator run in Anthropic's cloud, not in GitHub Actions, so no receipt in this repository has them. The session service keeps one
running count per session, which a thread can read (get_session → external_metadata.usage). `add` stores one reading:

  [{"id": "session_…", "title": "…", "created": "2026-12-22T17:22:46Z", "model": "claude-opus-5-6", "role": "thread|coordinator",
    "usage": {"input_tokens": 1, "output_tokens": 1, "cache_read_tokens": 1, "cache_write_tokens": 1, "cost_usd": 1.0}}]

→ studio/dev-usage.json {"readings": [{"at", "sessions": {id: {…}}}]}. A count only grows, so a session's latest reading is its total and
is never added to an earlier one. RM Inbox → Studio → Analytics shows the total under the posts, never inside them.

MEASURED: tokens by kind, per session. NOT MEASURED, and never guessed: which pull request, post or question took them; the share of the
Claude plan's limits a session used; sessions nobody read (listed under "missing" when known). `list_usd` is the service's own figure at
list prices: the plan is a subscription, nobody is billed it.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
OUT = ROOT / "studio/dev-usage.json"
KINDS = {"input": "input_tokens", "cache_write": "cache_write_tokens", "cache_read": "cache_read_tokens", "output": "output_tokens"}


def load():
    try:
        return json.loads(OUT.read_text())
    except (OSError, ValueError):
        return {"version": 1, "readings": []}


def add(rows, at=None, missing=()):
    """one reading of some or all sessions"""
    book, got = load(), {}
    for r in rows:
        u = r.get("usage") or {}
        if not all(isinstance(u.get(k), int) and u[k] >= 0 for k in KINDS.values()):
            raise ValueError(f"{r.get('title') or r.get('id')}: no token counts in this reading")
        got[r["id"]] = {"title": r.get("title", ""), "role": r.get("role", "thread"), "created": r.get("created", ""), "model": r.get("model", ""),
                        **{k: u[v] for k, v in KINDS.items()}, "list_usd": round(float(u.get("cost_usd") or 0), 2)}
    book["readings"].append({"at": at or datetime.now(timezone.utc).isoformat(timespec="seconds"), "sessions": got, **({"missing": list(missing)} if missing else {})})
    book["readings"].sort(key=lambda x: x["at"])
    book["total"] = total(book)                              # what the phone shows
    OUT.write_text(json.dumps(book, indent=1, ensure_ascii=False) + "\n")
    return book


def latest(book, until=None):
    """{session: its newest reading}"""
    out = {}
    for r in book["readings"]:
        if until is None or r["at"] < until:
            out.update({k: {**v, "at": r["at"]} for k, v in r["sessions"].items()})
    return out


def tokens(s):
    return sum(s[k] for k in KINDS)


def total(book):
    rows = list(latest(book).values())
    last = book["readings"][-1] if book["readings"] else {"at": None}
    return {"at": last["at"], "sessions": len(rows), "tokens": sum(map(tokens, rows)), **{k: sum(s[k] for s in rows) for k in KINDS},
            "list_usd": round(sum(s["list_usd"] for s in rows), 2)}


def report(book):
    if not book["readings"]:
        return ["no reading yet"]
    now, last = latest(book), book["readings"][-1]["at"]
    before, t = latest(book, last), total(book)
    out = [f"Building the studio, read {last} (measured; apart from every post):", "",
           "| Session | Tokens | Read again from cache | New input + cache write | Output | Since the reading before |", "|---|---|---|---|---|---|"]
    for k, s in sorted(now.items(), key=lambda kv: -tokens(kv[1])):
        more = f"{tokens(s) - tokens(before[k]):,}" if k in before else "first reading"
        out.append(f"| {s['title']} | {tokens(s):,} | {s['cache_read']:,} | {s['input'] + s['cache_write']:,} | {s['output']:,} | {more} |")
    out += [f"| **all {t['sessions']}** | {t['tokens']:,} | {t['cache_read']:,} | {t['input'] + t['cache_write']:,} | {t['output']:,} | |", "",
            f"{100 * t['cache_read'] / max(1, t['tokens']):.0f} % is the same conversation read again at every step. ${t['list_usd']:,.2f} at list prices, "
            "on a subscription: not a bill."]
    gone = sorted({m for r in book["readings"] for m in r.get("missing") or []})
    out.append("Not measured: tokens per pull request or question, each session's share of the plan's limits" + (f"; {'; '.join(gone)}" if gone else "") + ".")
    return out


def main(argv):
    if argv[1:2] == ["add"] and len(argv) == 3:
        got = json.loads(sys.stdin.read() if argv[2] == "-" else Path(argv[2]).read_text())
        rows, extra = (got["sessions"], {"at": got.get("at"), "missing": got.get("missing") or ()}) if isinstance(got, dict) else (got, {})
        print("\n".join(report(add(rows, **extra))))
        return 0
    if argv[1:2] == ["report"]:
        book = load()
        print(json.dumps(total(book), indent=1) if "--json" in argv else "\n".join(report(book)))
        return 0
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
