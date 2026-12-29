#!/usr/bin/env python3
"""engine/token_ledger.py <slug> [--json] · --all [--json] · save — model tokens per post, attempt by attempt, against the plan's targets.

Archit 2026-12-24 (carousel optimisation plan, step 1): "every later saving is measured with it". The receipts, the step rows and the
scorecard (post_cost.py, run_report.py) already hold every number; this reads them and answers what neither did:
  · how many model tokens one FINISHED post took, failed attempts, repairs and restarts included, against 110,000
  · which attempt, stage and model used them, and of which kind (new input, cache read, cache write, output)
  · the controller's builds apart from the old planner path, tests apart from production, fresh starts apart from resumes
  · the post since its last fresh start beside its lifetime, so a new engine is not judged by last week's builds

A build is one receipt (request id : attempt). Everything is recomputed from the receipts, so running it twice adds nothing.
Pictures and clips are dollars, never model tokens. An unread meter is named in `unknown`, never counted as zero. What the project's
threads use while developing is not in it: engine/dev_usage.py keeps that apart.

save → studio/post-tokens.json (RM Inbox → Analytics reads it); build_now.finish writes it after every build.
"""
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "engine"))
import post_cost  # noqa: E402
import run_report  # noqa: E402

KINDS = ("input", "cache_read", "cache_write", "output")
MEDIA = ("seedream", "seedance")
# model tokens for one finished carousel, everything it took included
TARGET = {"deepseek": 25_000, "sol": 25_000, "opus": 20_000, "sonnet": 40_000, "total": 110_000}
ATTEMPTS, REVIEW, RECHECK, USD = 1.5, 30_000, 10_000, 0.20
OUT = "studio/post-tokens.json"


def stamp(root, slug):
    """what a build ran on, for its receipt: the commit, the engine's own version (the git tree of engine/, so a commit that only saves a
    post does not look like a new engine) and the switches that were on for this post"""
    def git(*a):
        got = subprocess.run(["git", *a], cwd=root, capture_output=True, text=True, timeout=20)
        return got.stdout.strip() if got.returncode == 0 else ""
    out = {"commit": git("rev-parse", "--short=10", "HEAD"), "engine": git("rev-parse", "--short=10", "HEAD:engine")}
    try:
        import post_budget
        b = (post_budget.edition_budget.ECON or {}).get("budget") or {}
        names = {*(b.get("phases") or {}), *(b.get("phase_slugs") or {})}
        out["phases"] = sorted(n for n in names if not n.startswith("_") and post_budget.phase_on(n, slug))
    except Exception:  # noqa: BLE001 — a label never costs a receipt
        out["phases"] = None
    return {k: v for k, v in out.items() if v not in ("", None)}


def tokens_of(receipt):
    """{model: {calls, requests, tokens, input, cache_read, cache_write, output}} and what nobody read"""
    book, unknown = {}, []
    for m in receipt.get("measurements") or []:
        model = str(m.get("model") or "?")
        if model == "codex-account" or model in MEDIA:              # a quota reading · bought in dollars
            continue
        att = m.get("attempt") or {}
        d = m.get("detail") or att
        if m.get("tokens") is None and m.get("requests") == 0:      # the workers' row of a build that asked them nothing
            continue
        lost = sum((m.get("failed") or {}).values())                # sent, never answered: a request, not a billed call (E-616)
        if m.get("tokens") is None and lost and lost >= int(m.get("requests") or 0):
            continue
        row = book.setdefault(model, dict.fromkeys(("calls", "requests", "tokens", *KINDS), 0))
        row["calls"] += int(m.get("requests") or 1) - lost if model == "deepseek" else 1
        row["requests"] += int(m.get("requests") or att.get("requests") or att.get("turns") or 1)
        if m.get("tokens") is None:
            unknown.append(f"{model} call without a token reading")
            continue
        row["tokens"] += int(m["tokens"])
        for k in KINDS:
            row[k] += int(d.get(k) or 0)
        if m.get("tokens_partial"):
            unknown.append(f"{model} reading is partial")
    return book, unknown


