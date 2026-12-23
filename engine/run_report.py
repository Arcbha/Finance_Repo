#!/usr/bin/env python3
"""engine/run_report.py <build run id | slug> [--root DIR] [--json] — one build, stage by stage: which model worked, how many calls,
tokens, shell commands and what it cost (Archit 2026-12-23: "inspect every stage's consumption").

A slug means its latest run. --root reads another checkout (a `git archive` of main) with this code. Sources, all committed by the run:
the usage receipt (studio/model-usage, studio/carousel-usage.json), steps.jsonl, .paid-calls.json and stages.jsonl.

Every figure carries its standing: plain = recorded; "~" = estimated here (a call nobody metered: prompt and reply characters / 4);
"not recorded" is never shown as zero. Claude and Codex run on plans, so their cost is a share of a session, not dollars.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "engine"))
import post_cost  # noqa: E402

STAGES = ("readiness", "market", "selection", "facts", "plan", "slides", "copy", "creative", "layout", "options", "pick", "art",
          "render", "loop", "review", "certify", "done")
ROLES = {"creative-director": "creative", "poster-artist": "creative", "cold-reader": "review", "editorial-review": "review",
         "editorial-coordinator": "plan", "cover-motion": "loop", "coordinator": "plan"}
CODEX = post_cost.CODEX
PROVIDER = {"sol": "sol", "claude-opus": "opus", "claude-sonnet": "sonnet"}


def jsonl(path):
    try:
        return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
    except (OSError, ValueError):
        return []


def clock(text):
    return datetime.fromisoformat(str(text).replace("Z", "+00:00"))


def blank(model):
    return {"model": model, "calls": 0, "requests": 0, "input": 0, "cached": 0, "output": 0, "commands": None, "session_pct": None,
            "usd": None, "standing": "recorded", "notes": []}


def take(row, m):
    """one receipt measurement → the row"""
    att = m.get("attempt") or {}
    d = m.get("detail") or att
    row["calls"] += 1
    row["requests"] += int(m.get("requests") or att.get("requests") or att.get("turns") or 1)
    if any(d.get(k) for k in post_cost.SPLIT):
        row["input"] += int(d.get("input") or 0) + int(d.get("cache_write") or 0)
        row["cached"] += int(d.get("cache_read") or 0)
        row["output"] += int(d.get("output") or 0)
    else:
        row["input"] += int(m.get("tokens") or 0)
    if att.get("tool_calls") is not None or att.get("turns") == 1:      # one turn: the answer, no tool was opened
        row["commands"] = (row["commands"] or 0) + int(att.get("tool_calls") or 0)
    if m.get("session_pct") is not None:
        row["session_pct"] = (row["session_pct"] or 0) + float(m["session_pct"])
    if m.get("spend") is not None:
        row["usd"] = (row["usd"] or 0) + float(m["spend"])


def plan_prompt(root, slug):
    """characters of the plan call's prompt, rebuilt by that checkout's own code; None when it can't be"""
    import subprocess
    code = ("import sys; sys.path.insert(0, 'engine'); import editorial_coordinator as e; r = e.prompt_for(sys.argv[1]); "
            "print(len(r if isinstance(r, str) else ''.join(map(str, r))))")
    got = subprocess.run([sys.executable, "-c", code, slug], cwd=root, capture_output=True, text=True, timeout=60)
    return int(got.stdout.split()[-1]) if got.returncode == 0 and got.stdout.split() else None


def find(root, name):
    post_cost.ROOT = root
    runs = post_cost.receipts()
    keys = [k for k, r in runs.items() if k.rsplit(":", 1)[0] == name or r.get("slug") == name]
    if keys:
        key = max(keys, key=lambda k: (str(runs[k].get("at", "")), k))
        return key.rsplit(":", 1)[0], runs[key]
    return name, {}


