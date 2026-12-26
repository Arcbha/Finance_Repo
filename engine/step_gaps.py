#!/usr/bin/env python3
"""engine/step_gaps.py <build run id | slug> [--root DIR] [--json] — what the providers metered against the step rows, token by token:
every receipt measurement with no matching row in steps.jsonl, and why (A1-20261225, "step rows miss model calls that the receipts count").

A slug = every build of that post. Receipts stay the only source for totals and dollars; nothing here is added to them. No model is asked.
A gap whose reason starts with "unexplained" is the one to look at: every other reason names a call that is known and where it was seen.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "engine"))
import post_cost  # noqa: E402
import run_report  # noqa: E402

MEDIA = ("seedream", "seedance", "codex-account")
KINDS = ("requests", "input", "cached", "output")
SAID = re.compile(r"1 DeepSeek call \((\d+) in, (\d+) out\)")                 # fact_pack.py's own line, kept when the stage failed


def usage_of(call, left):
    """a DeepSeek step-row call as {requests, input, cached, output}. A row with only a total (the flow chart's words) takes it from what
    is left, kind by kind: the sum is right, the split is the receipt's to tell"""
    d = call.get("detail") or {}
    if not d and call.get("tokens"):
        got, n = {"requests": int(call.get("requests") or 1)}, int(call["tokens"])
        for k in ("cached", "output", "input"):
            got[k] = min(n, left[k])
            n -= got[k]
        return {**got, "input": got["input"] + n}
    return {"requests": int(call.get("requests") or 1), "input": int(d.get("input") or 0) + int(d.get("cache_write") or 0),
            "cached": int(d.get("cache_read") or 0), "output": int(d.get("output") or 0)}


def paired(metered, rows):
    """Claude and Codex: one measurement is one call. → [(measurement, reason)] for those no row matches by its tokens"""
    left, out = list(rows), []
    for m in metered:
        same = next((c for c in left if c.get("tokens") == m["tokens"]), None)
        if same is not None:
            left.remove(same)
        else:
            out.append(m)
    said = []
    for m in out:
        blank = next((c for c in left if not c.get("tokens")), None)
        if blank is not None:
            left.remove(blank)
            said.append((m, f"its {blank.get('role') or 'step'} row was written without tokens"))
        elif m.get("role") == "planner":
            said.append((m, "an agent steered this build: its own session writes no step row"))
        else:
            said.append((m, "unexplained: no step row for this call"))
    return said


def workers(m, rows, saved, stages, ran, broke, errors):
    """DeepSeek: the receipt has one measurement for the whole build. What its rows hold is taken off, then every other record that names
    a call, then what those records leave out. → [(tokens, requests, reason)]"""
    d = m.get("detail") or {}
    left = {"requests": int(m.get("requests") or 0), "input": int(d.get("input") or 0) + int(d.get("cache_write") or 0),
            "cached": int(d.get("cache_read") or 0), "output": int(d.get("output") or 0)}
    out, seen, loose = [], set(), False          # loose: a record without the cached input was used, so cached input is left over

    def off(got):
        """take a record off what is left; False when the receipt has no room for it (it belongs to another build)"""
        if any(got[k] > left[k] for k in KINDS):
            return False
        for k in KINDS:
            left[k] -= got[k]
        return True

    def name(got, reason):
        if off(got):
            out.append((got["input"] + got["cached"] + got["output"], got["requests"], reason))
            return True
        return False
    whole = [x for x in rows if not x[1].get("detail")]
    for step, c in [x for x in rows if x[1].get("detail")]:
        if off(usage_of(c, left)):
            seen.add(step.split("-")[0])
            loose = loose or "cache_read" not in c["detail"]
    for s in m.get("per_stage") or []:
        if isinstance(s, dict):
            name({"requests": int(s.get("requests_attempted") or s.get("turns") or 0), "input": int(s.get("input") or 0),
                  "cached": int(s.get("cache_read") or 0), "output": int(s.get("output") or 0)},
                 f"worker stage {s.get('stage') or '?'}: kept in the receipt and stages.jsonl, no step row")
    for step, c in whole:                        # after the records that know their split
        if off(usage_of(c, left)):
            seen.add(step.split("-")[0])
    for c in saved:
        step = str(c.get("step"))
        reply = c.get("reply") or c.get("refused_reply")
        u = reply.get("usage") if isinstance(reply, dict) else None
        if u and step.startswith("facts") and "facts" not in seen and name(
                {"requests": 1, "input": int(u.get("input_tokens") or 0) + int(u.get("cache_creation_input_tokens") or 0),
                 "cached": int(u.get("cache_read_input_tokens") or 0), "output": int(u.get("output_tokens") or 0)},
                f"{step}: the stage wrote no step row (seen in its saved answer)"):
            seen.add("facts-saved")
    if "slides" not in seen:
        for r in stages:
            if r.get("stage") == "slide-build" and int(r.get("calls") or 0) and name(
                    {"requests": int(r["calls"]), "input": int(r.get("input") or 0), "cached": 0, "output": int(r.get("output") or 0)},
                    "slide words: the stage wrote no step row (seen in stages.jsonl)"):
                loose = True
    if not {"facts", "facts-saved"} & seen:
        for e in errors:
            if (x := SAID.search(e)) and name({"requests": 1, "input": int(x[1]), "cached": 0, "output": int(x[2])},
                                              "facts: the stage failed and wrote no step row (seen in its error line)"):
                loose = True
                seen.add("facts-saved")
    new = left["input"] + left["output"]
    if left["requests"] == 1 and ("readiness" in ran or not ran) and "start" not in seen and 0 < new <= 60 and (loose or not left["cached"]):
        name({**left, "cached": 0}, "the start-up question, asked before the first stage")
    if left["cached"] and loose and not (left["requests"] or left["input"] or left["output"]):
        name(dict(left), "cached input of the calls above and of the repairs, which those records leave out")
    if left["requests"] in (1, 2) and "facts" in ran and not {"facts", "facts-saved"} & seen:
        name(dict(left), "facts: no step row and its saved answer was replaced by a later build"
             + (", with the start-up question" if left["requests"] == 2 else "") + (", and cached input of the other calls" if loose and left["cached"] else ""))
    if left["requests"] and "slides" in broke and "slides" not in seen:
        name(dict(left), "slide words: the stage crashed before it wrote any record")
    if any(left.values()):
        name(dict(left), "unexplained: no record names this call")
    return out


def gaps(key, receipt, root=HERE):
    """one build → {run, slug, receipt tokens, tokens in step rows, gaps: [{model, tokens, requests, reason}]}"""
    run = key.rsplit(":", 1)[0]
    slug = run_report.post_of(run, receipt, root)
    d, span = root / "studio/carousels" / slug, run_report.window(root, key)
    if (root / "studio/flowviz" / slug).is_dir():                       # the daily flow chart keeps its rows in its own folder
        d = root / "studio/flowviz" / slug
    rows = [r for r in run_report.jsonl(d / "steps.jsonl") if r.get("run") == run and run_report.inside(r.get("at"), span)]
    calls = [(r["step"], c) for r in rows for c in r.get("calls") or [] if not str(r["step"]).startswith("controller:")]
    model = lambda c: "deepseek" if c.get("provider") == "deepseek" else str(c.get("model") or c.get("provider") or "?").replace("claude-", "")  # noqa: E731
    req = post_cost.rj(root / "studio/schedule/build" / f"{run}.json", {})
    began = span[0].isoformat() if span[0] else req.get("added" if span[1] else "started")
    clock = run_report.clock
    stages = [r for r in run_report.jsonl(d / "stages.jsonl") if r.get("at") and began and receipt.get("at")
              and clock(began) <= clock(r["at"]) <= clock(receipt["at"])]
    saved = [c for c in post_cost.rj(d / ".paid-calls.json", {}).values()
             if c.get("req") == run and c.get("provider") == "deepseek" and run_report.inside(c.get("at"), span)]
    ran = {r["step"].split(":", 1)[1] for r in rows if str(r["step"]).startswith("controller:")}
    broke = {r["step"].split(":", 1)[1] for r in rows if str(r["step"]).startswith("controller:") and r.get("status") == "failed"}
    errors = [" ".join([str(r.get("error") or ""), *map(str, r.get("problems") or [])]) for r in rows if r["step"] == "controller:facts"]
    found, by, total = [], {}, 0
    for m in receipt.get("measurements") or []:
        name = str(m.get("model"))
        if name in MEDIA or (m.get("tokens") is None and not m.get("requests")):
            continue
        if m.get("tokens") is None:
            found.append({"model": name, "tokens": None, "requests": m.get("requests"), "reason": "the provider's own reading is missing"})
            continue
        total += int(m["tokens"])
        if name == "deepseek":
            found += [{"model": name, "tokens": t, "requests": n, "reason": why} for t, n, why in
                      workers(m, [(s, c) for s, c in calls if model(c) == name], saved, stages, ran, broke, errors)]
        else:
            by.setdefault(name, []).append(m)
    for name, ms in by.items():
        found += [{"model": name, "tokens": m["tokens"], "requests": 1, "reason": why}
                  for m, why in paired(ms, [c for _, c in calls if model(c) == name])]
    missing = sum(g["tokens"] or 0 for g in found)
    return {"run": key, "slug": slug, "at": receipt.get("at"), "receipt": total, "in_rows": total - missing, "gaps": found,
            "unexplained": sum(g["tokens"] or 0 for g in found if g["reason"].startswith("unexplained"))}


def every(name, root=HERE):
    """the builds a name stands for: one attempt, one request's attempts, or every build of a post"""
    post_cost.ROOT = root
    runs = post_cost.receipts()
    keys = [k for k, r in runs.items() if name in (k, k.rsplit(":", 1)[0]) or run_report.post_of(k.rsplit(":", 1)[0], r, root) == name]
    return [gaps(k, runs[k], root) for k in sorted(keys, key=lambda k: str(runs[k].get("at", "")))]


def lines(got):
    out = []
    for g in got:
        out.append(f"{g['run']}: receipt {g['receipt']:,} · in step rows {g['in_rows']:,} · missing {g['receipt'] - g['in_rows']:,}")
        out += [f"  {x['model']} {'?' if x['tokens'] is None else format(x['tokens'], ',')} ({x['requests']} request(s)): {x['reason']}" for x in g["gaps"]]
    total, held, odd = (sum(g[k] for g in got) for k in ("receipt", "in_rows", "unexplained"))
    return out + [f"{len(got)} build(s): receipt {total:,} · in step rows {held:,} · missing {total - held:,}, of which unexplained {odd:,}"]


def main(argv):
    args, root = [a for a in argv[1:] if a != "--json"], HERE
    if "--root" in args:
        i = args.index("--root")
        root = Path(args[i + 1]).resolve()
        del args[i:i + 2]
    if len(args) != 1:
        sys.exit(__doc__)
    got = every(args[0], root)
    if not got:
        sys.exit(f"no receipt for {args[0]}")
    print(json.dumps(got, indent=1) if "--json" in argv else "\n".join(lines(got)))


if __name__ == "__main__":
    main(sys.argv)
