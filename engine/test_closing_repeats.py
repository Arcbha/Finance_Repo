"""A closing that repeats a story slide is the line that changes, never the story slide (E-452)."""
import json

import cold_read
import repair_round as rr


def findings(tmp_path, monkeypatch, figure, slides):
    story = {"type": "statement", "heading": "The IPO pays the sellers", "dek": "They sell 50,660,446 shares.", "block": "para", "copy": ["This is an offer for sale."]}
    spec = {"slides": [{"type": "cover"}, story, {**story, "copy": ["It lists in 2027."]}, {"type": "end", "heading": "Follow The Rupee Magazine to see who gets paid"}]}
    row = {"slides": slides, "figure": figure, "why": "told already"}
    (tmp_path / "cold-read.json").write_text(json.dumps({"repeats": [row], "confusions": [], "desk": {}}))
    monkeypatch.setattr(rr, "words_owner", lambda d, s, n: "copy")
    monkeypatch.setattr(rr, "finished_words", lambda d, s: {})
    monkeypatch.setattr(cold_read, "told_twice", lambda rec, d: [row])
    monkeypatch.setattr(rr.slide_build if hasattr(rr, "slide_build") else __import__("slide_build"), "facts", lambda s: {})
    import post_state
    monkeypatch.setattr(post_state, "standing", lambda d, rec: rec)
    return rr.review_findings(tmp_path, spec)


def test_the_closing_changes(tmp_path, monkeypatch):
    f, = findings(tmp_path, monkeypatch, "Who gets the IPO money", [2, 4])
    assert f["slide"] == 4 and "look out for next" in f["what"]


def test_two_story_slides_are_as_before(tmp_path, monkeypatch):
    f, = findings(tmp_path, monkeypatch, "Who gets the IPO money", [2, 3])
    assert f["slide"] in (2, 3) and "remove it here" in f["what"]
