#!/usr/bin/env python3
"""engine/provider_ready.py — provider readiness, and no silent migration during a trial (P0-B task 1, 2026-12-21).

On 2026-12-16 the DeepSeek balance ran out mid-build (HTTP 402) and on 2026-12-17 the whole Flash workload moved to Sol and then to
the Claude coordinator (31M Claude tokens for one premarket). For a post on the hold list (studio/model-routing.json
provider_readiness.hold_slugs, plus every creative_director and controller trial slug) a missing provider never hands the work to a bigger model:
the run checkpoints, the job waits as `waiting-provider` (RM Inbox shows it as a blocked job with the reason), and nothing reruns it
by itself — a top-up then Retry in RM Inbox continues it from the files on disk.

  provider_ready.py hold <slug>              exit 0 when the slug must not migrate (trial), 1 otherwise
  provider_ready.py wait <slug> "<why>"      checkpoint + job → waiting-provider (+ RM Inbox alert row); prints the note
  outage(text) · wait_until(n)         used by engine/produce.py: a paid stage the provider never answered waits and runs again alone
  provider_ready.py status [--json]          zero model calls: DeepSeek key + balance, Claude tokens, Codex login, parked resets
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WAITING = "waiting-provider"


def routing() -> dict:
    return json.loads((ROOT / "studio/model-routing.json").read_text())


def hold_slugs(r: dict | None = None) -> set[str]:
    r = r or routing()
    pr = r.get("provider_readiness") or {}
    return (set(pr.get("hold_slugs") or []) | set((r.get("creative_director") or {}).get("trial_slugs") or [])
            | set((r.get("controller") or {}).get("trial_slugs") or []))       # a post on the controller never migrates either


def hold(slug: str) -> bool:
    import edition_flow
    return bool(slug) and (slug in hold_slugs() or edition_flow.on(slug))


# what the engine's own callers print when the provider, not the work, was the problem. A refused key, a content refusal, a failing
# check or a reply nobody could read is not an outage: the same request would end the same way.
OUTAGE = re.compile(
    r"reached (its|their) limits?\b|\bat its (usage )?limit\b|accounts are unavailable|budget_exhausted"
    r"|HTTP (Error )?(402|408|425|429|5\d\d)\b|\(HTTP (402|408|425|429|5\d\d)\)"
    r"|could not be reached|did not answer|took longer than 20 minutes|outcome is unknown|no task id came back"
    r"|check BytePlus billing and available credits"  # the balance ran out (HTTP 403, E-240): a top-up, then the stage alone runs
    r"|made the picture but its download failed"      # paid, its link saved: the next try fetches it, nothing is bought
    r"|upstream completion unknown|completion unknown|\btimed out\b|\bTimeoutError\b|\bURLError\b|\bConnection(Refused|Reset|Aborted)?Error\b"
    r"|\bRemoteDisconnected\b|: limit$", re.I | re.M)
WAITS_MIN = (10, 20, 40, 80, 160)      # a provider that names no reset time: about five hours in all, then the stage has failed
CREDIT = re.compile(r"check BytePlus billing and available credits|\bHTTP 402\b|insufficient balance", re.I)
CREDIT_MIN, CREDIT_WAITS = 180, 40    # an empty balance ends when someone tops it up: then every three hours, five days in all (E-302)


def outage(text: str) -> bool:
    return bool(OUTAGE.search(text or ""))


def waits_left(n: int, text: str) -> bool:
    """may a stage wait for the n-th time?"""
    return n <= (CREDIT_WAITS if CREDIT.search(text or "") else len(WAITS_MIN))


def reset_file() -> Path:
    """the role server writes the provider's own reset time here (engine/studio_role.py)"""
    return Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "provider-reset"


