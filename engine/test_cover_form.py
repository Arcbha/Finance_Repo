import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cover_form import needs, repeats  # noqa: E402


def cover(form, claim, dek=None):
    return {"form": form, "claim": {"lines": [claim]}, **({"dek": {"lines": [dek]}} if dek else {})}


def test_a_line_that_says_the_headline_again():
    assert repeats("Why did Karur Vysya Bank *pause* its app?", "The lender briefly stopped its customers from using mobile banking.")
    assert repeats("Nifty falls again", "The Nifty dropped again.")


def test_a_line_that_adds_a_reason_a_date_or_a_figure():
    for claim, dek in (("Why did Karur Vysya Bank pause its app?", "Suspicious internet addresses."),
                       ("Sensex sinks 1.09%", "Wednesday was its third fall in a row."),
                       ("SpiceJet seeks up to ₹55 billion", "The airline needs money to shore up its finances.")):
        assert not repeats(claim, dek)


def test_each_form_keeps_its_own_rule():
    assert not needs(cover("headline", "Sebi wants a wider trading freeze"))
    assert needs(cover("headline", "Sebi wants a wider trading freeze", "It is a draft."))
    assert needs(cover("context", "Who could face the freeze?"))
    assert needs(cover("context", "Who could face the freeze?", "This is a much longer line than eight words can ever be."))
    assert needs(cover("poem", "Sebi"))


def test_news_that_is_not_final_is_not_told_as_done():
    facts = ["The European Parliament must still give its consent to the India–EU trade deal on services."]
    assert needs(cover("headline", "EU opens services to India in trade deal"), facts)
    assert not needs(cover("headline", "EU pledges India steadier services trade"), facts)