def failed_of(receipt):
    """{model: {status: count}} of the requests a provider answered with an error or not at all"""
    out = {}
    for m in receipt.get("measurements") or []:
        for why, n in (m.get("failed") or {}).items():
            by = out.setdefault(str(m.get("model") or "?"), {})
            by[why] = by.get(why, 0) + int(n)
    return out


def repairs(rows):
    """tokens of the calls a repair made, off the post's own step rows"""
    return sum(int(c.get("tokens") or 0) for r in rows for c in r.get("calls") or []
               if "repair" in (r.get("purpose"), c.get("purpose")) and c.get("model") not in MEDIA and c.get("provider") not in MEDIA)


def reviews(rows):
    """[whole reviews, rechecks of what a repair changed] that were bought"""
    roles = [str(c.get("role")) for r in rows for c in r.get("calls") or [] if str(c.get("role")).startswith("cold-reader") and c.get("rc") in (0, None)]
    short = sum(x.endswith("recheck") for x in roles)
    return [len(roles) - short, short]


def attempt(key, receipt, root):
    """one build of a post"""
    run = key.rsplit(":", 1)[0]
    slug = run_report.post_of(run, receipt, root)
    rows = run_report.stage_rows(root, slug, run)
    mine = run_report.rows_of(root, slug, key)                      # this attempt's own, never the whole request's (Archit 2026-12-25)
    book, unknown = tokens_of(receipt)
    out = {"run": key, "at": receipt.get("at"), "slug": slug, "status": receipt.get("status"),
           "path": "controller" if rows else "planner" if book else "none", "test": post_cost.is_test(key), "phase": receipt.get("phase") or "not recorded",
           "engine": receipt.get("engine"), "commit": receipt.get("commit"), "phases": receipt.get("phases"),
           "models": book, "tokens": sum(r["tokens"] for r in book.values()), "stages": {}, "repair_tokens": repairs(mine), "reviews": reviews(mine), "commands": None,
           "usd": {}, "stopped": "", "began": "", "minutes": None, "reused": [], "unknown": unknown, **({"failed": bad} if (bad := failed_of(receipt)) else {})}
    try:
        full = run_report.report(key, root)
        got = run_report.measure(key, root, full)
    except (OSError, ValueError, KeyError, TypeError) as e:
        out["unknown"].append(f"stages not read ({type(e).__name__})")
        return out
    left = {m: r["tokens"] for m, r in book.items()}
    for name, s in full["stages"].items():
        for m, r in s["models"].items():
            n = r["input"] + r["cached"] + r["output"]
            if m in MEDIA or not n:
                continue
            if r["standing"] != "recorded":                        # characters / 4, for a call nobody metered: beside the total, not in it
                out["unknown"].append(f"{m} at {name}: about {n:,} tokens, not metered")
                continue
            take = min(n, left.get(m, 0))
            left[m] = left.get(m, 0) - take
            if take:
                out["stages"].setdefault(name, {})[m] = take
    for m, n in left.items():
        if n > 0:
            out["stages"].setdefault("not placed", {})[m] = n
    if got["floor"] and out["path"] == "planner":
        out["unknown"].append("the agent that steered this build")
    out["repair_tokens"] = max(out["repair_tokens"], sum(out["stages"].get("repair", {}).values()))      # the step rows keep no cache reads
    use = got["use"]
    out["first_pass"] = list(got.get("first_pass") or [0, 0])     # steps that passed on their first answer, of the steps run (E-247)
    out.update(stopped=got["stopped"], began=got["began"], minutes=use["minutes"], commands=use["commands"],
               reused=[s for s, w in got["stages"].items() if w == "reused"],
               usd={"pictures": use["pictures_usd"], "video": use["video_usd"], "total": use["usd"]})
    return out