def post_of(run, receipt, root):
    """the post whose folder holds this run's rows. The receipt names the family (a "-v9" rehearsal is filed under its edition), so
    the request's own slug comes first: rehearsal 1 of 2026-12-23 read "0 in stage records" with every row present"""
    asked = post_cost.rj(root / "studio/schedule/build" / f"{run}.json", {}).get("slug")
    return asked or receipt.get("slug") or ""


def report(name, root=HERE):
    run, receipt = find(root, name)
    req = post_cost.rj(root / "studio/schedule/build" / f"{run}.json", {})
    slug = post_of(run, receipt, root) or name
    d = root / "studio/carousels" / slug
    steps = [r for r in jsonl(d / "steps.jsonl") if r.get("run") == run]
    out = {s: {"status": "", "seconds": None, "models": {}} for s in STAGES}

    def cell(stage, model):
        return out.setdefault(stage, {"status": "", "seconds": None, "models": {}})["models"].setdefault(model, blank(model))

    before = req.get("started")                          # the first stage's clock includes GitHub installing the tools
    for r in steps:
        if r["step"].startswith("controller:"):
            s = out.setdefault(r["step"].split(":", 1)[1], {"status": "", "seconds": None, "models": {}})
            s["status"], s["error"] = r.get("status", ""), r.get("error", "")
            if before:
                s["seconds"] = (s["seconds"] or 0) + max(0, int((clock(r["at"]) - clock(before)).total_seconds()))
            before = r["at"]

    codex_pct, codex_unread, metered = None, 0, set()
    for m in receipt.get("measurements") or []:
        model, role = str(m.get("model")), m.get("role") or ""
        if model == "codex-account":
            if m.get("reading") == "measured" and m.get("session_pct") is not None:
                codex_pct = (codex_pct or 0) + float(m["session_pct"])
            else:
                codex_unread += 1
        elif model == "deepseek":
            deepseek(cell, m, d, run, req.get("started"), receipt.get("at"))
        else:
            stage = {"slide": "art", "cover": "options"}.get(role) if model == "seedream" else ROLES.get(role)
            take(cell(stage or f"other: {role or model}", model), m)
            metered.add((stage, model))

    paid = [c for c in post_cost.rj(d / ".paid-calls.json", {}).values() if c.get("req") == run]
    made = {}                                          # calls the step rows know: (stage, model) → count
    for r in steps:
        if not r["step"].startswith("controller:"):
            for c in r.get("calls") or []:
                model = str(c.get("model") or c.get("provider") or "?").replace("claude-", "")
                if model != "deepseek" and not any(x in model for x in ("seedream", "seedance")):
                    made.setdefault((ROLES.get(c.get("role"), r["step"]), model), []).append(c)
    for (stage, model), calls in made.items():
        if (stage, model) in metered:
            continue
        row = cell(stage, model)
        row["calls"], row["requests"] = len(calls), len(calls)
        tok = [int(c.get("tokens") or 0) for c in calls]
        if all(tok):
            row["input"] = sum(tok)
            continue
        row["standing"] = "estimated"
        replies = [len(str(c.get("reply") or "")) for c in paid if c["step"] == stage and PROVIDER.get(c["provider"]) == model]
        prompt = plan_prompt(root, slug) if stage == "plan" else None
        if prompt is None:
            row["standing"] = "not recorded"
            continue
        row["input"], row["output"] = len(calls) * prompt // 4, sum(replies) // 4
        row["notes"].append("tokens not metered: prompt and reply characters / 4, without the CLI's own instructions or thinking")
        if model in CODEX:
            row["commands"] = 0                        # the plan call runs without tools
    return {"run": run, "slug": slug, "status": receipt.get("status") or req.get("status"), "stages": out,
            "codex_session_pct": codex_pct, "codex_unread": codex_unread, "receipt": bool(receipt),
            "reconciled": reconcile(run, root)}


