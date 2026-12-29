"""six saved pictures for one story: 2 subject, 2 idea, 1 medium, 1 unexpected; the same few are not shown again and again"""
import json, subprocess, sys
from collections import Counter
from pathlib import Path

import pytest
from PIL import Image

import artwork_shortlist as A

def ok(*texts):
    return [{"text": t, "status": "OK"} for t in texts]


STORY = ok("Gold fell 5% as the Fed lifted rates", "Bullion lost value and gold demand dropped")


def rows(n=40):
    media = ["photo", "print", "collage", "craft", "3D", "illustration"]
    return [{"id": f"p{i:02d}", "medium": media[i % 6], "composition": ["close", "pattern", "centred"][i % 3],
             "suits": [["fall", "policy"], ["rise"], []][i % 3], "shows": [["gold"], [], ["train"], []][i % 4]} for i in range(n)]


def test_six_places_each_with_its_reason():
    got = A.pick(rows(), "a-post", STORY)
    assert [p["why"] for p in got["pictures"]] == ["subject", "subject", "idea", "idea", "medium", "unexpected"]
    assert len({p["id"] for p in got["pictures"]}) == 6
    by = {r["id"]: r for r in rows()}
    assert all("gold" in by[p["id"]]["shows"] for p in got["pictures"][:2])
    assert all({"fall", "policy"} & set(by[p["id"]]["suits"]) for p in got["pictures"][2:4])
    assert max(Counter(p["medium"] for p in got["pictures"]).values()) <= A.PER_MEDIUM


def test_the_same_post_gets_the_same_six():
    assert A.pick(rows(), "a-post", STORY) == A.pick(rows(), "a-post", STORY)


def test_among_equals_a_picture_just_shown_rests():
    past = []
    for i in range(3):
        ids = [p["id"] for p in A.pick(rows(120), f"post-{i}", STORY, past)["pictures"]]
        assert not set(ids) & {x for h in past for x in h}
        past.append(ids)


def test_the_one_right_picture_comes_back_and_says_why():
    r = [{**x, "shows": []} for x in rows()]
    r[7]["shows"] = ["gold"]
    got = A.pick(r, "a-post", STORY, [["p07"], ["p01"]])["pictures"][0]
    assert got["id"] == "p07" and got["why"] == "subject" and got["match"] == "shows gold"
    assert got["again"] == "shown 2 shortlists ago; no rested picture fits nearly as well"


def test_a_much_better_idea_beats_a_rested_weak_one():
    r = [{"id": f"p{i}", "medium": f"m{i}", "composition": "close", "suits": s, "shows": []} for i, s in enumerate([["fall"], ["people"], [], [], [], [], []])]
    story = ok("Shares fell and slipped and dropped, a record decline", "The regulator and the RBI spoke", "Its chairman left")
    assert A.pick(r, "a-post", story, [["p0"]])["pictures"][0]["id"] == "p0"


def test_an_association_is_not_a_subject():
    """Codex, 2026-12-28: airline → bus, China → dragon or tiger, oil → tin or food"""
    for text in ("SpiceJet, the airline, cancelled flights", "China and the US agreed a truce", "Crude oil rose past $90 a barrel"):
        assert A.subjects([text, text]) == []
    r = [{"id": t, "medium": t, "composition": "", "suits": [], "shows": [t]} for t in ("bus", "tiger", "food", "gold")]
    assert "subject" not in {p["why"] for p in A.pick(r, "a-post", ok("SpiceJet, the airline, cancelled flights"))["pictures"]}


def test_a_passing_mention_is_not_a_subject():
    assert A.subjects(["Sebi opened a probe", "Its chairman spoke", "Gold rose too"]) == []
    assert A.subjects(["Sebi opened a probe", "Gold rose too", "Gold loans grew"]) == ["gold"]


def test_every_picture_says_what_links_it():
    got = A.pick(rows(), "a-post", STORY)["pictures"]
    assert all(p["match"] for p in got)
    assert got[-1]["match"] == "no link looked for"


def test_a_small_library_still_fills_what_it_can():
    assert len(A.pick(rows(5), "a-post", STORY)["pictures"]) == 5
    assert A.pick([], "a-post", STORY)["pictures"] == []