def start_of(a):
    """fresh = it did the story again from its facts (or its shortlist); resume = it went on from saved work"""
    if a["path"] == "none":                                         # it stopped before anything ran
        return "none"
    if a["path"] == "controller":
        return "fresh" if a["began"] in ("selection", "facts") else "resume"
    return "fresh" if a["phase"] == "first-build" else "resume"


def sums(rows):
    models, stages = {}, {}
    for a in rows:
        for m, r in a["models"].items():
            t = models.setdefault(m, dict.fromkeys(r, 0))
            for k, v in r.items():
                t[k] += v
        for s, by in a["stages"].items():
            for m, n in by.items():
                stages.setdefault(s, {})[m] = stages.setdefault(s, {}).get(m, 0) + n
    usd = [a["usd"].get("total") for a in rows if a["usd"].get("total") is not None]
    cmds = [a["commands"] for a in rows]
    fp = [sum((a.get("first_pass") or [0, 0])[i] for a in rows) for i in (0, 1)]
    kinds = {k: sum(a.get("kind") == k for a in rows) for k in ("fresh", "rework", "continuation")}
    kinds["wait"] = sum(bool(a.get("waited")) for a in rows)
    lost = {}
    for a in rows:
        for m, by in (a.get("failed") or {}).items():
            for why, n in by.items():
                lost.setdefault(m, {})[why] = lost.setdefault(m, {}).get(why, 0) + n
    return {**({"failed": lost} if lost else {}), "attempts": len(rows), "requests": kinds["fresh"] + kinds["rework"] + sum(a.get("kind") is None for a in rows), "kinds": kinds,
            "first_pass": fp, "first_pass_rate": round(fp[0] / fp[1], 3) if fp[1] else None,
            "tokens": sum(a["tokens"] for a in rows), "models": models, "stages": stages,
            "repair_tokens": sum(a["repair_tokens"] for a in rows), "reviews": [sum(a["reviews"][i] for a in rows) for i in (0, 1)], "usd": round(sum(usd), 4),
            "commands": sum(c for c in cmds if c), "commands_unread": sum(c is None for c in cmds),
            "unread": sum(bool(a["unknown"]) for a in rows)}


def label(rows):
    """each attempt's request and kind: fresh, rework (a later request on saved work) or continuation (the same request again), and `waited`
    when it ended waiting for a limit or a provider (E-247). Every attempt is measured from its own receipt and rows, so its dollars,
    reviews and minutes are its own: nothing is set to zero, and two tries that both bought something both count."""
    seen = set()
    for a in rows:
        a["request"] = a["run"].rsplit(":", 1)[0]
        a["kind"] = "continuation" if a["request"] in seen else "fresh" if a.get("start") == "fresh" else "rework"
        a["waited"] = str(a.get("status")) in ("limited", "waiting")
        seen.add(a["request"])


def post(slug, root=HERE, runs=None):
    post_cost.ROOT = root
    runs = post_cost.receipts() if runs is None else runs
    mine = post_cost.family(slug)
    exact = [k for k, r in runs.items() if mine(r.get("slug"))]
    rows = sorted((attempt(k, runs[k], root) for k in exact), key=lambda a: str(a["at"] or ""))
    if re.search(r"-v\d+$", slug):                                  # a rebuild under its own name is its own story: "-v2" is not the edition
        rows = [a for a in rows if a["slug"] == slug]
    for a in rows:
        a["start"] = start_of(a)
    label(rows)
    first = max((i for i, a in enumerate(rows) if a["start"] == "fresh"), default=0)
    seen = {a["run"].rsplit(":", 1)[0] for a in rows}
    lost = [x["run"] for x in post_cost.unmetered(slug, [a["run"] for a in rows])
            if x["run"] not in seen and post_cost.rj(root / "studio/schedule/build" / f"{x['run']}.json", {}).get("slug") == slug]
    return {"slug": slug, "outcome": post_cost.outcome(slug), "attempts": rows, "lifetime": sums(rows), "since_fresh": sums(rows[first:]),
            "since": rows[first]["at"] if rows else None, "no_receipt": lost}


