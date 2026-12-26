"""E-503 (Archit, 2026-12-26): one minor reader question may stay on a ready post; everything he named still blocks."""
import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cold_read  # noqa: E402
import recheck  # noqa: E402
import reviewer_words  # noqa: E402

GOOD = {"what": "Patanjali Foods put its planned share buyback on hold.", "why": "The company wants to look at the terms again first.",
        "soWhat": "Shareholders have to wait before they can sell to it.", "score": 4, "repeats": [],
        "confusions": [{"slide": 7, "line": "was due in the buyback’s first half", "why": "I had to stop and guess that this is the first half of its running time."}],
        "desk": {"verdict": "PASS", "voice": "PASS", "fixes": [], "figures": [{"slide": 7, "figure": "₹386 crore", "fact": "F05", "ok": True}],
                 "question": {"slide": 7, "understood": True, "missing": "none", "kind": "minor"}}}


def changed(**kw):
    rec = copy.deepcopy(GOOD)
    for path, v in kw.items():
        at, keys = rec, path.split("__")
        for k in keys[:-1]:
            at = at[int(k) if k.isdigit() else k]
        at[int(keys[-1]) if keys[-1].isdigit() else keys[-1]] = v
    return rec


def test_one_minor_question_may_stand(tmp_path):
    assert cold_read.verdict(tmp_path, GOOD) == []
    assert cold_read.minor_question(tmp_path, GOOD)["slide"] == 7


@pytest.mark.parametrize("rec", [
    changed(score=3),
    changed(confusions=GOOD["confusions"] * 2),
    changed(repeats=[{"slides": [4, 7], "figure": "₹386 crore", "why": "told twice"}]),
    changed(soWhat=""),
    changed(desk__verdict="FIX"),
    changed(desk__voice="FAIL"),
    changed(desk__fixes=[{"slide": 5, "change": "x"}]),
    changed(desk__figures=[{"slide": 7, "figure": "₹386 crore", "fact": "none", "ok": False}]),
    changed(desk__question=None),
    changed(desk__question__kind="blocking"),
    changed(desk__question__understood=False),
    changed(desk__question__missing="the buyback runs 66 working days"),
    changed(desk__question__slide=4),
    changed(confusions__0__slide=1),
    changed(confusions__0__why="I had to guess whether these are customer deposits or the certificates on slide 2."),
    changed(confusions__0__why="I could not tell what 18.45% is a share of."),
    changed(confusions__0__why="The date here contradicts the earlier slide."),
    changed(confusions__0__why="This reads as misleading to me."),
])
def test_everything_he_named_still_blocks(tmp_path, rec):
    assert cold_read.minor_question(tmp_path, rec) is None
    assert cold_read.verdict(tmp_path, rec)


@pytest.mark.parametrize("why", [                       # questions labelled serious in Account 2's test of 26 December, in the readers' words
    "'Repo' is never explained.", "Neither seller is introduced or linked to EQT.", "It does not say what this is a share of.",
    "The next line calls this slower growth, but no earlier growth figure is given to compare it with.",
    "It reads as if gold rose only for these borrowers.", "It could sound as if nobody can trade the shares.",
    "At first read, the parent's shares sounded like shares in the French parent company.", "The year is not given.",
    "The trailing words are unclear to me."])
def test_code_refuses_a_serious_question_the_desk_called_minor(tmp_path, why):
    assert cold_read.minor_question(tmp_path, changed(confusions__0__why=why)) is None


def test_a_review_from_before_the_question_was_asked_stays_blocked():
    root = Path(__file__).resolve().parents[1] / "studio/carousels/evening-2026-12-21-v5"
    rec = cold_read.latest(root)
    rec["desk"].pop("question", None)
    if rec.get("confusions"):
        assert cold_read.verdict(root, rec)


def test_both_desk_prompts_ask_for_it(monkeypatch):
    monkeypatch.setattr(reviewer_words, "on", lambda slug: True)
    for text in (cold_read.DESK, recheck.DESK):
        got = reviewer_words.desk(text, "x")
        assert '"question": {{"slide": 5' in got and "exactly one confusion" in got


def test_a_second_look_keeps_the_word_on_a_question_that_still_stands():
    new = {"what": "a", "why": "b", "soWhat": "c", "score": 5, "confusions": [], "repeats": [], "desk": {"verdict": "PASS", "voice": "PASS"}}
    out = recheck.merged(GOOD, new, {"changed": {4}, "pictures": set()})
    assert out["desk"]["question"]["slide"] == 7
    assert "question" not in recheck.merged(GOOD, new, {"changed": {7}, "pictures": set()})["desk"]


def test_no_saved_reading(tmp_path):
    assert cold_read.latest(tmp_path) == {}
    assert cold_read.minor_question(tmp_path, {}) is None
