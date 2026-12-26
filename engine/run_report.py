#!/usr/bin/env python3
"""engine/run_report.py <build run id | slug> [--root DIR] [--json] [--card] — one build, stage by stage: which model worked, how many
calls, tokens, shell commands and what it cost (Archit 2026-12-23: "inspect every stage's consumption").

--card = the short scorecard every build saves by itself (build_now.py finish → the request's `card`): this build, the last build that
started at the same stage, every attempt on the post, the targets, one verdict and the cost per finished post. No model is asked.

A slug means its latest run. --root reads another checkout (a `git archive` of main) with this code. Sources, all committed by the run:
the usage receipt (studio/model-usage, studio/carousel-usage.json), steps.jsonl, .paid-calls.json and stages.jsonl.

Every figure carries its standing: plain = recorded; "~" = estimated here (a call nobody metered: prompt and reply characters / 4);
"not recorded" is never shown as zero. Claude and Codex run on plans, so their cost is a share of a session, not dollars.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "engine"))
import post_cost  # noqa: E402

STAGES = ("readiness", "market", "selection", "facts", "plan", "slides", "copy", "creative", "layout", "dry", "options", "pick", "art",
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
    if ":" in name and name in runs:                    # one named attempt, not the request's newest
        return name.rsplit(":", 1)[0], runs[name]
    keys = [k for k, r in runs.items() if k.rsplit(":", 1)[0] == name or r.get("slug") == name]
    if keys:
        key = max(keys, key=lambda k: (str(runs[k].get("at", "")), k))
        return key.rsplit(":", 1)[0], runs[key]
    return name, {}


def window(root, name):
    """(after, until) of one named attempt. A parked request retries under its own name (":1", ":2" …) and every attempt's rows carry
    only the request's name, so the receipts' times tell them apart. A bare request name = all of it."""
    post_cost.ROOT = root
    runs, base = post_cost.receipts(), name.rsplit(":", 1)[0]
    if ":" not in name or name not in runs:
        return None, None
    ends = sorted((clock(r["at"]), k) for k, r in runs.items() if k.rsplit(":", 1)[0] == base and r.get("at"))
    i = next((i for i, (_, k) in enumerate(ends) if k == name), None)
    if i is None:
        return None, None
    return ends[i - 1][0] if i else None, ends[i][0] if i + 1 < len(ends) else None


def inside(at, span):
    """does this moment belong to the attempt? A row with no time counts only for a request that never retried"""
    after, until = span
    if after is None and until is None:
        return True
    return bool(at) and (after is None or clock(at) > after) and (until is None or clock(at) <= until)


def rows_of(root, slug, name):
    """the step rows one build wrote; name = a request, or one attempt of it"""
    run, span = name.rsplit(":", 1)[0], window(root, name)
    return [r for r in jsonl(root / "studio/carousels" / str(slug) / "steps.jsonl") if r.get("run") == run and inside(r.get("at"), span)]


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
    span, steps = window(root, name), rows_of(root, slug, name)
    out = {s: {"status": "", "seconds": None, "models": {}} for s in STAGES}

    def cell(stage, model):
        return out.setdefault(stage, {"status": "", "seconds": None, "models": {}})["models"].setdefault(model, blank(model))

    began = span[0].isoformat() if span[0] else req.get("added" if span[1] else "started")      # `started` is the last attempt's
    before = began                                       # the first stage's clock includes GitHub installing the tools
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
            deepseek(cell, m, d, run, began, receipt.get("at"), span, booked(root, slug, name))
        else:
            stage = {"slide": "art", "cover": "options"}.get(role) if model == "seedream" else ROLES.get(role)
            take(cell(stage or f"other: {role or model}", model), m)
            metered.add((stage, model))

    paid = [c for c in post_cost.rj(d / ".paid-calls.json", {}).values() if c.get("req") == run and inside(c.get("at"), span)]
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
            "reconciled": reconcile(name if name.startswith(f"{run}:") else run, root)}


def reconcile(name, root=HERE):
    """one line: what the providers metered for this run against what its stages say they called"""
    run, receipt = find(root, name)
    slug = post_of(run, receipt, root)
    d = root / "studio/carousels" / slug
    span, req = window(root, name), post_cost.rj(root / "studio/schedule/build" / f"{run}.json", {})
    began = span[0].isoformat() if span[0] else req.get("added" if span[1] else "started")
    metered, logged = {}, {}

    def count(book, key, n=1):
        book[key] = book.get(key, 0) + n
    for m in receipt.get("measurements") or []:
        if m.get("model") != "codex-account":
            count(metered, str(m.get("model")), int(m.get("requests") or 0) if m.get("model") == "deepseek" else 1)
        for s in (m.get("per_stage") or []) if m.get("model") == "deepseek" else []:
            count(logged, "deepseek", int(s.get("requests_attempted") or s.get("turns") or 0))
    probed = False                                             # the start-up check asks DeepSeek one ~40-token question
    for r in rows_of(root, slug, name if name.startswith(f"{run}:") else run):
        probed = probed or r.get("step") == "controller:readiness"
        for c in r.get("calls") or []:
            if c.get("usd") == 0:                      # a picture found on disk: nothing was asked
                continue
            model = str(c.get("model") or c.get("provider") or "?").replace("claude-", "")
            count(logged, next((x for x in ("seedream", "seedance") if x in model), model))
    mine = booked(root, slug, name if name.startswith(f"{run}:") else run)
    if mine:                                           # its rows hold every DeepSeek request: nothing to add
        return compared(metered, logged, probed and "start-up" not in {s for s, _ in mine})
    count(logged, "deepseek", sum(1 for c in post_cost.rj(d / ".paid-calls.json", {}).values()
                                  if c.get("req") == run and inside(c.get("at"), span) and c.get("provider") == "deepseek" and str(c.get("step")).startswith("facts")))
    for r in jsonl(d / "stages.jsonl"):
        if r.get("stage") == "slide-build" and r.get("at") and began and receipt.get("at") and clock(began) <= clock(r["at"]) <= clock(receipt["at"]):
            count(logged, "deepseek", int(r.get("calls") or 0))
    return compared(metered, logged, probed)


DEEPSEEK_STEPS = {"facts": "facts", "slides": "slides", "repair": "repair", "start": "readiness"}      # step name up to its first "-"


def booked(root, slug, name):
    """[(step, call)] of the DeepSeek requests this build wrote with everything the provider counted (step_result.deepseek_call). [] for
    a build from before: its facts, slide words and cached input are pieced together from the saved answers and stages.jsonl"""
    return [(r["step"], c) for r in rows_of(root, slug, name) for c in r.get("calls") or []
            if c.get("provider") == "deepseek" and "cache_read" in (c.get("detail") or {})]


def compared(metered, logged, probed):
    out = []
    for k in sorted({k for b in (metered, logged) for k, v in b.items() if v}):
        a, b = metered.get(k, 0), logged.get(k, 0)
        if k == "deepseek" and probed and a == b + 1:
            out.append(f"deepseek {a} = {b} + the start-up check")
            continue
        out.append(f"{k} {a} = {b}" if a == b else f"{k} {a} metered" if k == "seedance" else   # no stage row for the cover loop
                    f"{k} {b} called, not metered" if not a else f"{k} {a} metered, {b} in stage records ✗")
    return " · ".join(out)


def deepseek(cell, m, d, run, start, end, span=(None, None), rows=()):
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
    if rows:                                           # every request has its own row: nothing to work out
        for step, c in rows:
            u = c["detail"]
            give(DEEPSEEK_STEPS.get(step.split("-")[0], step), {"requests": int(c.get("requests") or 1), "cached": int(u.get("cache_read") or 0),
                 "input": int(u.get("input") or 0) + int(u.get("cache_write") or 0), "output": int(u.get("output") or 0)}, 1)
        if any(left.values()):
            give("no step row", dict(left), left["requests"])
        return
    known = set()
    for c in post_cost.rj(d / ".paid-calls.json", {}).values():
        if c.get("req") == run and inside(c.get("at"), span) and c.get("provider") == "deepseek" and str(c.get("step")).startswith("facts"):
            u = c["reply"].get("usage") if isinstance(c.get("reply"), dict) else None
            if u:
                known.add("facts")
                give("facts", {"requests": 1, "input": int(u.get("input_tokens") or 0) + int(u.get("cache_creation_input_tokens") or 0),
                               "cached": int(u.get("cache_read_input_tokens") or 0), "output": int(u.get("output_tokens") or 0)}, 1)
    if start and end and "facts" not in known:           # facts' reply was dropped by a later run: the slide rows tell the two apart
        for r in jsonl(d / "stages.jsonl"):
            if r.get("stage") == "slide-build" and r.get("at") and clock(start) <= clock(r["at"]) <= clock(end):
                give("slides", {"requests": int(r.get("calls") or 0), "input": int(r.get("input") or 0), "cached": 0,
                                "output": int(r.get("output") or 0)}, int(r.get("calls") or 0))
                known.add("slides")
    for r in jsonl(d / "stages.jsonl") if start and end else ():      # a repair's own calls, never the slide words' (2026-12-24)
        if str(r.get("stage", "")).startswith("repair-round") and r.get("at") and clock(start) <= clock(r["at"]) <= clock(end):
            give("repair", {"requests": int(r.get("calls") or 0), "input": int(r.get("input") or 0), "cached": 0,
                            "output": int(r.get("output") or 0)}, int(r.get("calls") or 0))
            known.add("repair")
    if left["requests"]:
        give("facts" if "slides" in known else "slides", dict(left), left["requests"])
    elif any(left.values()) and known:                   # the stage log keeps no cache reads: they belong to the calls it lists
        give("slides" if "slides" in known else "repair" if "repair" in known else "facts", {**left, "requests": 0}, 0)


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


# ── the scorecard (Archit 2026-12-23) ────────────────────────────────────────────────────────────────────────────────────────────
BUYS = ("facts", "plan", "slides", "creative", "options", "art", "loop", "review")      # stages that ask a model or buy a picture or clip
CHECKS = ("readiness", "market")                                                        # run every time, they say nothing about progress
PICTURES = ("seedream", "seedance")
# what one finished carousel may use (ChatGPT's scorecard of 2026-12-23): for the report, nothing stops a run
CARD = (("DeepSeek calls", "deepseek_calls", 5), ("DeepSeek tokens", "deepseek_tokens", 50_000), ("Sol calls", "sol_calls", 2),
        ("Opus calls", "opus_calls", 2), ("Sonnet review calls", "review_calls", 1), ("Claude session %", "claude_pct", 5),
        ("Codex session %", "codex_pct", 3), ("Agent shell commands", "commands", 0),
        # pictures and video on their own lines, so a saving in one provider that turns up in another is seen (Archit, 2026-12-23):
        # two covers and five slide pictures; one half-length clip, or none when code moves the cover
        ("Pictures bought", "pictures", 7), ("Pictures $", "pictures_usd", 0.14), ("Video clips bought", "clips", 1),
        ("Video $", "video_usd", 0.045), ("Total spend $", "usd", 0.20), ("Minutes", "minutes", 15))


def stage_rows(root, slug, run):
    """{stage: [its result each time it ran in this build]} off the controller's own rows"""
    out = {}
    for r in rows_of(root, slug, run):
        if str(r.get("step", "")).startswith("controller:"):
            out.setdefault(r["step"].split(":", 1)[1], []).append(r.get("status") or "")
    return out