def overview(root=HERE, days=14, now=None):
    """every carousel built in the last days, and the price of a finished one on each path"""
    post_cost.ROOT = root
    runs, now = post_cost.receipts(), now or datetime.now().astimezone()
    since = (now - timedelta(days=days)).isoformat()
    slugs, reels = set(), set()
    for k, r in runs.items():
        if post_cost.within(r.get("at"), since, None):
            slug = run_report.post_of(k.rsplit(":", 1)[0], r, root)
            if slug and slug.startswith("flow-") and (root / "studio/flowviz" / slug).is_dir():
                reels.add(slug)                                     # a reel is benchmarked apart: never in the carousel price or streak
            elif slug and not slug.startswith(("menu-", "flow-")) and (root / "studio/carousels" / slug).is_dir():
                slugs.add(slug)
    family = {}
    for s in slugs:
        family.setdefault(re.sub(r"-v\d+$", "", s), []).append(s)
    posts = []
    for base, names in sorted(family.items()):
        whole = post(base, root, runs)                              # every build of the edition; each rebuild name is split off below
        for s in sorted(names):
            rows = [a for a in whole["attempts"] if a["slug"] == s]
            if rows:
                first = max((i for i, a in enumerate(rows) if a["start"] == "fresh"), default=0)
                posts.append({"slug": s, "outcome": post_cost.outcome(s), "attempts": rows, "lifetime": sums(rows),
                              "since_fresh": sums(rows[first:]), "since": rows[first]["at"], "path": next((a["path"] for a in reversed(rows) if a["path"] != "none"), "none"), "test": rows[-1]["test"]})
    posts.sort(key=lambda p: str(p["attempts"][-1]["at"]), reverse=True)
    price = {}
    for path in ("controller", "planner"):                             # the build path of today, and the one it replaced
        for test in (False, True):
            mine = [p for p in posts if p["path"] == path and p["test"] is test]
            ok = sum(p["outcome"] == "publishable" for p in mine)
            t = sums([a for p in mine for a in p["attempts"]])
            price[f"{path}{' tests' if test else ''}"] = {
                "posts": len(mine), "finished": ok, "attempts": t["attempts"], "tokens": t["tokens"], "usd": t["usd"],
                "per_finished": round(t["tokens"] / ok) if ok else None, "attempts_per_finished": round(t["attempts"] / ok, 1) if ok else None}
    return {"version": 1, "at": max((str(p["attempts"][-1]["at"]) for p in posts), default=None), "days": days, "target": {**TARGET, "attempts": ATTEMPTS, "review": REVIEW, "recheck": RECHECK, "usd": USD},
            "price": price, "streak": streak(posts), "posts": posts, "reels": reel_bench(reels, root, runs)}


def reel_bench(slugs, root, runs):
    """reels on their own benchmark (Archit 2026-12-25 23:11: "separate reel and carousel performance benchmarks"): no carousel target is
    applied to them; each reel with its attempts, tokens by model and dollars, and the price of a finished one"""
    posts = []
    for s in sorted(slugs):
        got = post(s, root, runs)
        if got["attempts"]:
            posts.append({"slug": s, "outcome": got["outcome"], "attempts": got["attempts"], "lifetime": got["lifetime"],
                          "test": got["attempts"][-1]["test"]})
    posts.sort(key=lambda p: str(p["attempts"][-1]["at"]), reverse=True)
    ok = sum(p["outcome"] == "publishable" for p in posts)
    t = sums([a for p in posts for a in p["attempts"]])
    return {"price": {"posts": len(posts), "finished": ok, "attempts": t["attempts"], "tokens": t["tokens"], "usd": t["usd"],
                      "models": {m: v["tokens"] for m, v in t["models"].items()},
                      "per_finished": round(t["tokens"] / ok) if ok else None, "attempts_per_finished": round(t["attempts"] / ok, 1) if ok else None},
            "posts": posts}


