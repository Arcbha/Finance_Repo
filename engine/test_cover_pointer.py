"""E-504: a cover line a word too long and a legal name told twice never buy a second plan call."""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import editorial_coordinator as ec  # noqa: E402

LONG = "slide 1: a dek sentence of 18 words (≤ 16: a child reads it in one breath)"
PLAN = {"slides": [{"n": 1, "dek": "The auto parts maker's stock rebounded from its low, but people trading the stock still faced a loss."},
                   {"n": 2, "dek": "Bosch Limited shares closed lower on Wednesday. Buyers paid less."}]}


def judge(plan):
    n = max(len(s.split()) for s in ec.re.split(r"(?<=[.!?])\s+", plan["slides"][0]["dek"]))
    return [LONG] if n > 16 else []


def test_a_long_cover_line_splits_at_its_turn():
    plan, left = ec.cover_dek(copy.deepcopy(PLAN), [LONG], judge)
    assert left == [] and plan["slides"][0]["dek"].endswith("its low. People trading the stock still faced a loss.")


def test_with_no_turn_slide_two_points_the_cover():
    p = copy.deepcopy(PLAN)
    p["slides"][0]["dek"] = "The lender takes jewellery as security so its shareholders have more than the stock chart to think about today."
    plan, left = ec.cover_dek(p, [LONG], judge)
    assert left == [] and plan["slides"][0]["dek"] == "Bosch Limited shares closed lower on Wednesday."


def test_the_line_stays_when_a_shorter_one_opens_something_new():
    plan, left = ec.cover_dek(copy.deepcopy(PLAN), [LONG], lambda p: ["slide 1: told twice"])
    assert left == [LONG] and plan == PLAN


def test_another_slides_long_line_is_left_alone():
    other = LONG.replace("slide 1", "slide 5")
    assert ec.cover_dek(copy.deepcopy(PLAN), [other], judge) == (PLAN, [other])


def test_the_legal_name_stands_once():
    fault = "'Rail Vikas Nigam Limited' 3× — the legal name once at most, then 'Rail Vikas'"
    p = {"slides": [{"n": 2, "heading": "Rail Vikas Nigam Limited pays", "dek": "Rail Vikas Nigam Limited is government-owned.", "cite": "F01"},
                    {"n": 3, "copy": ["Rail Vikas Nigam Limited buyers wait."], "picture": {"subject": "Rail Vikas Nigam Limited yard"}}]}
    plan, left = ec.legal_once(p, [fault], lambda q: [] if str(q["slides"]).count("Limited") == 2 else [fault])
    assert left == []
    assert plan["slides"][0]["heading"] == "Rail Vikas Nigam Limited pays" and plan["slides"][0]["dek"] == "Rail Vikas Nigam is government-owned."
    assert plan["slides"][1]["copy"] == ["Rail Vikas Nigam buyers wait."] and "Limited" in plan["slides"][1]["picture"]["subject"]


def test_an_amount_limited_to_something_is_no_legal_name():
    p = {"slides": [{"n": 2, "dek": "Losses were limited to 2%."}]}
    assert ec.legal_once(p, ["slide 2: x"], lambda q: []) == (p, ["slide 2: x"])


def test_a_dek_that_only_gets_shorter_is_no_new_fault():
    fault, long = "'Rail Vikas Nigam Limited' 2× — the legal name once at most, then 'Rail Vikas'", "slide 2: a dek sentence of {} words (≤ 16: a child reads it in one breath)"
    p = {"slides": [{"n": 2, "heading": "Rail Vikas Nigam Limited pays", "dek": "Rail Vikas Nigam Limited is owned by the state."}]}
    _, left = ec.legal_once(p, [fault, long.format(18)], lambda q: [long.format(17)])
    assert left == [long.format(17)]
