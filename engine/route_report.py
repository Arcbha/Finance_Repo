#!/usr/bin/env python3
"""engine/route_report.py — what will really make each stage of a post, read from the same switches the build reads. No model calls.

  route_report.py <slug> [--strict]        one post (--strict: exit 1 when a stage would run on the old planner path)
  route_report.py --next [--strict]        the next pre-market edition

Why (Archit's plan, 2026-12-23): premarket-2026-12-24 was named in one switch list only, so it would have run the old planner loops in
full, and the 06:45 report could not say so: it read the phases without the post's name ("2_slide_build off" on a post that had it on).
The report names one of three paths, then every stage with its maker and its largest number of model calls:
  code      engine/produce.py runs every stage; a failure stops there with its cause and Retry redoes that stage only
  words     facts, plan and slide words from code, then a planner session with DeepSeek worker loops
  planner   a planner session with DeepSeek worker loops for everything
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
LOOP = "planner session (Sol) + DeepSeek worker loops"
WHO = {"none": "Python", "deepseek": "DeepSeek, structured call", "sol": "Sol, structured call", "claude-opus": "Opus, structured call",
       "claude-sonnet": "Sonnet, structured call", "seedream": "Seedream pictures, ordered by Python", "seedance": "Seedance clip, ordered by Python"}
WORDS = ("readiness", "market", "selection", "facts", "plan", "slides", "copy")       # what words_first runs before its planner
DEEPSEEK_CALLS = {"facts": 2, "slides": 3}     # what the stage's own repairs may add up to (call_limits.TARGETS for the slides)


def path_of(slug: str) -> str:
    import produce
    return "code" if produce.controller_on(slug) else "words" if produce.words_first(slug) else "planner"


def missing(slug: str) -> list[str]:
    """switches a post on the code path needs beside its controller entry; without one that stage changes maker or refuses its work"""
    import cold_read
    import creative_director
    import editorial_coordinator
    import post_budget
    import provider_ready
    need = {"editorial_coordinator.trial_slugs (one structured plan call)": editorial_coordinator.enabled(slug),
            "creative_director.trial_slugs (one Opus cover call)": creative_director.trial(slug),
            "provider_readiness.hold_slugs (no move to another provider)": provider_ready.hold(slug),
            "phase 2_slide_build (structured slide words)": post_budget.phase_on("2_slide_build", slug),
            "phase 3_fact_pack (structured facts)": post_budget.phase_on("3_fact_pack", slug),
            "phase 4_cover_build (cover built by Python)": post_budget.phase_on("4_cover_build", slug),
            "one combined review": cold_read.combined(slug),
            "phase article_figures (one attributed source per figure)": post_budget.phase_on("article_figures", slug),
            "phase 11_inline_review (review pictures in the message)": cold_read.inline(slug)}
    return [k for k, on in need.items() if not on]


def report(slug: str) -> dict:
    import call_limits
    import produce
    path = path_of(slug)
    rows = []
    for st in produce.stages_for(slug):
        by_code = path == "code" or path == "words" and st.name in WORDS
        lim = call_limits.LIMITS.get(st.name)
        calls = (lim.max_calls if lim else DEEPSEEK_CALLS.get(st.name, 0)) if by_code else None      # None: a loop has no fixed number
        rows.append({"stage": st.name, "maker": WHO.get(st.model, st.model) if by_code else LOOP, "max_calls": calls, "code": by_code})
    problems = []
    if path != "code":
        old = [r["stage"] for r in rows if not r["code"]]
        problems.append(f"{len(old)} of {len(rows)} stages run on the old planner path: {', '.join(old)}")
    else:
        problems = [f"switch missing: {x}" for x in missing(slug)]
    return {"slug": slug, "path": path, "stages": rows, "problems": problems,
            "max_model_calls": sum(r["max_calls"] for r in rows) if path == "code" else None}


def markdown(r: dict) -> list[str]:
    head = {"code": f"every stage runs from code, at most {r['max_model_calls']} model calls before any repair round; a failure stops with its cause",
            "words": "facts, plan and words from code, then the old planner path", "planner": "the old planner path for the whole post"}
    out = ["## Who makes each stage", f"**{head[r['path']]}**", ""]
    out += [f"- {x['stage']}: {x['maker']}" + (f" (≤ {x['max_calls']})" if x["max_calls"] else "") for x in r["stages"]]
    return out + [f"- ✗ {p}" for p in r["problems"]]


def next_premarket(now: datetime | None = None) -> str:
    """the pre-market edition still to come: today's until noon IST (GitHub starts the 06:45 report late), then the next market day's"""
    import market_gate
    now = now or datetime.now(market_gate.IST)
    day: date = now.date() if now.hour < 12 else now.date() + timedelta(days=1)
    while not market_gate.market_day(day):
        day += timedelta(days=1)
    return f"premarket-{day.isoformat()}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--next", action="store_true")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    slug = next_premarket() if a.next else a.slug
    if not slug or not re.fullmatch(r"[a-z0-9-]+", slug):
        ap.error("name a post, or use --next")
    r = report(slug)
    print(f"# {slug}\n" + "\n".join(markdown(r)))
    return 1 if a.strict and r["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
