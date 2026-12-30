#!/usr/bin/env python3
"""engine/spend_guard.py — a trial's hard stop: every paid request is approved against what is left before it leaves (E-669).

Until now a trial compared its spend with its ceiling after a whole run, on finished receipts, one post at a time. One run could cross it, a
request that never answered was not counted, and nothing knew what the night's earlier trial had cost.

Only a machine that holds studio/spend-guard.json is guarded. studio/benchmarks/creative-trial/build.py setup writes it there; it is never
committed, so production does nothing new. The file:
    {"slug", "usd": this cycle's limit, "night_usd": the night's limit, "night_before": spent by the night's earlier trials,
     "tokens": model tokens for the post, "stop": ISO time after which nothing paid may still be running, "clips": may a clip be bought}

    hold(what, usd, tokens, minutes)   approve and write down the most this request can cost, or raise Stop. Nothing is sent before it returns
    settle(id, usd, tokens)            what it did cost. A request with no known outcome is never settled and stays at its full price
    receipts(usd, tokens)              the post's finished receipts, every earlier run included: the spend is never less than they say

The book is studio/jobs/<slug>.spend.jsonl, which travels with the post to the next machine. RM_SPEND_GUARD=1 (build.py loop) makes a missing
or unreadable limits file a refusal.

    python3 engine/spend_guard.py before <claude model | sol>    → an id, or exit 3 with the reason
    python3 engine/spend_guard.py after <id> [<claude json | codex events>]
    python3 engine/spend_guard.py status
"""
import fcntl
import json
import os
import sys
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILE = "studio/spend-guard.json"
NEED = ("slug", "usd", "night_usd", "night_before", "tokens", "stop", "clips")
# the most one call of each model took in the four trials, rounded up; and the longest it may run (minutes)
MODEL = {"opus": (30_000, 15), "sonnet": (35_000, 15), "haiku": (15_000, 15), "sol": (25_000, 15), "astra": (60_000, 33)}


class Stop(RuntimeError):
    """not sent: the reason"""


def now():
    return datetime.now(timezone.utc)


def limits(root=None):
    """the limits of this machine, or None when it is not guarded"""
    f = Path(root or ROOT) / FILE
    if not f.exists() and os.environ.get("RM_SPEND_GUARD") != "1":
        return None
    try:
        got = json.loads(f.read_text())
        assert all(k in got for k in NEED) and datetime.fromisoformat(got["stop"]).tzinfo
        assert all(isinstance(got[k], (int, float)) and got[k] >= 0 for k in ("usd", "night_usd", "night_before", "tokens"))
    except (OSError, ValueError, TypeError, AssertionError):
        raise Stop("this machine's spending limits can't be read: nothing paid is sent") from None
    return got


def book(root, lim):
    return Path(root or ROOT) / "studio/jobs" / f"{lim['slug']}.spend.jsonl"


@contextmanager
def held(root, lim):
    """the book, one caller at a time: pictures are bought side by side"""
    f = book(root, lim)
    f.parent.mkdir(parents=True, exist_ok=True)
    with f.open("a+") as s:
        fcntl.flock(s, fcntl.LOCK_EX)
        s.seek(0)
        try:
            rows = [json.loads(x) for x in s if x.strip()]
        except ValueError:
            raise Stop("the trial's spending book can't be read: nothing paid is sent") from None
        yield rows, lambda row: (s.write(json.dumps({**row, "at": now().isoformat(timespec="seconds")}) + "\n"), s.flush(), os.fsync(s.fileno()))


def used(rows):
    """→ {"usd", "tokens"}: every request at its settled price, or its full price when nobody knows; never less than the receipts and what came after"""
    out = {}
    for k in ("usd", "tokens"):
        price = {r["id"]: r[k] for r in rows if r["do"] == "hold"}
        price.update({r["id"]: r[k] for r in rows if r["do"] == "settle" and r["id"] in price})
        total = sum(price.values())
        for i, r in enumerate(rows):
            if r["do"] == "receipts":
                later = {x["id"] for x in rows[i:] if x["do"] == "hold"}
                total = max(total, r[k] + sum(v for n, v in price.items() if n in later))
        out[k] = total
    return out


