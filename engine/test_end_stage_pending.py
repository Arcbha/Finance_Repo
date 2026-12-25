"""token plan S5: end-stage gates print as pending in a draft audit, never as a ✗ to fix, and still fail the verdict"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import carousel  # noqa: E402


def test_cover_still_is_pending():
    assert carousel.end_stage_pending("Cover moves", "slide 1 is a still")


def test_weak_loop_is_a_real_fail():
    assert not carousel.end_stage_pending("Cover moves", "peak 3% · mean 1.0% of the frame moves")


def test_missing_review_is_pending():
    assert carousel.end_stage_pending("Sameness review", "no sameness.md (freshness agent: review <slug>); no elements recorded (sameness.py record)")


def test_review_with_resting_elements_is_a_real_fail():
    assert not carousel.end_stage_pending("Sameness review", "review verdict is not PASS; resting elements used: x")
    assert not carousel.end_stage_pending("Sameness review", "no sameness.md (freshness agent); resting elements used: x")


def test_other_gates_never_pending():
    assert not carousel.end_stage_pending("Follow accent", "slide 1 is a still")


def test_pending_rows_skip_autofix_but_keep_verdict(tmp_path):
    import audit_learn
    import autofix
    txt = ("FAIL — 2 gate(s)\ncarousel x\n◌ Cover moves · slide 1 is a still · pending end stage — do it once every ✗ gate "
           "passes, not before · want loop\n✗ Spacing · slide 2 tight · want 24 px\n")
    (tmp_path / "audit.txt").write_text(txt)
    assert set(autofix.failing(tmp_path)) == {"Spacing"}
    assert [f["gate"] for f in audit_learn.parse(txt)] == ["Spacing"]


def test_an_older_review_waits_for_the_next_look_and_a_refusal_does_not():
    """a new cover loop is judged by the look that follows it: the older PASS stopped the loop stage before that look (E-319)"""
    old = "review is older than the latest render — review again"
    assert carousel.end_stage_pending("Sameness review", old)
    assert not carousel.end_stage_pending("Sameness review", f"{old}; resting elements used: x")
    assert not carousel.end_stage_pending("Sameness review", f"review verdict is not PASS; {old}")
