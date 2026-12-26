#!/usr/bin/env python3
"""engine/reader_accept.py — a post whose only open findings are the fresh reader's finishes as needs-repair.

Archit, 2026-12-23 (decision card "Should a post finish when only fresh-reader confusions remain after one repair?" → "Yes, finish
as needs-repair"): "After one repair round, a post with only reader confusions left finishes as needs-repair, with them listed.
Figures, desk, freshness and clip still block." None of the 12 saved fresh reads had ever passed (all scored 2–3), so every
controller post stopped at review with nothing else wrong.

What still blocks, checked here again at every use (never taken from the marker):
  the engine's audit and the financial preflight (a printed figure with no cited fact) · the desk's own fixes, its voice and any
  engine line in its final · the freshness review · the cover loop's motion review · the slide review · an audit older than the
  exports · a figure the reader saw told twice (repeats are about figures, so they are not "only confusions").
What is accepted: the reader's confusions, its score under the bar and a sentence it could not say. They are listed on the job
and in RM Inbox as the needs-repair issues; nothing calls the post ready.

The controller (produce.py) writes the marker after the review stage's one repair round; certify (produce_end.py) and
`jobs.py done` read it. The marker is bound to the exports: a new render voids it.
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

MARK = "reader-accepted.json"
RULE = ("Archit 2026-12-23: after one repair round, a post with only fresh-reader confusions left finishes as needs-repair; "
        "figures, desk, freshness and clip still block")


def desk_blockers(d):
    """the desk final's own findings: everything in it except the line that only repeats the fresh reader's FAIL"""
    p = d / "desk.md"
    if not p.is_file() or "## Final" not in p.read_text(errors="ignore"):
        return ["no desk final"]
    fin = p.read_text(errors="ignore").rsplit("## Final", 1)[1]
    out = [ln.strip("- ").strip() for ln in fin.splitlines()
           if re.match(r"-\s*(Fix slide|Engine|the reviewer returned no desk part)", ln.strip())]
    if re.search(r"^Voice:\s*FAIL", fin, re.M):
        out.append("desk: voice FAIL")
    if not re.search(r"^Cold read:", fin, re.M) and not re.search(r"^Verdict:\s*PASS", fin, re.M):
        out.append("desk final has no verdict this rule can read")
    return out


def freshness_blockers(d):
    p = d / "sameness.md"
    if not p.is_file():
        return ["no freshness review (sameness.md)"]
    m = re.findall(r"^Verdict:\s*(PASS|FAIL)", p.read_text(errors="ignore"), re.M)
    return [] if m and m[-1] == "PASS" else ["freshness review is not PASS"]


def motion_blockers(slug):
    import cold_read
    got = cold_read.motion_part(slug)
    if not got:
        return []
    try:
        review = str((json.loads((got[0] / "poster.json").read_text()).get("motion") or {}).get("review") or "")
    except (OSError, ValueError):
        review = ""
    if review.lower().startswith("pass") and not cold_read.motion_passed(got[0]):
        return ["cover loop review is of an earlier cut"]
    return [] if review.lower().startswith("pass") else [f"cover loop review is not PASS ({review[:80] or 'none'})"]


def check(slug, d=None):
    """→ (reader lines accepted, blockers). Accept only when there are reader lines and no blockers."""
    import cold_read
    import desk_verdict
    import slide_review
    d = Path(d or ROOT / "studio/carousels" / slug)
    rec_p = d / "cold-read.json"
    try:
        rec = json.loads(rec_p.read_text()) if rec_p.is_file() else None
        current = cold_read.export_hash(d)
    except (OSError, ValueError) as exc:
        return [], [f"cannot read the fresh read: {exc}"]
    if not rec:
        return [], ["no fresh read"]
    if rec.get("export") != current:
        return [], ["the fresh read is for older exports"]
    import post_state
    if post_state.stale_facts(d, rec):
        return [], post_state.stale_facts(d, rec)
    reader = [x for x in cold_read.verdict(d, rec) if " told twice" not in x]
    blockers = [x for x in cold_read.verdict(d, rec) if " told twice" in x]
    blockers += cold_read.audit_gate(d) + cold_read.money_gate(slug)
    blockers += desk_blockers(d) + freshness_blockers(d) + motion_blockers(slug)
    blockers += list(desk_verdict.stale_audit(d))
    try:
        blockers += slide_review.from_review(d)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        blockers.append(f"cannot verify slide review: {exc}")
    return reader, blockers


def accept(slug, d=None):
    """after the review's one repair round → the accepted lines, or [] (nothing written) when anything else still blocks"""
    import cold_read
    d = Path(d or ROOT / "studio/carousels" / slug)
    reader, blockers = check(slug, d)
    if not reader or blockers:
        return []
    (d / MARK).write_text(json.dumps({"export": cold_read.export_hash(d), "issues": reader, "rule": RULE,
                                      "at": datetime.now(timezone.utc).isoformat(timespec="seconds")},
                                     indent=1, ensure_ascii=False) + "\n")
    return reader


def accepted(slug, d=None):
    """the accepted reader lines when the marker is for the current exports and nothing else blocks now; else None"""
    import cold_read
    d = Path(d or ROOT / "studio/carousels" / slug)
    try:
        mark = json.loads((d / MARK).read_text())
        if mark.get("export") != cold_read.export_hash(d):
            return None
    except (OSError, ValueError):
        return None
    reader, blockers = check(slug, d)
    return None if blockers else reader


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("check", "accepted"):
        sys.exit("reader_accept.py check|accepted <slug>")
    if sys.argv[1] == "check":
        r, b = check(sys.argv[2])
        print("\n".join([f"accepted: {x}" for x in r] + [f"blocks: {x}" for x in b]) or "nothing open")
        sys.exit(0 if r and not b else 1)
    got = accepted(sys.argv[2])
    print("\n".join(got) if got is not None else "not accepted")
    sys.exit(0 if got is not None else 1)
