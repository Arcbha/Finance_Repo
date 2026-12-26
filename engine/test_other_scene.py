"""A picture refused as too like recent posts is bought again on a clean order (E-589). The orders are those of midday-2026-12-25-v2."""
import json

import pytest

import repair_round as rr
import sameness

BELL = ("An Indian company's listing day at a stock exchange: an Indian woman founder in a plain sari and an Indian man press down together on one large brass "
        "bell on a wooden table, small team clapping behind them, editorial photograph, natural light. No flags, no banners. No readable text, no numbers, no names, no logos.")
OLD, NEW = "hanging exchange bell in a trading hall", "A new company nameplate being unwrapped beside an office entrance"


@pytest.fixture
def s(monkeypatch):
    monkeypatch.setattr(sameness, "resting", lambda slug: {"E1": ["a", "b"]})
    monkeypatch.setattr(sameness, "ledger", lambda: {"posts": {}, "elements": {"E1": {"name": OLD, "aliases": []}, "E2": {"name": "painted sailing boat", "aliases": []}}})
    return {"art": BELL, "picture": {"subject": "A listing ceremony with a bell", "kind": "place", "why": "It starts there."}, "artFact": "A bell: starts the clock."}


def ask(s, new=NEW, old=OLD, more=""):
    return rr.other_scene("p", s, f"seen in recent posts: do not show {old}; show {new}.{more}")


def test_the_new_scene_replaces_the_old_one(s):
    art, why = ask(s)
    assert not why and art.startswith(NEW + ". ")
    assert "bell" not in art.lower() and "clapping" not in art and rr.REFUSED not in art
    for kept in ("Editorial photograph, natural light", "Set in India", "No flags, no banners.", "No readable text, no numbers, no names, no logos."):
        assert kept in art
    assert s["picture"]["subject"] == NEW and "bell" not in s["artFact"].lower() and s["refusedScenes"] == [OLD]


def test_another_finding_beside_it_is_no_part_of_the_scene(s):
    assert ask(s, more="; desk: Show the hands.")[0].startswith(NEW + ". ")


def test_a_double_order_saved_earlier_is_cleaned(s):
    s["art"] = BELL + rr.REFUSED + "seen in recent posts: do not show a bell; show A nameplate under wrapping."
    assert "under wrapping" not in ask(s)[0] and "bell" not in ask(s)[0].lower()


@pytest.mark.parametrize("new", ["None", "", "N/A", "something else", "A different picture", "A brass exchange bell in a trading hall"])
def test_the_same_scene_is_not_bought_again(s, new):
    before = json.dumps(s)
    art, why = ask(s, new)
    assert not art and why and json.dumps(s) == before


def test_a_scene_refused_on_this_post_before_is_not_bought(s):
    s["refusedScenes"] = ["pale institutional building facade in a top band"]
    assert "was refused on this post" in ask(s, "An institutional building facade in the evening")[1]


def test_other_refusals_keep_their_own_way(s):
    assert rr.other_scene("p", s, "desk: Regenerate the picture with no lettering on the building.") == ("", "")
    s["coverEcho"] = {"element": "the clerk", "s3": "side-on"}                     # slide 3 shows the cover's character: its scene stays
    assert ask(s) == ("", "")


def test_nothing_is_sent_when_no_other_scene_is_named(s, monkeypatch):
    import slide_build
    spec = {"slides": [{}, s]}
    monkeypatch.setattr(slide_build, "load", lambda slug: spec)
    monkeypatch.setattr(slide_build, "save", lambda *a: pytest.fail("saved"))
    monkeypatch.setattr(slide_build, "art", lambda *a: pytest.fail("bought"))
    assert "no other scene was named" in rr.new_picture("p", 2, f"seen in recent posts: do not show {OLD}; show None")


def test_a_broken_follow_slide_is_the_last_slides_fault_alone(tmp_path):
    """the review's new last line broke the gate, and two pictures just bought were taken back with it"""
    (tmp_path / "carousel.json").write_text(json.dumps({"slides": [{}] * 8}))
    (tmp_path / "audit.txt").write_text("✗ Follow slide · the line is an echo · want its own\n✗ Spacing · slide 5: 12 px · want 24\n✗ Family · none · want one\n")
    assert rr.named_slides(tmp_path, ["✗ Follow slide"]) == {8}
    assert rr.named_slides(tmp_path, ["✗ Follow slide", "✗ Spacing"]) == {5, 8}
    assert rr.named_slides(tmp_path, ["✗ Follow slide", "✗ Family"]) == set()
