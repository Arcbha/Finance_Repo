"""Flash token economics: cheap by design, with no budget gates (editor 2026-12-15: "Token economics doesn't mean we put up a
gate or barrier but ensuring it doesn't cost us more than it should … maybe $0.20. Remove all gates/budget").

Nothing here stops work. The 2026-12-10…15 caps blocked every edition at $0.03-0.06 a stage and the redo runs cost more than
finishing would have. The ledger (129 stages, $1.35) shows where the money really went:
  output 44 % (about half of it hidden reasoning) · uncached input 37 % · cached re-reads 19 % · 21 % of all calls were repeats.
So the savings are built into engine/flash_agent.py, where the waste happens:
  1. Reasoning only where it pays: the first call of a stage and the call after a failure; routine follow-ups run without it.
  2. Old reasoning is not replayed: it is dropped from the history once the next reply arrives.
  3. No re-reads: a read/grep/command whose result is the same as one still in the context returns a one-line pointer to it.
  4. Edits answer with the changed lines, so nobody re-reads a file to check an edit.
  5. One rare, deep trim instead of a compaction every few calls (each one re-sent the whole history at full price), and a
     fresh context every 50 calls with a hand-over (E-106: without it a 646-call stage cost 6x what 646 calls should).
The target ($0.20 a post, studio/model-routing.json primary.economics) is a yardstick for reports (`python3 engine/edition_budget.py
report`), never a stop.
"""

import collections
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_ROUTE = json.loads((ROOT / "studio/model-routing.json").read_text())["primary"]
ECON = _ROUTE.get("economics") or {}
PRICE = _ROUTE.get("price_per_m") or {"input": 0.20, "cache_read": 0.02, "output": 0.30}
FAMILIES = ("pre", "post", "explained", "stock")


def family(slug, kind):
    if slug and Path(slug).name == slug:
        path = ROOT / "studio/carousels" / slug / "carousel.json"
        if path.is_file():
            try:
                value = json.loads(path.read_text()).get("edition")
                if value in FAMILIES:
                    return value
            except (ValueError, OSError):
                pass
        for prefix, key in (
            ("premarket-", "pre"),
            ("postmarket-", "post"),
            ("stock-", "stock"),
            ("midday-", "explained"),
            ("evening-", "explained"),
        ):
            if slug.startswith(prefix):
                return key
    return {
        "carousel": "explained",
        "premarket": "pre",
        "postmarket": "post",
        "midday": "explained",
        "evening": "explained",
    }.get(kind)


def total(usage):
    """raw tokens, for reports only"""
    return sum(int(usage.get(k) or 0) for k in ("input", "output", "cache_read", "cache_write"))


def cost(usage):
    """estimated USD at the routing file's prices; cache writes are billed as plain input"""
    u = {k: int(usage.get(k) or 0) for k in ("input", "output", "cache_read", "cache_write")}
    return ((u["input"] + u["cache_write"]) * PRICE["input"] + u["cache_read"] * PRICE["cache_read"]
            + u["output"] * PRICE["output"]) / 1e6


def target():
    return float(ECON.get("target_post_usd", 0.20))


def compact(messages):
    """Drop old write/edit payloads (the files are on disk) outside the latest ten turns. Used inside the one rare trim."""
    removed = 0
    for msg in messages[1:-20]:
        if msg["role"] != "assistant":
            continue
        for block in msg["content"]:
            if block.get("type") != "tool_use" or block.get("name") not in ("write", "edit"):
                continue
            args = block["input"]
            for key in ("content", "old", "new"):
                value = args.get(key)
                if isinstance(value, str) and len(value) > 512:
                    args[key] = value[:120] + " … [earlier payload omitted, read file if needed]"
                    removed += len(value) - len(args[key])
    return removed


def per_post(month=None):
    """{slug: USD} Flash spend per post from the committed usage ledger"""
    month = month or time.strftime("%Y-%m")
    try:
        runs = json.loads((ROOT / "studio/model-usage" / f"{month}.json").read_text()).get("runs") or {}
    except (OSError, ValueError):
        return {}
    out = collections.Counter()
    for run in runs.values():
        for m in run.get("measurements") or []:
            if m.get("role") == "flash-workers":
                out[run.get("slug")] += cost(m.get("detail") or {})
    return dict(out)


def report(month=None):
    rows = sorted(per_post(month).items(), key=lambda kv: -kv[1])
    t = target()
    for slug, usd in rows:
        print(f"{usd:6.3f}  {'over ' if usd > t else 'ok   '} {slug}")
    if rows:
        print(f"target ${t:.2f} a post · {sum(u <= t for _, u in rows)}/{len(rows)} within")


if __name__ == "__main__":
    if sys.argv[1:2] == ["report"]:
        report(sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        sys.exit("usage: edition_budget.py report [YYYY-MM]")
