"""The desk's explicit final verdict, read one way everywhere (P0-B task 3, 2026-12-21).

evening-2026-12-21 ended its desk final with "VOICE PASS … **Final verdict: REVISE.**" and jobs.py done read it as PASS
because it took the last bare PASS/fix token. Only an explicit verdict line counts now:

    Verdict: PASS            Final verdict: REVISE        **Verdict: FAIL**        Verdict: 3 fixes      **Verdict · PASS**

The last such verdict in the last `## Final` section decides. When the verdict opens with its word, the first clause is read
("Verdict: PASS. Fix 1 applied: …" passes; "Verdict: PASS pending the motion review" does not); otherwise the rest of the
line. PASS only with PASS and nothing negative (not PASS, REVISE, FAIL, fixes, block, pending, withheld); anything else —
REVISE, FAIL, fixes, no verdict, no Final section, a verdict naming both — is not ready.
"""
from __future__ import annotations

import re

LINE = re.compile(r"\b(?:final\s+)?(?:desk\s+)?verdict\b\s*(?:\*\*)?\s*[:\-—–·]\s*([^\n]*)", re.I)
NEG = re.compile(r"\bnot\s+(?:a\s+)?pass\b|\bREVISE\b|\bFAIL(?:ED|S)?\b|\bFIX(?:ES)?\b|\bBLOCK(?:ED|S)?\b|\bPENDING\b|"
                 r"\bNOT\s+READY\b|\bNO\s+PASS\b|\bWITHHELD\b|\b\d+\s+changes?\b", re.I)
POS = re.compile(r"\bPASS(?:ED|ES)?\b", re.I)


def final_section(desk: str) -> str:
    return desk.rsplit("## Final", 1)[1] if "## Final" in desk else ""


def verdict(desk: str) -> tuple[str, str]:
    """→ (PASS | REVISE | FAIL | FIX | MISSING | AMBIGUOUS, the verdict line). Reads the last ## Final section only."""
    fin = final_section(desk)
    if not fin:
        return "MISSING", "no ## Final section"
    found = list(LINE.finditer(fin))
    if not found:
        return "MISSING", "the final has no 'Verdict:' line"
    last, body = found[-1].group(0).strip(), found[-1].group(1)
    clause = re.split(r"[.;]\s|\.$|—|\(", re.sub(r"[*_`]", "", body).strip(), maxsplit=1)[0]
    head = clause if re.match(r"\s*(?:PASS|REVISE|FAIL|FIX|\d+\s+(?:fix|change)|not\b)", clause, re.I) else body
    neg, pos = NEG.search(head), POS.search(head)
    if neg and re.search(r"REVISE", neg.group(0), re.I):
        return "REVISE", last
    if neg and re.search(r"FAIL|BLOCK|NOT|NO\s", neg.group(0), re.I):
        return "FAIL", last
    if neg:
        return "FIX", last
    if pos:
        return "PASS", last
    return "AMBIGUOUS", last


def passed(desk: str) -> bool:
    return verdict(desk)[0] == "PASS"


def stale_audit(cd) -> list[str]:
    """the audit must be of the current output: newer than carousel.json and every export in out/ (5 s slack)."""
    from pathlib import Path
    cd = Path(cd)
    au = cd / "audit.txt"
    if not au.exists():
        return ["no audit.txt for the current output (run python3 engine/carousel.py " + cd.name + ")"]
    t = au.stat().st_mtime
    newer = [p for p in [cd / "carousel.json", *sorted((cd / "out").glob("*.png")), *sorted((cd / "out").glob("*.mp4"))]
             if p.exists() and p.stat().st_mtime > t + 5]
    if newer:
        return [f"audit.txt is older than the current output ({newer[0].relative_to(cd)}; re-run the audit)"]
    return []