def reconcile(name, root=HERE):
    """one line: what the providers metered for this run against what its stages say they called"""
    run, receipt = find(root, name)
    slug = post_of(run, receipt, root)
    d = root / "studio/carousels" / slug
    began = post_cost.rj(root / "studio/schedule/build" / f"{run}.json", {}).get("started")
    metered, logged = {}, {}

    def count(book, key, n=1):
        book[key] = book.get(key, 0) + n
    for m in receipt.get("measurements") or []:
        if m.get("model") != "codex-account":
            count(metered, str(m.get("model")), int(m.get("requests") or 0) if m.get("model") == "deepseek" else 1)
        for s in (m.get("per_stage") or []) if m.get("model") == "deepseek" else []:
            count(logged, "deepseek", int(s.get("requests_attempted") or s.get("turns") or 0))
    probed = False                                             # the start-up check asks DeepSeek one ~40-token question
    for r in jsonl(d / "steps.jsonl"):
        if r.get("run") == run:
            probed = probed or r.get("step") == "controller:readiness"
            for c in r.get("calls") or []:
                if c.get("usd") == 0:                      # a picture found on disk: nothing was asked
                    continue
                model = str(c.get("model") or c.get("provider") or "?").replace("claude-", "")
                count(logged, next((x for x in ("seedream", "seedance") if x in model), model))
    count(logged, "deepseek", sum(1 for c in post_cost.rj(d / ".paid-calls.json", {}).values()
                                  if c.get("req") == run and c.get("provider") == "deepseek" and str(c.get("step")).startswith("facts")))
    for r in jsonl(d / "stages.jsonl"):
        if r.get("stage") == "slide-build" and began and receipt.get("at") and clock(began) <= clock(r["at"]) <= clock(receipt["at"]):
            count(logged, "deepseek", int(r.get("calls") or 0))
    out = []
    for k in sorted({k for b in (metered, logged) for k, v in b.items() if v}):
        a, b = metered.get(k, 0), logged.get(k, 0)
        if k == "deepseek" and probed and a == b + 1:
            out.append(f"deepseek {a} = {b} + the start-up check")
            continue
        out.append(f"{k} {a} = {b}" if a == b else f"{k} {a} metered" if k == "seedance" else   # no stage row for the cover loop
                    f"{k} {b} called, not metered" if not a else f"{k} {a} metered, {b} in stage records ✗")
    return " · ".join(out)


def deepseek(cell, m, d, run, start, end):
    """the receipt has one DeepSeek row for the whole run: tool-using workers are read off per_stage, facts off its kept reply,
    the slide words off stages.jsonl. What is left goes to the stage whose own record is missing."""
    import edition_budget
    keys = ("input", "cached", "output")
    detail = m.get("detail") or {}
    left = {"requests": int(m.get("requests") or 0), "input": int(detail.get("input") or 0) + int(detail.get("cache_write") or 0),
            "cached": int(detail.get("cache_read") or 0), "output": int(detail.get("output") or 0)}
    price = dict(zip(keys, (edition_budget.PRICE[k] for k in ("input", "cache_read", "output"))))

    def give(stage, got, calls, commands=0):
        row = cell(stage, "deepseek")
        row["calls"] += calls
        for k in left:
            row[k] += got[k]
            left[k] = max(0, left[k] - got[k])
        row["commands"] = (row["commands"] or 0) + commands
        row["usd"] = (row["usd"] or 0) + sum(got[k] * price[k] for k in keys) / 1e6
    for s in m.get("per_stage") or []:
        if isinstance(s, dict):
            give(f"worker: {s.get('stage') or '?'}", {"requests": int(s.get("requests_attempted") or s.get("turns") or 0),
                 "input": int(s.get("input") or 0), "cached": int(s.get("cache_read") or 0), "output": int(s.get("output") or 0)},
                 1, int(s.get("tools") or 0))
    known = set()
    for c in post_cost.rj(d / ".paid-calls.json", {}).values():
        if c.get("req") == run and c.get("provider") == "deepseek" and str(c.get("step")).startswith("facts"):
            u = c["reply"].get("usage") if isinstance(c.get("reply"), dict) else None
            if u:
                known.add("facts")
                give("facts", {"requests": 1, "input": int(u.get("input_tokens") or 0) + int(u.get("cache_creation_input_tokens") or 0),
                               "cached": int(u.get("cache_read_input_tokens") or 0), "output": int(u.get("output_tokens") or 0)}, 1)
    if start and end and "facts" not in known:           # facts' reply was dropped by a later run: the slide rows tell the two apart
        for r in jsonl(d / "stages.jsonl"):
            if r.get("stage") == "slide-build" and clock(start) <= clock(r["at"]) <= clock(end):
                give("slides", {"requests": int(r.get("calls") or 0), "input": int(r.get("input") or 0), "cached": 0,
                                "output": int(r.get("output") or 0)}, int(r.get("calls") or 0))
                known.add("slides")
    if left["requests"]:
        give("facts" if "slides" in known else "slides", dict(left), left["requests"])


