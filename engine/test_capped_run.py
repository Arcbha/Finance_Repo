"""E-547: "capped" that ends a run is no unexplained limit (evening-2026-12-18-v2: the review's own words went on the slide by half)"""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carousel  # noqa: E402

CAPPED = next(k for k in carousel.VAGUE if "capped" in k)


@pytest.mark.parametrize("line", ["That capped nine straight trading sessions of gains, worth over 18% in total.", "The record capped a nine-day rally.",
                                  "The government capped the price of the drug."])
def test_a_run_is_ended_not_limited(line):
    assert not re.search(CAPPED, line, re.I)


@pytest.mark.parametrize("line", ["Rivals were capped until January.", "The regulator capped rivals.", "Output was capped for 30 days.", "Prices were capped after the rally."])
def test_a_limit_still_says_of_what(line):
    assert re.search(CAPPED, line, re.I)
