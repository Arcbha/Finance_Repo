#!/usr/bin/env python3
"""engine/post_cost.py <slug> [--json] — everything one post has used, under one post id (Archit 2026-12-22).
engine/post_cost.py --finished [YYYY-MM] [--json] — what each FINISHED post cost, and what was spent on posts that never finished.

The pieces existed but nothing added them up: carousel_usage.py keeps a receipt per build run, post_budget.py totals DeepSeek and
pictures, steps.jsonl counts calls. ChatGPT's audit of PR 433 asked for the whole figure: every attempt, revision, cover pick and
recovery. This reads the committed receipts (studio/model-usage/*.json and studio/carousel-usage.json, the same run counted once),
the post's own step rows, and the build requests that left no receipt.

One post = its slug, a rebuild of the same story (engine/story.py), the post it `replaces`, and its deep-dive menu (menu-<slug>).
Test builds are totalled apart from production. Finished = the job is done and the engine's audit is a PASS.
A call whose usage nobody read is listed as "not read", never as zero. The targets are for the report only: nothing stops a run
(Archit 2026-12-21: track spend, no ceilings).
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import story  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
CLAUDE = ("opus", "sonnet", "haiku", "claude-other")
CODEX = ("sol", "astra")
SPLIT = ("input", "cache_read", "cache_write", "output")
# the audit's targets for one finished post (2026-12-22): (label, provider, field, at most)
TARGETS = (("DeepSeek requests", "deepseek", "requests", 5), ("DeepSeek tokens", "deepseek", "tokens", 50_000),
           ("Sol calls", "sol", "calls", 2), ("Opus calls", "opus", "calls", 2), ("Sonnet review calls", "review", "calls", 1),
           ("Claude session %", "claude", "session_pct", 5), ("Codex session %", "codex", "session_pct", 3),
           ("tool calls by DeepSeek agents", "agents", "commands", 0))


def rj(path, default):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return default


_READ = {}


def receipts():
    """{run id: receipt}; a run in both ledgers is one run. The files are read again only when one of them changed."""
    files = [ROOT / "studio/carousel-usage.json", *sorted((ROOT / "studio/model-usage").glob("*.json"))]
    key = tuple((str(f), f.stat().st_mtime_ns, f.stat().st_size) for f in files if f.is_file())
    if key not in _READ:
        _READ.clear()
        _READ[key] = _receipts()
    return dict(_READ[key])


def _receipts():
    out = dict(rj(ROOT / "studio/carousel-usage.json", {}).get("runs") or {})
    for f in sorted((ROOT / "studio/model-usage").glob("*.json")):
        got = rj(f, {})
        out.update((got.get("runs") or {}) if isinstance(got, dict) else {})
    return {k: r for k, r in out.items() if isinstance(r, dict)}


def built(run, receipt):
    """the name a build worked on. The receipt drops the number (-v3), its request keeps it: 172 builds were filed under the day's first story"""
    return rj(ROOT / "studio/schedule/build" / f"{run.rsplit(':', 1)[0]}.json", {}).get("slug") or receipt.get("slug") or ""


def mine(slug):
    """→ a test: is this name the post, a rebuild of it, the post it replaces, or its menu?"""
    menu = lambda s: re.sub(r"^menu-", "", str(s or ""))  # noqa: E731
    return lambda s: bool(s) and story.same(menu(s), slug, ROOT)


def family(slug):
    """→ a test: does this slug belong to the post's day and edition? (every story of it, for the ledger that splits them)"""
    base = re.sub(r"-v\d+$", "", slug)
    old = rj(ROOT / "studio/carousels" / slug / "carousel.json", {}).get("replaces") or []
    names = {base, *([old] if isinstance(old, str) else old)}
    return lambda s: re.sub(r"-v\d+$", "", re.sub(r"^menu-", "", str(s or ""))) in names


def empty():
    return {"calls": 0, "tokens": 0, "turns": 0, "requests": 0, "commands": 0, "session_pct": 0.0, "usd": 0.0, "not_read": 0,
            "detail": dict.fromkeys(SPLIT, 0)}


def add(book, name, m, calls=1):
    p = book.setdefault(name, empty())
    att = m.get("attempt") or {}
    p["calls"] += calls
    p["tokens"] += int(m.get("tokens") or 0)
    p["turns"] += int(att.get("turns") or 0)
    p["requests"] += int(m.get("requests") or att.get("requests") or 0)
    p["commands"] += int(att.get("tool_calls") or 0)
    p["usd"] += float(m.get("spend") or 0)
    if m.get("session_pct") is not None:
        p["session_pct"] += float(m["session_pct"])
    for k in SPLIT:
        p["detail"][k] += int((m.get("detail") or att).get(k) or 0)


