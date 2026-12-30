"""The feeling travels from the plan to the shortlist and is checked by the creative call; a stock scene is never the fallback; the first
picture can win over the corrected one. No model is called."""
import json

import pytest

import art_direction as D
import artwork_shortlist as S
import artwork_tone as T
import cold_read
import edition_plan as ep
import recheck
from test_recheck import FIRST, GOOD, SLUG, post  # noqa: F401

FACTS = [{"id": "F01", "status": "OK", "text": "Alpha Bank froze the accounts of 4,000 customers on 5 January 2099"}]


@pytest.fixture
def desk(tmp_path, monkeypatch):
    for m in (D, T):
        monkeypatch.setattr(m, "ROOT", tmp_path)
    monkeypatch.setattr(D, "on", lambda name, slug: True)
    monkeypatch.setattr(D, "is_open", lambda slug: False)              # switch 37 has its own tests: a refused chart gets a page there (test_open_direction.py)
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    (d / "facts.json").write_text(json.dumps({"facts": FACTS}))
    return d


def test_off_the_plan_is_asked_nothing_and_keeps_nothing():
    spec = {"slides": []}
    D.keep_feeling("x", {"feeling": {"mood": "alarm"}}, spec)
    assert D.ask_feeling("x") == "" and spec == {"slides": []} and ep.rules("premarket-2099-01-05") == ep.story_rules("premarket-2099-01-05")
    assert D.ask_choice("x", [4], True) == ("", [])


def test_the_plans_word_reaches_the_shortlist(desk):
    assert all(m in D.ask_feeling("x") for m in T.MOODS)
    spec = {"slides": []}
    D.keep_feeling("x", {"feeling": {"mood": "Alarm.", "second": "ruling", "because": "customers cannot reach their money"}}, spec)
    (desk / "carousel.json").write_text(json.dumps(spec))
    got = T.known("x")
    assert (got["mood"], got["second"], got["from"]) == ("alarm", "ruling", "plan")
    assert "calls this news alarm" in D.feeling_line(got) and T.NEVER["alarm"] in D.feeling_line(got)


@pytest.mark.parametrize("said", [None, "alarm", {}, {"mood": "gloomy"}, {"mood": None}])
def test_no_word_or_a_strange_one_is_never_a_problem(desk, said):
    spec = {}
    D.keep_feeling("x", {"feeling": said}, spec)
    (desk / "carousel.json").write_text(json.dumps(spec))
    assert spec == {} and T.known("x")["from"] == "words"


def test_the_creative_call_can_overrule_the_plan_and_a_wrong_reference_is_dropped(desk, monkeypatch):
    (desk / "carousel.json").write_text(json.dumps({"feeling": {"mood": "triumph"}}))
    monkeypatch.setattr(T, "cards", lambda: {"p1": {"tone": ["celebratory"], "playful": 4}, "p2": {"tone": ["sombre"], "playful": 1}})
    order = {"medium": "Photograph", "view": "eye level", "shows": "a locked door", "relations": ["one door"], "visible": ["the door"], "never": []}
    opts = [{"id": i, "approach": a, "art": {"order": dict(order), "ref": [f"studio/artwork/bm-{r}/01.jpg"]}} for i, a, r in (("a", "reference", "p1"), ("c", "hybrid", "p2"))]
    reply = {"color": {}, "cover_spec": {"mood": "alarm", "options": opts}}
    done = D.answer(reply, "x")
    assert reply["feeling"] == {"plan": "triumph", "words": "", "creative": "alarm", "agree": False, "left_out": ["p1"]}
    assert opts[0]["approach"] == "direction" and not opts[0]["art"]["ref"] and opts[1]["art"]["ref"] and any("does not suit alarm" in x for x in done)
    D.keep("x", reply)
    assert json.loads((desk / "picture-orders.json").read_text())["feeling"]["agree"] is False


def test_every_mood_has_its_line():
    assert set(T.NEVER) == set(T.MOODS)


def rows(n=40):
    media = ("photo", "print", "craft", "illustration")
    return [{"id": f"p{i}", "medium": media[i % 4], "composition": f"c{i % 9}", "suits": ["rise"] if i % 3 else [], "shows": []} for i in range(n)]


def test_with_a_feeling_the_same_pictures_do_not_come_back_every_time():
    R, facts, cards = rows(), [{"status": "OK", "text": "Alpha shares rose 5% on Monday"}], {}
    for i, r in enumerate(R):
        cards[r["id"]] = {"tone": ["confident"] if i % 5 < 3 else ["sombre"], "playful": 1, "polish": 3}
    past, m = [], {"mood": "gain", "second": ""}
    for k in range(6):
        got = S.pick(R, f"s{k}", facts, past, mood=m, cards=cards)["pictures"]
        assert len(got) == 6 and not any(cards[x["id"]]["tone"] == ["sombre"] for x in got)
        assert len({x["medium"] for x in got}) >= 2
        past.append([x["id"] for x in got])
    assert len({i for ids in past for i in ids}) >= 18                    # 24 fit at all


