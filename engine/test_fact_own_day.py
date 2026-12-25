"""a fact that only carries the day its article came out is still that article's own sentence (E-312)"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import claims  # noqa: E402
import fact_pack  # noqa: E402

PAGE = """# Lupin sells Brazilian arm Medquimica for $40 million; here's what changes
2026-12-20T11:51:16+05:30

What does Medquimica do? Medquimica has been part of the Lupin Group since 2015. Following the divestment, Lupin will continue to serve the Brazilian market through a dedicated local affiliate.
"""
STAYS = "Following the divestment, Lupin will continue to serve the Brazilian market through a dedicated local affiliate"


def row(text, page=PAGE, *more):
    rows = [{"id": f"F{n:02d}", "text": t, "sources": ["S01"]} for n, t in enumerate((text, *more), 1)]
    return fact_pack.check(rows, {"S01": page}, single_source=True, dates=True)[0]


def status(text, page=PAGE):
    """HOLD also when the claim gave way to the article's own sentence: the claim itself did not get through"""
    r = row(text, page)
    return ("HOLD" if r["reason"] == "own_words" else r["status"]), r["text"]


def test_the_articles_own_day_does_not_hold_a_true_sentence():
    assert status(f"{STAYS}, as of 20 December 2026.") == ("OK", f"{STAYS}.")          # and is printed without it
    assert status(f"{STAYS}, as reported on 20 December 2026.")[0] == "OK"


def test_the_day_may_stand_anywhere_in_the_sentence():
    assert status("After the divestment announced on 20 December 2026, Lupin will continue to serve the Brazilian market through a dedicated local affiliate.")[0] == "OK"
    assert status("After the divestment announced on 14 December 2026, Lupin will continue to serve the Brazilian market through a dedicated local affiliate.")[0] == "HOLD"


def test_a_date_the_article_never_prints_does_not_reach_the_slide():
    page = PAGE + "\nThe company has filed its draft papers confidentially with the market regulator."
    assert status("The company filed its draft papers confidentially with the market regulator on 20 December 2026.", page) == \
        ("OK", "The company filed its draft papers confidentially with the market regulator.")


def test_the_articles_own_year_and_weekday_are_not_missing():
    """answers of 23 and 24 December: "in November 2026" for "in November", "on Tuesday, 22 Dec 2026" for "On Tuesday" (E-314)"""
    page = ("# Gold\n2026-12-22T21:00:00+05:30\n\nOn Tuesday, gold fell for a third straight session to more than a three-week low. "
            "Monthly inflation slowed in November amid lower energy costs, but underlying price pressures persisted.")
    assert status("Gold fell for a third straight session on Tuesday, 22 Dec 2026, to more than a three-week low.", page)[0] == "OK"
    assert status("Monthly inflation slowed in November 2026 amid lower energy costs, but underlying price pressures persisted.", page)[0] == "OK"
    assert status("Monthly inflation slowed in November 2025 amid lower energy costs, but underlying price pressures persisted.", page)[0] == "HOLD"
    assert status("Gold fell for a third straight session on Friday, 18 Dec 2026, to more than a three-week low.", page)[0] == "HOLD"


def test_a_denial_in_the_next_sentence_is_not_the_facts():
    page = ("# Papers\n2026-12-21T13:00:00+05:30\n\nThe company has filed its draft papers confidentially with market regulator Sebi. It filed them with "
            "both stock exchanges for its proposed mainboard offering, without mentioning any further details.")
    assert status("The company has filed draft papers confidentially with regulator Sebi and both exchanges for a proposed mainboard offering.", page)[0] == "OK"
    assert status("The company has not filed draft papers confidentially with regulator Sebi and both exchanges for a proposed mainboard offering.", page)[0] == "HOLD"


def test_a_sale_of_a_subsidiary_keeps_the_approval_it_still_needs():
    need = "The transaction is subject to customary conditions, including approval by Brazil's Administrative Council for Economic Defense (CADE)."
    rows = [{"id": "F01", "text": "Lupin agreed on 20 December 2026 to sell its Brazilian subsidiary Medquimica for $40 million.", "status": "OK", "verified_in": ["S01"]}]
    rows = claims.keep_condition(rows, {"S01": PAGE + "\n" + need})
    assert [(r["id"], r["reason"]) for r in rows[1:]] == [("F02", "condition")] and "CADE" in rows[1]["text"]
    assert not claims.DEAL.search("The company sells inhalers in Brazil.")