def labels(rows, spent=(), waiting=False):
    """every stage in one word, so work that did not happen never reads as a free success:
    fresh · repaired (failed, then passed in the same build) · reused (finished by an earlier build) · failed · waiting · not reached.
    No rows at all: the old planner path, which keeps no result per stage → unknown."""
    if not rows:
        return dict.fromkeys(STAGES, "unknown")
    last = max(STAGES.index(s) for s in rows if s in STAGES)
    out = {}
    for i, s in enumerate(STAGES):
        got = rows.get(s)
        if not got and s == "dry":                                  # the trial render runs only where its switch is on
            continue
        if not got:
            out[s] = "reused" if i < last else "not reached"        # the controller writes no row for a stage it took as finished
        elif got[-1] in ("parked", "waiting"):
            out[s] = "waiting"
        elif got[-1] not in ("done", "skipped"):
            out[s] = "failed"
        elif all(x == "skipped" for x in got):
            out[s] = "reused"
        elif s in BUYS and s not in spent:                          # it ran, but the answer, pictures or clip were already there
            out[s] = "reused"
        else:
            out[s] = "repaired" if "failed" in got else "fresh"
    if waiting and out["pick"] != "failed":
        out["pick"] = "waiting"
        for s in STAGES[STAGES.index("pick") + 1:]:
            out[s] = "not reached"
    return out


