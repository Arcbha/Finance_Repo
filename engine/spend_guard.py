#!/usr/bin/env python3
"""engine/spend_guard.py — a trial's hard stop: every paid request is approved against what is left before it leaves (E-669, E-671, E-672).

Until now a trial compared its spend with its ceiling after a whole run, on finished receipts, one post at a time. One run could cross it, a
request that never answered was not counted, and nothing knew what the night's earlier trial had cost.

Only a machine that holds studio/spend-guard.json is guarded. studio/benchmarks/creative-trial/build.py setup writes it there; it is never
committed, so production does nothing new. The file:
    {"slug", "usd": this cycle's limit, "night_usd": the night's limit, "night_before": spent by the night's earlier trials,
     "tokens": model tokens for the post, "stop": ISO time after which nothing paid may still be running, "clips": may a clip be bought}
     and, only where wanted: "reading": tokens nobody but the reader may use, "count": true lets the provider count a request that seems too long

    start()                            the book of a post nobody has started, once. Nothing else ever makes one
    hold(what, usd, tokens, minutes)   approve and write down the most this request can cost, or raise Stop. Nothing is sent before it returns
    settle(id, usd, tokens)            what it did cost. A request with no known outcome is never settled and stays at its full price
    receipts(usd, tokens)              the post's finished receipts, every earlier run included: the spend is never less than they say

The book is studio/jobs/<slug>.spend.jsonl, which travels with the post to the next machine. Each row carries the hash of the row before it, and
studio/spend-guard.head.json holds the number and hash of the newest: a book that is lost, empty, cut short, changed or an older copy is a refusal.
build.py park checks it against the head the earlier machine printed in its public log. RM_SPEND_GUARD=1 (build.py loop) makes a missing or
unreadable limits file a refusal.

Token prices are upper limits, not guesses: a text token is at least one byte, a picture costs what its size gives, and the answer is bounded by the
request's own max_tokens (Claude, engine/claude_gate.py; DeepSeek). A Codex call can't be given such a bound on a ChatGPT login, so a guarded trial asks
Codex nothing: its plan goes to Claude Sonnet, by the fallback production already allows (engine/editorial_coordinator.py).

    python3 engine/spend_guard.py launch <minutes>       may something that runs so long start at all? exit 3 with the reason if not
    python3 engine/spend_guard.py status
"""
import fcntl
import hashlib
import json
import os
import sys
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILE = "studio/spend-guard.json"
NEED = ("slug", "usd", "night_usd", "night_before", "tokens", "stop", "clips")
HEAD = "studio/spend-guard.head.json"
EXTRA = 2_000                 # what a provider wraps around a request: roles, tool notes
READS = {"cold-reader", "editorial-review"}          # who reads the finished post: the kept room is theirs (E-720)
RUN = 15                      # minutes: the longest a guarded Claude call may run (engine/claude_run.sh cuts it there)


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


def link(row, before):
    return hashlib.sha256((before + json.dumps({k: v for k, v in row.items() if k != "h"}, sort_keys=True)).encode()).hexdigest()[:16]


def read(text, slug):
    """the rows of a book, or Stop when it is not whole"""
    try:
        rows = [json.loads(x) for x in text.splitlines()]
        whole = text.endswith("\n") and rows[0]["do"] == "start" and rows[0]["slug"] == slug and [r["n"] for r in rows] == list(range(len(rows)))
        whole = whole and all(r["h"] == link(r, rows[i - 1]["h"] if i else "") for i, r in enumerate(rows))
    except (ValueError, KeyError, IndexError, TypeError):
        whole = False
    if not whole:
        raise Stop("the trial's spending book is empty, cut short or changed: nothing paid is sent")
    return rows


def head_of(rows):
    return {"n": rows[-1]["n"], "h": rows[-1]["h"]}


def set_head(root, head):
    f = Path(root or ROOT) / HEAD
    new = f.with_suffix(".tmp")
    with new.open("w") as s:
        s.write(json.dumps(head) + "\n")
        s.flush()
        os.fsync(s.fileno())
    new.replace(f)


