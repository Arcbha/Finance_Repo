"""E-440 to E-442, all from the Sundaram-Clayton post of 25 December 2026 (midday-2026-12-25-v3)."""
import types

import carousel
import fact_pack
import replay_history
import slide_build

ARTICLE = ("# Sebi says it may oust company secretary\n\nBy a reporter\n\nThe regulator sent a notice to Alpha Clayton on 16 December. According to the notice, "
           "Alpha Clayton admitted in a 28 September letter that Beta Motor Corp. paid Dev Kishan's salary until March 2026, and that no employment "
           "agreement existed between Dev Kishan and Alpha Clayton until 29 March. The regulator gave it 60 days.")


def test_a_company_ending_does_not_end_the_sentence():
    got = fact_pack.sentences(ARTICLE)
    assert any("Beta Motor Corp. paid" in x for x in got) and not any(x.startswith("paid") for x in got)
    assert fact_pack.sentences("It paid V. Srinivasan on Monday. Shares fell.") == ["It paid V. Srinivasan on Monday.", "Shares fell."]


def test_the_fact_keeps_who_paid():
    fact = {"id": "F1", "text": "Alpha Clayton admitted Beta Motor Corp. paid the salary of Dev Kishan until March 2026, when no employment agreement existed.",
            "who": "Alpha Clayton shareholders", "sources": ["S01"]}
    row = fact_pack.check([fact], {"S01": ARTICLE}, single_source=True, dates=True)[0]
    assert "Beta Motor Corp. paid" in row["text"]


def test_the_tail_of_a_cut_sentence_never_becomes_a_fact():
    cut = "# T\n\nBy X\n\nAlpha said it\n\npaid Dev Kishan's salary until March 2026, and no employment agreement existed between Dev Kishan and Alpha Clayton."
    assert fact_pack.own_words("Beta paid Dev Kishan's salary until March 2026 and no employment agreement existed with Alpha Clayton.", cut, []) == ""


def test_a_body_may_tell_a_fact_that_is_a_negative():
    s = {"heading": "Alpha reinstated its secretary", "copy": ["The board did not seek the committee's recommendation."],
         "fact": "F03 | The notice said the board did not seek the committee's recommendation. | Alpha shareholders"}
    assert not carousel.negative_lines(s)
    assert carousel.negative_lines({**s, "fact": "F03 | The board reinstated him on 30 March. | Alpha shareholders"})
    assert carousel.negative_lines({**s, "title": "India didn't change today"})
    assert carousel.negative_lines({**s, "copy": ["The board did not ask", "x"], "heading": "The board did not ask"})


def planned(dek, **k):
    s = {"type": "clip", "block": "bullets", "heading": "Alpha Clayton faces a separate family dispute", "dek": dek, **k}
    spec = {"plannedBy": "editorial-coordinator", "slides": [{}, s, {}]}
    assert slide_build.prepared(spec)
    return s


def test_a_long_second_line_leaves_room_for_the_list():
    s = planned("Its owner seeks an equal share of the family assets, a separate issue for its many shareholders.")
    assert "dek" not in s["lockedCopy"] and "at most" in s["reword"]["dek"][0]
    assert "dek" in planned("Its owner seeks an equal share of assets.")["lockedCopy"]
    done = planned("Its owner seeks an equal share of the family assets, a separate issue for its many shareholders.", bullets=["a b", "c d", "e f"])
    assert "dek" in done["lockedCopy"]


def test_a_busy_git_is_no_broken_replay(monkeypatch):
    said = iter([("", "Another git process seems to be running in this repository"), ('RESULT {"id": "b", "original": "cleared"}\n', "")])
    monkeypatch.setattr(replay_history.time, "sleep", lambda s: None)
    monkeypatch.setattr(replay_history.subprocess, "run", lambda *a, **k: types.SimpleNamespace(**dict(zip(("stdout", "stderr"), next(said)))))
    assert replay_history.child({"id": "b", "testable": True}, True, {})["original"] == "cleared"