def steered(receipt, rows):
    """an agent ran this build and nobody metered its own session: its Sol tokens and commands are unknown, not zero"""
    ms = [m for m in receipt.get("measurements") or [] if m.get("model") != "codex-account"]
    agents = any(m.get("per_stage") for m in ms if m.get("model") == "deepseek")
    return (agents or not rows) and not any(m.get("model") == "sol" and m.get("role") == "planner" for m in ms)


def total_or_none(values):
    """None (unknown) as soon as one part is unknown"""
    values = list(values)
    return None if any(v is None for v in values) else round(sum(values), 4)


def measure(run, root=HERE, got=None):
    """one build as the card's figures; None = nobody recorded it"""
    got = got or report(run, root)
    req = post_cost.rj(root / "studio/schedule/build" / f"{got['run']}.json", {})
    name = run if run.startswith(f"{got['run']}:") else got["run"]
    rows = stage_rows(root, got["slug"], name)
    pairs = [(n, r) for n, s in got["stages"].items() for r in s["models"].values()]
    models = [r for _, r in pairs]
    spent = {n for n, r in pairs if r["model"] not in PICTURES or r["usd"] != 0}
    dark = steered(find(root, name)[1], stage_rows(root, got["slug"], got["run"]))
    seen = got["receipt"]
    pick = lambda f: [r for r in models if f(r)]  # noqa: E731
    deep, sol = pick(lambda r: r["model"] == "deepseek"), pick(lambda r: r["model"] == "sol")
    claude = pick(lambda r: r["model"] in post_cost.CLAUDE)
    n = lambda rs, k: sum(r[k] or 0 for r in rs)  # noqa: E731
    tok = lambda rs: total_or_none(None if r["standing"] == "not recorded" else r["input"] + r["cached"] + r["output"] for r in rs)  # noqa: E731
    minutes = None
    if req.get("started") and req.get("finished") and window(root, name)[1] is None:      # the request keeps only its last attempt's end
        minutes = round((clock(req["finished"]) - clock(req["started"])).total_seconds() / 60, 1)
    use = {"deepseek_calls": n(deep, "requests"), "deepseek_tokens": tok(deep), "sol_calls": n(sol, "calls") or (None if dark else 0),
           "opus_calls": n([r for r in claude if r["model"] == "opus"], "calls"),
           "review_calls": sum(r["calls"] for s, r in pairs if s == "review"),
           "claude_pct": total_or_none(r["session_pct"] for r in claude), "codex_pct": got["codex_session_pct"] if sol or dark else 0,
           "commands": n([r for r in models if r["model"] not in PICTURES], "commands") or (None if dark else 0),
           **{k: v for name, many, usd in (("seedream", "pictures", "pictures_usd"), ("seedance", "clips", "video_usd"))
              for k, v in ((many, n(pick(lambda r: r["model"] == name and r["usd"] != 0), "calls")),  # noqa: B023
                           (usd, round(n(pick(lambda r: r["model"] == name), "usd"), 4)))},  # noqa: B023
           "usd": round(n(models, "usd"), 4)}
    floor = ["sol_calls", "commands"] if dark else []
    lost = re.search(r"deepseek (\d+) called, not metered", got["reconciled"] or "")
    if lost:                                           # the stages called it, the receipt has no reading: unknown, not free
        use.update(deepseek_calls=int(lost[1]), deepseek_tokens=None)
        floor.append("usd")
    if not seen:                                       # no receipt: the build died or never saved its usage
        use = dict.fromkeys(use, None)
    words = labels(rows, spent if seen else BUYS, req.get("verdict") == "CHOOSE")
    fresh = [s for s in rows if s in STAGES and s not in CHECKS and words[s] in ("fresh", "repaired", "failed")]
    per = {s: {"tokens": tok([r for r in got["stages"][s]["models"].values() if r["model"] not in PICTURES]),
               "usd": round(n(got["stages"][s]["models"].values(), "usd"), 4)} for s in fresh}
    return {"run": got["run"], "slug": got["slug"], "status": got["status"] or req.get("status") or "no result",
            "stopped": next((s for s, w in words.items() if w in ("failed", "waiting")), ""), "stages": words, "began": next((s for s in STAGES if s in fresh), ""),
            "reach": max((STAGES.index(s) + 1 for s, w in words.items() if w in ("fresh", "repaired", "reused")), default=0),
            "first_pass": [sum(rows[s][0] in ("done", "skipped") for s in fresh), len(fresh)],
            "use": {**use, "minutes": minutes}, "floor": floor, "per": per if seen else {}}


