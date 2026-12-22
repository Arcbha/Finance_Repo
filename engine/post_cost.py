#!/usr/bin/env python3
"""engine/post_cost.py <slug> [--json] — everything one post has used, under one post id (Archit 2026-12-22).

The pieces existed but nothing added them up: carousel_usage.py keeps a receipt per build run, post_budget.py totals DeepSeek and
pictures, steps.jsonl counts calls. ChatGPT's audit of PR 433 asked for the whole figure: every attempt, revision, cover pick and
recovery. This reads the committed receipts (studio/model-usage/*.json and studio/carousel-usage.json, the same run counted once),
the post's own step rows, and the build requests that left no receipt.

One post = its slug, a -vN rebuild, the post it `replaces`, and its deep-dive menu (menu-<slug>).
A call whose usage nobody read is listed as "not read", never as zero. The targets are for the report only: nothing stops a run
(Archit 2026-12-21: track spend, no ceilings).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
CLAUDE = ("opus", "sonnet", "haiku", "claude-other")
CODEX = ("sol", "astra")
SPLIT = ("input", "cache_read", "cache_write", "output")
# the audit's targets for one finished post (2026-12-22): (label, provider, field, at most)
TARGETS = (("DeepSeek requests", "deepseek", "requests", 5), ("DeepSeek tokens", "deepseek", "tokens", 100_000),
           ("Sol calls", "sol", "calls", 2), ("Opus calls", "opus", "calls", 2), ("Sonnet review calls", "review", "calls", 1),
           ("Claude session %", "claude", "session_pct", 5), ("Codex session %", "codex", "session_pct", 3),
           ("tool calls by DeepSeek agents", "agents", "commands", 0))


def rj(path, default):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return default


def receipts():
    """{run id: receipt}; a run in both ledgers is one run"""
    out = dict(rj(ROOT / "studio/carousel-usage.json", {}).get("runs") or {})
    for f in sorted((ROOT / "studio/model-usage").glob("*.json")):
        got = rj(f, {})
        out.update((got.get("runs") or {}) if isinstance(got, dict) else {})
    return {k: r for k, r in out.items() if isinstance(r, dict)}


def family(slug):
    """→ a test: does this slug belong to the post?"""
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
    mine = family(slug)
    out = []
    for f in sorted((ROOT / "studio/schedule/build").glob("*.json")):
        r = rj(f, {})
        if mine(r.get("slug")) and r.get("status") not in ("queued", "running", None) and r.get("started") \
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
    mine = family(slug)
    runs = sorted(((k, r) for k, r in receipts().items() if mine(r.get("slug"))), key=lambda kv: str(kv[1].get("at", "")))
    rows = [{"run": k, "at": r.get("at"), "slug": r.get("slug"), "kind": r.get("kind"), "phase": r.get("phase") or "not recorded",
             "status": r.get("status"), "usage": one_run(r)} for k, r in runs]
    tot = total(x["usage"] for x in rows)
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
    return {"slug": slug, "runs": rows, "phases": phases, "total": tot, "targets": targets,
            "unmetered": unmetered(slug, [k for k, _ in runs]), "steps": steps}


def summary(got):
    """the small record a build request keeps"""
    t = got["total"]
    return {"runs": len(got["runs"]), "phases": got["phases"], "unmetered_runs": len(got["unmetered"]),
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
