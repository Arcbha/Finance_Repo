"""the named costs inside a reel's "Other running costs" (26 December): drawn only when the filing's lines add up to Screener's Other Expenses"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import flow_build as fb  # noqa: E402
import flow_filing as ff  # noqa: E402

PAGE = """Revenue from operations  1,000.0  900.0
Other income  30.0  20.0
Expenses
Aircraft fuel expenses  300.0  250.0
Supplementary rentals and aircraft repair and maintenance (net)  150.0  140.0
Airport fees and charges  50.0  45.0
Employee benefits expense  100.0  90.0
Finance costs  20.0  19.0
Depreciation and amortisation expense  50.0  49.0
Other expenses  100.0  90.0
Total expenses  770.0  683.0
Profit before tax  260.0  237.0
Profit for the period  200.0  177.0
"""
NOW = {"revenue": 1000, "expenses": 700, "interest": 20, "depreciation": 50, "pbt": 260, "net_profit": 200, "other_income": 30,
       "expense_lines": {"Employee Cost": 100, "Other Expenses": 600}}
AGO = {"revenue": 900, "expenses": 615, "interest": 19, "depreciation": 49, "pbt": 237, "net_profit": 177, "other_income": 20,
       "expense_lines": {"Employee Cost": 90, "Other Expenses": 525}}


def bands(page=PAGE, look="A", **now):
    pack = {"latest": "Sep 2026", "quarters": {"Sep 2026": {**NOW, **now}, "Sep 2025": AGO}}
    got, why = ff.confirm(pack, [page])
    assert got, why
    return fb.bands(pack, got, look)


def test_the_two_largest_named_costs_get_a_band_and_the_rest_adds_up():
    b = bands()
    assert {k: b["crore"][k] for k in ("fuel", "aircraft", "running")} == {"fuel": 300, "aircraft": 150, "running": 150}
    assert "airport" not in b["out"] and round(sum(b["out"].values()), 1) == round(sum(b["in"].values()), 1) == 100
    assert b["was"]["fuel"] == round(100 * 250 / 920, 1)
    assert fb.band_name("fuel", b) == "Fuel" and "on fuel" in " ".join(fb.own_title("IndiGo", "fuel", b, 99))


def test_lines_that_do_not_add_up_keep_the_band_whole():
    for page in (PAGE.replace("Airport fees and charges  50.0", "Airport fees and charges  53.0"), PAGE.replace("Airport fees and charges  50.0  45.0\n", "")):
        b = bands(page)
        assert "fuel" not in b["out"] and b["crore"]["running"] == 600
    assert "fuel" not in bands(expense_lines={"Employee Cost": 100})["out"]                 # Screener shows no such line to hold it against


def test_a_year_ago_without_the_names_compares_no_rest():
    b = bands(PAGE.replace("50.0  45.0", "50.0  55.0"))
    assert "fuel" in b["out"] and not {"fuel", "running"} & set(b["was"]) and "staff" in b["was"]


def test_small_bands_and_look_b_stay_as_they_were():
    page = PAGE.replace("Aircraft fuel expenses  300.0  250.0", "Purchases of stock-in-trade  310.0  250.0").replace("Supplementary rentals and aircraft repair and maintenance (net)  150.0", "Fuel  140.0")
    b = bands(page, expense_lines={"Employee Cost": 100, "Material Cost": 310, "Other Expenses": 290})
    assert b["crore"]["running"] == 290 and "fuel" not in b["out"]
    assert set(bands(look="B")["out"]) == {"running", "staff", "operating"}
