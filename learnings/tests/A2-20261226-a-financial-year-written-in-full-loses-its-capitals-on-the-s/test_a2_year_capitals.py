"""A financial year keeps its capitals however long it is written: "over FY2028-29" was printed "over fy2028-29"."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carousel  # noqa: E402
import preflight  # noqa: E402


def test_years_keep_their_capitals():
    for line in ("A cost of around 0.5% of GDP over FY2028-29.", "The target for FY28 stands.", "Sales grew in CY2026.", "It covers FY 2028-29."):
        assert preflight._decap(line, []) == line


def test_a_shouted_word_is_still_set_small():
    assert preflight._decap("Shares fell AGAIN in FY2028.", []) == "Shares fell again in FY2028."
