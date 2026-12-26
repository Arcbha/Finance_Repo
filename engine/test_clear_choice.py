"""The studio picks the cover whose words need no box over the picture (E-439)."""
import json

import produce_end


def pick(tmp_path, first, **boxed):
    (tmp_path / "cover-settled.json").write_text(json.dumps({"options": [
        {"id": i, "claim": {"plate": "base"} if k == "claim" else {}, "dek": {"plate": "base"} if k == "dek" else {}} for i, k in boxed.items()]}))
    return produce_end.clear_choice(tmp_path, first)


def test_a_clear_cover_replaces_a_boxed_one(tmp_path):
    assert pick(tmp_path, "c", a="", c="claim") == "a" and pick(tmp_path, "a", a="dek", c="") == "c"


def test_the_directors_choice_stands_otherwise(tmp_path):
    assert pick(tmp_path, "c", a="", c="") == "c"
    assert pick(tmp_path, "c", a="claim", c="") == "c"
    assert pick(tmp_path, "c", a="dek", c="claim") == "c"


def test_nothing_settled_yet(tmp_path):
    assert produce_end.clear_choice(tmp_path, "a") == "a"


def test_a_range_on_the_cover_is_read_as_both_its_ends():
    import edition
    slide = {"title": "Morgan Stanley sees central pay bill up 10–20%", "fact": "The bill could rise by 10% to 20%."}
    assert not [x for x in edition.copy_errors(1, slide) if "numbers outside" in x]
    assert [x for x in edition.copy_errors(1, {**slide, "fact": "The bill could rise by up to 20%."}) if "numbers outside" in x]
    assert [x for x in edition.copy_errors(1, {**slide, "title": "Pay bill up 15–20%"}) if "numbers outside" in x]
