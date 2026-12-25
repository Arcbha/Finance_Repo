"""E-403: a dek two words over loses an opening date the slide prints anyway (saved line of evening-2026-12-25-v2)."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import slide_build  # noqa: E402

DEK = "For FY26, the company's profit as a share of sales was higher on an adjusted basis than reported."


def cut(dek, change="FY26"):
    s = {"heading": "Straive reports a higher adjusted profit margin", "dek": dek, "block": "rows", "rows": [{"name": "Reported", "value": "23.09%", "change": change}, {"name": "Adjusted", "value": "25.11%", "change": change}]}
    over = lambda: [x for x in re.split(r"(?<=[.])\s+", s["dek"]) if len(x.split()) > 16]  # noqa: E731
    return slide_build.shorten({"slides": [{}, s]}, 2, over), s["dek"]


def test_the_opening_date_goes_when_the_slide_prints_it():
    assert cut(DEK) == (True, "The company's profit as a share of sales was higher on an adjusted basis than reported.")
    assert slide_build.TOO_LONG.search("a dek sentence of 18 words (≤ 16: a child reads it in one breath)")


def test_a_date_only_the_dek_prints_stays():
    assert cut(DEK, "profit")[1] == DEK
    assert json.dumps(cut("For investors, the company's profit as a share of sales was higher on an adjusted basis than reported.")[1]).startswith('"For investors')