def streak(posts):
    """finished controller posts in a row, newest first, each fresh and within the token target: the plan asks for five. A post still in
    work breaks nothing and counts for nothing."""
    n = 0
    for p in posts:
        if p["path"] != "controller" or not p["outcome"]:
            continue
        if p["outcome"] != "publishable" or p["lifetime"]["tokens"] > TARGET["total"] or p["lifetime"]["unread"]:
            break
        n += 1
    return n


def slim(got):
    """what the dashboard needs: small enough to load on a phone"""
    keep = ("run", "at", "status", "start", "kind", "waited", "first_pass", "stopped", "tokens", "stages", "repair_tokens", "reviews", "minutes", "engine", "unknown")
    for p in [*got["posts"], *got.get("reels", {}).get("posts", [])]:
        p["attempts"] = [{**{k: a.get(k) for k in keep if a.get(k) not in (None, "", [], {})}, "usd": a["usd"].get("total")} for a in p["attempts"]]
    return got


def save(root=HERE):
    p = root / OUT
    p.write_text(json.dumps(slim(overview(root)), ensure_ascii=False, separators=(",", ":")) + "\n")
    return p


def table(t, title):
    k = t.get("kinds") or {}
    fp = t.get("first_pass") or [0, 0]
    out = [f"{title}: {t['attempts']} attempt(s) · {t['tokens']:,} model tokens · ${t['usd']:.3f}",
           f"Builds: {k.get('fresh', 0)} fresh · {k.get('rework', 0)} rework · {k.get('continuation', 0)} continuation(s) of the same request · "
           f"{k.get('wait', 0)} ended waiting for a limit or provider · first-pass acceptance {fp[0]} of {fp[1]} steps"
           + (f" ({t['first_pass_rate']:.0%})" if t.get("first_pass_rate") is not None else ""), "",
           "| Model | Tokens | Target | New input | Cache write | Cache read | Output | Requests |", "|---|---|---|---|---|---|---|---|"]
    for m in sorted({*t["models"], *(k for k in TARGET if k != "total")}):
        r = t["models"].get(m) or dict.fromkeys(("tokens", "requests", *KINDS), 0)
        goal = TARGET.get(m, 0)
        out.append(f"| {m} | {r['tokens']:,}{' ✗' if r['tokens'] > goal else ''} | {goal:,} | {r['input']:,} | {r['cache_write']:,} | "
                   f"{r['cache_read']:,} | {r['output']:,} | {r['requests']} |")
    out.append(f"| **all** | {t['tokens']:,}{' ✗' if t['tokens'] > TARGET['total'] else ''} | {TARGET['total']:,} | | | | | |")
    if t.get("failed"):
        out.append("Failed requests, nothing billed: " + " · ".join(f"{m} {why} × {n}" for m, by in t["failed"].items() for why, n in by.items()))
    big = sorted(((n, s, m) for s, by in t["stages"].items() for m, n in by.items()), reverse=True)[:5]
    out += ["", "Most tokens: " + " · ".join(f"{s} ({m}) {n:,}" for n, s, m in big)] if big else []
    out.append(f"Repairs: {t['repair_tokens']:,} of them · whole reviews: {t['reviews'][0]} · rechecks: {t['reviews'][1]} · shell commands by a model: "
               f"{t['commands']}" + (f" + {t['commands_unread']} build(s) not read" if t["commands_unread"] else ""))
    return out


