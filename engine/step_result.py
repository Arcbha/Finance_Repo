#!/usr/bin/env python3
"""engine/step_result.py — one result format for every structured step (engine/CONTROLLER.md "The step contract", Phase 8 P0,
2026-12-20: "standardise response parsing, validation, checkpoints and error reporting").

Before this, each structured step reported its own way: the coordinator in coordinator.jsonl, the creative call in creative.jsonl,
the fresh read in cold-read-ledger.jsonl, Flash stages in stages.jsonl, Seedream purchases in cover-image-trial.jsonl. Nobody
could answer "what did this post's plan, creative, cover and review steps cost, and which one failed" in one place.

  step(post) -> StepResult {step, status, calls, problems, outputs, error, at, run, purpose}
    status   done | skipped (outputs current) | failed | blocked (needs the editor) | fallback (handed to the old path)
    calls    [{provider, model, role, purpose, tokens, session_pct, usd, seconds, rc, error}]
    purpose  production | repair | testing  (benches never write a post's ledger)

  studio/carousels/<slug>/steps.jsonl          one row per step run, committed with the post (beside Flash's stages.jsonl)
  python3 engine/step_result.py <slug>         the post's steps: status, calls, Claude %, Codex %, $, open problems, flags,
                                               and the scorecard (first pass, retries, fallbacks, time, quality, cost)
"""
import json
import os
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATUSES = ("done", "skipped", "failed", "blocked", "fallback")
PURPOSES = ("production", "repair", "testing")


@dataclass
class StepResult:
    step: str
    status: str
    calls: list = field(default_factory=list)
    problems: list = field(default_factory=list)
    outputs: list = field(default_factory=list)
    error: str = ""
    purpose: str = "production"
    fallback: list = field(default_factory=list)   # PR 4: every provider switch inside the step, [{from, to, why}] (never silent)

    def __post_init__(self):
        if self.status not in STATUSES:
            raise ValueError(f"status {self.status!r}: one of {', '.join(STATUSES)}")
        if self.purpose not in PURPOSES:
            raise ValueError(f"purpose {self.purpose!r}: one of {', '.join(PURPOSES)}")
        self.problems = [str(p)[:300] for p in self.problems][:20]
        self.error = redact(self.error)[:400]


def redact(text):
    import re
    return re.sub(r"[A-Za-z0-9_\-]{32,}", "…", str(text or ""))


def usage_rows(detail):
    """a run_claude `detail` → the usage list that travels back through the role server (2026-12-23: replies carried none, so every
    production row in steps.jsonl said "calls: 13, tokens: 0" while only the run's total was known)"""
    detail = detail or {}
    keep = ("tokens", "turns", "requests", "session_pct", "minutes", "account", "outcome")
    rows = [{k: a[k] for k in keep if a.get(k) is not None} for a in detail.get("attempts") or []]
    return [{"attempts": rows, **({"num_turns": detail["num_turns"]} if detail.get("num_turns") else {})}] if rows else []


def codex_usage(turn):
    """a carousel_usage.cli_codex_turn row in the same shape"""
    d = turn.get("detail") or {}
    if turn.get("tokens") is None:
        return []
    return [{"attempts": [{"tokens": {"total": turn["tokens"], **{k: d.get(k, 0) for k in ("input", "cache_read", "output")}},
                           "turns": d.get("turns") or 1, "tools": d.get("tool_calls", 0)}]}]


def measured(usage):
    """{tokens, session_pct, turns, requests, detail} summed over a usage list; a value nobody measured is left out"""
    out, detail = {}, {}
    rows = [a for u in usage or [] for a in u.get("attempts") or []]
    for m in [m for u in usage or [] for m in u.get("measurements") or []]:      # a Sol call logged by codex_run.sh
        if m.get("model") == "codex-account":
            rows.append({"session_pct": m.get("session_pct")})
        else:
            d = m.get("attempt") or {}
            rows.append({"tokens": {"total": m.get("tokens"), **{k: d.get(k) for k in ("input", "cache_read", "output")}},
                         "turns": d.get("turns")})
    for a in rows:
        t = a.get("tokens") or {}
        for k in ("input", "cache_read", "cache_write", "output"):
            if t.get(k):
                detail[k] = detail.get(k, 0) + int(t[k])
        for k, v in (("tokens", t.get("total")), ("session_pct", a.get("session_pct")), ("turns", a.get("turns")),
                     ("requests", a.get("requests"))):
            if v is not None:
                out[k] = round(out.get(k, 0) + v, 2)
    return {**out, **({"detail": detail} if detail else {})}


