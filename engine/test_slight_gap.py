"""E-727: a cover that rests on a few paise gives way to the plan's next pair, when there is one. Written before the first run."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import headline as H  # noqa: E402

YES = "SMBC would buy shares from Yes Bank at ₹22.1 each. The stock rose 2.41% to ₹21.71."


@pytest.mark.parametrize("head,dek,held", [
    ("Yes Bank stock closes below deal price", YES, True), ("Yes Bank stock ends just under the transaction price", YES, True), ("Acme stock trades above its takeover price", "It closed at ₹1,020, against the ₹1,000 offered.", True),
    ("Acme stock sits near the open offer price", "It ended at ₹412, and the offer pays ₹415.", True),
    ("Acme stock closes below deal price", "It ended at ₹75. The buyer would pay ₹100.", False), ("Acme stock falls below its issue price", "It ended at ₹98, against ₹100 in its IPO.", False),
    ("Acme stock closes above its record high", "It ended at ₹1,001; the old record was ₹1,000.", False), ("Yes Bank stock closes below deal price", "The bank would sell ₹53,180 crore of new shares.", False),
    ("Acme stock closes above deal price", "It closed at ₹105. The buyer would pay ₹100.", False), ("Acme stock closes above deal price", "The buyer would pay ₹100. It closed at ₹105.", False),          # 5% of the offer, not 4.8% of the close
    ("Acme stock closes above deal price", "It closed at ₹104. The buyer would pay ₹100.", True), ("Acme stock closes below deal price", "The buyer would pay ₹100. It closed at ₹96.", True), ("Acme stock closes below deal price", "It closed at ₹95. The buyer would pay ₹100.", False),
    ("Acme stock closes below deal price", "It closed at ₹96, up from ₹95 on Monday.", False), ("Acme stock closes below deal price", "The buyer would pay ₹100, and a dividend of ₹99 is due.", False),          # two prices of one side, or an amount of neither
    ("Japan's SMBC to own 62% of Yes Bank", YES, False), ("Oil slips under $70", "It was $71 on Tuesday.", False), ("Deal price of Acme set at ₹22.1", "The stock closed at ₹21.71.", False)])
def test_a_gap_of_a_few_paise_is_no_headline(head, dek, held):
    assert any("rests on a gap" in x for x in H.faults(head, dek)) == held


def test_the_plans_next_pair_takes_its_place_and_nothing_is_lost_without_one():
    own = {"heading": "Yes Bank stock closes below deal price", "dek": YES}
    other = {"heading": "Yes Bank backs a 62% stake for Japan's SMFG", "dek": "The group owns 24.9% now. Regulators and shareholders still have to agree.", "rank": 2}
    first = {**own, "rank": 1}
    assert H.pick(own, [first, other], lambda o: True) is other
    assert H.pick(own, [first, other], lambda o: False) is own          # the next one is wrong: the slight one stays
    assert H.pick(own, [first], lambda o: True) is own
