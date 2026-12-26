"""Another cover for a finished story: slide 3's picture follows it, and the story is not read in full again (E-455)."""
import json

import post_state
import repair_round as rr
import slide_fields

CHAIR = {"id": "c", "title": "Raised seat", "alt": "A blue office chair", "echo": {"element": "The towel-backed chair", "s3": "beside a long desk"}}
CLERK = {"id": "a", "title": "The long payslip", "alt": "A clerk with a payslip", "echo": {"element": "The clerk", "s3": "sits on a bench"}}


def deck():
    return {"slides": [{"type": "cover"}, {}, {"heading": "Panel formed", "art": "An open office, no readable papers.", "seedreamAssets": ["old.png"]}, {}, {}]}


def test_the_old_covers_object_leaves_slide_three():
    spec = deck()
    slide_fields.cover_echo(spec, CHAIR)
    assert spec["slides"][2]["seedreamAssets"] == ["old.png"]              # the first cover: nothing older to take back
    slide_fields.cover_echo(spec, CHAIR)
    assert spec["slides"][2]["seedreamAssets"] == ["old.png"]              # the same cover again keeps the paid picture
    slide_fields.cover_echo(spec, CLERK)
    assert "seedreamAssets" not in spec["slides"][2] and "clerk" in spec["slides"][2]["art"]


def test_an_empty_chair_is_no_empty_page():
    art = "The clerk on a bench, no readable papers or signs."
    say = "Replace the empty chair picture with the cover clerk"
    assert not rr.other_subject({"art": art, "heading": "Panel formed"}, say)
    assert not rr.other_subject({"art": "A sheet of paper", "coverEcho": {"element": "x", "s3": "y"}, "heading": "Panel"}, "it is blank")
    assert rr.other_subject({"art": "A sheet of paper on a desk", "heading": "Panel formed"}, "the page is empty")


def decided(tmp_path, monkeypatch, verdict, score, blocking=()):
    monkeypatch.setattr(post_state, "ROOT", tmp_path)
    monkeypatch.delenv("RM_PAID_FRESH", raising=False)
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    old = {"export": "e", "rules": post_state.RULES, "desk": {"verdict": verdict, "slide3": "It shows."}, "freshness": {"a": 1}, "looks": {"1": "a"}, "score": score}
    (d / "cold-read.json").write_text(json.dumps(old))
    (d / "carousel.json").write_text(json.dumps({"slides": [{}] * 8}))
    import cold_read
    monkeypatch.setattr(cold_read, "combined", lambda s: True)
    monkeypatch.setattr(post_state, "since", lambda d, o: ({1, 3}, {1, 3}))
    monkeypatch.setattr(post_state, "blockers", lambda d: list(blocking))
    monkeypatch.setattr(post_state, "refused_before", lambda *a: "")
    monkeypatch.setattr(post_state, "moved_facts", lambda *a: [])
    monkeypatch.setattr(post_state, "own_words", lambda *a: set())
    monkeypatch.setattr(post_state, "files_of", lambda d, o: [f"0{i}.png" for i in range(1, 9)])
    return post_state.decide("x")


def test_a_passed_story_is_looked_at_where_it_changed(tmp_path, monkeypatch):
    got = decided(tmp_path, monkeypatch, "PASS", 5)
    assert got["action"] == "changed" and got["changed"] == [1, 3]


def test_a_story_not_passed_is_read_in_full(tmp_path, monkeypatch):
    assert decided(tmp_path, monkeypatch, "FIX", 5)["action"] == "full"


def test_a_story_the_reader_could_not_follow_is_read_in_full(tmp_path, monkeypatch):
    assert decided(tmp_path, monkeypatch, "PASS", 3)["action"] == "full"
