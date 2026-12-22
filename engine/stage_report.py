#!/usr/bin/env python3
"""engine/stage_report.py <slug> [--note FILE] — calls and Flash cost per stage for a whole post, across every run of it.

Why (2026-12-17): one fix stage of midday-2026-12-16 ran 646 calls ($1.32) and nobody saw it until the day's bill. Every build run
now appends its stage rows to studio/carousels/<slug>/stages.jsonl (engine/planner_studio_run.sh); this prints the post's table —
stages by calls, the post's Flash total against the $0.20 yardstick, and a flag on every stage past 120 calls or $0.15 — and with
--note appends the two-line summary to the run note RM Inbox shows. Visibility only: nothing here stops or caps a stage.
Also: `python3 engine/stage_report.py --day YYYY-MM-DD` — every post of that day, one line each.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LONG_CALLS, LONG_USD = 120, 0.15


def rows(slug):
    f = ROOT / "studio/carousels" / slug / "stages.jsonl"
    if not f.is_file():
        f = ROOT / "studio/flowviz" / slug / "stages.jsonl"
    return [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.is_file() else []


def target():
    try:
        return float(json.loads((ROOT / "studio/model-routing.json").read_text())["primary"]["economics"]["target_post_usd"])
    except (OSError, KeyError, ValueError):
        return 0.20


def report(slug):
    rs = rows(slug)
    if not rs:
        return [f"{slug}: no stage rows yet (studio/carousels/{slug}/stages.jsonl)"], ""
    calls = sum(int(r.get("turns") or 0) for r in rs)
    usd = sum(float(r.get("est_usd") or 0) for r in rs)
    lines = [f"{'calls':>6} {'$':>7}  stage (run)"]
    for r in sorted(rs, key=lambda r: -(r.get("turns") or 0)):
        long = (r.get("turns") or 0) > LONG_CALLS or (r.get("est_usd") or 0) > LONG_USD
        lines.append(f"{r.get('turns') or 0:>6} {float(r.get('est_usd') or 0):>7.3f}  {r.get('stage')} ({str(r.get('run', '?'))[-6:]})"
                     + ("  ← long stage" if long else ""))
    longs = [r for r in rs if (r.get("turns") or 0) > LONG_CALLS or (r.get("est_usd") or 0) > LONG_USD]
    summary = (f"Whole post, every run so far: {len(rs)} worker stages · {calls} Flash calls in them · ${usd:.2f} (yardstick ${target():.2f} a post)"
               + (f" · long: " + ", ".join(f"{r.get('stage')} {r.get('turns')} calls" for r in longs[:4]) if longs else ""))
    lines.append(summary)
    return lines, summary


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--note", help="append the summary line to this run-note file")
    ap.add_argument("--day", help="YYYY-MM-DD: one line per post of that day")
    a = ap.parse_args()
    if a.day:
        for d in sorted((ROOT / "studio/carousels").glob(f"*{a.day}*")):
            print(report(d.name)[1] or f"{d.name}: no stage rows")
        return
    if not a.slug:
        ap.error("slug or --day")
    lines, summary = report(a.slug)
    print("\n".join(lines))
    import step_result                              # the structured steps (plan, creative, cover, review), 2026-12-20
    if step_result.rows(a.slug):
        print("\nStructured steps:\n" + "\n".join(step_result.report(a.slug)))
    if a.note and summary:
        with open(a.note, "a") as f:
            f.write("\n" + summary + "\n")


if __name__ == "__main__":
    main()