def one_run(receipt):
    """a receipt → {provider: usage}, with "review", "claude", "codex" and "agents" beside the models"""
    book, unread = {}, 0
    for m in receipt.get("measurements") or []:
        model = str(m.get("model") or "?")
        if model == "codex-account":              # the account's own reading, not a call
            if m.get("reading") == "measured" and m.get("session_pct") is not None:
                book.setdefault("codex", empty())["session_pct"] += float(m["session_pct"])
            else:
                unread += 1
            continue
        if model in CLAUDE:
            add(book, model, m)
            add(book, "claude", m)
            if m.get("role") in ("cold-reader", "editorial-review"):
                add(book, "review", m)
            if m.get("session_pct") is None:
                for name in (model, "claude"):
                    book[name]["not_read"] += 1
        elif model in CODEX:
            add(book, model, m)
            add(book, "codex", m)
        else:
            add(book, model, m, calls=0 if model == "deepseek" else 1)
            if model == "deepseek":
                add(book, "agents", {"attempt": {"tool_calls": sum(int(s.get("tools") or 0) for s in m.get("per_stage") or []
                                                                   if isinstance(s, dict))}}, calls=len(m.get("per_stage") or []))
    if unread:                                    # Codex may have worked in this run; nobody read the account
        book.setdefault("codex", empty())["not_read"] += unread
    return book


def is_test(run):
    """a build request marked as a test (controller_test, or "TEST BUILD …" / "REHEARSAL …" as its reason)"""
    r = rj(ROOT / "studio/schedule/build" / f"{run.rsplit(':', 1)[0]}.json", {})
    return r.get("controller_test") is True or str(r.get("why", "")).strip().upper().startswith(("TEST BUILD", "REHEARSAL"))


def outcome(slug):
    """"publishable" (job done, engine audit PASS) · "needs-repair" (done with open findings: a still cover, reader confusions, a forced
    close) · "" (not done). Only the first is a finished post (Archit's audit, 2026-12-23: never count needs-repair as a success)"""
    job, audit = rj(ROOT / "studio/jobs" / f"{slug}.json", {}), audit_of(slug)
    if job.get("status") != "done":
        return ""
    ok = audit.is_file() and audit.read_text(errors="ignore").startswith("PASS")
    return "publishable" if ok and job.get("publish") != "needs-repair" else "needs-repair"


# where each pipeline writes its own verdict: a flow reel's PASS sits in studio/flowviz, never in studio/carousels (E-335)
AUDITS = (("flow-", "studio/flowviz/{}/audit.txt"), ("", "studio/carousels/{}/audit.txt"))


def audit_of(slug):
    for prefix, where in AUDITS:
        if slug.startswith(prefix):
            return ROOT / where.format(slug)


def finished(slug):
    return outcome(slug) == "publishable"


def dollars(book):
    return sum(book.get(k, empty())["usd"] for k in ("deepseek", "seedream", "seedance"))


def brief(book):
    """one line: money, DeepSeek requests, session shares"""
    get = lambda k: book.get(k, empty())  # noqa: E731
    out = [f"${dollars(book):.3f}", f"{get('deepseek')['requests']:,} DeepSeek requests",
           f"Claude {get('claude')['session_pct']:.1f} %" + (f" + {get('claude')['not_read']} unread" if get("claude")["not_read"] else ""),
           f"Codex {get('codex')['session_pct']:.1f} %" + (f" + {get('codex')['not_read']} unread" if get("codex")["not_read"] else "")]
    return " · ".join(out)


def within(at, since, until):
    """is this moment between the two? Every receipt carries its own time zone"""
    from datetime import datetime
    try:
        at, a, b = (x and datetime.fromisoformat(str(x).replace("Z", "+00:00")) for x in (at, since, until))
        return bool(at) and (not a or a <= at) and (not b or at <= b)
    except (TypeError, ValueError):
        return False


