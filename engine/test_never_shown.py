"""words nobody sees on the follow slide are no repeat, and take no follow line off it (E-342)"""
import json

import cold_read
import recheck
import repair_round as rr

END = {"type": "end", "line": "Follow The Rupee Magazine as we track drugmakers' deals.", "heading": "Lupin Ltd keeps serving Brazil",
       "cta": "Indian pharma investors can watch for clearance from Brazil's antitrust body."}
STORY = {"type": "clip", "heading": "Lupin Ltd keeps an affiliate in Brazil", "dek": "Customers will have it."}
REPEAT = {"slides": [1, 2, 3], "figure": "Lupin will still serve Brazil through an affiliate", "why": "again"}


def post(tmp_path, end):
    (tmp_path / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover"}, STORY, end]}))
    return tmp_path


def test_a_hidden_heading_is_no_third_telling_and_a_printed_line_is(tmp_path):
    assert cold_read.told_twice({"repeats": [REPEAT]}, post(tmp_path, END)) == []              # the cover and the one slide that tells it
    said = {**END, "cta": "Lupin will still serve Brazil through a local affiliate."}
    assert cold_read.told_twice({"repeats": [REPEAT]}, post(tmp_path, said)) == [REPEAT]
    bond = {"slides": [2, 3], "figure": "The auction raised ₹9,000 crore", "why": "again"}       # told somewhere this rule can't see: it stays
    assert cold_read.told_twice({"repeats": [bond]}, post(tmp_path, END)) == [bond]


def test_the_next_look_reads_the_follow_slide_as_printed(tmp_path, monkeypatch):
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    post(d, END)
    monkeypatch.setattr(recheck, "ROOT", tmp_path)
    text = recheck.words("x", {1})
    assert END["cta"] in text and END["line"] in text and END["heading"] not in text and STORY["heading"] in text


def test_the_reviews_headline_never_takes_the_follow_line_off(tmp_path, monkeypatch):
    monkeypatch.setattr(rr, "words_owner", lambda *a: "copy")
    (tmp_path / "cold-read.json").write_text(json.dumps({"desk": {"clearer": [
        {"slide": 3, "set": {"headline": "Lupin Ltd awaits a decision"}}, {"slide": 2, "set": {"headline": "Lupin Ltd stays in Brazil"}}]}}))
    assert rr.finished_words(tmp_path, {"slides": [{"type": "cover"}, STORY, END]}) == {2: {"heading": "Lupin Ltd stays in Brazil"}}


def test_a_term_the_reader_did_not_know_comes_with_our_plain_words():
    said = rr.in_plain_words("reader: “rating cut from Overweight” — I did not know what Overweight means")
    assert "Overweight = the broker expects the stock to beat its peers" in said
    for kept in ("reader: “the price fell” — I had to guess when", "desk: say Overweight in full"):
        assert rr.in_plain_words(kept) == kept
