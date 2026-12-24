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
