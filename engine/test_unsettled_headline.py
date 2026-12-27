"""A headline that tells an estimate or a proposal as settled (E-593). The facts and headlines are those of the saved posts named."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import claims  # noqa: E402

JEFFERIES = "Jefferies estimates that gold loan growth could moderate to 25% to 30% following the price correction, which could reduce overall retail credit growth by 2.5-3 percentage points or more."
OCTOBER = "Retail gold loan growth across banks and NBFCs eased to around 67% in October 2026, compared with 101% in March."
LISTED = "Companies getting listed after the issuance of the circular will be covered from the first day of the second quarter following their listing quarter, Sebi proposed."
TOP = "The top 1,000 listed companies, excluding benchmark constituents, will come under the extended framework from July 1, 2027, Sebi proposed on 24 December 2026."
CELLS = "JM Financial forecast: India domestic solar cell manufacturing capacity grows from 50 GW in December 2026 to 90 GW by June 2027."
LISTING = "PhonePe's IPO is likely to list in late January or early February 2027."


def said(head, *facts, **more):
    return claims.forecast({"heading": head, **more}, [{"text": f} for f in facts])


@pytest.mark.parametrize("head, fact, word", [
    ("RBI weighs gold loan relief as retail credit growth slows", JEFFERIES, "could"),
    ("Sebi gives newly listed companies a later start", LISTED, "proposed"),
    ("Sebi ties new listings to their listing quarter", LISTED, "proposed"),
    ("Sebi sets start date for 1,000 listed companies", TOP, "proposed"),
    ("Domestic cell capacity rises to 90 GW", CELLS, "forecast"),
    ("PhonePe lists in early 2027", LISTING, "likely"),
])
def test_a_headline_keeps_the_doubt_of_its_fact(head, fact, word):
    assert word in said(head, fact)[0]


def test_a_doubt_elsewhere_on_the_slide_is_no_cover_for_the_headline():
    assert said("RBI weighs gold loan relief as retail credit growth slows", JEFFERIES, dek="Jefferies sees gold loan growth easing to 25% to 30%.")
    assert said("Domestic cell capacity rises to 90 GW", CELLS, dek="JM sees it by June 2027.")
    assert not said("Cell capacity", CELLS, dek="JM sees 90 GW by June 2027.")          # the lines below stand together, as before


@pytest.mark.parametrize("head, fact", [
    ("Sebi proposes a later start for new listings", LISTED),
    ("Sebi proposes a start date for 1,000 companies", TOP),
    ("Sebi’s draft remains open for feedback", "Sebi has sought public comments on the proposals and the draft circular by January 14, 2027."),
    ("Gold loan growth may slow further, Jefferies says", JEFFERIES),
    ("Jefferies expects retail credit growth to slow", JEFFERIES),
    ("Will retail credit growth slow?", JEFFERIES),
    ("RBI weighs relief for gold loans", JEFFERIES),
    ("PhonePe plans to list in early 2027", LISTING),
    ("EU pledges steadier access across 144 service subsectors", "The EU has agreed to provide Indian businesses more predictable access to 144 service subsectors."),
    ("Sebi clears Baanganga Gold’s ₹720 crore IPO", "Baanganga Gold & Diamond Ltd has received final observations from Sebi for its proposed ₹720 crore IPO."),
    ("Patanjali Foods pauses its ₹965-crore buyback", "Patanjali Foods has put its proposed ₹965-crore share buyback on hold and will revisit its terms."),
])
def test_a_headline_that_says_no_more_than_its_fact_passes(head, fact):
    assert not said(head, fact, dek="The board could still change its terms.")


def test_the_certain_part_of_a_fact_may_be_told_as_certain():
    assert not said("Retail gold loan growth slows to about 67%", JEFFERIES, OCTOBER)
    assert not said("Sebi sets start date for 1,000 listed companies", TOP, "Sebi set July 1, 2027 as the start date for the top 1,000 listed companies.")
    both = "Acme's retail sales fell 5% in October, and Acme's export sales could fall 9% next year."
    assert not said("Acme’s retail sales fall", both) and said("Acme’s export sales fall", both)


def test_code_words_it_where_it_can_and_tells_the_repair_where_not():
    s = {"heading": "RBI weighs gold loan relief as retail credit growth slows", "lockedCopy": {"heading": "x"}, "fact": JEFFERIES}
    assert claims.set_right(s, {}) and s["heading"] == s["lockedCopy"]["heading"] == "RBI weighs gold loan relief as retail credit growth may slow"
    assert not claims.set_right(s, {}) and not claims.forecast(s, [{"text": JEFFERIES}])
    s = {"heading": "Sebi gives newly listed companies a later start", "fact": LISTED}
    assert claims.set_right(s, {}) and s["heading"] == "Sebi proposes a later start for newly listed companies"
    s = {"heading": "Sebi ties new listings to their listing quarter", "fact": LISTED}
    assert not claims.set_right(s, {}) and "say “proposes”" in claims.forecast(s, [{"text": LISTED}])[0]


@pytest.mark.parametrize("head, fact", [
    ("Rupee weakens against the US dollar", "The rupee closed at 92.93 per dollar, down 0.1%. Traders say the rupee may weaken to 93 against the US dollar."),
    ("Home loan rates fall after RBI cut", "Banks lowered home loan rates by 25 bps. Home loan rates could fall further in April."),
    ("Sebi tightens margin rules for brokers", "The margin rules for brokers, which Sebi proposed in May, take effect from January 1."),
])
def test_what_did_happen_is_not_put_in_doubt_because_more_may_follow(head, fact):
    s = {"heading": head, "fact": fact}
    assert not said(head, fact) and not claims.head_kept(s, fact) and s["heading"] == head


@pytest.mark.parametrize("head, fact", [
    ("Home loan rates fall in April", "Banks lowered home loan rates by 25 bps. Home loan rates could fall further in April."),
    ("Sebi tightens margin rules for brokers", "Margin rules for brokers will take effect from January 1, Sebi proposed."),
])
def test_what_is_still_to_come_stays_in_doubt(head, fact):
    assert said(head, fact)
