"""Archit 2026-12-23, decision card → "Yes, finish as needs-repair": after one repair round a post with only fresh-reader
confusions left finishes as needs-repair; figures, desk, freshness and clip still block (engine/reader_accept.py)."""
import json

import pytest

import cold_read
import desk_verdict
import produce
import reader_accept
import repair_round as rr
import slide_review
from test_repair_round import SLUG, controller

DESK_READER_ONLY = """# Desk

## Final · combined review (2026-12-23T10:00:00+00:00)

Why: the story holds.
Cold read: FAIL — 2 problem(s) in cold-read.json
Voice: PASS
Verdict: 1 fix
"""


@pytest.fixture
def post(tmp_path, monkeypatch):
    d = tmp_path / SLUG
    d.mkdir()
    rec = {"export": "E1", "what": "Nifty fell as chip stocks slid overnight in the US",
           "why": "a selloff in American chip makers reached Asian markets this morning",
           "soWhat": "Indian investors holding tech funds may see a weak open today",
           "confusions": [{"slide": 4, "line": "basis points", "why": "term not explained"}], "repeats": [], "score": 3}
    (d / "cold-read.json").write_text(json.dumps(rec))
    (d / "desk.md").write_text(DESK_READER_ONLY)
    (d / "sameness.md").write_text("# Freshness\n\nVerdict: PASS\n")
    state = {"export": "E1", "gates": [], "money": [], "slides": [], "stale": []}
    monkeypatch.setattr(cold_read, "export_hash", lambda dd: state["export"])
    monkeypatch.setattr(cold_read, "audit_gate", lambda dd: state["gates"])
    monkeypatch.setattr(cold_read, "money_gate", lambda s: state["money"])
    monkeypatch.setattr(cold_read, "motion_part", lambda s: None)
    monkeypatch.setattr(desk_verdict, "stale_audit", lambda dd: state["stale"])
    monkeypatch.setattr(slide_review, "from_review", lambda dd: state["slides"])
    return d, rec, state


def test_only_reader_confusions_are_accepted_and_listed(post):
    d, _, _ = post
    got = reader_accept.accept(SLUG, d)
    assert any("basis points" in x for x in got) and any("reader score 3" in x for x in got)
    assert reader_accept.accepted(SLUG, d) == got


@pytest.mark.parametrize("what", ["money", "gates", "desk", "fresh", "repeat", "slides", "stale"])
def test_figures_desk_freshness_and_the_rest_still_block(post, what):
    d, rec, state = post
    if what == "money":
        state["money"] = ["slide 2: 8% has no cited fact"]
    elif what == "gates":
        state["gates"] = ["audit.txt is not PASS"]
    elif what == "desk":
        (d / "desk.md").write_text(DESK_READER_ONLY.replace("Why:", "- Fix slide 3: the date is wrong\n\nWhy:"))
    elif what == "fresh":
        (d / "sameness.md").write_text("Verdict: FAIL\n")
    elif what == "repeat":
        (d / "cold-read.json").write_text(json.dumps({**rec, "repeats": [{"slides": [2, 7], "figure": "25,900"}]}))
    elif what == "slides":
        state["slides"] = ["slide review: slide 3 visual not described"]
    else:
        state["stale"] = ["audit.txt is older than the exports"]
    assert reader_accept.accept(SLUG, d) == [] and not (d / reader_accept.MARK).exists()


def test_a_new_render_voids_the_acceptance(post):
    d, _, state = post
    assert reader_accept.accept(SLUG, d)
    state["export"] = "E2"
    assert reader_accept.accepted(SLUG, d) is None


def test_the_desk_blocking_later_voids_it_too(post):
    d, _, state = post
    assert reader_accept.accept(SLUG, d)
    state["money"] = ["a figure lost its fact"]
    assert reader_accept.accepted(SLUG, d) is None


def test_the_controller_goes_on_after_the_repair_round(tmp_path, monkeypatch):
    d, log, runner, calls = controller(tmp_path, monkeypatch, {"retry": False, "fixed": [], "left": [
        rr.finding("words", "fresh reader: slide 4: basis points", 4)]}, "review", times=9)
    monkeypatch.setattr(reader_accept, "accept", lambda slug, dd: ["slide 4: ‘basis points’ — term not explained"])
    for f in ("cold-read.json", "desk.md"):                  # a failed review still saves its answer
        (d / f).write_text("{}")
    rows = produce.run(SLUG, runner, d, repair=produce.repair_round)
    review = [r for r in rows if r.step == "review"]
    assert review[-1].status == "done" and "needs-repair" in review[-1].problems[0]
    assert rows[-1].step == "done", rows[-1]
    assert calls == ["review"] and log.count("review") == 1