def test_a_story_with_no_known_words_still_gets_six():
    assert len(A.pick(rows(), "a-post", ok("zebra quartz"))["pictures"]) == 6


def test_an_unusable_picture_is_never_offered():
    r = rows(12)
    for x in r[:6]:
        x["usable"] = False
    assert not {x["id"] for x in r[:6]} & {p["id"] for p in A.pick(r, "a-post", STORY)["pictures"]}


@pytest.mark.parametrize("status", ["DROPPED", "HOLD", "SINGLE-SOURCE,", "", None])
def test_only_confirmed_facts_steer_the_choice(status):
    bad = {"text": "The railway collapsed in a gold fraud", "status": status}
    assert A.pick(rows(), "a-post", [*STORY, bad]) == A.pick(rows(), "a-post", STORY)
    assert A.pick(rows(), "a-post", [bad])["pictures"] == []


def test_a_fact_s_own_background_line_does_not_steer_it():
    assert A.pick(rows(), "a-post", [{**f, "why": "a train war", "background": "tigers"} for f in STORY]) == A.pick(rows(), "a-post", STORY)


def test_layouts_offered_are_the_longest_unused():
    used = list(A.COMPOSITIONS)[:5]
    assert not set(A.compositions(used)) & set(used)
    assert len(A.compositions(list(A.COMPOSITIONS))) == 3


def shelf(tmp_path, *ids):
    for i in ids:
        d = tmp_path / "bookmarks" / i
        d.mkdir(parents=True)
        Image.new("RGB", (40, 60), (200, 30, 30)).save(d / "01.jpg")
        (d / "bookmark.json").write_text(json.dumps({"id": i, "images": ["01.jpg"], "note": "a gold coin"}))
    return tmp_path / "bookmarks"


def test_a_picture_saved_later_joins_alone(tmp_path, monkeypatch):
    s, cat = shelf(tmp_path, "one", "two"), tmp_path / "catalogue.json"
    A.save([{"id": "one", "medium": "print", "composition": "close", "suits": ["fall"], "shows": []}], cat)
    opened, real = [], A.measure
    monkeypatch.setattr(A, "measure", lambda p: opened.append(p.parent.name) or real(p))
    assert A.sync(cat, s) == (["two"], 0)
    assert opened == ["two"]
    new = A.catalogue(cat)[1]
    assert new["medium"] == "new" and new["shows"] == ["gold"] and new["look"]["shape"] == "tall"
    assert A.catalogue(cat)[0]["suits"] == ["fall"]
    assert A.sync(cat, s) == ([], 0) and opened == ["two"]


def test_a_new_picture_takes_the_unexpected_place():
    r = rows() + [{"id": "today", "medium": "new", "composition": "", "suits": [], "shows": []}]
    last = A.pick(r, "a-post", STORY)["pictures"][-1]
    assert (last["id"], last["why"]) == ("today", "unexpected")


def test_a_removed_or_broken_picture_does_no_harm(tmp_path):
    s, cat = shelf(tmp_path, "one"), tmp_path / "catalogue.json"
    (s / "bad").mkdir(); (s / "bad/01.jpg").write_text("not a picture"); (s / "bad/bookmark.json").write_text('{"images": ["01.jpg"]}')
    A.save([{"id": "gone", "medium": "print", "suits": [], "shows": []}], cat)
    assert A.sync(cat, s) == (["one"], 1)
    assert [r["id"] for r in A.catalogue(cat)] == ["one"]


def test_what_the_creative_call_said_is_kept(tmp_path):
    cat = tmp_path / "catalogue.json"
    A.save([{"id": "one", "medium": "new", "composition": "", "suits": [], "shows": []}], cat)
    A.learn("one", "collage", "pattern", ["deal", "nonsense"], cat)
    assert A.catalogue(cat)[0] == {"id": "one", "medium": "collage", "composition": "pattern", "suits": ["deal"], "shows": []}
    with pytest.raises(SystemExit):
        A.learn("two", "collage", path=cat)


def test_the_real_catalogue_is_sound():
    c = A.catalogue()
    assert len({r["id"] for r in c}) == len(c) > 100
    assert all(set(r["suits"]) <= set(A.STORY) for r in c)
    assert not any("subjects" in r for r in c)
    shown = {t for r in c for t in r["shows"]}
    assert set(A.SUBJECT) <= shown
