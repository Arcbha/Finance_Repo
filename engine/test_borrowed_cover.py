"""E-463: a replay that borrows a cover plan carries its own post's date and no line of the lender; the same finding a stage later is no repair"""
import pytest

import rehearse
import replay_history


@pytest.mark.parametrize("slug,label", [("premarket-2026-12-18-v2", "18 December · Open"), ("postmarket-2026-12-17-v2", "17 December · Close"),
                                        ("evening-2026-12-24-v4", "24 December · Evening"), ("midday-2026-12-26", "26 December · Midday")])
def test_the_date_label_is_the_posts_own(tmp_path, slug, label):
    spec = {"options": [{"id": "a", "label": {"text": "21 December · Midday"}}]}
    got = rehearse.relabel(spec, {}, "plan", slug, False, tmp_path)
    assert got["cover_spec"]["options"][0]["label"]["text"] == label


def test_the_lenders_closing_object_stays_with_it(tmp_path, monkeypatch):
    replay_history.lend_cover(tmp_path, "evening-2026-12-24-v4")
    monkeypatch.setattr(rehearse, "own_words", lambda *a: None)
    spec = rehearse.creative_answer(tmp_path, "evening-2026-12-24-v4", leader=False, borrow=replay_history.LENT)["cover_spec"]
    assert {o["echo"]["element"] for o in spec["options"]} == {"the borrowed cover's object"}


def test_the_same_finding_a_stage_later_is_still_open():
    row = {"id": "b", "stage": "dry", "outage": False, "cause": "✗ preflight (copy): Edition copy: slide 2: name the affected group (who) in the headline, dek or copy"}
    assert replay_history.judge(row, "render", ["✗ preflight (copy): Edition copy: slide 2: name the affected group (who) in the headline, dek or copy"]) == "open"
    assert replay_history.judge(row, "render", ["✗ Header contrast (pixels)"]) == "cleared"
    other = "✗ preflight (copy): Edition copy: slide 5: 'IPO' alone — fix these words in carousel.json / notes.md, then render; nothing was rendered"
    assert replay_history.judge({**row, "cause": row["cause"] + " — fix these words in carousel.json / notes.md, then render; nothing was rendered"}, "render", [other]) == "cleared"
