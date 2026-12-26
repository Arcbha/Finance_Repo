"""a price move with no direction in the source never reaches a slide (E-517, midday-2026-12-26-v7)"""
import pytest

import fact_pack


@pytest.mark.parametrize("was, now", [
    ("Karur Vysya Bank shares closed 0.61% at ₹308.40 per share on NSE on Thursday.", "Karur Vysya Bank shares closed at ₹308.40 per share on NSE on Thursday."),
    ("Profit rose 9%. The stock was trading 2.5% at ₹410.", "Profit rose 9%. The stock was trading at ₹410."),
    *[(x, x) for x in ("The stock closed 0.61% lower at ₹308.40.", "The stock closed up 0.61% at ₹308.40.", "The stock fell and closed 0.61% at ₹308.40.",
                       "The bond yield ended at 6.5%.", "The share closed at ₹308.40.")]])
def test_only_a_move_without_a_direction_goes(was, now):
    assert fact_pack.known_moves(was) == now


def test_the_row_keeps_its_price_and_loses_the_figure():
    row = fact_pack.plain_rows([{"id": "F04", "text": "Its shares closed 0.61% at ₹308.40 on Thursday.", "figures": ["0.61%", "308.40"]}])[0]
    assert row["text"] == "Its shares closed at ₹308.40 on Thursday." and row["figures"] == ["308.40"]
