"""A plan is not told as something that will happen, also when the slide uses another verb than its source."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import meaning_words  # noqa: E402

RBI = "The RBI plans to prioritise VRRs of varying maturities over other tools to manage upcoming CD redemptions, a person familiar with the central bank's thinking said."


def test_another_verb_is_still_a_promise():
    assert meaning_words.swapped("The RBI will favour these VRR loans over its other cash tools.", [RBI])


def test_the_plan_and_the_reader_may_stand():
    for line in ("The RBI plans to favour these VRR loans.", "Bank funding teams will watch these loan terms.", "The RBI will not comment."):
        assert meaning_words.swapped(line, [RBI]) == []


def test_a_source_that_says_will_is_left_alone():
    assert meaning_words.swapped("Vedanta will list the unit in March.", ["Vedanta expects to list in March and will demerge four units."]) == []


def test_the_short_company_name_and_a_condition():
    told = ["Vedanta Ltd plans to split the unit once lenders approve."]
    assert meaning_words.swapped("Vedanta will divide the unit in March.", told)
    assert meaning_words.swapped("Once lenders approve, Vedanta will divide the unit.", told) == []