def per_finished(month=None, since="", until=""):
    """every carousel with a receipt (in a month, or between two times): its production spend, and whether it ended as a post"""
    all_, books, names, best = receipts(), {}, {}, {}
    for k, r in all_.items():
        slug = re.sub(r"^menu-", "", built(k, r))
        if not slug or not (ROOT / "studio/carousels" / slug).is_dir() or (month and not str(r.get("at", "")).startswith(month)) \
                or ((since or until) and not within(r.get("at"), since, until)):
            continue
        slug = names.setdefault(slug, story.story(slug, ROOT))
        b = books.setdefault(slug, {"slug": slug, "production": [], "test": []})
        b["test" if is_test(k) else "production"].append(one_run(r))
    for n, s in names.items():                     # a story is finished when any of its builds is
        best[s] = max(best.get(s, ""), outcome(n), key=("", "needs-repair", "publishable").index)
    rows = [{"slug": s, "finished": best[s] == "publishable", "outcome": best[s], "runs": len(b["production"]), "test_runs": len(b["test"]),
             "production": total(b["production"]), "test": total(b["test"])} for s, b in sorted(books.items())]
    done = [r for r in rows if r["finished"]]
    made = [r for r in done if r["runs"]]           # a post only test builds made has no production price to share
    spent = {"finished": sum(dollars(r["production"]) for r in done),
             "unfinished": sum(dollars(r["production"]) for r in rows if not r["finished"]),
             "tests": sum(dollars(r["test"]) for r in rows)}
    production = spent["finished"] + spent["unfinished"]
    claude = sum(r["production"].get("claude", empty())["session_pct"] for r in rows)
    return {"posts": rows, "finished": len(done), "needs_repair": sum(r["outcome"] == "needs-repair" for r in rows), "started": len(rows), "usd": {k: round(v, 3) for k, v in spent.items()},
            "usd_per_finished": round(production / len(made), 3) if made else None,        # failed posts' spend is part of the price
            "claude_pct_per_finished": round(claude / len(made), 1) if made else None}


def finished_lines(got):
    out = [f"{'post':32} {'done':4} runs  production"]
    out += [f"{r['slug'][:32]:32} {'yes' if r['finished'] else 'fix' if r['outcome'] else 'no':4} {r['runs']:4}  {brief(r['production'])}"
            + (f"  | tests ({r['test_runs']}): {brief(r['test'])}" if r["test_runs"] else "") for r in got["posts"]]
    u = got["usd"]
    out.append(f"{got['finished']} of {got['started']} posts publishable (job done, audit PASS), {got['needs_repair']} more done but needing repair · spent on them ${u['finished']:.2f} · on unfinished "
               f"posts ${u['unfinished']:.2f} · on tests ${u['tests']:.2f}")
    if got["finished"]:
        out.append(f"cost per finished post, failed posts included: ${got['usd_per_finished']:.3f} and {got['claude_pct_per_finished']} % of a "
                   "Claude session (DeepSeek and pictures in dollars; Claude and Codex are plan usage; unread meters are not in it)")
    return out


def total(books):
    out = {}
    for b in books:
        for name, p in b.items():
            t = out.setdefault(name, empty())
            for k, v in p.items():
                if k == "detail":
                    for x in SPLIT:
                        t["detail"][x] += v[x]
                else:
                    t[k] = round(t[k] + v, 4)
    return out


def unmetered(slug, seen):
    """build requests of this post that ended without a receipt: their usage is unknown, not zero"""
    ours = mine(slug)
    out = []
    for f in sorted((ROOT / "studio/schedule/build").glob("*.json")):
        r = rj(f, {})
        if ours(r.get("slug")) and r.get("status") not in ("queued", "running", None) and r.get("started") \
                and not any(k.rsplit(":", 1)[0] == f.stem for k in seen):
            out.append({"run": f.stem, "status": r.get("status"), "at": r.get("started")})
    return out


def step_calls(slug):
    """model calls in the post's own rows, by provider: {provider: [calls, calls with no usage]}"""
    f = ROOT / "studio/carousels" / slug / "steps.jsonl"
    out = {}
    for line in (f.read_text().splitlines() if f.is_file() else []):
        try:
            row = json.loads(line)
        except ValueError:
            continue
        for c in row.get("calls") or []:
            if c.get("provider") and not str(row.get("step", "")).startswith("controller:"):
                p = out.setdefault(c["provider"], [0, 0])
                p[0] += 1
                p[1] += not (c.get("tokens") or c.get("session_pct") is not None or c.get("usd"))
    return out