def call(provider, role, *, model="", purpose="production", tokens=None, session_pct=None, usd=None, seconds=None, rc=0,
         error="", turns=None, requests=None, detail=None):
    """one model or paid-API call inside a step. session_pct None = not measured (never 0 for unread). turns = what the CLI
    counts (tool results included); requests = model requests really made, where the runner counts them."""
    row = {"provider": provider, "model": model, "role": role, "purpose": purpose, "rc": int(rc or 0)}
    for k, v in (("tokens", tokens), ("session_pct", session_pct), ("usd", usd), ("seconds", seconds),
                 ("turns", turns), ("requests", requests), ("detail", detail)):
        if v is not None:
            row[k] = v
    if error:
        row["error"] = redact(error)[:300]
    return row


def deepseek_call(slug, step, usage, purpose="production"):
    """one answered DeepSeek request, in the post's own rows with everything the provider counted. Facts, slide words and the start-up
    question wrote none and a repair's left the cached input out: on 25 Dec 2026 the rows held 18,112 of the 118,504 tokens paid for.
    Call it only for an answer that came now, never for a saved one. A row that can't be written never stops the build."""
    usage = usage if isinstance(usage, dict) else {}
    d = {k: int(usage.get(f) or 0) for k, f in (("input", "input_tokens"), ("cache_read", "cache_read_input_tokens"),
                                                ("cache_write", "cache_creation_input_tokens"), ("output", "output_tokens"))}
    try:
        return record(slug, StepResult(step, "done", purpose=purpose, calls=[
            call("deepseek", step, purpose=purpose, tokens=sum(d.values()) or None, detail=d, requests=1)]))
    except (OSError, ValueError) as exc:
        print(f"(step row not written: {exc})", file=sys.stderr)


def claude_calls(log_rows, role, purpose="production"):
    """creative_director / editorial_coordinator log rows → call rows (tokens and session % from claude_cost attempts)"""
    out = []
    for r in log_rows or []:
        if r.get("reused"):                 # a saved reply replayed: no call was made
            continue
        prov = "codex" if r.get("provider") == "sol" else "claude"
        out.append(call(prov, role, model=str(r.get("provider") or ""), purpose=purpose, **measured(r.get("usage")),
                        seconds=r.get("seconds"), rc=r.get("rc") or 0,
                        error=r.get("error") or ""))
    return out


def ledger(slug):
    for base in ("studio/carousels", "studio/flowviz"):
        d = ROOT / base / slug
        if d.is_dir():
            return d / "steps.jsonl"
    return None


