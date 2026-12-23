#!/usr/bin/env python3
"""engine/readiness.py — the 06:45 IST readiness report before the pre-market edition (P1, 2026-12-21). Zero model calls.

  readiness.py [--slug premarket-YYYY-MM-DD] [--kind premarket] [--write]

Reports, for the edition about to run: the deployed commit · the trial switches for this slug · effective routing and the only
permitted fallbacks · provider capacity (DeepSeek key + balance, Claude tokens, Codex login) · market data (engine/market_gate.py)
· stage limits and targets · any legacy agent path still enabled · and the run's classification: "optimised trial" only when every
piece is active for this slug, else "partial optimisation trial" with what is missing. Provider trouble adds a waiting-provider
alert row (studio/alerts.jsonl). --write saves studio/readiness/<slug>.md + .json.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
IST = ZoneInfo("Asia/Kolkata")
PIECES = {   # what an optimised run needs, and the file that proves it is deployed
    "PR 4 · execution limits (Sol/Sonnet/Opus)": "engine/call_limits.py",
    "PR 5 · production quality gates": "engine/cover_quality.py",
    "P0-B · explicit desk verdict": "engine/desk_verdict.py",
    "P0-B · provider readiness (no migration)": "engine/provider_ready.py",
    "P0-B · market-data gate": "engine/market_gate.py",
    "P0-C · DeepSeek containment": "engine/flash_contain.py",
}
STRUCTURED = {"2_slide_build": "slide copy through the structured path", "3_fact_pack": "batched facts",
              "4_cover_build": "cover layout in Python"}


def git(*a: str) -> str:
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip()


def report(slug: str, kind: str, providers: dict | None = None, market: dict | None = None) -> dict:
    import call_limits
    import creative_director
    import editorial_coordinator
    import flash_contain
    import post_budget
    import provider_ready
    import route_report
    r = json.loads((ROOT / "studio/model-routing.json").read_text())
    prim = r.get("primary") or {}
    econ = prim.get("economics") or {}
    out: dict = {"slug": slug, "kind": kind, "at": datetime.now(IST).isoformat(timespec="minutes"), "model_calls": 0}
    out["commit"] = {"sha": git("rev-parse", "--short", "HEAD"), "subject": git("log", "-1", "--format=%s"),
                     "date": git("log", "-1", "--format=%cI")}
    out["deployed"] = {k: (ROOT / f).is_file() for k, f in PIECES.items()}
    cold = None
    try:
        import cold_read
        cold = cold_read.combined(slug) if hasattr(cold_read, "combined") else None
    except Exception:  # noqa: BLE001
        pass
    out["switches"] = {
        "structured plan (Sol, editorial_coordinator)": editorial_coordinator.enabled(slug),
        "one creative call (Opus, creative_director)": creative_director.trial(slug),
        "combined review (Sonnet, cold_read)": cold,
        "provider hold (no migration)": provider_ready.hold(slug),
        "DeepSeek containment": flash_contain.applies(slug),
        **{f"{k} · {v}": post_budget.phase_on(k, slug) for k, v in STRUCTURED.items()},
    }
    out["route"] = route_report.report(slug)          # per stage: Python, one structured call, or the old planner loop
    out["routing"] = {"mode": prim.get("mode"), "workers": (prim.get("workers") or {}).get("provider"),
                      "planner_order": prim.get("planner_order"),
                      "permitted_fallbacks": [f"{s}: {a} → {b}" for (s, a, b) in call_limits.ALLOWED_FALLBACKS],
                      "on_provider_missing": ("waiting-provider (no Sol/Claude coordinator)" if provider_ready.hold(slug)
                                              else "Sol coordinator (legacy handoff)")}
    out["providers"] = providers if providers is not None else provider_ready.status()
    if market is None:
        import market_gate
        now = datetime.now(IST)
        try:                                   # the slug's own session: premarket-2026-12-22 reads 21 Dec's close
            day = datetime.fromisoformat(re.search(r"(\d{4}-\d{2}-\d{2})(?:-v\d+)?$", slug).group(1)).date()
            if day != now.date():
                now = datetime.combine(day, datetime.min.time().replace(hour=6, minute=45), IST)
        except (ValueError, AttributeError):
            pass
        market = market_gate.check(kind, now) if kind in ("premarket", "postmarket") else {"ok": None, "why": "not a market edition"}
    out["market"] = market
    out["limits"] = {"calls": {k: {"providers": list(v.providers), "max_calls": v.max_calls, "max_turns": v.max_turns}
                               for k, v in call_limits.LIMITS.items()},
                     "targets": {k: {"calls": c, "share_pct": s} for k, (c, s) in call_limits.TARGETS.items()},
                     "trial_containment": flash_contain.config() if flash_contain.applies(slug) else None,
                     "stage_safeguards": {"mode": (econ.get("stage_safeguards") or {}).get("mode"),
                                          "emergency_calls": (econ.get("stage_safeguards") or {}).get("emergency_calls")}}
    legacy = []
    if not out["switches"]["structured plan (Sol, editorial_coordinator)"]:
        legacy.append("planner agent (picks, storyteller, plan stages)")
    if not out["switches"]["one creative call (Opus, creative_director)"]:
        legacy.append("poster-artist agent for the cover")
    for k, v in STRUCTURED.items():
        if not post_budget.phase_on(k, slug):
            legacy.append(f"Flash agent loop for {v} ({k} off)")
    if (econ.get("stage_safeguards") or {}).get("mode") != "enforce" and not flash_contain.applies(slug):
        legacy.append("Flash stage limits observed, not enforced")
    if r.get("coordinator_fallback") and not provider_ready.hold(slug):
        legacy.append("Sol → Claude coordinator handoff when Flash is unavailable")
    legacy += out["route"]["problems"]
    out["legacy_paths"] = legacy
    missing = [k for k, ok in out["deployed"].items() if not ok] + \
              [k for k, ok in out["switches"].items() if ok is False] + out["route"]["problems"]
    out["classification"] = "optimised trial" if not missing else "partial optimisation trial"
    out["not_active"] = missing
    # a pre-market post on the old path is an alert, not a line in a file nobody opens (premarket-2026-12-24 was one switch list short)
    warn = [f"route: {x}" for x in out["route"]["problems"]] if kind == "premarket" else []
    ds = (out["providers"] or {}).get("deepseek") or {}
    if ds.get("ok") is not True or ds.get("note"):
        warn.append(f"DeepSeek: {ds.get('note')}")
    if not ((out["providers"] or {}).get("codex") or {}).get("login"):
        warn.append("Codex login missing")
    if not ((out["providers"] or {}).get("claude") or {}).get("tokens"):
        warn.append("Claude credentials not detected by readiness (check build-now configuration)")
    if market.get("ok") is False:
        warn.append(f"market data: {market.get('why')} (mode {market.get('mode')})")
    out["warnings"] = warn
    return out


def markdown(r: dict) -> str:
    import route_report
    yes = lambda v: "on" if v else ("off" if v is False else "unknown")  # noqa: E731
    L = [f"# Readiness · {r['slug']} · {r['at']}", "",
         f"**{r['classification']}** · model calls for this report: {r['model_calls']}", "",
         f"Deployed: `{r['commit']['sha']}` {r['commit']['subject']} ({r['commit']['date']})", "", "## Deployed pieces"]
    L += [f"- {'✓' if v else '✗'} {k}" for k, v in r["deployed"].items()]
    L += ["", *route_report.markdown(r["route"])]
    L += ["", "## Switches for this slug"] + [f"- {k}: {yes(v)}" for k, v in r["switches"].items()]
    ro = r["routing"]
    L += ["", "## Routing", f"- mode {ro['mode']} · workers {ro['workers']} · planner order {' → '.join(ro['planner_order'] or [])}",
          f"- permitted fallbacks: {'; '.join(ro['permitted_fallbacks']) or 'none'}", f"- provider missing → {ro['on_provider_missing']}"]
    p = r["providers"] or {}
    ds = p.get("deepseek") or {}
    bal = ((ds.get("balance") or {}).get("balance") or {})
    L += ["", "## Providers", f"- DeepSeek: key {yes(ds.get('key'))} · balance {bal.get('total', '—')} {bal.get('currency', '')} · "
          f"{ds.get('note') or 'ok'}", f"- Claude tokens: {', '.join((p.get('claude') or {}).get('tokens') or []) or 'none here'}",
          f"- Codex: {json.dumps(p.get('codex') or {})}"]
    m = r["market"]
    L += ["", "## Market data", f"- session {m.get('session', '—')} · mode {m.get('mode', '—')} · "
          + ("in: " + ", ".join(f"{k} {v['close']} ({v['change']})" for k, v in (m.get("closes") or {}).items())
             if m.get("ok") else f"missing: {m.get('why')}" + (f" (read failed: {m['error']})" if m.get("error") else ""))]
    L += ["", "## Limits"] + [f"- {k}: {v['providers']} ≤ {v['max_calls']} calls, ≤ {v['max_turns']} turns"
                               for k, v in r["limits"]["calls"].items()]
    tc = r["limits"]["trial_containment"]
    if tc:
        L.append(f"- DeepSeek on this post: kind limits enforced, ≤ {tc['repairs_per_edition']} repairs per edition, "
                 f"≤ {tc['attempts_per_slide']} attempts per slide, identical repairs refused")
    L += ["", "## Legacy paths still enabled"] + [f"- {x}" for x in r["legacy_paths"] or ["none"]]
    if r["not_active"]:
        L += ["", "## Not active (why this is partial)"] + [f"- {x}" for x in r["not_active"]]
    if r["warnings"]:
        L += ["", "## Warnings"] + [f"- {x}" for x in r["warnings"]]
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kind", default="premarket")
    ap.add_argument("--slug")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    slug = a.slug or f"{a.kind}-{datetime.now(IST).date().isoformat()}"
    r = report(slug, a.kind)
    md = markdown(r)
    print(md)
    if a.write:
        d = ROOT / "studio/readiness"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{slug}.json").write_text(json.dumps(r, indent=1, ensure_ascii=False, default=str) + "\n")
        (d / f"{slug}.md").write_text(md)
        if r["warnings"]:
            import provider_ready
            provider_ready.alert(slug, "readiness: " + "; ".join(r["warnings"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
