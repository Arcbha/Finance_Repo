import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import looks  # noqa: E402


def test_a_look_comes_back_for_a_story_it_suits():
    assert looks.offer(["The founder's family will hand the group to the next generation."])["id"] == "stamps"
    assert looks.offer(["The bank reported a cyber fraud of ₹92 crore."])["id"] == "face-behind-bar"


def test_a_passing_word_is_not_enough_and_a_resting_look_waits():
    assert looks.offer(["Shares closed at ₹308.", "The founder owns 4%."]) is None
    assert looks.offer(["The bank reported a fraud."], resting=["face-behind-bar"]) is None


def test_every_look_keeps_both_verdicts_and_names_no_old_subject():
    rows = json.loads(looks.LOOKS.read_text())["looks"]
    assert rows and all(r["art"] and r["fit"] and r["from"] for r in rows)
    assert not any(w in r["how"].lower() for r in rows for w in ("sebi", "bank", "guard", "karur"))
