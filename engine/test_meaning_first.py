"""What a word means is said where the reader first meets the word (E-583). The words are those of evening-2026-12-26-v3, first look."""
import copy

import pytest

import clear_copy as cc

SUB = "A subsector is a smaller branch within a wider service industry."
AREAS = "IT, IT-enabled and professional services are among the areas covered."
PLEDGE = "The EU pledged this access under its trade agreement with India."
POST = [
    {"title": "EU pledges steadier access across 144 service subsectors", "dek": "The promise covers Indian IT firms."},
    {"block": "para", "heading": "EU makes commitments across 144 service subsectors", "dek": "Indian IT and professional services firms get a promise of more predictable access.",
     "copy": [PLEDGE, AREAS], "lockedCopy": {"heading": "", "dek": ""}},
    {"block": "para", "heading": "India and EU signed on 16 December 2026", "dek": "They signed the Free Trade Agreement in Brussels.", "copy": ["Negotiations under it ran for nearly two decades."]},
    {"block": "para", "heading": "India makes commitments in 102 service subsectors", "dek": "The commitments run both ways.", "copy": [SUB]},
    {"type": "end", "heading": "Follow The Rupee Magazine"}]


@pytest.fixture
def post():
    return copy.deepcopy(POST)


def longest(slides, words):
    """the checks: a word limit on slide 2 and the repeats"""
    return lambda n: [*(["too long"] if n == 2 and len(" ".join(cc.lines(slides[1])).split()) > words else []), *cc.repeats(slides[:-1]).get(n, [])]


@pytest.mark.parametrize("line, term", [
    (SUB, "subsector"), ("A refund is tax handed back.", "refund"), ("An index is a list of stocks with weights.", "index"),
    ("Promoters are the people who founded or run the company.", "promoters"), ("Back pay is money workers could receive for earlier months.", "back pay"),
    ("A round-trip is one buy and one sell of the same contract.", "round-trip"), ("A buyback means the company buys back its own shares.", "buyback")])
def test_a_meaning(line, term):
    assert cc.meaning(line)[0] == term


@pytest.mark.parametrize("line", [
    "The plan is a merger of two banks.", "This means the price falls.", "That is the biggest single-day gain since the listing.", "It is a holding company.",
    "The toll is a ticket you can't skip.", "The offer is due to open in January.", "Signing is targeted for next year.", "Gold is most of the loans at both lenders.",
    "Gold is the metal they pledge.", "Neutral is not a sell call.", "Buying that day is a mistake.", "A vote is a step towards the merger.", "A deal is weeks away.",
    "A refund is ₹18 of every ₹100 collected.", "Muthoot is a lender.", "A pledge is the start for Muthoot.", "Most are the people who run it.",
    "A buyback is the company buying back its own shares: the price sits 21.2% above the close."])
def test_no_meaning(line):
    assert cc.meaning(line) is None


def test_the_late_meaning_is_found_and_the_cover_may_use_the_word(post):
    assert cc.late_meanings(post[:-1]) == [("subsector", 2, 4, SUB)]
    assert "explained only on slide 4" in cc.unexplained(post[:-1])[2][0] and 1 not in cc.unexplained(post[:-1])
    post[1]["heading"] = "EU makes commitments to Indian firms"               # only the cover uses it before
    assert cc.late_meanings(post[:-1]) == []


def test_a_slide_that_says_it_in_its_own_words_is_enough(post):
    post[1]["copy"][1] = "Subsectors are narrower service areas, including IT, IT-enabled and professional services."
    assert cc.late_meanings(post[:-1]) == []


def test_it_moves_when_a_full_line_stays_behind(post):
    stays = "EU businesses selling these services would find the rules easier to plan around."
    post[3]["copy"] = [f"{SUB} {stays}"]
    assert cc.meaning_first(post, longest(post, 60)) == ["slide 2: says what “subsector” means, where it is first used; it moved from slide 4"]
    assert SUB in " ".join(post[1]["copy"]) and PLEDGE in " ".join(post[1]["copy"]) and post[3]["copy"] == [stays]
    assert cc.late_meanings(post[:-1]) == []


