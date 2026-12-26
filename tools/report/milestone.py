"""tools/report/milestone.py — the scorecard of Archit's five-post milestone (26 Dec 2026 12:22 IST), code only.

Window: studio/benchmarks/milestone-v2.json lists the fresh stories in the order they were queued, from a starting story fixed
before it built. Every attempt of every listed post counts, failed ones included; a post is never dropped and counters are never
reset after a fix. Met when five consecutive listed posts are certified and those five, with all their attempts, meet the targets.

  python3 tools/report/milestone.py            table + verdict (markdown)
  python3 tools/report/milestone.py --json     the same as JSON (Studio Analytics can read it)
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "engine"))
import token_ledger as tl  # noqa: E402

WINDOW = ROOT / "studio/benchmarks/milestone-v2.json"


def reader_score(slug):
    try:
        return json.loads((ROOT / "studio/carousels" / slug / "cold-read.json").read_text()).get("score")
    except (OSError, ValueError):
        return None


def receipts(slug):
    """bought pictures and clips: every receipt version in git history → (bought, bought again for the same order)"""
    dirs = [ROOT / "studio/carousels" / slug / "assets", ROOT / "studio/posters" / f"{slug}-cover" / "assets"]
    files = [f for d in dirs if d.is_dir() for f in d.rglob("*.json") if f.name.endswith((".seedream.json", ".seedance.json"))]
    bought, again = 0, 0
    for f in files:
        rel = f.relative_to(ROOT).as_posix()
        log = subprocess.run(["git", "-C", str(ROOT), "log", "--format=%H", "--", rel], capture_output=True, text=True).stdout.split()
        seen = {}
        for h in log or ["HEAD"]:
            try:
                r = json.loads(subprocess.run(["git", "-C", str(ROOT), "show", f"{h}:{rel}"], capture_output=True, text=True).stdout)
            except ValueError:
                continue
            seen.setdefault(r.get("request_sha256"), set()).add(r.get("sha256"))
        bought += sum(len(v) for v in seen.values())
        again += sum(len(v) - 1 for v in seen.values() if len(v) > 1)
    return bought, again


def moved(slug):
    """the names a listed story was built under before its edition changed: their attempts, tokens and spend still count"""
    old = json.loads(WINDOW.read_text()).get("moved", {}).get(slug)
    return [old] if old else []


def row(slug):
    g = tl.post(slug)
    t = {**g["lifetime"]}
    m = {k: v["tokens"] for k, v in t["models"].items()}
    bought, again = receipts(slug)
    for old in moved(slug):
        o = tl.post(old)["lifetime"]
        for k in ("attempts", "tokens", "usd"):
            t[k] += o[k]
        for k, v in o["models"].items():
            m[k] = m.get(k, 0) + v["tokens"]
        more = receipts(old)
        bought, again = bought + more[0], again + more[1]
    return {"slug": slug, "certified": g["outcome"] == "publishable", "outcome": g["outcome"] or "not finished",
            "attempts": t["attempts"], "tokens": t["tokens"], "usd": round(t["usd"], 4), "models": m,
            "reader": reader_score(slug), "bought": bought, "bought_again": again}


def judge(rows, targets):
    """the latest run of consecutive certified posts, and whether its last five meet the targets"""
    streak = []
    for r in rows:
        streak = streak + [r] if r["certified"] else []
    five = streak[-5:]
    n = len(five)
    got = {"posts": n,
           "avg_tokens": round(sum(r["tokens"] for r in five) / n) if n else None,
           "attempts": sum(r["attempts"] for r in five),
           "avg_usd": round(sum(r["usd"] for r in five) / n, 4) if n else None,
           "min_reader": min((r["reader"] or 0) for r in five) if n else None,
           "bought_again": sum(r["bought_again"] for r in five)}
    met = (n == 5 and got["avg_tokens"] <= targets["avg_tokens"] and got["attempts"] <= targets["attempts"]
           and got["avg_usd"] <= targets["avg_usd"] and got["min_reader"] >= targets["min_reader"] and got["bought_again"] == 0)
    return got, met


def totals(rows):
    n = len(rows)
    return {"posts": n, "certified": sum(r["certified"] for r in rows), "attempts": sum(r["attempts"] for r in rows),
            "tokens": sum(r["tokens"] for r in rows), "usd": round(sum(r["usd"] for r in rows), 4),
            "avg_tokens_per_certified": (round(sum(r["tokens"] for r in rows) / sum(r["certified"] for r in rows))
                                         if any(r["certified"] for r in rows) else None),
            "bought_again": sum(r["bought_again"] for r in rows)}


def state(slug, r):
    """certified | needs-repair | failed | building | queued, from the post's outcome and its newest build request"""
    if r["certified"]:
        return "certified", ""
    if r["outcome"] == "needs-repair":
        return "needs-repair", ""
    reqs = sorted((ROOT / "studio/schedule/build").glob(f"build-*-{slug}.json"))
    last = json.loads(reqs[-1].read_text()) if reqs else {}
    st = last.get("status", "")
    if st == "running":
        return "building", ""
    if st in ("pending", "queued", "limited", "retry") or not reqs:
        return "queued", ""
    if st == "thin":
        return "failed", last.get("thin_why", "")
    return "failed", (last.get("error") or "")[:200]