def comparable(card, root=HERE, look=15):
    """the last earlier build of the same edition that started at the same stage: a resumed build is never held against a whole one"""
    import step_result
    if not card["began"]:
        return None
    post_cost.ROOT = root
    runs = {k.rsplit(":", 1)[0]: r for k, r in post_cost.receipts().items()}
    order = lambda run: str(post_cost.rj(root / "studio/schedule/build" / f"{run}.json", {}).get("started") or "")  # noqa: E731
    mine, kind = order(card["run"]), step_result.edition(card["slug"])
    earlier = [(order(k), k, r) for k, r in runs.items() if step_result.edition(str(r.get("slug") or "")) == kind]
    for _, k, r in sorted((x for x in earlier if x[0] and (not mine or x[0] < mine)), key=lambda x: x[:2], reverse=True)[:look]:
        if k != card["run"] and stage_rows(root, post_of(k, r, root), k):
            old = measure(k, root)
            if old["began"] == card["began"]:
                return old
    return None


def verdict(now, old):
    """(word, why). Money and tokens are compared only over the stages BOTH builds really ran: stopping early or reusing pictures is
    not a saving."""
    if not now["began"]:
        return "Inconclusive", "this build left no result for any step"
    if not old:
        return "Inconclusive", "no earlier build of this edition started at the same stage"
    asked = lambda x, s: x["per"][s]["tokens"] != 0 or x["per"][s]["usd"]  # noqa: E731 — held before its call: no price
    both = [s for s in now["per"] if s in old["per"] and s in BUYS and asked(now, s) and asked(old, s)]
    ratio = []
    for k in ("tokens", "usd"):
        a, b = (total_or_none(x["per"][s][k] for s in both) for x in (now, old))
        if a is None or b is None:
            ratio.append(None)
        elif max(a, b) > 0:
            ratio.append(1.0 if a == b else a / b if b else 99.0)
    known = bool(ratio) and None not in ratio
    dearer, cheaper = known and max(ratio) > 1.1, known and min(ratio) < 0.9 and max(ratio) <= 1.1
    cost = "cost unknown" if not known else "dearer" if dearer else "cheaper" if cheaper else "about the same cost"
    why = f"{cost} over the {len(both)} paid step(s) both ran" if both else "no paid step ran in both, so cost can't be compared"
    step = now["reach"] - old["reach"]
    if step > 0:
        return ("Inconclusive" if dearer else "Improved"), f"got {step} step(s) further, {why}"
    if step < 0:
        return ("Inconclusive" if cheaper else "Regressed"), f"stopped {-step} step(s) earlier, {why}"
    word = "Inconclusive" if not known else "Regressed" if dearer else "Improved" if cheaper else "Unchanged"
    return word, f"got equally far, {why}"


