"""Read-only evidence for the first three completed posts after a rollout.

Example: python3 engine/rollout_report.py 2026-12-18T16:42:15Z
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import json

import post_budget
import repair


def summarize(slug, runs):
    measures = [m for r in runs for m in r.get("measurements", [])]
    costs = [post_budget.run_cost(r) for r in runs]
    ds = [m for m in measures if m["model"] == "deepseek"]
    stages = [s for m in ds for s in m.get("per_stage", [])]
    tokens = Counter()
    for m in measures:
        if m["model"] in ("deepseek", "seedream", "seedance"):
            continue
        if m.get("tokens") is not None:
            tokens[m["model"]] += m["tokens"]
    audit = post_budget.ROOT / "studio/carousels" / slug / "audit.txt"
    lines = audit.read_text().splitlines() if audit.exists() else []
    gates = {repair.gate_name(l): l[0] for l in lines if l.startswith(("✓", "✗")) and repair.mandatory(repair.gate_name(l))}
    estimates = sum(c["deepseek_est"] for c in costs)
    media = sum(c["images"] for c in costs)
    slots = Counter((m["role"], m.get("slide_number")) for m in measures
                    if m["model"] == "seedream" and m.get("role") == "slide" and m.get("slide_number"))
    return dict(slug=slug, attempts=len(runs), deepseek_est=round(estimates, 4) if ds else None,
                image_and_video_est=round(media, 4), combined_est=round(estimates + media, 4) if ds else None,
                repeated_slide_purchases=sum(n-1 for n in slots.values()) if slots else None,
                requests=sum(m.get("requests") or 0 for m in ds),
                repairs=sum(s.get("turns") or 0 for s in stages if s.get("stage") == "repair") if stages else None,
                fix_calls=sum(s.get("turns") or 0 for s in stages if str(s.get("stage")).startswith("fix")) if stages else None,
                refused=sum(m["refused"] for m in ds) if ds and all("refused" in m for m in ds) else None,
                observed_mandatory_checks=gates or None, recorded_tokens=tokens,
                account_usage=[{k: m.get(k) for k in ("model", "role", "session_pct", "reading")} for m in measures
                               if m["model"] not in ("seedream", "seedance", "deepseek")])


def report(since):
    posts = defaultdict(list)
    completed = []
    for _, run in sorted(post_budget._runs(), key=lambda pair: datetime.fromisoformat(pair[1]["at"])):
        slug = run.get("slug") or ""
        if not post_budget.POST_PREFIX.match(slug) or run.get("phase") == "rating":
            continue
        posts[slug].append(run)
        if (datetime.fromisoformat(posts[slug][0]["at"]) >= since and run.get("status") == "done"
                and slug not in completed):
            completed.append(slug)
    return [summarize(slug, posts[slug]) for slug in completed[:3]]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("since", type=datetime.fromisoformat)
    rows = report(parser.parse_args().since)
    print(json.dumps({"posts": rows, "waiting_for": 3-len(rows)}, indent=2))
    print("Daily account reconciliation across all jobs. Per-post costs above are estimates.")
    post_budget.reconcile()
