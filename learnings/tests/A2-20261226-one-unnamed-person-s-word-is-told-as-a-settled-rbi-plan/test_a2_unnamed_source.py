"""a fact that rests on unnamed people is passed on as their word (evening-2026-12-21-v5). Actual fact and slide words."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clear_copy

FACT = "The RBI plans to prioritise VRRs of varying maturities over other tools to manage upcoming CD redemptions, a person familiar with the central bank's thinking said."


def said(body, fact=FACT):
    s = {"heading": "RBI to favour repo loans of different durations", "dek": "Bank funding teams have certificates of deposit coming due.", "block": "para", "copy": [body], "cite": "F06"}
    return [x for x in clear_copy.one(7, s, {"F06": {"id": "F06", "text": fact, "status": "OK"}}) if "told as settled" in x]


def test_one_unnamed_person_is_not_told_as_settled():
    assert "a person familiar with" in said("The RBI plans to favour these VRR loans over its other cash tools.")[0]


def test_a_line_that_passes_it_on_and_a_named_source_stay_silent():
    assert not said("A person familiar with the RBI’s thinking said it plans to use these loans first.")
    assert not said("The RBI reportedly plans to favour these VRR loans.")
    assert not said("The RBI plans to favour these VRR loans.", "The RBI plans to prioritise VRRs, Governor Sanjay Malhotra said.")
    assert not said("Traders point to companies buying dollars.", "The rupee closed at 92.93 per dollar, down 0.1% from its previous close.")