def whole_post(slug, root=HERE):
    """every attempt on the post under the card's own names; `unknown` = what nobody read"""
    post_cost.ROOT = root
    got = post_cost.cost(slug)
    t, none = got["total"], post_cost.empty()
    part = lambda k: t.get(k, none)  # noqa: E731
    missing = max(0, got["steps"].get("codex", [0, 0])[0] - part("sol")["calls"])
    minutes, dark, unread, receipts, timed = 0.0, 0, 0, post_cost.receipts(), set()
    for x in got["runs"]:
        run = x["run"].rsplit(":", 1)[0]
        blind = steered(receipts.get(x["run"], {}), stage_rows(root, post_of(run, x, root), run))
        dark += blind
        if x["usage"].get("codex", none)["not_read"] and (blind or x["usage"].get("sol", none)["calls"]):    # no Sol, nothing to read
            unread += 1
        r = post_cost.rj(root / "studio/schedule/build" / f"{run}.json", {})
        if r.get("started") and r.get("finished") and run not in timed:     # one request's clock once, however many attempts (E-247)
            timed.add(run)
            minutes += (clock(r["finished"]) - clock(r["started"])).total_seconds() / 60
    use = {"deepseek_calls": part("deepseek")["requests"], "deepseek_tokens": part("deepseek")["tokens"], "sol_calls": part("sol")["calls"] + missing,
           "opus_calls": part("opus")["calls"], "review_calls": part("review")["calls"], "claude_pct": round(part("claude")["session_pct"], 1),
           "codex_pct": round(part("codex")["session_pct"], 1),
           "commands": sum(part(k)["commands"] for k in ("agents", "claude", "codex")),
           "pictures": part("seedream")["calls"], "pictures_usd": round(part("seedream")["usd"], 4), "clips": part("seedance")["calls"],
           "video_usd": round(part("seedance")["usd"], 4), "usd": round(post_cost.dollars(t), 4),
           "minutes": round(minutes, 1)}
    unknown = [f"{n} {what}" for n, what in ((dark, "build(s) steered by an agent whose own tokens and commands"), (unread, "build(s) whose Codex share"),
                                            (part("claude")["not_read"], "Claude call(s) whose session share"),
                                            (missing, "Sol call(s) whose tokens"), (len(got["unmetered"]), "whole build(s) whose usage")) if n]
    return {"attempts": len(got["runs"]) + len(got["unmetered"]), "tests": got["test_runs"], "finished": got["finished"], "outcome": got["outcome"],
            "slugs": sorted({post_of(x["run"].rsplit(":", 1)[0], x, root) for x in got["runs"]}), "use": use, "unknown": unknown,
            "floor": [k for k, gap in (("codex_pct", unread), ("claude_pct", part("claude")["not_read"]), ("sol_calls", dark), ("commands", dark)) if gap]
            + (list(use) if got["unmetered"] else [])}