def cost(slug):
    ours = mine(slug)
    runs = sorted(((k, r) for k, r in receipts().items() if ours(built(k, r))), key=lambda kv: str(kv[1].get("at", "")))
    rows = [{"run": k, "at": r.get("at"), "test": is_test(k), "slug": r.get("slug"), "kind": r.get("kind"), "phase": r.get("phase") or "not recorded",
             "status": r.get("status"), "usage": one_run(r)} for k, r in runs]
    tot = total(x["usage"] for x in rows)
    split = {name: total(x["usage"] for x in rows if x["test"] is want) for name, want in (("production", False), ("test", True))}
    phases = {}
    for x in rows:
        phases[x["phase"]] = phases.get(x["phase"], 0) + 1
    steps = step_calls(slug)
    # receipts before 23 Dec left Sol's plan calls out: the post's own rows know how many there were
    missing = max(0, steps.get("codex", [0, 0])[0] - tot.get("sol", empty())["calls"])
    targets = []
    for label, name, field, most in TARGETS:
        got = dict(tot.get(name, empty()))
        if name == "sol":
            got["calls"] += missing
        targets.append({"what": label, "used": round(got[field], 2), "target": most, "over": got[field] > most,
                        **({"not_read": got["not_read"]} if field == "session_pct" and got["not_read"] else {})})
    return {"slug": slug, "runs": rows, "phases": phases, "total": tot, "split": split,
            "test_runs": sum(x["test"] for x in rows), "finished": finished(slug), "outcome": outcome(slug), "targets": targets,
            "unmetered": unmetered(slug, [k for k, _ in runs]), "steps": steps}


def summary(got):
    """the small record a build request keeps"""
    t = got["total"]
    return {"runs": len(got["runs"]), "test_runs": got["test_runs"], "finished": got["finished"], "phases": got["phases"], "unmetered_runs": len(got["unmetered"]),
            "providers": {k: {f: p[f] for f in ("calls", "requests", "turns", "tokens", "session_pct", "usd", "not_read") if p[f]}
                          for k, p in t.items() if k not in ("agents", "review")},
            "over_target": [x["what"] for x in got["targets"] if x["over"]]}


def lines(got):
    t = got["total"]
    out = [f"Whole post {got['slug']}: {len(got['runs'])} run(s) — " + (", ".join(f"{v} {k}" for k, v in got["phases"].items()) or "none")]
    for name in ("deepseek", "claude", "opus", "sonnet", "haiku", "codex", "sol", "astra", "seedream", "seedance"):
        p = t.get(name)
        if not p:
            continue
        indent = "    " if name in CLAUDE + CODEX else "  "
        bits = [f"{p['calls']} call(s)"] if p["calls"] else []
        bits += [f"{p['requests']} model request(s)"] if p["requests"] else []
        bits += [f"{p['turns']} turn(s)"] if p["turns"] else []
        d = p["detail"]
        bits += [f"{p['tokens']:,} tokens" + (f" (new {d['input'] + d['cache_write']:,}, cached {d['cache_read']:,}, written "
                                             f"{d['output']:,})" if any(d.values()) else "")] if p["tokens"] else []
        bits += [f"{p['session_pct']:.1f} % of a session"] if p["session_pct"] else []
        bits += [f"${p['usd']:.3f}"] if p["usd"] else []
        bits += [f"{p['not_read']} reading(s) missing"] if p["not_read"] else []
        out.append(f"{indent}{name}: " + (" · ".join(bits) or "nothing read"))
    if got["test_runs"]:
        for name, n in (("production", len(got["runs"]) - got["test_runs"]), ("test", got["test_runs"])):
            out.append(f"  {name}: {n} run(s) · {brief(got['split'][name])}")
    out.append(f"  finished: {'yes' if got['finished'] else 'no, done but needs repair' if got['outcome'] else 'no (this spend has not produced a post yet)'}")
    if got["runs"]:
        x = got["runs"][-1]
        out.append(f"  latest run {x['run']} ({x['status']}{', test' if x['test'] else ''}): {brief(x['usage'])}")
    if got["unmetered"]:
        out.append(f"  no receipt for {len(got['unmetered'])} run(s), usage unknown: " + ", ".join(x["run"] for x in got["unmetered"]))
    gone = {k: v for k, v in got["steps"].items() if v[1]}
    if gone:
        out.append("  step rows without usage: " + ", ".join(f"{k} {v[1]} of {v[0]}" for k, v in gone.items()))
    out.append("  against the targets (report only):")
    for x in got["targets"]:
        word = "over" if x["over"] else "?   " if x.get("not_read") else "ok  "        # an unread meter is never "ok"
        out.append(f"    {word} {x['what']}: {x['used']:,} (target {x['target']:,})"
                   + (f", {x['not_read']} not read" if x.get("not_read") else ""))
    return out


def main(argv):
    args = [a for a in argv[1:] if a != "--json"]
    if args[:1] == ["--finished"]:
        got = per_finished(*args[1:2])
        print(json.dumps(got, indent=1) if "--json" in argv else "\n".join(finished_lines(got)))
        return 0
    if len(args) != 1:
        sys.exit(__doc__)
    got = cost(args[0])
    if not got["runs"] and not got["unmetered"]:
        print(f"no receipts for {args[0]}")
        return 1
    print(json.dumps(got, indent=1, ensure_ascii=False) if "--json" in argv else "\n".join(lines(got)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
