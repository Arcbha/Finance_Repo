"""DeepSeek containment for trial posts (P0-C, 2026-12-21).

For a post on the hold list (engine/provider_ready.py: provider_readiness.hold_slugs + creative_director.trial_slugs) a Flash
stage is never an unrestricted loop:

  * the per-kind call limits (stage_safeguards.limits) are ENFORCED as the stage's max turns, whatever the global mode;
  * at most `repairs_per_edition` corrective stages (fix, repair, revise, polish, mandatory) per edition, across runs;
  * at most `attempts_per_slide` stages per slide (a stage naming slide N: "slide-3", "s3-copy", "fix-slide3");
  * a corrective stage whose brief is identical to an earlier one for this edition is refused (the same repair twice);
  * every admitted stage is written to studio/carousels/<slug>/flash-ledger.jsonl, which these counts read.

Approved assets stay protected by flash_agent's corrective-stage guard (snapshot → roll back when a stage adds failing gates).
Limits come from studio/model-routing.json primary.economics.trial_containment; defaults below. Nothing here applies to a post
outside the hold list.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULTS = {"repairs_per_edition": 5, "attempts_per_slide": 2,
            "kind_limits": {"facts": 10}}   # editor 2026-12-22: outside lookups 5–10 calls, then the article's figure
CORRECTIVE = re.compile(r"fix|repair|correct|mandatory|revis|polish", re.I)
SLIDE = re.compile(r"(?:slide[-_ ]?|\bs)(\d{1,2})\b", re.I)


def config() -> dict:
    try:
        econ = (json.loads((ROOT / "studio/model-routing.json").read_text()).get("primary") or {}).get("economics") or {}
    except (OSError, ValueError):
        econ = {}
    return {**DEFAULTS, **(econ.get("trial_containment") or {})}


def applies(slug: str) -> bool:
    try:
        import provider_ready
        return provider_ready.hold(slug)
    except Exception:  # noqa: BLE001
        return False


def ledger(slug: str) -> Path:
    return ROOT / "studio/carousels" / slug / "flash-ledger.jsonl"


def rows(slug: str) -> list[dict]:
    p = ledger(slug)
    out = []
    if p.is_file():
        for line in p.read_text().splitlines():
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


def slide_of(stage: str) -> int | None:
    m = SLIDE.search(stage or "")
    return int(m.group(1)) if m else None


def trial_limit(stage, limit, repair_limit):
    """Use the same corrective classification as the edition ledger."""
    if CORRECTIVE.search(stage or ""):
        return min(limit or 40, repair_limit or 20)
    return limit or 40


def brief_hash(brief: str) -> str:
    return hashlib.sha256(" ".join((brief or "").split()).encode()).hexdigest()[:16]


def admit(slug: str, stage: str, brief: str, cfg: dict | None = None, past: list[dict] | None = None) -> str:
    """'' when the stage may run, else the BLOCKED reason for the planner. Records an admitted stage."""
    cfg = cfg or config()
    past = rows(slug) if past is None else past
    h, corrective, slide = brief_hash(brief), bool(CORRECTIVE.search(stage or "")), slide_of(stage)
    if corrective:
        if any(r.get("corrective") and r.get("brief") == h for r in past):
            return (f"BLOCKED: stage {stage} repeats an earlier repair brief word for word (trial containment): the same repair "
                    "will not clear it the second time. Change the approach in the plan or block the job for the editor.")
        n = sum(1 for r in past if r.get("corrective"))
        if n >= cfg["repairs_per_edition"]:
            return (f"BLOCKED: {n} repair stages already ran for this edition (trial cap {cfg['repairs_per_edition']}). Finish with "
                    f"`jobs.py done {slug} --force --note \"<what is still open>\"` (it records needs-repair) or block for the editor.")
    targets = {int(n) for n in SLIDE.findall(stage or "")}
    if corrective and not targets:
        # Generic fix-gates stages put the target in the brief. Ignore incidental
        # mentions on non-repairs and prefer explicit stage labels.
        targets = {int(n) for n in re.findall(r"\bslide[-_ ]?(\d{1,2})\b", brief or "", re.I)}
    for target in sorted(targets):
        n = sum(1 for r in past if target in (r.get("slides") or [r.get("slide")]))
        if n >= cfg["attempts_per_slide"]:
            return (f"BLOCKED: slide {target} already had {n} worker attempts (trial cap {cfg['attempts_per_slide']}). Keep the best "
                    "version on disk and report what is left; a third attempt goes back to the plan.")
    row = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "stage": stage, "corrective": corrective,
           "slide": slide, "slides": sorted(targets), "brief": h}
    p = ledger(slug)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a") as fh:
        fh.write(json.dumps(row) + "\n")
    return ""