def card(name, root=HERE, days=7):
    now = measure(name, root)
    old = comparable(now, root)
    word, why = verdict(now, old)
    req = post_cost.rj(root / "studio/schedule/build" / f"{now['run']}.json", {})
    from datetime import timedelta
    # the receipt is written a moment after `finished`: this build's own spend belongs in the price
    end = max([clock(x) for x in (req.get("finished"), req.get("started"), find(root, now["run"])[1].get("at")) if x]
              or [datetime.now().astimezone()])
    price = post_cost.per_finished(since=(end - timedelta(days=days)).isoformat(), until=end.isoformat())
    return {"build": now, "previous": old, "post": whole_post(now["slug"], root), "verdict": word, "why": why,
            "per_finished": {"days": days, **{k: price[k] for k in ("finished", "needs_repair", "started", "usd", "usd_per_finished", "claude_pct_per_finished")}},
            "targets": {k: v for _, k, v in CARD}}


def figure(x, key):
    v = x["use"][key]
    if v is None:
        return "not recorded"
    return ("at least " if key in x["floor"] else "") + (f"{v:.3f}" if key.endswith("usd") else f"{v:g}" if isinstance(v, float) else f"{v:,}")


def card_lines(c):
    b, o, p = c["build"], c["previous"], c["post"]
    counts = lambda x: ", ".join(f"{sum(v == w for s, v in x['stages'].items() if s not in CHECKS)} {w}" for w in  # noqa: E731
                                 ("fresh", "repaired", "reused", "waiting", "failed", "not reached", "unknown") if w in x["stages"].values())
    out = [f"Scorecard {b['slug']} · {b['run']} · {b['status']}" + (f" at {b['stopped']}" if b["stopped"] else ""), "",
           f"| | This build | {'Last comparable: ' + o['run'][6:21] if o else 'No comparable build'} | All {p['attempts']} attempts on the post | Target for a finished post |",
           "|---|---|---|---|---|",
           f"| Steps | {counts(b)} | {counts(o) if o else '—'} | {p['outcome'] or 'not finished'} | all |",
           f"| Passed first time | {b['first_pass'][0]} of {b['first_pass'][1]} steps run | "
           + (f"{o['first_pass'][0]} of {o['first_pass'][1]}" if o else "—") + " | — | ≥ 85 % |"]
    for label, key, most in CARD:
        over = " ✗ over" if p["use"][key] > most else ""
        out.append(f"| {label} | {figure(b, key)} | {figure(o, key) if o else '—'} | {figure(p, key)}{over} | {most:,} |")
    out += ["", f"Verdict: {c['verdict']} ({c['why']})."]
    for w in ("fresh", "repaired", "reused", "failed", "waiting"):
        names = [s for s, x in b["stages"].items() if x == w and s not in CHECKS]
        if names:
            out.append(f"  {w}: {', '.join(names)}" + (" (finished or bought by an earlier build, not free)" if w == "reused" else ""))
    if "unknown" in b["stages"].values():
        out.append("  steps unknown: this build left no result per step")
    if len(p["slugs"]) > 1:
        out.append(f"  the post counts {' + '.join(p['slugs'])}")
    if p["unknown"]:
        out.append(f"  not recorded on this post: {', '.join(p['unknown'])}")
    f = c["per_finished"]
    head = f"Cost per finished post, last {f['days']} days, failed posts included: "
    u = f["usd"]
    out.append(head + (f"${f['usd_per_finished']:.2f} and {f['claude_pct_per_finished']:g} % of a Claude session ({f['finished']} of {f['started']} posts publishable)"
                       if f["finished"] else f"none of {f['started']} publishable, ${u['finished'] + u['unfinished']:.2f} spent") + f"; {f['needs_repair']} more done but needing repair, not counted" * bool(f["needs_repair"]) + f"; tests apart ${u['tests']:.2f}")
    return out


def main(argv):
    root = HERE
    args = [a for a in argv[1:] if a not in ("--json", "--card")]
    if "--root" in args:
        i = args.index("--root")
        root = Path(args[i + 1]).resolve()
        del args[i:i + 2]
    if len(args) != 1:
        sys.exit(__doc__)
    if "--card" in argv:
        got = card(args[0], root)
        print(json.dumps(got, indent=1) if "--json" in argv else "\n".join(card_lines(got)))
        return
    got = report(args[0], root)
    print(json.dumps(got, indent=1) if "--json" in argv else "\n".join(lines(got)))


if __name__ == "__main__":
    main(sys.argv)