def record(slug, result):
    """append the step's row to the post's ledger; testing never writes a post's ledger. → the row (or None)"""
    if result.purpose == "testing":
        return None
    path = ledger(slug)
    if path is None:
        return None
    row = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "run": os.environ.get("REQ", ""), **asdict(result)}
    try:                                    # per-stage targets + regression vs comparable editions (tracked, never a stop)
        import call_limits
        got = call_limits.flags(row, baseline(slug, result.step))
        if got:
            row["flags"] = got
            print("FLAG " + " · ".join(got), file=sys.stderr)
    except Exception as exc:  # noqa: BLE001 — a flag never stops the step's own row
        print(f"(flags not computed: {exc})", file=sys.stderr)
    with path.open("a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def edition(slug):
    """premarket-2026-12-21 → premarket (the comparable editions); a slug with no date keeps its whole name"""
    import re
    m = re.match(r"(.+?)-\d{4}-\d{2}-\d{2}", slug)
    return m.group(1) if m else slug


def baseline(slug, step, last=10):
    """done rows of this step on the last comparable editions (same edition kind, not this post)"""
    kind, out = edition(slug), []
    base = ROOT / "studio/carousels"
    if not base.is_dir():
        return out
    for d in sorted(base.glob(f"{kind}-*"), reverse=True):
        if d.name == slug or not (d / "steps.jsonl").is_file():
            continue
        got = [r for r in rows(d.name) if r.get("step") == step and r.get("status") == "done"]
        if got:
            out.append(got[-1])
        if len(out) >= last:
            break
    return out


def scorecard(slug, run=None):
    """Archit 2026-12-21: first-pass success, calls, tokens, provider usage, retries/fallbacks, elapsed time, quality verdict
    and cost per post — from the step rows and the post's own verdict files. run = one build request: only its own rows (a
    test's report showed the first run's 33,422 Claude tokens beside a later run's name)."""
    rs = [r for r in rows(slug) if run is None or r.get("run") == run]
    d = (ledger(slug) or Path("/nonexistent")).parent
    calls = [c for r in rs for c in r.get("calls") or []]
    by = {}
    for c in calls:
        p = by.setdefault(c.get("provider") or "?", {"calls": 0, "tokens": 0, "pct": 0.0, "usd": 0.0, "unread": 0})
        p["calls"] += 1
        p["tokens"] += int(c.get("tokens") or 0)
        p["usd"] += float(c.get("usd") or 0)
        if c.get("provider") in ("claude", "codex"):
            if c.get("session_pct") is None:
                p["unread"] += 1
            else:
                p["pct"] += float(c["session_pct"])
    first = {}
    for r in rs:
        first.setdefault(r["step"], r["status"])
    audit = (d / "audit.txt").read_text(errors="ignore")[:4] if (d / "audit.txt").is_file() else ""
    cold = json.loads((d / "cold-read.json").read_text()).get("score") if (d / "cold-read.json").is_file() else None
    desk = ""
    if (d / "desk.md").is_file():
        import desk_verdict
        desk = desk_verdict.verdict((d / "desk.md").read_text(errors="ignore"))[0]
    secs = sum(float(c.get("seconds") or 0) for c in calls)
    metered = from_receipt(run) if run else None
    if metered:                                         # the providers' own readings beat the step rows
        by = {**by, **metered["providers"]}
    return {"slug": slug, **({"run": run} if run else {}), "steps": len(rs), "first_pass": sum(1 for v in first.values() if v in ("done", "skipped")),
            "first_steps": len(first), "retries": len(rs) - len(first),
            "fallbacks": sum(len(r.get("fallback") or []) for r in rs),
            "flags": [f for r in rs for f in r.get("flags") or []], "providers": by, "call_seconds": round(secs),
            "audit": "PASS" if audit.startswith("PASS") else (audit.strip() or "—"), "cold_read": cold, "desk": desk or "—",
            "usd": round(sum(p["usd"] for p in by.values()), 3), "consumption": metered["consumption"] if metered else consumption(slug, calls, whole=run is None),
            **({"requests": metered["requests"]} if metered else {})}


def from_receipt(run):
    """what the providers reported for one run (build_now writes the receipt just before the scorecard), beside the calls the stages
    recorded. Test 15's card had no DeepSeek line and "claude 2 unread" while its receipt held 4 requests and 3 %."""
    import post_cost
    import run_report
    name, receipt = run_report.find(ROOT, run)
    if name != run or not receipt.get("measurements"):
        return None
    book = post_cost.one_run(receipt)
    out, meas, est, gone = {}, {}, {}, []
    for name in ("deepseek", "claude", "codex", "seedream", "seedance"):
        p = book.get(name)
        if not p:
            continue
        calls = p["requests"] if name == "deepseek" else p["calls"]
        if calls:
            out[name] = {"calls": calls, "tokens": p["tokens"], "pct": p["session_pct"], "usd": round(p["usd"], 4), "unread": p["not_read"]}
        if p["tokens"]:
            meas[f"{name} tokens"] = p["tokens"]
        if name in ("claude", "codex"):
            if p["not_read"]:
                gone.append(f"{name} session % ({p['not_read']} reading(s))")
            if p["session_pct"]:
                meas[f"{name} session %"] = round(p["session_pct"], 2)
        elif p["usd"]:
            est[f"{name} USD"] = round(p["usd"], 4)
    return {"providers": out, "requests": run_report.reconcile(run, ROOT),
            "consumption": {"measured": meas, "estimated": est, "unavailable": gone}}


def consumption(slug, calls, whole=True):
    """Archit 2026-12-21 (mandatory post-build scorecard): measured, estimated and unavailable kept apart, never blended.
    measured = read from the provider (Claude/Codex session % from the account meter, tokens the provider reported);
    estimated = derived (USD = tokens × list price, the Flash workers' per-post USD); unavailable = a call with no reading."""
    meas, est, gone = {}, {}, []
    for c in calls:
        p = c.get("provider") or "?"
        if c.get("session_pct") is not None:
            meas[f"{p} session %"] = round(meas.get(f"{p} session %", 0) + float(c["session_pct"]), 2)
        if c.get("tokens"):
            meas[f"{p} tokens"] = meas.get(f"{p} tokens", 0) + int(c["tokens"])
        if c.get("usd"):
            est[f"{p} USD"] = round(est.get(f"{p} USD", 0) + float(c["usd"]), 4)
        if p in ("claude", "codex") and c.get("session_pct") is None:
            gone.append(f"{p} {c.get('role') or ''} session %".replace("  ", " "))
        elif p not in ("claude", "codex") and not c.get("tokens") and not c.get("usd"):
            gone.append(f"{p} {c.get('role') or ''} usage".replace("  ", " "))
    try:
        import edition_budget
        flash = edition_budget.per_post().get(slug) if whole else None       # a whole-post figure never goes on one run's card
        if not whole:
            gone.append("deepseek flash workers (see cost_note / post_total)")
        elif flash:
            est["deepseek flash workers USD"] = round(flash, 4)
        else:
            gone.append("deepseek flash workers (no usage ledger row for this post yet)")
    except Exception:  # noqa: BLE001
        gone.append("deepseek flash workers (ledger unreadable)")
    return {"measured": meas, "estimated": est, "unavailable": sorted(set(gone))}


def rows(slug):
    path = ledger(slug)
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path and path.is_file() else []


def report(slug):
    rs = rows(slug)
    if not rs:
        return [f"{slug}: no structured steps recorded (studio/carousels/{slug}/steps.jsonl)"]
    lines = [f"{'step':<10} {'status':<9} {'calls':>5} {'Claude %':>9} {'Codex %':>8} {'$':>7}  problems"]
    for r in rs:
        cs = r.get("calls") or []
        def pct(p):
            vals = [c.get("session_pct") for c in cs if c.get("provider") == p]
            if not vals:
                return "—"
            return "n/m" if any(v is None for v in vals) else f"{sum(vals):.0f}"
        usd = sum(float(c.get("usd") or 0) for c in cs)
        lines.append(f"{r['step']:<10} {r['status']:<9} {len(cs):>5} {pct('claude'):>9} {pct('codex'):>8} {usd:>7.3f}  "
                     + ("; ".join(r.get("problems") or [])[:120] or (r.get("error") or "")[:120] or "—")
                     + "".join(f"  [FALLBACK {f.get('from')} → {f.get('to')}]" for f in r.get("fallback") or []))
    return lines


def scorecard_lines(slug, run=None):
    sc = scorecard(slug, run)
    prov = " · ".join(f"{k} {v['calls']} call(s)" + (f" {v['pct']:.1f} %" if k in ("claude", "codex") else "")
                      + (f" ({v['unread']} unread)" if v["unread"] else "") + (f" ${v['usd']:.3f}" if v["usd"] else "")
                      for k, v in sc["providers"].items())
    return [f"scorecard {slug}{' · this run' if run else ' · every run'}: first pass {sc['first_pass']}/{sc['first_steps']} steps · retries {sc['retries']} · "
            f"fallbacks {sc['fallbacks']} · model time {sc['call_seconds']} s · ${sc['usd']:.3f}",
            f"  providers: {prov or '—'}",
            f"  quality: audit {sc['audit']} · fresh read {sc['cold_read'] if sc['cold_read'] is not None else '—'} · desk {sc['desk']}",
            "  measured: " + (" · ".join(f"{k} {v}" for k, v in sc["consumption"]["measured"].items()) or "—"),
            "  estimated: " + (" · ".join(f"{k} {v}" for k, v in sc["consumption"]["estimated"].items()) or "—"),
            "  unavailable: " + ("; ".join(sc["consumption"]["unavailable"]) or "—"),
            *([f"  provider requests against stage records: {sc['requests']}"] if sc.get("requests") else []),
            *[f"  ⚑ {f}" for f in sc["flags"]]]


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "start-up":       # planner_studio_run.sh: DeepSeek's reply to the start-up question
        try:
            deepseek_call(sys.argv[2], "start-up", json.loads(Path(sys.argv[3]).read_text()).get("usage"))
        except (OSError, ValueError, AttributeError) as exc:
            print(f"(start-up row not written: {exc})", file=sys.stderr)
        sys.exit(0)
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print("\n".join(report(sys.argv[1]) + [""] + scorecard_lines(sys.argv[1])))
