"""Local usage comparison, including failed attempts and continuations. No API calls."""

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def aggregate(runs):
    totals = {}
    for run in sorted(runs, key=lambda r: r["at"]):
        if run.get("phase") in ("rating", "revision") or run.get("process") in ("rate", "menu"):
            continue
        slug = run["slug"]
        row = totals.setdefault(
            slug, {"attempts": 0, "tokens": 0, "missing": 0, "copy_calls": 0, "v2": False, "first": False}
        )
        row["attempts"] += 1
        row["first"] |= run.get("phase") == "first-build"
        row["status"] = run["status"]
        for m in run.get("measurements", []):
            if m["model"] in ("seedream", "seedance"):
                continue
            if m.get("tokens") is None:
                row["missing"] += 1
            else:
                row["tokens"] += m["tokens"]
            for stage in m.get("per_stage") or []:
                if (stage.get("stage") or "").startswith("copy-"):
                    row["copy_calls"] += stage.get("turns") or 0
                    row["v2"] |= stage["stage"] == "copy-v2"
    return totals


def report(runs):
    totals = aggregate(runs)
    groups = defaultdict(list)
    for slug, row in totals.items():
        if row["status"] == "done" and row["first"] and row["tokens"] and not row["v2"]:
            groups[slug.split("-")[0]].append(row["tokens"])
    for slug, row in totals.items():
        old = groups[slug.split("-")[0]]
        if row["v2"] and old:
            row["prior_median"] = statistics.median(old)
            row["prior_count"] = len(old)
            row["above_prior"] = row["tokens"] > row["prior_median"]
    return totals


def stage_report(runs):
    """Costly failures first. Older runs may lack input and cache counts."""
    groups = defaultdict(lambda: {"calls": 0, "failures": 0, "tokens": 0, "partial": 0, "trimmed": 0})
    for run in runs:
        for m in run.get("measurements", []):
            for stage in m.get("per_stage") or []:
                group = groups[stage.get("stage") or "other"]
                group["calls"] += stage.get("turns") or 0
                group["failures"] += int(stage.get("status") == "failed" or bool(stage.get("blocked")))
                group["partial"] += int(any(stage.get(k) is None for k in ("input", "cache_read", "output")))
                group["tokens"] += sum(stage.get(k) or 0 for k in ("input", "cache_read", "output"))
                group["trimmed"] += stage.get("compacted_chars") or 0
    return sorted(groups.items(), key=lambda x: x[1]["tokens"], reverse=True)


if __name__ == "__main__":
    runs = json.loads((ROOT / "studio/carousel-usage.json").read_text())["runs"]
    if "--stages" in sys.argv:
        print("Stage  logged tokens  calls  failures  partial meters  compacted characters")
        for name, row in stage_report(runs.values()):
            print(name, row["tokens"], row["calls"], row["failures"], row["partial"], row["trimmed"])
        sys.exit(0)
    print("Recorded text tokens only. Missing meters and partial histories prevent certification.")
    print("Edition  status  attempts  tokens  missing meters  logged copy calls  vs prior completed median")
    for slug, r in sorted(report(runs.values()).items()):
        compare = (
            ("OVER" if r["above_prior"] else "within") + f" {r['prior_median']:,} (n={r['prior_count']})"
            if "prior_median" in r
            else "—"
        )
        print(slug, r["status"], r["attempts"], f"{r['tokens']:,}", r["missing"], r["copy_calls"], compare)
