"""right answers of a story about a trade deal that the checks refused (midday-2026-12-26-v9, rehearsed offline before its paid build)"""
import json
from pathlib import Path

import clear_copy as cc
import editorial
import editorial_coordinator as ec

ROOT = Path(__file__).resolve().parents[1]
PACK = ("one-call fact pack\n\n| id | text | source | status |\n"
        "| F06 | Self-employed Indian professionals get EU market access in 17 sectors. | S01 | OK |\n"
        "| F07 | The European Parliament must still give its consent, and the Commission is aiming for provisional application "
        "around summer 2027. | S01 | OK |\n")


def test_provisional_application_is_the_news_not_an_unsure_figure():
    assert ec.provisional(PACK) == set()
    assert set(ec.fact_status(PACK).values()) == {"confirmed"}


def test_a_note_about_a_provisional_figure_still_holds_it_back():
    said = PACK + "\nF06 is provisional: the count is not final.\n"
    assert "F06" in ec.provisional(said) and ec.fact_status(said)["F06"] == "provisional"
    hand = "| F01 | Nifty 25,662.55, provisional | S01 | OK |\n"                      # not our own fact pack: read as before
    assert "F01" in ec.provisional(hand)


def test_the_writer_is_given_words_for_import_duty_that_the_check_accepts():
    head = "Nearly $33 billion of exports will enter Europe without import duty"
    assert editorial.jargon_issues([(2, head)])                                        # left alone, the term is still asked about
    given = cc.explain(head)["import duty"]
    for line in (f"Import duty is {given}.", "Clothes, leather and footwear skip this tax on goods", "It is a tax on imports"):
        assert not [x for x in editorial.jargon_issues([(2, head), (2, line)]) if "import duty" in x], line
    assert "duty-free" in cc.explain("Indian exports may go duty-free")


def test_a_comparison_the_slide_prints_is_not_asked_for_again():
    fact = {"id": "F03", "text": "The EU agreed to give Indian businesses access to 144 service subsectors (compare: India made similar commitments "
            "in 102 subsectors).", "compare": "India made similar commitments in 102 subsectors"}
    slide = {"heading": "The European Union opens 144 service areas to Indian businesses", "cite": "F03", "block": "rows",
             "rows": [{"name": "India opens to Europe", "value": "102", "change": "service areas"}]}
    asked = lambda s: [x for x in cc.one(4, s, {"F03": fact}) if "nothing to size" in x]  # noqa: E731
    assert not asked(slide)
    assert asked({**slide, "rows": [{"name": "IT services", "value": "Included"}]})


def test_the_glossary_is_readable():
    g = json.loads((ROOT / "studio/glossary.json").read_text())
    assert all(any(p in words.lower() for p in g["terms"][t]["plain"]) for t in ("import duty", "customs duty") for words in [g["first_draft"][t]])
