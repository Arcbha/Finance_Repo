"""engine/validation_gate.py: a test build of an edition starts only with every validation switch on (Account 2, 25 Dec)"""
import json
from pathlib import Path

import validation_gate as vg

ROUTING = json.loads((Path(__file__).resolve().parent.parent / "studio/model-routing.json").read_text())
TEST = {"controller_test": True}


def test_a_test_copy_in_no_list_is_refused_before_anything_is_bought():
    ok, why = vg.check("premarket-2099-12-28-v2", TEST, ROUTING)
    assert not ok and "validation.slugs.premarket" in why and "Nothing was bought" in why


def test_every_declared_validation_story_passes():
    for kind, slugs in ROUTING["validation"]["slugs"].items():
        for slug in slugs:
            assert vg.check(slug, TEST, ROUTING) == (True, f"{slug}: every validation switch is on"), slug


def test_a_live_build_or_a_reel_is_never_stopped_here():
    assert vg.check("premarket-2099-12-28", {"why": "scheduled 07:00"}, ROUTING)[0]
    assert vg.check("flow-2026-12-25", TEST, ROUTING)[0]
    assert not vg.check("midday-2099-01-01-v2", {"why": "VALIDATION V1 story 6"}, ROUTING)[0]


def test_studio_run_calls_the_gate_before_any_model():
    from pathlib import Path
    s = (Path(__file__).resolve().parent / "studio_run.sh").read_text()
    gate = s.index("python3 engine/validation_gate.py")
    assert s.index("python3 engine/enrol.py") < gate < s.index("bash engine/planner_studio_run.sh")


def test_add_declares_a_story_with_a_siblings_switches_and_keeps_the_layout():
    text = (Path(__file__).resolve().parent.parent / "studio/model-routing.json").read_text()
    new = vg.add("premarket-2099-12-28-v2", text)
    assert vg.check("premarket-2099-12-28-v2", TEST, json.loads(new))[0]
    assert len(new.splitlines()) == len(text.splitlines()) and vg.add("premarket-2099-12-28-v2", new) == new


def test_a_story_newer_than_its_posts_cutoff_is_refused_before_it_is_queued(tmp_path, monkeypatch):
    """midday-2026-12-26-v8 (E-557): a story of 17:55 can't be told by a midday post"""
    link, two = "https://example.com/gold.html", "https://example.com/two.html"
    (tmp_path / "news/morning/2026-12-26").mkdir(parents=True)
    (tmp_path / "news/morning/2026-12-26/candidates.json").write_text(json.dumps({"candidates": [
        {"newest": "2026-12-26T17:55:32+05:30", "links": [link]}, {"newest": "2026-12-26T17:55:32+05:30", "links": [two, "https://example.com/early.html"]}]}))
    monkeypatch.setattr(vg, "ROOT", tmp_path)
    ok, why = vg.check("midday-2026-12-26-v8", {**TEST, "note": f"Editor's story link: {link}"}, ROUTING)
    assert not ok and "17:55" in why and "Nothing was bought" in why
    assert vg.late("evening-2026-12-26-v2", link) == "" and vg.late("midday-2026-12-26-v8", two) == ""
    assert vg.late("midday-2026-12-26-v8", None) == "" and vg.late("midday-2026-12-26-v8", "https://example.com/other") == ""
