#!/usr/bin/env python3
"""engine/call_limits.py — execution limits for the Claude-track structured calls, enforced in code (PR 4, plan of 2026-12-21:
"Enforce execution limits programmatically and prohibit silent fallback").

Why: on 21 Dec the premium roles ran as agents. The Opus poster-artist took 31–51 turns and 9–16 % of a Claude session a post,
Sol read 22.4 M tokens for one cover pick, and when DeepSeek's balance ran out the work moved to the expensive accounts with no
line saying so (codex-brief/2026-12-21 Part C2). The structured modules (editorial_coordinator, creative_director, cold_read)
already exist; this file is the one place their limits live, so a prompt, a config edit or a retry loop cannot quietly raise them.

  LIMITS[step]          the step's providers, its call cap, its turn cap per call and the tools a call may have
  Guard(slug, step)     counts calls, refuses a call past the cap, checks each call's turns, and records every fallback
  python3 engine/call_limits.py [<slug>]   the limits, and the fallbacks recorded for a post

Rules:
- A call cap is a progress rule, not a spend cap (Archit, 2026-12-21: spend is tracked, never stopped). The config may lower a
  cap (studio/model-routing.json `max_calls`), never raise it.
- Each structured call runs with no fail-retry on another account (claude_run.sh CLAUDE_RUN_NO_FAIL_RETRY: a failed call is a
  failed call, and the step's own repair decides what happens next) and a hard turn cap (CLAUDE_RUN_MAX_TURNS). A usage limit
  still moves to the next account: that is the same call on another login, not a second call.
- A fallback is allowed only if ALLOWED_FALLBACKS names it, and it is always recorded: a line on stderr, and in production a
  row in studio/model-usage/fallbacks.jsonl and the step row's `fallback`. Any other fallback raises FallbackRefused, so the step fails
  with its reason. No step hands its work to an open-ended agent (the poster-artist, a storyteller, the desk-editor agent).
"""
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FALLBACKS = ROOT / "studio/model-usage/fallbacks.jsonl"


@dataclass(frozen=True)
class Limit:
    step: str
    role: str
    providers: tuple          # in order; a later one is reached only through an allowed fallback
    max_calls: int            # every call, the repairs included
    max_turns: int            # per call (Claude CLI --max-turns): reading the attached sheets, then one answer
    tools: tuple              # () = bare: a prompt in, JSON out


LIMITS = {
    # Sol plans the post in one structured call; ≤ 2 repairs carry only the failing parts (CONTROLLER step 3)
    "plan": Limit("plan", "editorial-coordinator", ("sol", "claude-sonnet"), 3, 1, ()),
    # Opus: palette + BOTH cover options + strategy in one call, at most one text-only repair (CONTROLLER step 4)
    "creative": Limit("creative", "creative-director", ("claude-opus",), 2, 6, ("Read",)),
    # Sonnet: the fresh read, the freshness review and the desk's final in ONE call on the exported slides (step 10)
    "review": Limit("review", "editorial-review", ("claude-sonnet",), 1, 16, ("Read",)),
}

# (step, from, to): when. Sol at its limit (or with no login on this runner) → Claude Sonnet plans (editor 2026-12-17,
# "Sol first as planner"; model-routing primary.planner_order). Nothing else falls back.
ALLOWED_FALLBACKS = {("plan", "sol", "claude-sonnet"): "Sol is limited or unavailable (editor 2026-12-17 planner order)"}


class LimitReached(RuntimeError):
    pass


class FallbackRefused(RuntimeError):
    pass


def cap(step, configured=None):
    """the step's call cap: the code's, or a lower configured one (never higher)"""
    hard = LIMITS[step].max_calls
    try:
        return max(1, min(hard, int(configured))) if configured is not None else hard
    except (TypeError, ValueError):
        return hard


def call_env(step, vision=False):
    """environment for one structured Claude call of this step (claude_run.sh reads both)"""
    lim = LIMITS[step]
    return {"CLAUDE_RUN_MAX_TURNS": str(lim.max_turns if vision or lim.tools else 1), "CLAUDE_RUN_NO_FAIL_RETRY": "1"}


class Guard:
    """one step's call counter. before_call() raises LimitReached past the cap; after_call() returns a violation line when
    a call used more turns than its cap (the CLI stops it there; the line is kept as evidence); fallback() records or refuses."""

    def __init__(self, slug, step, configured=None):
        self.slug, self.step, self.limit = slug, step, LIMITS[step]
        self.max_calls = cap(step, configured)
        self.calls, self.violations, self.fallbacks = 0, [], []

    def before_call(self, provider):
        if provider not in self.limit.providers:
            raise FallbackRefused(f"{self.step}: provider {provider} is not one of {', '.join(self.limit.providers)}")
        if self.calls >= self.max_calls:
            raise LimitReached(f"{self.step}: call {self.calls + 1} refused — the cap is {self.max_calls} "
                               f"(engine/call_limits.py; the step fails with its open problems instead)")
        self.calls += 1
        return self.calls

    def after_call(self, detail):
        turns = (detail or {}).get("num_turns")
        cap_ = self.limit.max_turns if self.limit.tools else 1
        if isinstance(turns, int) and turns > cap_:
            line = f"{self.step}: a call used {turns} turns (cap {cap_})"
            self.violations.append(line)
            return line
        return None

    def fallback(self, frm, to, why):
        """→ the record; raises FallbackRefused when the pair is not allowed"""
        allowed = ALLOWED_FALLBACKS.get((self.step, frm, to))
        rec = {"slug": self.slug, "step": self.step, "from": frm, "to": to, "why": str(why)[:300],
               "allowed": bool(allowed), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        self.fallbacks.append(rec)              # the caller persists them (production only: persist(guard))
        print(f"FALLBACK {self.step}: {frm} → {to} ({rec['why']})" + ("" if allowed else " — REFUSED"), file=sys.stderr)
        if not allowed:
            raise FallbackRefused(f"{self.step}: no fallback from {frm} to {to} ({why}); the step fails with its reason")
        return rec


def persist(guard, path=None):
    """a production step's fallbacks (allowed and refused) → studio/model-usage/fallbacks.jsonl"""
    for rec in guard.fallbacks:
        record_fallback(rec, path)


def record_fallback(rec, path=None):
    p = Path(path or FALLBACKS)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def refused(slug, step, frm, to, why):
    """a fallback the code will not take (e.g. creative → the poster-artist agent): recorded, then the message to return"""
    record_fallback({"slug": slug, "step": step, "from": frm, "to": to, "why": str(why)[:300], "allowed": False,
                     "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
    print(f"FALLBACK {step}: {frm} → {to} REFUSED ({str(why)[:200]})", file=sys.stderr)
    return f"{step}: no fallback to {to} (engine/call_limits.py): {why}"


def fallbacks_for(slug, path=None):
    p = Path(path or FALLBACKS)
    if not p.is_file():
        return []
    out = []
    for line in p.read_text().splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("slug") == slug:
            out.append(r)
    return out


def main(argv):
    for k, v in LIMITS.items():
        print(f"{k:<9} {v.role:<22} providers {'→'.join(v.providers):<22} ≤ {v.max_calls} call(s) · ≤ {v.max_turns} turns · "
              f"tools {','.join(v.tools) or 'none'}")
    if argv:
        rows = fallbacks_for(argv[0])
        print(f"\nfallbacks for {argv[0]}: {len(rows)}")
        for r in rows:
            print(f"- {r['at']} {r['step']}: {r['from']} → {r['to']} {'allowed' if r['allowed'] else 'REFUSED'} · {r['why']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
