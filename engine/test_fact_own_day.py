"""a fact that only carries the day its article came out is still that article's own sentence (E-312)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import claims  # noqa: E402
import fact_pack  # noqa: E402

PAGE = """# Lupin sells Brazilian arm Medquimica for $40 million; here's what changes
2026-12-20T11:51:16+05:30

What does Medquimica do? Medquimica has been part of the Lupin Group since 2015. Following the divestment, Lupin will continue to serve the Brazilian market through a dedicated local affiliate.
"""
STAYS = "Following the divestment, Lupin will continue to serve the Brazilian market through a dedicated local affiliate"


def status(text, page=PAGE):
    row = fact_pack.check([{"id": "F01", "text": text, "sources": ["S01"]}], {"S01": page}, single_source=True, dates=True)[0]
    return row["status"], row["text"]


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
