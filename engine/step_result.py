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
  python3 engine/step_result.py <slug>         the post's steps: status, calls, Claude %, Codex %, $, open problems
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


def call(provider, role, *, model="", purpose="production", tokens=None, session_pct=None, usd=None, seconds=None, rc=0,
         error=""):
    """one model or paid-API call inside a step. session_pct None = not measured (never 0 for unread)."""
    row = {"provider": provider, "model": model, "role": role, "purpose": purpose, "rc": int(rc or 0)}
    for k, v in (("tokens", tokens), ("session_pct", session_pct), ("usd", usd), ("seconds", seconds)):
        if v is not None:
            row[k] = v
    if error:
        row["error"] = redact(error)[:300]
    return row


def claude_calls(log_rows, role, purpose="production"):
    """creative_director / editorial_coordinator log rows → call rows (tokens and session % from claude_cost attempts)"""
    out = []
    for r in log_rows or []:
        tok, pct, read = 0, 0.0, False
        for u in r.get("usage") or []:
            for a in u.get("attempts") or []:
                tok += int((a.get("tokens") or {}).get("total") or 0)
                if a.get("session_pct") is not None:
                    pct, read = pct + float(a["session_pct"]), True
        prov = "codex" if r.get("provider") == "sol" else "claude"
        out.append(call(prov, role, model=str(r.get("provider") or ""), purpose=purpose, tokens=tok or None,
                        session_pct=pct if read else None, seconds=r.get("seconds"), rc=r.get("rc") or 0,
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
    with path.open("a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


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


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print("\n".join(report(sys.argv[1])))
