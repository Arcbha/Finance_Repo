"""the slide-words check refuses what the free dry run refuses, before the cover call is paid for (Lupin, midday-2026-12-20-v2, 25 December)"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import early_checks  # noqa: E402
import edition  # noqa: E402
import slide_build  # noqa: E402

FACT = "Belrise Industries agreed to buy AE Group for €90.82 million on 21 December 2026."
SLUG = "evening-2027-01-05"


@pytest.fixture(autouse=True)
def enrolled(monkeypatch):
    monkeypatch.setattr(early_checks, "on", lambda slug: True)


def post(**over):
    s = {"type": "clip", "component": "BODY 1", "layout": "stack-bottom", "kicker": "The deal", "heading": "Belrise Industries buys AE Group",
         "dek": "Shareholders would own a Spanish parts maker through it.", "block": "para", "copy": ["The price is €90.82 million."],
         "who": "shareholders", "cite": ["F01"], "fact": FACT, "art": "a factory hall",
         "picture": {"subject": "a factory hall", "kind": "place", "why": "where it is made", "medium": "photo"}, **over}
    cover = {"type": "cover", "layout": "full-bleed-caption", "title": "Belrise buys abroad", "dek": "What it means for you."}
    return {"slug": SLUG, "plannedBy": "editorial-coordinator", "slides": [cover, s, {"type": "end", "line": "Follow us"}]}


def words(spec):
    return slide_build.check_all(spec, [2], {"F01": {"id": "F01", "text": FACT, "status": "OK"}}, slide_build.layouts()).get(2, [])


def about_group(found):
    return [x for x in found if "affected group" in x or "group goes inside" in x or "as a label" in x]


def test_a_group_no_line_names_goes_back_to_the_writer():
    spec = post(dek="The deal adds a Spanish parts maker.")
    assert any("name the affected group (shareholders)" in x for x in words(spec))
    spec["slides"][1]["copy"] = ["Shareholders would own it for €90.82 million."]
    assert not about_group(words(spec))


def test_an_open_dek_is_held_to_the_dry_runs_rules():
    for dek in ("For shareholders, the deal adds a Spanish parts maker.", "Shareholders: the deal adds a Spanish parts maker."):
        assert about_group(words(post(dek=dek))), dek
    assert any("advice" in x for x in words(post(dek="Shareholders will definitely gain.")))


def test_the_writer_is_not_asked_to_change_a_locked_dek():
    dek = "For shareholders, the deal adds a Spanish parts maker."
    assert not about_group(words(post(dek=dek, lockedCopy={"dek": dek})))


def test_every_refusal_of_the_dry_run_is_one_the_words_check_gives():
    for over in ({"who": "pension savers"}, {"dek": "Belrise Industries buys AE Group"}, {"heading": " ".join(["Belrise"] * 13)},
                 {"dek": "It rose. It fell. Shareholders saw it."}):
        spec = post(**over)
        s = spec["slides"][1]
        assert [x for x in edition.copy_errors(2, s) if "numbers outside" not in x], over
        assert words(spec), over