def test_any_other_day_still_has_to_be_in_the_article():
    assert status(f"{STAYS}, as of 14 December 2026.")[0] == "HOLD"
    assert status(f"{STAYS}, as of 20 December 2025.")[0] == "HOLD"
    assert status(f"{STAYS} from 20 December 2026.")[0] == "HOLD"               # a claim about when it happens, not the article's day
    assert status(f"{STAYS}, as of 20 December 2026.", PAGE.replace("2026-12-20T11:51:16+05:30", ""))[0] == "HOLD"


def test_the_day_never_makes_an_untrue_sentence_true():
    assert status("Following the divestment, Lupin will no longer serve the Brazilian market, as of 20 December 2026.")[0] == "HOLD"
    assert status("Lupin will build a second factory in Brazil with a dedicated local partner, as of 20 December 2026.")[0] == "HOLD"


# E-315: a fact without a figure is judged by whether the article supports it, not by its wording
DEAL = """# Lupin sells Brazilian arm Medquimica to Biolab
2026-12-20T11:51:16+05:30

Lupin has agreed to sell its Brazilian subsidiary Medquimica to Biolab Farma Genericos. Medquimica has been part of the Lupin Group since 2015.

The buyer might raise fresh debt from Brazilian lenders to pay for the purchase, Biolab executives told analysts. Meanwhile, Cipla sells its own respiratory medicines in Brazil through several regional distributors.
"""
FALSE = [
    "Biolab Farma Genericos has agreed to sell its Brazilian subsidiary Medquimica to Lupin.",                  # who did what
    "Lupin has agreed to sell its Brazilian subsidiary Medquimica to Cipla.",                                  # another company
    "Medquimica has been part of the Lupin Group since 2005.",                                                 # another year
    "Lupin has not agreed to sell its Brazilian subsidiary Medquimica to Biolab Farma Genericos.",             # the opposite
    "The buyer will raise fresh debt from Brazilian lenders to pay for the purchase, Biolab executives told analysts.",      # surer than the article
    "Lupin has agreed to sell its Brazilian subsidiary Medquimica to Biolab Farma Genericos on 14 January 2027.",      # another day
]


def test_a_false_claim_never_gets_through_and_gives_way_to_the_articles_sentence():
    for claim in FALSE:
        r = row(claim, DEAL)
        assert r["text"] != claim or r["status"] == "HOLD", claim
        assert r["reason"] in ("own_words", "no_checkable_figure"), claim
        assert r["status"] == "HOLD" or r["text"] in DEAL, claim


def test_a_loose_wording_costs_no_fact():
    r = row("Medicines made by Cipla for respiratory illness reach patients in Brazil through a network of regional distributors.", DEAL)
    assert (r["status"], r["reason"]) == ("OK", "own_words")
    assert r["text"] == "Cipla sells its own respiratory medicines in Brazil through several regional distributors." and r["asked"].startswith("Medicines")


def test_nothing_the_article_does_not_speak_of_is_filled_in():
    r = row("Sun Pharma will open a research centre for cancer drugs in Hyderabad with government support.", DEAL)
    assert r["status"] == "HOLD" and r["text"].startswith("Sun Pharma")


def test_the_articles_sentence_is_used_once():
    told = "Medquimica has been part of the Lupin Group since 2015."
    r = row("Medquimica became a member company inside the Lupin Group back in 2015 after a purchase.", DEAL, told)
    assert r["status"] == "HOLD"


def test_a_sentence_that_cannot_stand_alone_is_not_used():
    page = "# News\n2026-12-20T10:00:00+05:30\n\n" + " ".join((
        "It will build the Pune plant with money from its own reserves and bank loans.",
        "Should you buy Lupin after it builds the Pune plant with bank loans?",
        "Lupin said yesterday it will build the Pune plant with bank loans and reserves.",
        "Lupin will build the Pune plant with bank loans, ET reported on Friday."))
    assert row("Lupin plans on constructing the Pune plant using bank loans plus reserves.", page)["status"] == "HOLD"