@pytest.mark.parametrize("art,heading,stock", [
    ("A stock exchange trading floor with screens out of focus: shows the market", "Alpha's debt fell", True),
    ("Bombay Stock Exchange building facade", "Three IPOs open", True),
    ("The National Stock Exchange building: the business being valued", "NSE's own shares go on sale", False),
    ("Reserve Bank of India building: the central bank responsible", "RBI cut its rate", False),
    ("Bank staff across a meeting table in an office: a talk", "Alpha Bank cut its rate", True),
    ("Gold bangles in a pawnbroker's tray: the loan's security", "Gold loans doubled", False),
    ("An Indian port handling imported cargo: the trade behind it", "Imports rose", False)])
def test_a_scene_that_fits_any_market_story(art, heading, stock):
    assert bool(D.stock_scene({"artFact": art, "heading": heading})) == stock


def test_such_a_scene_becomes_a_page_of_type_at_most_three_times(desk):
    (desk / "cover-strategy.md").write_text("SLIDE 2: SCALE | this line does not work\n")
    (desk / "color.json").write_text(json.dumps({"tokens": {}, "accent": "#8C1546", "counter": "#0F6E5C", "ground": "#F3E9D8"}))
    slides = [{"type": "cover"}] + [{"type": "clip", "block": "para", "heading": f"Heading {n}", "copy": ["Body"], "art": "A trading floor: the market"} for n in range(2, 7)] + [{"type": "end"}]
    spec = {"slides": slides}
    done = D.prepare("x", spec)
    typed = [n for n, s in enumerate(slides, 1) if s.get("drawn") == "TYPE ONLY"]
    assert typed == [2, 3, 4] and sum("set in type" in x for x in done) == 3 and sum("LOOK AT THIS" in x for x in done) == 2, done
    again = D.prepare("x", spec)
    assert [n for n, s in enumerate(slides, 1) if s.get("drawn")] == typed and not any("set in type" in x for x in again)


@pytest.fixture
def bought_again(post, monkeypatch, tmp_path):  # noqa: F811
    import repair_round
    import slide_build
    monkeypatch.setattr(D, "ROOT", tmp_path)
    monkeypatch.setattr(D, "on", lambda name, slug: True)
    monkeypatch.setattr(slide_build, "ROOT", tmp_path)
    monkeypatch.setattr(slide_build, "load", lambda slug: json.loads((post.d / "carousel.json").read_text()))
    monkeypatch.setattr(slide_build, "save", lambda slug, spec: (post.d / "carousel.json").write_text(json.dumps(spec)))
    monkeypatch.setattr(repair_round, "compose_slides", lambda slug, nums: "")
    picture = lambda: json.loads((post.d / "carousel.json").read_text())["slides"][3]["seedreamAssets"][0]  # noqa: E731
    monkeypatch.setattr(repair_round, "render", lambda slug: (post.d / "out/04.png").write_bytes(b"with " + picture().encode()))
    for x in ("first", "second"):
        (tmp_path / f"{x}.jpg").write_bytes(x.encode())
    cold_read.save(SLUG, FIRST)
    spec = json.loads((post.d / "carousel.json").read_text())
    old = {**spec["slides"][3], "art": "one", "seedreamAssets": ["first.jpg"]}
    spec["slides"][3] = {**old, "art": "two", "seedreamAssets": ["second.jpg"]}
    (post.d / "carousel.json").write_text(json.dumps(spec))
    (post.d / "out/04.png").write_bytes(b"with second.jpg")
    D.remember(SLUG, 4, old, "desk: the hand has six fingers")
    post.picture, post.old = picture, json.loads((post.d / "cold-read.json").read_text())
    return post


def job(p):
    return {"changed": [4], "own": [], "pictures": [4], "old": p.old, "clip": False}


def test_the_look_that_is_bought_anyway_can_put_the_first_picture_back(bought_again):
    p = bought_again
    p.answer = {**GOOD, "picture_choice": [{"slide": 4, "keep": "first", "why": "it shows the locked door"}]}
    recheck.run(SLUG, job(p))
    assert len(p.sent) == 1 and "six fingers" in p.sent[0] and "first.jpg" in p.sent[0]
    assert p.picture() == "first.jpg"
    rec = json.loads((p.d / "cold-read.json").read_text())
    assert rec["export"] == cold_read.export_hash(p.d) and "picture_choice" not in rec             # the review is bound to what is printed
    assert not D.to_choose(SLUG, [4])                                                           # asked once


@pytest.mark.parametrize("said", [None, [], [{"slide": 4, "keep": "new", "why": "x"}], [{"slide": 5, "keep": "first"}], ["first"]])
def test_otherwise_the_new_picture_stays(bought_again, said):
    p = bought_again
    p.answer = {**GOOD, **({"picture_choice": said} if said is not None else {})}
    recheck.run(SLUG, job(p))
    assert p.picture() == "second.jpg"


def test_a_first_picture_the_audit_refuses_is_taken_out_again(bought_again, monkeypatch):
    p = bought_again
    monkeypatch.setattr(cold_read, "audit_gate", lambda d: ["Spacing"] if p.picture() == "first.jpg" else [])
    assert "could not go back" in D.choose(SLUG, [{"slide": 4, "keep": "first", "why": "x"}], [4])[0] and p.picture() == "second.jpg"


def test_a_picture_recent_posts_already_showed_never_comes_back(bought_again):
    D.choice_file(SLUG).unlink()
    D.remember(SLUG, 4, {"seedreamAssets": ["first.jpg"]}, "seen in recent posts: do not show coins")
    assert not D.choice_file(SLUG).exists()