def test_a_slide_with_nothing_else_keeps_it_unless_the_writer_is_next(post):
    before = copy.deepcopy(post)
    assert cc.meaning_first(post, longest(post, 60)) == [] and post == before
    assert "slide 4 gets a new line" in cc.meaning_first(post, longest(post, 60), writer_next=True)[0]
    assert "says slide 2 again" in cc.repeats(post[:-1])[4][0]


def test_only_a_line_told_elsewhere_makes_room(post):
    post[2]["dek"] = "The trade agreement was signed in Brussels, and access was pledged by the EU to India."
    cc.meaning_first(post, longest(post, 45), writer_next=True)
    assert post[1]["copy"] == [SUB, AREAS]


@pytest.mark.parametrize("line", ["The EU may still pledge access under this agreement with India.", "The EU pledged India access to 144 areas."])
def test_no_figure_and_no_condition_is_cut_for_it(post, line):
    post[2]["dek"] = "Under the trade agreement access to areas was still pledged by the EU to India."
    post[1]["copy"] = [line, AREAS]
    before = copy.deepcopy(post)
    assert cc.meaning_first(post, longest(post, 45), writer_next=True) == [] and post == before
    assert 2 in cc.unexplained(post[:-1])                                       # the writer is asked instead


def test_a_locked_body_and_a_slide_not_open_stay(post):
    post[1]["lockedCopy"]["copy"] = post[1]["copy"]
    assert cc.meaning_first(post, longest(post, 60), writer_next=True) == []
    del post[1]["lockedCopy"]["copy"]
    assert cc.meaning_first(post, longest(post, 60), [4], writer_next=True) == []


def test_capital_is_explained_where_a_lender_holds_less_of_it():
    s = lambda line: [{"title": "x"}, {"block": "para", "heading": "RBI weighs relief", "copy": [line]}]  # noqa: E731
    assert "less capital" in cc.unexplained(s("Lenders could also hold less capital under the proposals."))[2][0]
    assert not cc.unexplained(s("Lenders could also hold less capital, their own money set aside for losses."))
    assert not cc.unexplained(s("The company raised venture capital."))


def test_the_writers_loop_moves_it_and_asks_only_for_the_later_slide(post, tmp_path, monkeypatch):
    import json

    import slide_build as sb
    slides = post
    for n, s in enumerate(slides[1:-1], 2):
        s.update(type="clip", component=f"BODY {n}", cite="F01", kicker="Trade pact terms", layout="stack-bottom", art="a harbour at work",
                 picture={"subject": "a harbour", "kind": "literal", "why": "trade moves by sea"})
        s["said"] = s.pop("copy")
    slides[1]["lockedCopy"] = {k: slides[1][k] for k in ("heading", "dek")}
    said = {str(n): {"kicker": s["kicker"], "art": s["art"], "picture": s["picture"], "copy": s.pop("said")} for n, s in enumerate(slides[1:-1], 2)}
    (tmp_path / "carousel.json").write_text(json.dumps({"slug": "p", "plannedBy": "editorial-coordinator", "slides": slides}))
    (tmp_path / "facts.json").write_text(json.dumps({"facts": [{"id": "F01", "text": "The EU and India signed.", "status": "OK"}]}))
    monkeypatch.setattr(sb, "folder", lambda slug: tmp_path)
    monkeypatch.setattr(sb, "check_all", lambda sp, nums, pack, allowed: {n: ["no copy"] for n in nums if not sp["slides"][n - 1].get("copy")})
    monkeypatch.setattr(cc, "on", lambda slug: True)
    monkeypatch.setattr(cc, "read", lambda sl, pack=None, nums=None, slug="": {n: p for n, p in {**cc.unexplained(sl[:-1]), **cc.repeats(sl[:-1])}.items() if nums is None or n in nums})
    new, asked = "EU businesses gain a clearer view of the Indian market.", []

    def ask(msg):
        asked.append(msg)
        return (said if len(asked) == 1 else {"4": {"copy": [new]}}), {}
    assert sb.plan("p", ask_fn=ask) == 0
    done = json.loads((tmp_path / "carousel.json").read_text())["slides"]
    assert SUB in " ".join(done[1]["copy"]) and done[3]["copy"] == [new]
    assert len(asked) == 2 and "says slide 2 again" in asked[1] and "explained only on" not in asked[1]
