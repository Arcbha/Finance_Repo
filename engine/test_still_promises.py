"""\"will still\" in front of what a customer gets is a promise; in front of what a deal needs it is not"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import claims  # noqa: E402

PAGE = ("Harbour Pharma sells its unit in Brazil\n2026-12-20\n\nHarbour Pharma agreed to sell its Brazilian unit. The two companies plan to collaborate to ensure continued access "
        "to select Harbour medicines in Brazil. The sale is subject to approval by the regulator.")


def judged(line):
    return claims.stronger({"block": "para", "copy": [line]}, [PAGE])


@pytest.mark.parametrize("line", ["Brazilian customers will still get every Harbour medicine.", "All Harbour medicines will still be sold in Brazil.", "Patients will still pay the same price."])
def test_a_promise_the_article_does_not_make_is_refused(line):
    assert judged(line)


@pytest.mark.parametrize("line", ["The sale will still need approval by the regulator.", "The two companies plan to work together so customers in Brazil can still get some Harbour medicines."])
def test_what_the_article_says_passes(line):
    assert not judged(line)
