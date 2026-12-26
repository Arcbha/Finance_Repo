"""four results tables the filing reader could not follow (E-540): Reliance and Varun Beverages (excise duty), Bharti Airtel (no label on the
sum of its costs), Pidilite (its total misread). A figure that differs from Screener's still refuses the company"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import flow_build as fb  # noqa: E402
import flow_filing as ff  # noqa: E402

Q = {"revenue": 1000, "expenses": 700, "interest": 20, "depreciation": 50, "pbt": 260, "net_profit": 200, "other_income": 30,
     "expense_lines": {"Employee Cost": 100, "Material Cost": 400, "Other Expenses": 200}}
YA = {"revenue": 900, "expenses": 630, "interest": 19, "depreciation": 49, "pbt": 211, "net_profit": 150, "other_income": 9,
      "expense_lines": {"Employee Cost": 90, "Material Cost": 360, "Other Expenses": 180}}
PACK = {"latest": "Sep 2026", "quarters": {"Sep 2026": Q, "Sep 2025": YA}}
COSTS = """Other income  30.0  9.0
Cost of materials consumed  300.0  300.0
Purchases of stock-in-trade  110.0  90.0
Changes in inventories  (10.0)  {30.0)
Employee benefits expense  100.0  90.0
Finance costs  20.0  19.0
Depreciation expense  50.0  49.0
Other expenses  200.0  180.0
"""
TAIL = "Profit before tax  260.0  211.0\nProfit for the period  200.0  150.0\n"
EXCISE = "Revenue from operations  1,080.0  970.0\nExcise duty  80.0  70.0\n" + COSTS + "Total expenses  850.0  768.0\n" + TAIL
AIRTEL = ("Revenue from operations  1,000.0  900.0\n" + COSTS + "   700.0   630.0\nProfit before depreciation, finance costs and tax  330.0  279.0\n"
          + TAIL)
MISREAD = "Revenue from operations  1,000.0  900.0\nTotal income  1,030.0  909.0\n" + COSTS + "Total expenses  870.0  698.0\n" + TAIL


def read(page):
    got = ff.confirm(PACK, [page])[0]
    return got and got["quarters"]


@pytest.mark.parametrize("page", [EXCISE, AIRTEL, MISREAD])
def test_both_quarters_hold(page):
    got = read(page)
    assert [(q["revenue"], q["total_expenses"], q["materials"]) for q in got.values()] == [(1000, 770, 400), (900, 698, 360)]


@pytest.mark.parametrize("page,old,new", [
    (EXCISE, "80.0  70.0", "95.0  70.0"),                     # sales less this duty is not Screener's figure
    (EXCISE, "850.0", "870.0"),                               # the costs have to hold too
    (AIRTEL, "   700.0", "   740.0"),
    (MISREAD, "200.0  180.0", "215.0  180.0"),                # the lines do not add up either
    (MISREAD, "1,030.0", "1,050.0"),                          # the sum leaves a profit the filing does not print
    (MISREAD, "Purchases of stock-in-trade", "Stock bought"),  # a line is missing
    (MISREAD, "Other expenses", "Other expenses  400.0  1.0\nOther expenses"),      # two readings of a line: nothing is picked
])
def test_a_table_that_does_not_hold_is_refused(page, old, new):
    assert page.count(old) == 1 and read(page.replace(old, new)) is None


def reel(quarters):
    return {"name": "X", "pack": {"latest": "Sep 2026", "basis": "consolidated"}, "filing": {"quarters": quarters}}


def test_the_reel_says_its_sales_are_after_excise():
    assert "after excise duty" in fb.source_line(reel(read(EXCISE)))
    assert "excise" not in fb.source_line(reel(read(AIRTEL)))


def test_goods_read_in_one_year_only_are_never_compared():
    """without them last year's "other running costs" would hold the goods too, a false fall"""
    got = read(AIRTEL)
    assert {"goods", "running"} <= set(fb.bands(PACK, {"quarters": got}, "A")["was"])
    got["Sep 2025"]["materials"] = None
    was = fb.bands(PACK, {"quarters": got}, "A")["was"]
    assert "running" not in was and "goods" not in was and "staff" in was


ONE_OFF = ("Revenue from operations  1,000.0  900.0\nTotal income  1,080.0  909.0\n" + COSTS.replace("30.0  9.0", "80.0  9.0", 1)
           + "Total expenses  770.0  698.0\nProfit before exceptional items and tax  310.0  211.0\nExceptional items (note 6)  (50.0)  -\n" + TAIL)


def test_a_large_one_off_is_read_and_moves_the_reel_to_operating_profit(monkeypatch, tmp_path):
    """IRCTC, September 2026: a provision of ₹116 crore hid inside "₹2.7 one-offs & other items" while the reel said profit fell"""
    q, base = read(ONE_OFF), read(MISREAD)
    assert [x["exceptional"] for x in q.values()] == [-50, None] and base["Sep 2026"]["exceptional"] is None
    assert fb.one_off(q["Sep 2026"]) and not fb.one_off(q["Sep 2025"])
    monkeypatch.setattr(fb, "folder", lambda slug: tmp_path)
    for got, look in ((q, "B"), (base, "A")):
        monkeypatch.setattr(fb, "choose_look", lambda *a: "A")
        assert fb.figures("flow-2026-12-26-v2", {"pack": PACK, "filing": {"quarters": got}})[0]["look"] == look


def test_last_years_profit_with_a_one_off_is_not_compared():
    got = read(MISREAD)
    assert "profit" in fb.bands(PACK, {"quarters": got}, "A")["was"]
    got["Sep 2025"]["exceptional"] = -60
    was = fb.bands(PACK, {"quarters": got}, "A")["was"]
    assert "profit" not in was and "running" in was


def test_the_steady_share_of_associates_is_no_one_off():
    page = MISREAD.replace("Total income  1,030.0  909.0", "Total income  1,010.0  909.0").replace("Other income  30.0", "Other income  10.0")
    page = page.replace("Profit before tax", "Share of profit of associates  20.0  0.0\nProfit before tax")
    got = ff.confirm({**PACK, "quarters": {**PACK["quarters"], "Sep 2026": {**Q, "other_income": 30}}}, [page])[0]
    assert got["quarters"]["Sep 2026"]["exceptional"] is None


@pytest.mark.parametrize("basis,page_no", [("consolidated", 2), ("standalone", 1)])
def test_the_table_of_the_right_statement_is_read(basis, page_no):
    """IRCTC's standalone page came first and agreed within ₹1 crore, under a chart that says consolidated"""
    pages = [f"STATEMENT OF UNAUDITED {b} FINANCIAL RESULTS FOR THE QUARTER\n{AIRTEL}" for b in ("STANDALONE", "CONSOLIDATED")]
    assert ff.confirm({**PACK, "basis": basis}, pages)[0]["page"] == page_no
    assert ff.confirm({**PACK, "basis": "consolidated"}, pages[:1])[0] is None
