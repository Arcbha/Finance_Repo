import json
from pathlib import Path

import artwork_shortlist as S
import artwork_tone as T

ROOT = Path(__file__).resolve().parents[1]
CARDS = json.loads((ROOT / "studio/artwork/tone.json").read_text())["pictures"]
ok = lambda *t: [{"status": "OK", "text": x} for x in t]  # noqa: E731


def test_every_saved_picture_is_described_and_nothing_private_is():
    rows = S.catalogue()
    assert set(CARDS) == {r["id"] for r in rows}
    for c in CARDS.values():
        assert c["tone"] and set(c["tone"]) <= set(T.TONES) and all(1 <= c[k] <= 5 for k in ("energy", "playful", "abstract", "polish")) and c["lesson"]
        assert not {"note", "url", "link"} & set(c) and all(m in T.MOODS for m in c.get("avoid", []))


def test_what_happened_is_read_from_who_lost_and_who_gained():
    assert T.mood(ok("The company's losses fell 40% to ₹20 crore in the quarter.", "Its shares rose 3%."))["mood"] == "gain"
    assert T.mood(ok("Shares fell 9% to a 52-week low."))["mood"] == "strain"
    assert T.mood(ok("Sebi is investigating the resignation of the airline's auditors."))["mood"] == "inquiry"
    assert T.mood(ok("The size of the issue was not disclosed."))["mood"] == ""               # weak evidence says so and steers nothing


def test_only_confirmed_facts_are_read():
    assert T.mood([{"status": "HOLD", "text": "Shares hit a record high."}])["mood"] == ""


def test_a_festive_picture_never_carries_a_loss():
    party, grave = {"tone": ["celebratory", "playful"], "playful": 5, "polish": 4}, {"tone": ["sombre", "calm"], "playful": 1, "polish": 5}
    assert T.fit(party, {"mood": "strain"}) == 0 < T.fit(grave, {"mood": "strain"})
    assert T.fit(grave, {"mood": "triumph"}) == 0 < T.fit(party, {"mood": "triumph"})
    assert T.fit(party, {"mood": ""}) == T.fit(grave, {"mood": ""}) == 1


def test_a_picture_of_one_countrys_symbol_waits_for_its_story():
    card = {"tone": ["authoritative"], "only": "us congress"}
    assert T.fit(card, {"mood": ""}, "The RBI rejected bids") == 0 < T.fit(card, {"mood": ""}, "The US Congress voted")


def test_the_shortlist_without_a_mood_is_what_it_was():
    rows = S.catalogue()
    for f in sorted((ROOT / "studio/carousels").glob("*/facts.json"))[:12]:
        facts = json.loads(f.read_text()).get("facts", [])
        got = S.pick(rows, f.parent.name, facts)
        assert got == S.pick(rows, f.parent.name, facts, cards=CARDS) and "mood" not in got


def test_loved_and_wrong_teach_a_little_and_only_for_that_mood():
    c = {"p": {"tone": ["calm"], "playful": 1}}
    before = T.fit(c["p"], {"mood": "wait"})
    for _ in range(9):
        T.learn(c, "p", "wait", "loved", "tone")
    assert c["p"]["liked"] == {"wait": T.MOST} and before < T.fit(c["p"], {"mood": "wait"}) <= before * 1.3 + .001
    T.learn(c, "p", "strain", "wrong", "art")
    assert c["p"]["liked"]["strain"] == -.1


def test_what_teaches_nothing():
    c = {"p": {"tone": ["calm"]}}
    T.learn(c, "p", "wait", "fine"); T.learn(c, "p", "wait", "wrong", "story"); T.learn(c, None, "wait", "wrong", "art")
    assert "liked" not in c["p"]
    assert "kept" in T.learn(c, "p", "wait", "wrong") and "liked" not in c["p"]
    T.learn(c, "p", "wait", "wrong")
    assert c["p"]["liked"] == {"wait": -.1} and "unsure" not in c["p"]
