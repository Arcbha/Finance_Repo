"""P0-B task 3: only an explicit final desk verdict passes; the audit must be of the current output."""
import os
import time
from pathlib import Path

import desk_verdict as dv

ROOT = Path(__file__).resolve().parent.parent


def fin(body):
    return "## Picks\n| a | 5 | PASS |\n\n## Final\n" + body


def test_evening_2026_12_21_fails_readiness():
    """the real post: 'VOICE PASS' late in the text, then '**Final verdict: REVISE.**' — read as PASS before."""
    f = ROOT / "studio/carousels/evening-2026-12-21/desk.md"
    text = f.read_text() if f.exists() else fin("VOICE PASS. No new defect.\n\n**Final verdict: REVISE.** Second cold read 3/5.\n")
    assert dv.verdict(text)[0] == "REVISE"
    assert not dv.passed(text)


def test_inline_regression_shape():
    assert dv.verdict(fin("Typography clear. VOICE PASS.\n\nCold read: PASS\n\n**Final verdict: REVISE.** loops spent\n"))[0] == "REVISE"


def test_explicit_pass_forms():
    for line in ["Verdict: PASS", "**Verdict: PASS**", "Final verdict: PASS.",
                 "Verdict: Slides not edited; nothing desk-owned is left open. **PASS**"]:
        assert dv.verdict(fin("Cold read: PASS\n" + line + "\n"))[0] == "PASS", line


def test_negative_and_ambiguous_forms():
    cases = {"Verdict: 3 fixes.": "FIX", "Verdict: 1 fix": "FIX", "**Verdict: FAIL** — cannot publish": "FAIL",
             "Verdict: FIXES (not PASS). Cold read FAIL": "FIX", "Verdict: not PASS": "FAIL",
             "Verdict: PASS pending the motion review": "FIX", "Verdict: looks fine": "AMBIGUOUS"}
    for line, want in cases.items():
        got = dv.verdict(fin(line + "\n"))[0]
        assert got == want and got != "PASS", (line, got)


def test_missing_verdict_is_not_pass():
    assert dv.verdict("## Picks\nVerdict: PASS\n")[0] == "MISSING"          # a picks PASS is not a final
    assert dv.verdict(fin("Cold read: PASS\nVOICE PASS\nAll good. PASS\n"))[0] == "MISSING"


def test_last_final_and_last_line_win():
    text = fin("Verdict: 2 fixes\n") + "\n## Final · loop 2\nCold read: PASS\nVerdict: PASS\n"
    assert dv.verdict(text)[0] == "PASS"
    assert dv.verdict(fin("Verdict: PASS\nlater: re-read\nFinal verdict: REVISE\n"))[0] == "REVISE"


def test_combined_review_output_passes(tmp_path):
    """cold_read.save_desk writes 'Verdict: PASS' / 'Verdict: n fixes' — both read correctly."""
    assert dv.verdict(fin("Cold read: PASS\nVoice: PASS\nVerdict: PASS\n"))[0] == "PASS"
    assert dv.verdict(fin("Cold read: FAIL — 2 problem(s)\nVoice: PASS\nVerdict: 2 fixes\n"))[0] == "FIX"


def test_audit_must_be_newer_than_the_output(tmp_path):
    (tmp_path / "out").mkdir()
    (tmp_path / "carousel.json").write_text("{}")
    assert dv.stale_audit(tmp_path)                       # no audit at all
    (tmp_path / "audit.txt").write_text("PASS")
    png = tmp_path / "out/03.png"; png.write_text("x")
    old = time.time() - 60
    os.utime(tmp_path / "audit.txt", (old, old)); os.utime(tmp_path / "carousel.json", (old - 10, old - 10))
    assert "out/03.png" in dv.stale_audit(tmp_path)[0]    # a slide re-rendered after the audit
    os.utime(png, (old - 10, old - 10))
    assert dv.stale_audit(tmp_path) == []


def test_real_desk_shapes():
    assert dv.verdict(fin("News copy unchanged. **Verdict · PASS**\n"))[0] == "PASS"
    assert dv.verdict(fin("Ceiling: clear. Cold read: PASS. Verdict: PASS (desk).\n"))[0] == "PASS"
    assert dv.verdict(fin("Verdict: PASS. Fix 1: slide 2 now reads the date.\n"))[0] == "PASS"
    assert dv.verdict(fin("Verdict: 3 fixes, not PASS. Cold read: NOT RUN\n"))[0] == "FIX"
    assert dv.verdict(fin("**Verdict: FIX — 3 changes** (plus one gate)\n"))[0] == "FIX"
    assert dv.verdict(fin("Verdict: 3 fixes (above). PASS is withheld until the fresh read\n"))[0] == "FIX"
