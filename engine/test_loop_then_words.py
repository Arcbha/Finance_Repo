"""a redo of the cover loop: the lines the last look wrote are printed before the next look is paid for (E-319)"""
import json

import pytest

import produce
import repair_round as rr


@pytest.mark.parametrize("ran, taken", [("loop", True), ("render", False)])
def test_the_saved_lines_go_on_before_the_next_look(tmp_path, monkeypatch, ran, taken):
    d = tmp_path / "midday-2026-12-20-x"
    d.mkdir()
    (d / "carousel.json").write_text("{}")
    (d / ".produce-review.json").write_text(json.dumps({"status": "done", "needs_repair": ["slide 8: not clear"]}))
    calls = []
    monkeypatch.setattr(produce, "stages_for", lambda slug: [produce.Stage(n, "x", (), (), ()) for n in (ran, "review")])
    monkeypatch.setattr(produce, "run_stage", lambda slug, st, *a, **k: calls.append(st.name) or produce.StepResult(st.name, "done", []))
    monkeypatch.setattr(produce, "show_stopped", lambda *a: None)
    for name, got in (("resume", None), ("settled", None), ("carry_on", []), ("loop_again", ""), ("second_due", False), ("take_up", ["reader: not clear"])):
        monkeypatch.setattr(rr, name, lambda *a, got=got, **k: got)
    monkeypatch.setattr(produce, "repair_round", lambda slug, st, d: (calls.append("repair") or produce.StepResult("repair", "done", []), True))
    produce.run("midday-2026-12-20-x", d=d)
    assert calls == ([ran, "repair", "review"] if taken else [ran, "review"])