def test_no_repair_round_no_acceptance(tmp_path, monkeypatch):
    d, _, runner, _ = controller(tmp_path, monkeypatch, None, "review", times=9)       # an outage: nothing was repaired
    monkeypatch.setattr(reader_accept, "accept", lambda slug, dd: ["x"])
    rows = produce.run(SLUG, runner, d, repair=produce.repair_round)
    assert rows[-1].step == "review" and rows[-1].status == "failed"


def test_certify_passes_only_reader_lines_that_were_accepted(monkeypatch, tmp_path):
    import produce_end
    monkeypatch.setattr(produce_end, "render", lambda slug, *a: (0, ""))
    produce_end.render.started = 0
    monkeypatch.setattr(produce_end, "failing", lambda *a, **k: [])
    monkeypatch.setattr(produce_end, "crashed", lambda *a: [])
    monkeypatch.setattr(produce_end, "folder", lambda slug: tmp_path)
    monkeypatch.setattr(cold_read, "problems", lambda dd: ["fresh reader: slide 4: ‘basis points’ — term not explained"])
    monkeypatch.setattr(reader_accept, "accepted", lambda slug, dd: None)
    assert produce_end.certify(SLUG) == 1
    monkeypatch.setattr(reader_accept, "accepted", lambda slug, dd: ["slide 4: ‘basis points’ — term not explained"])
    assert produce_end.certify(SLUG) == 0
    monkeypatch.setattr(cold_read, "problems", lambda dd: ["the fresh read is for older exports"])
    assert produce_end.certify(SLUG) == 1


@pytest.mark.parametrize("change,paid", [({}, 0), ({"retry": False}, 1), ({"recheck": None}, 1), ({"lines": []}, 1)])
def test_a_saved_second_review_with_only_confusions_is_not_bought_again(tmp_path, monkeypatch, change, paid):
    """run 15 of premarket-2026-12-23: a new request finishes from the saved verdict, and only from one made after a repair round (E-184)"""
    d, log, runner, _ = controller(tmp_path, monkeypatch, {"retry": False, "fixed": [], "left": []}, "review", times=9)
    produce.run(SLUG, runner, d, repair=produce.repair_round, stop_after="loop")
    lines = change.get("lines", ["slide 4: ‘basis points’ — term not explained"])
    monkeypatch.setattr(reader_accept, "accept", lambda slug, dd: lines)
    (d / "cold-read.json").write_text(json.dumps({"recheck": change.get("recheck", {"slides": [4]})}))
    (d / "desk.md").write_text("x")
    (d / ".repair-round.json").write_text(json.dumps({"req": "the build before", "stages": {"review": {"status": "done", "retry": change.get("retry", True)}}}))
    (d / ".produce-review.json").write_text(json.dumps({"step": "review", "status": "failed", "problems": ["x"]}))
    before = log.count("review")
    rows = produce.run(SLUG, runner, d, repair=produce.repair_round)
    assert (log.count("review") > before) == bool(paid)
    if not paid:
        assert rows[-1].step == "done" and rows[-1].status == "done"


def test_saying_who_a_company_is_tells_nothing_twice(tmp_path):
    """"AE Group, a Spanish aircraft-parts maker" on slide 2 was a repeat of slide 4's story (test 39, E-236)"""
    import cold_read
    told = {"repeats": [{"slides": [1, 2, 4], "figure": "Spanish aircraft-parts maker"}]}
    slides = [{}, {"dek": "This would buy AE Group, a Spanish aircraft-parts maker."}, {}, {"copy": ["AE Group is a Spanish aircraft-parts maker."]}]
    (tmp_path / "carousel.json").write_text(json.dumps({"slides": slides}))
    assert cold_read.told_twice(told) and not cold_read.told_twice(told, tmp_path)
    both = {"repeats": [{"slides": [2, 3, 4], "figure": "Spanish aircraft-parts maker"}]}
    assert cold_read.told_twice(both, tmp_path)[0]["slides"] == [3, 4]
    assert cold_read.told_twice({"repeats": [{"slides": [2, 4], "figure": "€90.82 million"}]}, tmp_path)