def save():
    """studio/benchmarks/milestone.json in the shape Studio Analytics reads (written after every build by build_now.finish)"""
    from datetime import datetime, timezone
    w = json.loads(WINDOW.read_text())
    rows = [row(s) for s in w["posts"]]
    got, met = judge(rows, w["targets"])
    T = w["targets"]
    A = totals(rows)
    stories = []
    for r in rows:
        st, why = state(r["slug"], r)
        stories.append({"slug": r["slug"], "title": w.get("titles", {}).get(r["slug"], ""), "state": st, "attempts": r["attempts"],
                        "tokens": r["tokens"], "usd": r["usd"], "reader": r["reader"], "repeats": r["bought_again"], "why": why})
    out = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "name": "Five fresh carousels", "opened": w["opened"],
           "opening_story": w["start"],
           "targets": {"posts": 5, "tokens": T["avg_tokens"], "attempts": T["attempts"], "usd": T["avg_usd"], "reader": T["min_reader"], "repeats": 0},
           "now": {"in_a_row": got["posts"], "certified": got["posts"], "attempts": got["attempts"],
                   "tokens_per_post": got["avg_tokens"], "usd_per_post": got["avg_usd"], "reader_lowest": got["min_reader"],
                   "repeats": got["bought_again"], "passed": met},
           "all": {"stories": len(rows), "certified": A["certified"], "attempts": A["attempts"],
                   "tokens_per_post": A["avg_tokens_per_certified"],
                   "usd_per_post": round(A["usd"] / A["certified"], 4) if A["certified"] else None,
                   "reader_lowest": min((r["reader"] for r in rows if r["reader"] is not None), default=None),
                   "repeats": A["bought_again"]},
           "stories": stories}
    (ROOT / "studio/benchmarks/milestone.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    return out


def main():
    if "--write" in sys.argv:
        print(json.dumps(save()["now"]))
        return
    w = json.loads(WINDOW.read_text())
    rows = [row(s) for s in w["posts"]]
    got, met = judge(rows, w["targets"])
    out = {"window": {k: w[k] for k in ("name", "opened", "start", "targets")}, "posts": rows, "all": totals(rows),
           "streak": got, "met": met}
    if "--json" in sys.argv:
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    T = w["targets"]
    print(f"# {w['name']} · opened {w['opened']} · start {w['start'] or 'not fixed yet'}\n")
    print("| # | Post | Certified | Attempts | Tokens | DeepSeek | Sol | Opus | Sonnet | $ | Reader | Bought | Bought again |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for i, r in enumerate(rows, 1):
        m = r["models"]
        print(f"| {i} | {r['slug']} | {'yes' if r['certified'] else r['outcome']} | {r['attempts']} | {r['tokens']:,} | {m.get('deepseek', 0):,} | "
              f"{m.get('sol', 0):,} | {m.get('opus', 0):,} | {m.get('sonnet', 0):,} | {r['usd']:.3f} | {r['reader'] or '—'} | {r['bought']} | {r['bought_again']} |")
    a = out["all"]
    print(f"\nEvery listed post, all attempts: {a['certified']} of {a['posts']} certified · {a['attempts']} attempts · {a['tokens']:,} tokens"
          f" ({a['avg_tokens_per_certified'] or '—'} per certified post) · ${a['usd']:.3f} · bought again {a['bought_again']}")
    print(f"Latest consecutive certified run: {got['posts']} of 5 · avg tokens {got['avg_tokens']} (≤{T['avg_tokens']:,}) · attempts "
          f"{got['attempts']} (≤{T['attempts']}) · avg ${got['avg_usd']} (≤{T['avg_usd']}) · lowest reader {got['min_reader']} (≥{T['min_reader']})"
          f" · bought again {got['bought_again']} (0)")
    print(f"\nMilestone: {'MET' if met else 'not met'}")


if __name__ == "__main__":
    main()