def why_not(lim, rows, what, usd=0.0, tokens=0, minutes=0):
    """→ "" or why this request may not leave"""
    if what == "seedance" and not lim["clips"]:
        return "bought moving covers are off for this trial"
    if now() + timedelta(minutes=minutes) > datetime.fromisoformat(lim["stop"]):
        return f"it could still be running at {lim['stop'][11:16]}, when paid work ends"
    u = used(rows)
    cycle, night = lim["usd"] - u["usd"], lim["night_usd"] - lim["night_before"] - u["usd"]
    if usd > min(cycle, night) + 1e-9 or min(cycle, night) <= 1e-9:
        return f"it may cost ${usd:.4f} and ${max(0, min(cycle, night)):.4f} is left {'of this trial' if cycle <= night else 'of the night'}"
    if u["tokens"] + tokens > lim["tokens"] or u["tokens"] >= lim["tokens"]:
        return f"it may take {tokens:,} tokens and {max(0, lim['tokens'] - u['tokens']):,} are left for this post"
    return ""


def hold(what, usd=0.0, tokens=0, minutes=5, root=None):
    lim = limits(root)
    if lim is None:
        return None
    with held(root, lim) as (rows, write):
        if why := why_not(lim, rows, what, usd, tokens, minutes):
            write({"do": "refuse", "what": what, "usd": round(usd, 6), "tokens": tokens, "why": why})
            raise Stop(f"Not sent, {what}: {why}")
        key = f"r{sum(r['do'] == 'hold' for r in rows) + 1}"
        write({"do": "hold", "id": key, "what": what, "usd": round(usd, 6), "tokens": tokens})
        return key


def settle(key, usd=None, tokens=None, root=None):
    """a value left out stays at its full price"""
    if key is None or (lim := limits(root)) is None:
        return
    with held(root, lim) as (rows, write):
        was = next((r for r in rows if r["do"] == "hold" and r["id"] == key), None)
        if was:
            write({"do": "settle", "id": key, "usd": was["usd"] if usd is None else round(usd, 6), "tokens": was["tokens"] if tokens is None else int(tokens)})


def receipts(usd, tokens, root=None):
    if (lim := limits(root)) is not None:
        with held(root, lim) as (_, write):
            write({"do": "receipts", "usd": round(usd, 6), "tokens": int(tokens)})


def stopped(root=None):
    """why nothing more can be started on this machine at all, or "" """
    if (lim := limits(root)) is None:
        return ""
    with held(root, lim) as (rows, _):
        return why_not(lim, rows, "a new run", minutes=15)


def before(model):
    name = next((m for m in MODEL if m in model.lower()), "opus")          # an unnamed Claude model is taken for the dearest
    tokens, minutes = MODEL[name]
    return hold(name, tokens=tokens, minutes=minutes)


def tokens_in(path):
    """the tokens a Claude reply or a Codex event stream reports, or None: then the full hold stands"""
    try:
        text = Path(path).read_text(errors="ignore")
    except OSError:
        return None
    import claude_cost
    got, _ = claude_cost.tokens_of(path)
    if got:
        return got["total"]
    n = None
    for line in text.splitlines():
        try:
            u = json.loads(line).get("usage") if line.startswith("{") else None
        except (ValueError, AttributeError):
            continue
        if isinstance(u, dict) and "input_tokens" in u:                    # Codex: cached input is inside input
            n = (n or 0) + int(u["input_tokens"] or 0) + int(u.get("output_tokens") or 0)
    return n


def main(argv):
    try:
        if argv[:1] == ["before"] and len(argv) == 2:
            print(before(argv[1]) or "-")
        elif argv[:1] == ["after"] and len(argv) in (2, 3):
            settle(None if argv[1] == "-" else argv[1], tokens=tokens_in(argv[2]) if len(argv) == 3 else None)
        elif argv == ["status"]:
            lim = limits()
            if lim is None:
                print("not guarded")
            else:
                with held(None, lim) as (rows, _):
                    print(json.dumps({**lim, "used": used(rows), "refused": sum(r["do"] == "refuse" for r in rows)}))
        else:
            print(__doc__)
            return 2
    except Stop as exc:
        print(exc, file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
