"""the creative call's brief with six chosen pictures: only four things change, and nothing is sent"""
from pathlib import Path

import pytest

import artwork_brief as B
import artwork_shortlist as A
import creative_director as C

POST = "evening-2026-12-27-v2"
pytestmark = pytest.mark.skipif(not (B.ROOT / "studio/carousels" / POST / "facts.json").exists(), reason="the saved post is gone")


@pytest.fixture
def pair(tmp_path):
    return B.both(POST, out=tmp_path)


def test_everything_else_in_the_brief_stays(pair):
    old, new = pair["old"][0].splitlines(), pair["new"][0].splitlines()
    kept = [x for x in old if x in new]
    lost = [x for x in old if x not in new]
    assert [x for x in new if x and x in old] == [x for x in kept if x]             # the same lines in the same order
    for part in ("VERIFIED FACTS", "PALETTE SEEDS", "FRESHNESS BRIEF", "- Claim:", "- Boxes stay", "- Colour:", "- The cover is a short loop", "EXAMPLE color.json"):
        assert any(x.startswith(part) for x in kept), part
    assert not [x for x in lost if x.startswith(("- F0", "- p0", "- Claim"))]


def test_the_six_are_the_only_saved_pictures_offered(pair):
    new = pair["new"][0]
    ids = [p["id"] for p in pair["shortlist"]["pictures"]]
    assert len(ids) == 6 and all(new.count(i) == 1 for i in ids)
    assert "taste-sheet" not in new and "OFFERED" not in new and "art.src path" not in new
    assert [Path(s).name for s in pair["new"][1]] == [B.SHEET, "recent.jpg", "palette-seeds.jpg"]


def test_the_new_call_is_no_larger_and_the_sheet_is_not_shrunk(pair):
    s = B.sizes(pair)
    assert s["new"]["characters"] <= s["old"]["characters"] * 1.06           # the six pictures say how they feel (29 December): 130 characters
    w, h, tokens = s["new"]["sheets"][B.SHEET]
    assert (w, h) == (1248, 896) and tokens <= s["old"]["sheets"]["taste-sheet.jpg"][2]


def test_a_held_fact_reaches_neither_the_six_nor_the_facts(pair):
    held = [f["text"] for f in A.rj(B.ROOT / "studio/carousels" / POST / "facts.json")["facts"] if f["status"] != "OK"]
    assert held and not [t for t in held if t[:60] in pair["new"][0]]


def test_no_confirmed_fact_leaves_today_s_call(tmp_path, monkeypatch):
    monkeypatch.setattr(A, "pick", lambda *a, **k: {"pictures": [], "compositions": []})
    got = B.both(POST, out=tmp_path)
    assert got["new"] == got["old"] and not list(tmp_path.iterdir())


def test_a_changed_brief_is_an_error_never_a_guess(pair):
    with pytest.raises(ValueError, match="needs an update"):
        B.rewrite(pair["old"][0].replace("EDITOR ARTWORK OFFERED", "PICTURES"), pair["shortlist"])


def test_the_post_folder_is_not_touched_and_no_call_is_made(tmp_path, monkeypatch):
    monkeypatch.setattr(C, "call", lambda *a, **k: pytest.fail("a paid call"))
    before = {p: p.stat().st_mtime for p in (B.ROOT / "studio/carousels" / POST).iterdir()}
    B.both(POST, out=tmp_path)
    assert before == {p: p.stat().st_mtime for p in (B.ROOT / "studio/carousels" / POST).iterdir()}


def test_no_cloth_no_slide_three_repeat_and_type_is_the_exception(pair):
    new = pair["new"][0]
    for gone in ("cloth swelling", "COVER MOVEMENTS THAT PASSED", "comes back once, on slide 3", "oversized type"):
        assert gone not in new, gone
    assert "Pictures lead" in new and "exception, for ONE option" in new and "who" in new


def test_the_planners_pictures_are_not_handed_over(pair):
    """the trial of 28 December 2026 gave Opus the finished posts' inner pictures, and half its slides came back as the same ones"""
    assert "PICTURES PLANNED" not in pair["new"][0] and "real, named place" in pair["new"][0]


def test_what_archit_asked_after_the_trial(pair):
    new = pair["new"][0]
    for part in ("A picture claims things too", "at least two of", "never only a colour", "what the reader learns", "never by habit", "80 to 96", "could belong to no other story", "SLIDE 8: CLOSE", "free to change", '"view"', '"how": ["concept'):
        assert part in new, part
    assert '"y": 222' not in new


def test_a_trial_sees_nothing_of_what_earlier_posts_looked_like(tmp_path):
    got = B.both(POST, out=tmp_path, alone=True)
    text, sheets = got["new"]
    assert [Path(s).name for s in sheets] == [B.SHEET, "palette-seeds.jpg"]
    for gone in ("recent.jpg", "recent sheet", "FRESHNESS BRIEF", "kite were", "chips against", "PICTURES PLANNED", "comic", "caricature"):
        assert gone not in text, gone
    for part in ("VERIFIED FACTS", "PALETTE SEEDS", "House rules", "- Claim:", "ANSWER SHAPE", '"grade_vf": "eq='):
        assert part in text, part