def wait_until(n: int) -> str:
    """when to try again after the n-th wait of a stage: the provider's reset time when it gave one, else a growing pause"""
    now = datetime.now(timezone.utc)
    try:
        at = datetime.fromisoformat(reset_file().read_text().strip()).astimezone(timezone.utc)
        if at > now:
            return at.isoformat(timespec="seconds")
    except (OSError, ValueError):
        pass
    return (now + timedelta(minutes=WAITS_MIN[n - 1] if n <= len(WAITS_MIN) else CREDIT_MIN)).isoformat(timespec="seconds")


def alert(slug: str, why: str) -> None:
    """an RM Inbox-visible row: studio/alerts.jsonl (Studio's banner reads blocked jobs; this keeps the provider history too)"""
    row = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "slug": slug, "kind": WAITING, "why": why[:400]}
    with (ROOT / "studio/alerts.jsonl").open("a") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def wait(slug: str, why: str) -> str:
    sys.path.insert(0, str(ROOT / "engine"))
    import jobs
    note = f"WAITING-PROVIDER: {why} — top up / restore the provider, then Retry in RM Inbox (the run continues from the files on disk; " \
           "no automatic move to Sol or Claude during the trial)"
    alert(slug, why)
    try:
        j = jobs.load(slug)
    except SystemExit:
        print(note)
        jobs.checkpoint(f"job {slug}: {WAITING}")
        return note
    j["status"] = "blocked"; j["waiting"] = WAITING; j["blocked"] = note
    jobs.history(j, WAITING, why[:300])
    jobs.save(j, f"job {slug}: {WAITING}")
    print(note)
    return note


def status() -> dict:
    """what each provider looks like right now, with no model call (the balance is an account API read, not a completion)"""
    out: dict = {"deepseek": {}, "claude": {}, "codex": {}}
    key = bool(os.environ.get("DEEPSEEK_API_KEY", "").strip())
    out["deepseek"]["key"] = key
    if key:
        try:
            sys.path.insert(0, str(ROOT / "engine"))
            import provider_usage
            bal = provider_usage.deepseek_balance()
            out["deepseek"]["balance"] = bal
            import flash_balance
            tmp = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "ready-balance.json"
            tmp.write_text(json.dumps(bal))
            code, note = flash_balance.check(tmp)
            out["deepseek"]["ok"] = code == 0
            out["deepseek"]["note"] = note
        except Exception as exc:  # noqa: BLE001
            out["deepseek"].update(ok=None, note=f"balance unreadable: {type(exc).__name__} {str(exc)[:120]}")
    else:
        out["deepseek"].update(ok=None, note="no DEEPSEEK_API_KEY in this environment (GitHub secret; checked in the Action)")
    toks = [n for n in ("CLAUDE_TOKEN_A", "CLAUDE_TOKEN_B", "CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY", "ANTHROPIC_API_KEY_2") if os.environ.get(n)]
    if os.environ.get("RM_CLAUDE_CONFIGURED") == "true" and not toks:
        toks.append("configured in build-now")
    out["claude"] = {"tokens": toks, "ok": bool(toks) or None}
    out["codex"] = {"login": os.environ.get("RM_CODEX_CONFIGURED") == "true" or bool(os.environ.get("CODEX_AUTH_JSON")) or (Path.home() / ".codex/auth.json").exists()}
    if state := os.environ.get("RM_CODEX_LOGIN"):                  # ok | due | missing | invalid | expired (engine/codex_login.py)
        out["codex"]["state"] = state
        out["codex"]["login"] = state in ("ok", "due")
    for name, f in (("sol_reset", "/tmp/codex_studio_reset"), ("planner_parked", "/tmp/planner_parked")):
        if Path(f).exists():
            out["codex"][name] = Path(f).read_text().strip()[:40]
    return out


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    cmd, rest = argv[0], argv[1:]
    if cmd == "hold":
        return 0 if hold(rest[0] if rest else "") else 1
    if cmd == "wait":
        wait(rest[0], " ".join(rest[1:]) or "provider unavailable")
        return 0
    if cmd == "status":
        s = status()
        print(json.dumps(s, indent=1) if "--json" in rest else
              "\n".join(f"{k}: {v}" for k, v in s.items()))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