def lines(got):
    out = [f"{got['slug']} · {got['outcome'] or 'not finished'}", "",
           "| Attempt | Engine | Start | Ended | Tokens | DeepSeek | Sol | Opus | Sonnet | $ |", "|---|---|---|---|---|---|---|---|---|---|"]
    for a in got["attempts"]:
        n = lambda m: f"{a['models'].get(m, {}).get('tokens', 0):,}"  # noqa: E731,B023
        out.append(f"| {a['run']} | {a['engine'] or '?'} | {a.get('kind') or a['start']}{' test' if a['test'] else ''}, {a['path']} | {a['status']}"
                   f"{' at ' + a['stopped'] if a['stopped'] else ''} | {a['tokens']:,}{' +?' if a['unknown'] else ''} | {n('deepseek')} | {n('sol')} | "
                   f"{n('opus')} | {n('sonnet')} | {a['usd'].get('total') if a['usd'].get('total') is not None else '?'} |")
    out += ["", *table(got["lifetime"], "Whole post")]
    if got["since_fresh"]["attempts"] != got["lifetime"]["attempts"]:
        out += ["", *table(got["since_fresh"], "Since its last fresh start")]
    gone = sorted({u for a in got["attempts"] for u in a["unknown"]})
    out += ["", *([f"+? = not everything was read: {'; '.join(gone)}"] if gone else []),
            *([f"No receipt, usage unknown: {', '.join(got['no_receipt'])}"] if got["no_receipt"] else []),
            "Pictures and clips are in the dollars. Development is counted apart: engine/dev_usage.py report."]
    return out


def overview_lines(got):
    out = [f"Last {got['days']} days · finished posts in a row within {TARGET['total']:,} tokens: {got['streak']} of 5", "",
           "| Path | Posts | Finished | Attempts | Model tokens | Per finished post |", "|---|---|---|---|---|---|"]
    for k, p in got["price"].items():
        if p["posts"]:
            out.append(f"| {k} | {p['posts']} | {p['finished']} | {p['attempts']} | {p['tokens']:,} | "
                       f"{format(p['per_finished'], ',') if p['per_finished'] else 'none finished'} |")
    out += ["", "| Post | Outcome | Attempts | Whole post | Since last fresh start | $ |", "|---|---|---|---|---|---|"]
    for p in got["posts"]:
        t, f = p["lifetime"], p["since_fresh"]
        more = " +?" if t["unread"] else ""
        out.append(f"| {p['slug']}{' (test)' if p['test'] else ''} | {p['outcome'] or 'not finished'} | {t['attempts']} | {t['tokens']:,}{more} | "
                   f"{f['tokens']:,} in {f['attempts']} | {t['usd']:.3f} |")
    r = got.get("reels") or {}
    if r.get("posts"):
        pr = r["price"]
        out += ["", f"Reels (own benchmark, no carousel target): {pr['posts']} reel(s), {pr['finished']} finished, {pr['attempts']} attempt(s), "
                f"{pr['tokens']:,} model tokens, ${pr['usd']:.3f}" + (f", {pr['per_finished']:,} per finished reel" if pr["per_finished"] else ""), "",
                "| Reel | Outcome | Attempts | Tokens | DeepSeek | Sol | Sonnet | $ |", "|---|---|---|---|---|---|---|---|"]
        for p in r["posts"]:
            t, m = p["lifetime"], p["lifetime"]["models"]
            n = lambda k: f"{m.get(k, {}).get('tokens', 0):,}"  # noqa: E731,B023
            out.append(f"| {p['slug']}{' (test)' if p['test'] else ''} | {p['outcome'] or 'not finished'} | {t['attempts']} | {t['tokens']:,}"
                       f"{' +?' if t['unread'] else ''} | {n('deepseek')} | {n('sol')} | {n('sonnet')} | {t['usd']:.3f} |")
    return out


def main(argv):
    args = [a for a in argv[1:] if a != "--json"]
    if args == ["save"]:
        print(save().relative_to(HERE))
        return 0
    if len(args) != 1:
        sys.exit(__doc__)
    every = args[0] == "--all"
    got = overview() if every else post(args[0])
    if not every and not got["attempts"]:
        print(f"no receipts for {args[0]}")
        return 1
    print(json.dumps(got, indent=1, ensure_ascii=False) if "--json" in argv else "\n".join((overview_lines if every else lines)(got)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