def num(v, est=False):
    return ("~" if est else "") + f"{v:,}"


def lines(got):
    out = [f"{got['run']} · {got['status'] or 'no receipt yet'}", "",
           "| Stage | Result | Time | Model | Calls | Requests | New input | Cached | Output | Shell / tool calls | Cost |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, s in got["stages"].items():
        if not s["status"] and not s["models"]:
            continue
        t = f"{s['seconds'] // 60}m {s['seconds'] % 60:02d}s" if s["seconds"] is not None else "—"
        label = f"tool set-up + {name}" if name == STAGES[0] else name
        head = f"| {label} | {s['status'] or '—'} | {t} |"
        if not s["models"]:
            out.append(f"{head} code only | 0 | 0 | 0 | 0 | 0 | 0 | none |")
        for r in s["models"].values():
            e, gone = r["standing"] == "estimated", r["standing"] == "not recorded"
            tok = ["not recorded"] * 3 if gone else [num(r[k], e) for k in ("input", "cached", "output")]
            cost = " + ".join(x for x in (f"${r['usd']:.4f}" if r["usd"] is not None else "",
                                          f"{r['session_pct']:.1f} % of a Claude session" if r["session_pct"] is not None else "") if x)
            cmd = "not recorded" if r["commands"] is None and r["model"] not in ("seedream", "seedance") else str(r["commands"] or 0)
            out.append(f"{head} {r['model']} | {r['calls']} | {r['requests']} | {' | '.join(tok)} | {cmd} | {cost or 'not recorded'} |")
    out.append("")
    rows = [r for s in got["stages"].values() for r in s["models"].values()]
    out.append(f"Dollars: ${sum(r['usd'] or 0 for r in rows):.4f} · Claude: {sum(r['session_pct'] or 0 for r in rows):.1f} % of a session"
               f" · Codex: " + (f"{got['codex_session_pct']:.1f} % of a session" if got["codex_session_pct"] is not None else "not recorded"))
    big = sorted(((r["input"] + r["cached"] + r["output"], n, r["model"], r["standing"]) for n, s in got["stages"].items()
                  for r in s["models"].values() if r["model"] not in ("seedream", "seedance")), reverse=True)[:3]
    if big:
        out.append("Most model tokens: " + " · ".join(f"{n} ({m}) {num(t, st == 'estimated')}" for t, n, m, st in big))
    if any(r["standing"] == "estimated" for r in rows):
        out.append("~ = estimated: nobody metered that call; prompt and reply characters / 4, a floor.")
    if got.get("reconciled"):
        out.append(f"Provider requests against stage records: {got['reconciled']}")
    if not got["receipt"]:
        out.append("No receipt: the run is still going, or never saved its usage.")
    return out


def main(argv):
    root = HERE
    args = [a for a in argv[1:] if a != "--json"]
    if "--root" in args:
        i = args.index("--root")
        root = Path(args[i + 1]).resolve()
        del args[i:i + 2]
    if len(args) != 1:
        sys.exit(__doc__)
    got = report(args[0], root)
    print(json.dumps(got, indent=1) if "--json" in argv else "\n".join(lines(got)))


if __name__ == "__main__":
    main(sys.argv)
