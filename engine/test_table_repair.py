"""the review's corrected table reaches the slide (midday-2026-12-26-v6, E-555), and a sheet over a thing swells for nothing (E-556)"""
from pathlib import Path

import pytest

import carousel
import preflight
import repair
import soft_motion

FACT = ["Jakson Powergen's diesel generator portfolio, powered by Cummins engines, ranges from 5 kVA to 3,750 kVA and complies with CPCB IV+ emission standards."]


def slide():
    return {"block": "rows", "rows": [{"name": "Engine source", "value": "Cummins", "change": "Power source"},
                                      {"name": "Power ratings", "value": "5 kVA to the top rating"}]}


def test_a_value_may_be_said_in_full_and_a_stray_label_goes():
    new = [{"name": "Engine source", "value": "Cummins"}, {"name": "Power ratings", "value": "5 kVA to 3,750 kVA"}]
    assert repair.check_patch(slide(), {"rows": new}, FACT) == ({"rows": new}, "")


@pytest.mark.parametrize("value", ["5 kVA to 9,000 kVA", "up to 3,750 kVA"])          # a figure nobody confirmed; the old one lost
def test_a_figure_is_neither_made_up_nor_lost(value):
    new = [{"name": "Engine source", "value": "Cummins"}, {"name": "Power ratings", "value": value}]
    assert repair.check_patch(slide(), {"rows": new}, FACT)[0]["rows"][1]["value"] == "5 kVA to the top rating"


def test_labels_on_every_row_and_figures_stay():
    s = {"block": "rows", "rows": [{"name": "New shares", "value": "₹420 crore", "change": "Goes to companies"}, {"name": "Old shares", "value": "₹593 crore", "change": "Goes to sellers"}]}
    bare = [{"name": r["name"], "value": r["value"]} for r in s["rows"]]
    assert repair.check_patch(s, {"rows": bare}, [])[0]["rows"] == s["rows"]
    s["rows"][1]["change"], s["rows"][0]["change"] = "", "up 4%"
    assert repair.check_patch(s, {"rows": bare}, [])[0]["rows"][0]["change"] == "up 4%"


def test_a_tight_tarpaulin_swells_from_the_ground():
    plate = Path(__file__).resolve().parents[1] / "studio/posters/midday-2026-12-26-v6-cover/loop-plate.png"
    if not plate.is_file():
        pytest.skip("the saved cover is not here")
    assert soft_motion.make(plate, "The big green tarpaulin swells gently outward over the generator and settles back where it hangs.", None).get("action") == "tarpaulin"


def test_a_roman_numeral_keeps_its_capitals():
    assert preflight._decap("Meets India's CPCB IV+ air pollution standard, like Basel III", ("CPCB",)) == "Meets India's CPCB IV+ air pollution standard, like Basel III"
    assert preflight._decap("Profit RISES", ()) == "Profit rises"
    assert not carousel.allcaps("Meets India's CPCB IV+ air pollution standard", ("CPCB",)) and carousel.allcaps("Profit RISES")
