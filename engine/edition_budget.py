"""Flash token economics — metered in dollars, finish-first (editor 2026-12-15: "we need to change our strategy from budget that
stops the production at all to something else for token economics").

What went wrong (2026-12-15): stage caps of 500-900 k raw tokens counted cached re-reads (1/10 the price) at full weight, so a
normal stage was cut after ~40 calls at $0.03-0.06; the block said "hold without retry", jobs.py refused to retry it, and five
editions sat unbuilt while the day's whole Flash spend was ~$0.55.

The strategy now:
  1. One meter: dollars at the routing file's real prices (cache reads at their price), never raw tokens.
  2. A stage's slice is a SEGMENT, not a stop: when a context has spent it, flash_agent.py hands over to a fresh context
     (files touched + last notes), which is also the cheapest way on (calls in a short context cost less). Up to
     `segments_per_stage` segments, then the stage reports CONTINUE for the planner.
  3. Only two ceilings stop work: the post (per edition family, across all its runs that day) and the day (all Flash work).
     Past `ship_mode_at` of the post ceiling the workers are told to finish and skip optional exploring.
  4. A post stopped at its ceiling resumes on the next run while the day has room (jobs.py stall retry); only the day ceiling
     parks it until tomorrow.
"""

import json
import os
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_ROUTE = json.loads((ROOT / "studio/model-routing.json").read_text())["primary"]
POLICY = _ROUTE["edition_limits"]
PRICE = _ROUTE.get("price_per_m") or {"input": 0.20, "cache_read": 0.02, "output": 0.30}


def family(slug, kind):
    if slug and Path(slug).name == slug:
        path = ROOT / "studio/carousels" / slug / "carousel.json"
        if path.is_file():
            try:
                value = json.loads(path.read_text()).get("edition")
                if value in POLICY["post"]:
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
    """raw tokens (for reports only: never a limit — cached reads cost a tenth)"""
    return sum(int(usage.get(k) or 0) for k in ("input", "output", "cache_read", "cache_write"))


def cost(usage):
    """estimated USD at the routing file's prices; cache writes are billed as plain input"""
    u = {k: int(usage.get(k) or 0) for k in ("input", "output", "cache_read", "cache_write")}
    return ((u["input"] + u["cache_write"]) * PRICE["input"] + u["cache_read"] * PRICE["cache_read"]
            + u["output"] * PRICE["output"]) / 1e6


def segment(stage):
    """USD one context may spend before it hands over to a fresh one (not a stop)"""
    prefix = (stage or "").lower().split("-")[0]
    return float(POLICY["segment"].get(prefix, POLICY["segment"]["default"]))


def segments(stage=None):
    return int(POLICY.get("segments_per_stage", 4))


def post_cap(fam):
    return float(POLICY["post"].get(fam or "default", POLICY["post"]["default"]))


def day_cap():
    return float(os.environ.get("RM_FLASH_DAY_USD") or POLICY["day"])


def ist_day(t=None):
    return time.strftime("%Y%m%d", time.gmtime((t or time.time()) + 5.5 * 3600))


def _flash_rows(day):
    """flash-workers measurements of every run started on <day> (IST, yyyymmdd) from the committed usage ledger"""
    path = ROOT / "studio/model-usage" / f"{day[:4]}-{day[4:6]}.json"
    try:
        runs = json.loads(path.read_text()).get("runs") or {}
    except (OSError, ValueError):
        return
    for run_id, run in runs.items():
        if f"-{day}-" not in run_id:
            continue
        for m in run.get("measurements") or []:
            if m.get("role") == "flash-workers":
                yield run, m


def spent_today(day=None, slug=None):
    """USD Flash already spent today (all runs, or one post's runs) — the relay adds its own run on top"""
    out = 0.0
    for run, m in _flash_rows(day or ist_day()):
        if slug and run.get("slug") != slug:
            continue
        out += cost(m.get("detail") or {})
    return round(out, 4)


def compact(messages):
    """Keep the brief, complete tool exchanges and latest ten turns. Remove old write payloads."""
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
