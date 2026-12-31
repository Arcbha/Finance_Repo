"""is a right line worth reading (E-696): told to the writer, never a stop. Offline, no model"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deal_words as W  # noqa: E402
import worth  # noqa: E402

COVER = {"type": "cover", "title": "Frauds of ₹48,379 crore reported"}
END = {"type": "end", "line": "Follow The Rupee Magazine to check later motor claim counts."}


def slides(last):
    return [COVER, {"heading": "Cases reported fell to 10,085", "dek": "Banks had reported 23,707 a year earlier."}, {"heading": "Older cases were reported afresh", "dek": "A court ruling asked for that."},
            {"heading": "Cooperative lenders are moving websites", "dek": "54 of 55 have done so."}, last, END]


def test_an_ending_names_what_to_look_for_in_any_words():
    for x in ("Watch pending claims in the next RBI report.", "Brazil's regulator must approve the sale.", "The board meets on 28 December to consider a dividend.", "See whether banks pass the rise on."):
        assert not worth.review(slides({"heading": "H", "dek": x})), x
    assert list(worth.review(slides({"heading": "The tool reaches 31 banks", "dek": "It flags accounts used to move stolen money."}))) == [5]
    assert not worth.review(slides({"heading": "The tool reaches 31 banks", "dek": "It flags accounts used to move stolen money."}), "premarket-2026-12-31")          # a roundup owes none


def test_a_slide_with_nothing_new_is_named_and_one_new_figure_is_enough():
    same = {"heading": "Fewer cases reported by banks", "dek": "The cases banks reported fell from a year earlier."}
    s = slides({"heading": "H", "dek": "Watch the next report."})
    s[3] = same
    assert list(worth.review(s)) == [4]
    s[3] = {**same, "dek": "The cases banks reported fell 57% from a year earlier."}
    assert not worth.review(s)


def test_it_never_stops_a_post(monkeypatch):
    monkeypatch.setattr(worth, "on", lambda slug: True)
    monkeypatch.setattr(W, "on", lambda slug: True)
    s = slides({"heading": "The tool reaches 31 banks", "dek": "It flags accounts used to move stolen money."})
    assert 5 in W.unclear("x", s) and W.stops("x", {"slides": s}, {}) == []


def test_the_two_wordings_code_puts_right(monkeypatch):
    monkeypatch.setattr(worth, "on", lambda slug: True)
    spec = {"slides": [COVER, {"heading": "H", "rows": [{"name": "Private insurers, FY22 and FY26", "value": "around 74%", "change": "ratio stayed there"}, {"name": "State-run, FY26", "value": "110.3%", "change": "stayed there"}]}, dict(END)]}
    assert len(worth.polish("x", spec, lambda n: [], lambda n: [])) == 2
    assert "change" not in spec["slides"][1]["rows"][0] and spec["slides"][1]["rows"][1]["change"]          # one year only: the cell still says something
    assert spec["slides"][2]["line"] == "Follow The Rupee Magazine for the next motor claim count."
    spec["slides"][2] = dict(END)
    assert not worth.polish("x", spec, lambda n: [], lambda n: [spec["slides"][2]["line"]] if "next" in spec["slides"][2]["line"] else []) and spec["slides"][2] == END          # refused: as it was


def test_the_plans_own_answer_is_kept_and_a_missing_slide_dropped():
    spec = {"slides": slides({"heading": "H"})}
    worth.keep({"reader": {"question": "Is my bank less safe?", "surprise": 2, "explanation": 3, "counterpoint": 0}}, spec)
    assert spec["reader"] == {"question": "Is my bank less safe?", "surprise": 2, "explanation": 3}
    del spec["reader"]
    worth.keep({"reader": {"surprise": 6, "explanation": "3", "counterpoint": True}}, spec)
    assert "reader" not in spec
