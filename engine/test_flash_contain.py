"""P0-C: trial posts — capped repairs per edition, two attempts per slide, no identical repair, enforced kind limits."""
import flash_contain as fc
import json as _json
from pathlib import Path as _Path
TRIAL = _json.loads((_Path(__file__).resolve().parent.parent / "studio/model-routing.json").read_text())["provider_readiness"]["hold_slugs"][0]

CFG = {"repairs_per_edition": 5, "attempts_per_slide": 2}


def test_identical_repair_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(fc, "ROOT", tmp_path)
    assert fc.admit("p", "fix-gates", "Fix the spacing on slide 4", CFG) == ""
    assert "word for word" in fc.admit("p", "fix-gates-2", "Fix  the spacing on slide 4 ", CFG)
    assert fc.admit("p", "fix-gates-2", "Move the dek 32 px down on slide 4", CFG) == ""


def test_five_repairs_per_edition(tmp_path, monkeypatch):
    monkeypatch.setattr(fc, "ROOT", tmp_path)
    for i in range(5):
        assert fc.admit("p", f"repair-{i}", f"brief {i}", CFG) == ""
    assert "trial cap 5" in fc.admit("p", "repair-6", "brief 6", CFG)
    assert fc.admit("p", "facts", "read the sources", CFG) == ""         # non-corrective work is not counted


def test_two_attempts_per_slide(tmp_path, monkeypatch):
    monkeypatch.setattr(fc, "ROOT", tmp_path)
    assert fc.admit("p", "slide-3-copy", "a", CFG) == ""
    assert fc.admit("p", "fix-slide3", "b", CFG) == ""
    assert "slide 3 already had 2" in fc.admit("p", "s3-polish", "c", CFG)
    assert fc.admit("p", "slide-4-copy", "d", CFG) == ""


def test_slide_parse():
    assert fc.slide_of("slide-7") == 7 and fc.slide_of("fix-s2") == 2 and fc.slide_of("facts") is None
    assert fc.slide_of("slides") is None


def test_only_trial_posts(monkeypatch):
    assert fc.applies(TRIAL)
    assert not fc.applies("midday-2026-12-22")


def test_flash_agent_enforces_for_trials():
    from pathlib import Path
    src = (Path(fc.__file__).parent / "flash_agent.py").read_text()
    assert "enforce = enforce or trial" in src and "flash_contain.admit(" in src


def test_generic_repairs_count_explicit_slide_targets(tmp_path, monkeypatch):
    monkeypatch.setattr(fc, "ROOT", tmp_path)
    assert not fc.admit("p", "facts", "slide 3 in source")
    assert not fc.admit("p", "fix-gates", "Fix slide 3 and slide 4")
    assert not fc.admit("p", "fix-gates", "Adjust slide 3 contrast")
    assert "slide 3 already had 2" in fc.admit("p", "repair", "Change slide 3 spacing")
    assert not fc.admit("p", "fix-s4", "New headline")
    assert "slide 4 already had 2" in fc.admit("p", "fix-slide4", "Another headline")
    assert len(fc.rows("p")) == 4


def test_trial_repair_ceiling_is_independent_of_name():
    for stage in ("fix", "polish-cover", "mandatory", "revise-slides"):
        assert fc.trial_limit(stage, 40, 20) == 20
    assert fc.trial_limit("facts", 60, 20) == 60
    assert fc.trial_limit("repair", 5, 20) == 5