def start(root=None):
    """a post nobody has started: an empty book. Never over one that is there, nor over the head of one that was"""
    lim = limits(root)
    f = book(root, lim)
    if f.exists() or (Path(root or ROOT) / HEAD).exists():
        raise Stop("this post already has a spending book, or had one: it is never begun again")
    f.parent.mkdir(parents=True, exist_ok=True)
    row = {"do": "start", "slug": lim["slug"], "n": 0, "at": now().isoformat(timespec="seconds")}
    row["h"] = link(row, "")
    with f.open("x") as s:
        s.write(json.dumps(row) + "\n")
        s.flush()
        os.fsync(s.fileno())
    set_head(root, head_of([row]))


def carry_on(head, root=None):
    """a later machine: the book that came along must be the very one the earlier machine ended with"""
    lim = limits(root)
    if (Path(root or ROOT) / HEAD).exists():
        raise Stop("this machine already has a spending book")
    try:
        rows = read(book(root, lim).read_text(), lim["slug"])
    except OSError:
        raise Stop("the trial's spending book is missing: nothing paid is sent") from None
    if head_of(rows) != {"n": head.get("n"), "h": head.get("h")}:
        raise Stop("the trial's spending book is not the newest copy: nothing paid is sent")
    set_head(root, head_of(rows))


@contextmanager
def held(root, lim):
    """the book, one caller at a time: pictures are bought side by side"""
    try:
        s = book(root, lim).open("r+")
    except OSError:
        raise Stop("the trial's spending book is missing: nothing paid is sent") from None
    with s:
        fcntl.flock(s, fcntl.LOCK_EX)
        rows = read(s.read(), lim["slug"])
        try:
            head = json.loads((Path(root or ROOT) / HEAD).read_text())
        except (OSError, ValueError):
            raise Stop("the head of the trial's spending book is missing: nothing paid is sent") from None
        ahead = len(rows) > 1 and head == head_of(rows[:-1])          # a machine that died between the row and its head: the row counts
        if head != head_of(rows) and not ahead:
            raise Stop("the trial's spending book is an old or changed copy: nothing paid is sent")

        def write(row):
            row = {**row, "n": rows[-1]["n"] + 1, "at": now().isoformat(timespec="seconds")}
            row["h"] = link(row, rows[-1]["h"])
            s.seek(0, 2)
            s.write(json.dumps(row) + "\n")
            s.flush()
            os.fsync(s.fileno())
            set_head(root, head_of([row]))
            rows.append(row)
        yield rows, write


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


def kept(lim):
    """tokens this caller must leave for the last reading: a post that spends them on another try of its words ends unread"""
    return 0 if os.environ.get("RM_ASKED_BY") in READS else int(lim.get("reading") or 0)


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
    if kept(lim) and tokens and u["tokens"] + tokens > lim["tokens"] - kept(lim):
        return f"it may take {tokens:,} tokens and {max(0, lim['tokens'] - u['tokens'] - kept(lim)):,} are left beside the {kept(lim):,} kept for the last reading"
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


def stopped(root=None, minutes=RUN):
    """why nothing more can be started on this machine at all, or "" """
    if (lim := limits(root)) is None:
        return ""
    with held(root, lim) as (rows, _):
        return why_not(lim, rows, "a new run", minutes=minutes)


def left(root=None):
    """tokens this caller may still use, holds counted in full and the last reading's room left alone"""
    lim = limits(root)
    with held(root, lim) as (rows, _):
        return lim["tokens"] - used(rows)["tokens"] - kept(lim)


def main(argv):
    try:
        if argv[:1] == ["launch"] and len(argv) == 2:
            if why := stopped(minutes=float(argv[1])):
                raise Stop(f"Not started: {why}")
        elif argv == ["status"]:
            lim = limits()
            if lim is None:
                print("not guarded")
            else:
                with held(None, lim) as (rows, _):
                    print(json.dumps({**lim, "used": used(rows), "refused": sum(r["do"] == "refuse" for r in rows), "head": head_of(rows)}))
        else:
            print(__doc__)
            return 2
    except Stop as exc:
        print(exc, file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