def test_a_pre_market_draft_uses_the_same_rule(tmp_path, monkeypatch):
    """most facts refused for having no figure were pre-market ones: Monday's 7:00 post reads them by the same rule"""
    seen = {}
    monkeypatch.setattr(fact_pack, "source_texts", lambda slug: {"S01": DEAL, "S02": PAGE})
    monkeypatch.setattr(fact_pack, "check", lambda facts, texts, single_source=False, dates=False: seen.update(dates=dates) or sys.exit("seen"))
    monkeypatch.setattr(fact_pack, "folder", lambda slug: tmp_path)
    import paid_calls
    monkeypatch.setattr(paid_calls, "ask", lambda *a, **k: ({"content": [{"type": "text", "text": '{"facts": []}'}]}, "k", True))
    for article, want in ((True, True), (False, False)):
        with pytest.raises(SystemExit):
            fact_pack.draft("premarket-2026-12-28", quotes=[], single_source=article)
        assert seen["dates"] is want


SOLD = ("# Lupin sells Brazilian arm to Biolab\n2026-12-20T11:51:16+05:30\n\nLupin has agreed to sell its Brazilian subsidiary Medquimica to Biolab for $40 million. "
        "The shareholders were told on Friday that the board approved the disposal of the Brazilian subsidiary Medquimica.")


def test_a_weekday_is_the_one_before_the_article_never_the_next():
    said = "The Lupin board told shareholders on Friday, {} December 2026 that it approved the disposal of the Brazilian subsidiary Medquimica"
    assert fact_pack.same_days(said.format(18), SOLD.split("\n\n")[1], fact_pack.published(SOLD))
    assert not fact_pack.same_days(said.format(25), SOLD.split("\n\n")[1], fact_pack.published(SOLD))


@pytest.mark.parametrize("text, wrong", [
    ("Lupin agreed to sell Medquimica to Biolab for $40 million", False),
    ("Medquimica was sold to Biolab by Lupin for $40 million", False),
    ("Biolab agreed to buy Medquimica from Lupin for $40 million", False),
    ("Biolab agreed to sell Medquimica to Lupin for $40 million", True),
    ("Medquimica was sold by Biolab to Lupin for $40 million", True),
    ("Lupin agreed to acquire Medquimica from Biolab for $40 million", True),
])
def test_buyer_and_seller_never_change_places(text, wrong):
    assert fact_pack.swapped(text, SOLD) is wrong
    row = fact_pack.check([{"id": "F01", "text": text, "sources": ["S01"]}], {"S01": SOLD}, True, True)[0]
    assert (row["status"] != "OK") is wrong, row


@pytest.mark.parametrize("line", ["Sources claim the regulator approved the merger of the two listed cement companies",
                                  "The company denied that the regulator approved the merger of the two listed cement companies",
                                  "The regulator rejected the merger of the two listed cement companies"])
def test_a_rumour_a_denial_or_a_refusal_is_no_approval(line):
    fact = "The regulator approved the merger of the two listed cement companies"
    head = "# Cement merger news\n2026-12-20T11:51:16+05:30\n\n"
    assert not fact_pack.stated(fact, head + line + ".")
    assert fact_pack.stated(fact, head + fact + ".")


def test_a_replacement_keeps_the_facts_own_date():
    """"Banks must repay the money to the RBI on 18 January 2027" became the article's sentence on what a repo auction is, with no date in it"""
    import fact_pack
    source = ("# RBI to inject cash\n2026-12-20T20:50:52+05:30\n\nThe funds will remain available to banks for 28 days, with repayment due on January 18, 2027, "
              "according to the RBI. A Variable Rate Repo (VRR) auction is a mechanism through which the RBI lends money to banks for a specified period "
              "to meet their short-term cash requirements.\n")
    got = fact_pack.check([{"id": "F01", "text": "Banks must repay the money to the RBI on 18 January 2027", "sources": ["S01"]}], {"S01": source},
                          single_source=True, dates=True)[0]
    assert "mechanism" not in got["text"]


def test_a_close_sentence_may_still_stand_in_without_the_date():
    """three true facts of saved posts were lost when every replacement had to carry the fact's date or its "tier-1" """
    import fact_pack
    line = ("The markets regulator will examine whether fund managers who bought shares of Sagar Defence Engineering in the unlisted market complied with "
            "mutual fund regulations, following media reports flagging potential conflicts of interest.")
    fact = ("Sebi will examine whether fund managers who bought Sagar Defence Engineering unlisted shares complied with mutual fund regulations, "
            "as stated at its board meeting on 22 Dec 2026.")
    assert fact_pack.own_words(fact, "# Sebi looks at funds\n2026-12-22\n\n" + line, []) == line
