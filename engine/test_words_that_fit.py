"""A repair is not lost to a word code can settle (evening-2026-12-21-v5: the desk's finished words were refused for "will prioritise", then
three paid rewrites for being two or three words too long)."""
import pytest

import repair_round as rr
import slide_build

FACT = "F06 | The RBI plans to prioritise VRRs of varying maturities over other tools to manage upcoming CD redemptions, a person familiar with the central bank's thinking said."
LONG = "The RBI plans to favour short loans it auctions to banks, of different durations, over its other cash tools, a person familiar said."


def deck():
    s = {"type": "clip", "block": "para", "cite": "F06", "fact": FACT, "who": "bank funding teams", "kicker": "Next step", "heading": "RBI to favour repo loans of different durations",
         "dek": "Bank funding teams have certificates of deposit coming due.", "copy": ["The RBI plans to favour these VRR loans over its other cash tools."]}
    return {"slug": "evening-2026-12-21-v5", "slides": [{"type": "cover"}, *({} for _ in range(5)), s, {"type": "end"}]}


def answer(monkeypatch, line, theirs):
    monkeypatch.setattr(rr, "complaints", lambda spec, n, pack: {"will": "copy: “will prioritise” where its source says “plans to prioritise”"} if "will prior" in str(spec["slides"][n - 1]["copy"]) else {})
    monkeypatch.setattr(rr, "writing", lambda spec, n: {})
    spec = deck()
    got = rr.one_answer(spec, 7, [rr.finding("copy", "desk: replace the body", 7)], {"copy": [line]}, {"F06": {"text": FACT}}, None, theirs)
    return got, spec["slides"][6]["copy"]


def test_the_desks_own_words_are_told_as_the_plan_they_are(monkeypatch):
    got, copy = answer(monkeypatch, "A person familiar with RBI thinking says it will prioritise these over other cash tools.", True)
    assert not got[1] and copy == ["A person familiar with RBI thinking says it plans to prioritise these over other cash tools."]


@pytest.mark.parametrize("line, above, after", [
    (LONG, "RBI to favour repo loans of different durations", "The RBI plans to favour short loans it auctions to banks over its other cash tools, a person familiar said."),
    (LONG, "RBI to favour repo loans", LONG),                                                        # nothing above says it
    ("Loans, in 14 days, fall due", "Loans due in 14 days", "Loans, in 14 days, fall due"),           # a figure stays
    ("Prices rose, not in Delhi, on Friday", "Prices in Delhi", "Prices rose, not in Delhi, on Friday"),
    ("Loans, with no security, cost more", "Loans with security", "Loans, with no security, cost more"),
])
def test_a_phrase_the_headline_says_already_goes(line, above, after):
    assert slide_build.untold(line, above) == after
