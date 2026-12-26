"""the review's finished words, paid for and right, refused by a check that misread them; and what each check still has to refuse"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carousel  # noqa: E402
import claims  # noqa: E402
import editorial  # noqa: E402
import repair  # noqa: E402
import repair_round  # noqa: E402


def test_a_stock_gaining_18_percent_is_a_move():
    """evening-2026-12-18-v2 slide 3: the old line stayed, and two more looks asked about it"""
    asks = lambda t: any("% of what" in x for x in carousel.english_problems({"slot": "data", "type": "clip"}, [t]))  # noqa: E731
    assert not asks("The stock reached ₹2,749 after rising nine sessions in a row, gaining over 18%.")
    assert asks("Revenue was 5% in the quarter.")
    assert asks("For shareholders, that part nearly doubled, to 18.45% from 9.49%.")
    assert asks("Lending is gaining ground, with 18% in the quarter.")


def test_part_of_the_one_sum_above():
    """midday-2026-12-17-v3 slide 3"""
    bad = lambda *t: editorial.referent_issues([(3, ["Siemens has work.", *t])])  # noqa: E731
    line = "Its Mobility business accounted for ₹26,300 crore of that."
    assert not bad("As of March 2026, pending orders totalled ₹45,000 crore.", line)
    assert bad(line)                                                                          # nothing above it
    assert bad("Orders were ₹45,000 crore and sales ₹17,000 crore.", line)                    # either sum
    assert bad("It raised $40 million.", line) and bad("Orders were ₹45,000 crore.", "They pay extra for that.")


def test_free_of_cash_is_without_cash():
    """midday-2026-12-20-v2 slide 2"""
    fact = "Lupin Ltd agreed to sell its subsidiary for $40 million on a cash-free and debt-free basis."
    s = {"dek": "The agreed price is $40 million on a cash-free, debt-free basis."}
    ok = lambda t: repair.meaning_problem(s, {"dek": t}, [fact])  # noqa: E731
    assert not ok("The $40 million price assumes the business is handed over without its cash or debt.")
    assert "negation" in ok("The $40 million price is handed over without its staff.")
    assert "negation" in ok("The price is not $40 million, without its cash or debt.")
    assert "negation" in ok("The $40 million price does not cover the cash.")


def test_several_companies_sum_under_one_companys_heading():
    """evening-2026-12-21-v4 slide 7"""
    fact = "Three mainboard and three SME IPOs are scheduled to open this week, collectively seeking to raise ₹4,089 crore."
    other = "Pernod Ricard India plans an IPO of ₹6,000 crore."
    own = lambda t, facts=(fact,): claims.owner(t, facts, [fact, other], "Pernod Ricard India’s IPO bidding dates are still awaited")  # noqa: E731
    assert not own("Separately, three large-company and three small-business IPOs open this week, together seeking ₹4,089 crore.")
    assert own("It is seeking ₹4,089 crore.")
    assert own("Pernod Ricard India is seeking ₹4,089 crore.")


def test_a_row_of_words_that_moved_into_the_line_above():
    """evening-2026-12-25-v2 slide 5"""
    row = lambda n, v, c="FY26": {"name": n, "value": v, "change": c}  # noqa: E731
    s = {"dek": "Margin means profit as a share of sales.", "rows": [row("Reported EBITDA margin", "23.09%"), row("Adjusted EBITDA margin", "25.11%"),
                                                                    row("EBITDA", "Profit before interest and tax", "")]}
    new = [row("Reported", "23.09%", "EBITDA margin, FY26"), row("Adjusted", "25.11%", "EBITDA margin, FY26")]
    dek = "EBITDA is profit before interest, tax and asset wear costs."
    assert repair_round.rows_kept(s, {"dek": dek, "rows": new}) == s["rows"][:2]
    assert not repair_round.rows_kept(s, {"rows": new})                                       # the term's meaning would be gone
    assert not repair_round.rows_kept(s, {"dek": dek, "rows": new[:1]})                       # a figure would be gone
    assert not repair_round.rows_kept(s, {"dek": dek, "rows": [new[0], row("Adjusted", "26.11%")]})
