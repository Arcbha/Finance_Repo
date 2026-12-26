"""five results tables the filing reader could not follow (26 December): each figure still has to equal Screener's"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import flow_filing as ff  # noqa: E402


def pack(**q):
    base = {"revenue": 1000, "expenses": 700, "interest": 20, "depreciation": 50, "pbt": 260, "net_profit": 200, "other_income": 30,
            "expense_lines": {"Employee Cost": 100}}
    return {"latest": "Sep 2026", "quarters": {"Sep 2026": {**base, **q}}}


TAIL = "Employee benefits expense  100.0  90.0\nFinance costs  20.0  19.0\nDepreciation expense  50.0  49.0\n{}Profit before tax  260.0  200.0\nProfit for the period  200.0  150.0\n"


def test_revenue_as_two_parts_under_its_heading():
    page = "Revenue from operations (refer note 4)\n - Sale of products  900.0  800.0\n - Other operating revenues  100.0  90.0\nOther income  30.0  9.0\n" + TAIL.format("Total expenses  770.0  700.0\n")
    assert ff.confirm(pack(), [page])[0]["quarters"]["Sep 2026"]["revenue"] == 1000
    assert ff.confirm(pack(revenue=1010), [page])[0] is None


def test_excise_duty_leaves_sales_and_costs_alike():
    page = "Revenue from operations  1,080.0  900.0\nOther income  30.0  9.0\nExcise duty  80.0  70.0\n" + TAIL.format("Total expenses  850.0  700.0\n")
    got = ff.confirm(pack(), [page])[0]["quarters"]["Sep 2026"]
    assert (got["revenue"], got["total_expenses"]) == (1000, 770)
    assert ff.confirm(pack(), [page.replace("850.0", "870.0")])[0] is None                # the total has to hold too


def test_operating_costs_without_a_label():
    page = ("Revenue from operations  1,000.0  900.0\nOther income  30.0  9.0\nEmployee benefits expense  100.0  90.0\nOther expenses  600.0  500.0\n   700.0   590.0\n"
            "Profit before depreciation, finance costs and tax  330.0  319.0\nDepreciation expenses  50.0  49.0\nFinance costs  20.0  19.0\nProfit before tax  260.0  200.0\nProfit for the period  200.0  150.0\n")
    assert ff.confirm(pack(), [page])[0]["quarters"]["Sep 2026"]["total_expenses"] == 770
    assert ff.confirm(pack(), [page.replace("   700.0", "   740.0")])[0] is None


def test_two_readings_of_the_total_need_every_cost_line():
    page = ("Revenue from operations  1,000.0  900.0\nOther income  30.0  9.0\nCost of materials consumed  300.0  300.0\nPurchases of stock-in-trade  110.0  90.0\n"
            "Changes in inventories  (10.0)  5.0\n" + TAIL.format("g) Other expenses  200.0  180.0\nTotal expenses  870.0  700.0\n"))
    q, scan = {"expense_lines": {"Employee Cost": 100, "Material Cost": 400}}, "\n\nTotalExpenses 8770.0 | 700.0\n"
    assert ff.confirm(pack(**q), [page + scan])[0]["quarters"]["Sep 2026"]["total_expenses"] == 770
    assert ff.confirm(pack(**q), [page])[0] is None                                                  # one clear total that differs refuses, as before
    assert ff.confirm(pack(**q), [page.replace("  200.0  180.0", "  210.0  180.0") + scan])[0] is None
    assert ff.confirm(pack(**q), [page.replace("Purchases of stock-in-trade", "Stock bought") + scan])[0] is None
