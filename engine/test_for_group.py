"""the affected group stands inside a sentence, never bolted on as "For <group>, …" (evening-2026-12-21-v3, E-241)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import edition  # noqa: E402

FACT = "Belrise Industries agreed to buy AE Group for €90.82 million; shares closed at ₹279 on 21 December 2026."


def errs(heading, dek, who):
    return [e for e in edition.copy_errors(3, {"heading": heading, "dek": dek, "who": who, "fact": FACT})
            if "affected group" in e or "never as an opening" in e]


def test_a_group_bolted_on_in_front_is_refused():
    out = errs("Belrise Industries signs through its UK subsidiary",
               "For Belrise Industries shareholders, the holding company owns AE Group.", "Belrise Industries shareholders")
    assert len(out) == 1 and "never as an opening" in out[0]
    assert errs("Belrise Industries signs", "Shareholders would own AE Group through it.", "Belrise Industries shareholders") == []
    assert errs("Bond auction", "For Indian bond market investors, the RBI rejected two offers.", "Indian bond market investors")


def test_the_group_inside_the_sentence_passes():
    assert errs("Bond auction", "Indian bond market investors saw the RBI reject two offers.", "Indian bond market investors") == []


def test_for_as_a_plain_word_is_no_label():
    for dek in ("For the first time since 2019, banks cut rates.", "For now, Belrise Industries shareholders wait.",
                "Fortis Healthcare rose 3%, its best day in a month."):
        assert not edition.FOR_GROUP.search(dek)


def test_an_index_name_is_no_figure():
    s = {"heading": "Nifty 50 fell 1.1% on Wednesday", "dek": "Traders saw the Nifty 50 slip.", "who": "traders",
         "fact": "The Nifty fell 1.1% on Wednesday."}
    assert not [e for e in edition.copy_errors(2, s) if "numbers outside fact" in e]


def test_the_reviews_own_opening_goes_inside_the_sentence():
    """a right line was refused twice for "For <group>:" alone (midday-2026-12-20-v2, E-319)"""
    from repair_round import group_inside
    said = group_inside("For Indian pharma investors: Lupin Ltd keeps serving Brazil through a local affiliate.", "Indian pharma investors")
    assert said == "What matters to Indian pharma investors: Lupin Ltd keeps serving Brazil through a local affiliate."
    assert not errs("Lupin Ltd keeps serving Brazil", said, "Indian pharma investors")
    assert group_inside("Gold loan borrowers: the lender may sell the gold.", "gold loan borrowers").startswith("What matters to gold loan borrowers: The")
    for kept in ("Bond investors lost two offers.", "Bond investors, who bid high, lost.", "For now, bond investors wait."):
        assert group_inside(kept, "bond investors") == kept


def test_a_group_in_the_reviews_own_words_goes_inside_too():
    from repair_round import group_inside
    said = group_inside("For gold borrowers, costlier pledged gold can ease the risk of auction. JPMorgan still expects weaker prices.", "borrowers")
    assert said.startswith("What matters to gold borrowers: Costlier pledged gold") and said.endswith("weaker prices.")
    assert not [e for e in errs("Gold rose today", said, "gold borrowers") if "opening" in e]


def test_a_group_the_post_names_elsewhere_is_not_forced_into_the_line():
    """"What matters to shareholders: Friday brought a 0.51% fall" was code's sentence, and the reader stopped at it (evening-2026-12-19-v2, E-404)"""
    from repair_round import group_inside, group_told
    here = {"heading": "Patanjali Foods closed at ₹311.40 on Friday", "copy": ["Friday’s close was below the buyback price."]}
    line = "For shareholders, Friday, 18 December brought a 0.51% fall from Thursday’s ₹313 close."
    told = {"slides": [{"title": "₹965 crore on hold", "dek": "Shareholders now have to wait."}, here]}
    alone = {"slides": [{"title": "₹965 crore on hold", "dek": "The company will wait."}, here]}
    assert group_inside(line, "shareholders", told, 2) == "Friday, 18 December brought a 0.51% fall from Thursday’s ₹313 close."
    assert group_inside(line, "shareholders", alone, 2).startswith("What matters to shareholders: Friday")
    assert group_told(told, 2, "shareholders") and not group_told(alone, 2, "shareholders")
    s = {**here, "dek": "Friday brought a fall.", "who": "shareholders", "fact": "₹311.40"}
    assert any("affected group" in x for x in edition.copy_errors(2, s))
    assert not any("affected group" in x for x in edition.copy_errors(2, {**s, "whoTold": True}))
