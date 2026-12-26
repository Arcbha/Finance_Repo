"""E-578: a locked dek of 15 words left the gold loan post's closing slide 14 words, and three bodies came back too long (evening-2026-12-26-v2,
the saved words of 26 December 2026; the shorter dek in these tests is written here)."""
import json
import re

import pytest

import slide_build as sb

HEAD = "RBI weighs relief as retail credit faces slower growth"
DEK = "After December’s gold price fall, watch whether slower gold lending pulls down retail credit growth."
PLAIN = "Watch whether slower gold lending now pulls down retail credit growth across banks and lenders."      # no side clause code can drop by itself (E-559)
SHORT = "Watch whether slower gold lending pulls down retail credit growth."
ROUND3 = "Jefferies sees gold loan growth slowing, cutting retail credit growth by 2.5 percentage points or more."
LONG = ["40 words on the slide (≤ 38)"]


def closing(**more):
    return {"type": "clip", "component": "CLOSING", "kind": "sentence", "cite": "F06", "heading": HEAD, "dek": DEK, "block": "para", "copy": [ROUND3],
            "lockedCopy": {"heading": HEAD, "dek": DEK}, **more}


def test_a_dek_that_leaves_no_room_is_opened():
    s = closing()
    assert sb.visible_words(s) == 40 and sb.copy_limit(s) == 38 and sb.top_words(s) == 24
    assert sb.open_dek(s, LONG)
    assert s["lockedCopy"] == {"heading": HEAD} and s["reword"] == {"dek": ["say it in at most 11 words: the body below needs the room"]}
    assert sb.top_words(s) == 20                                   # the body is offered the 18 words it will have
    assert not sb.open_dek(s, LONG)                                # once


@pytest.mark.parametrize("s,faults", [
    (closing(), [*LONG, "numbers not in its fact: 40%"]),          # something else is wrong too: the body's own fault
    (closing(), []),
    (closing(dek=SHORT, lockedCopy={"heading": HEAD, "dek": SHORT}), LONG),          # the dek is short: the body is too long
    (closing(lockedCopy={"heading": HEAD}), LONG),
    ({k: v for k, v in closing().items() if k != "lockedCopy"}, LONG)])
def test_any_other_slide_keeps_its_dek(s, faults):
    was = json.loads(json.dumps(s))
    assert not sb.open_dek(s, faults) and s == was


@pytest.fixture
def post(monkeypatch, tmp_path):
    """slide 2 of a small planned post; the check is its length alone → run(answers) gives (code, requests, slide 2 as saved)"""
    spec = {"plannedBy": "editorial-coordinator", "slides": [{"type": "cover"}, closing(dek=PLAIN), {"type": "end", "heading": "Follow"}]}
    del spec["slides"][1]["copy"], spec["slides"][1]["lockedCopy"]
    state = {"spec": spec}
    monkeypatch.setattr(sb, "folder", lambda slug: tmp_path)
    monkeypatch.setattr(sb, "load", lambda slug: json.loads(json.dumps(state["spec"])))
    monkeypatch.setattr(sb, "save", lambda slug, s: state.update(spec=json.loads(json.dumps(s))))
    monkeypatch.setattr(sb, "facts", lambda slug: {"F06": {"text": "Jefferies estimates that gold loan growth could moderate.", "status": "OK"}})
    monkeypatch.setattr(sb, "check_all", lambda spec, nums, pack, allowed: {n: [f"{sb.visible_words(spec['slides'][n - 1])} words on the slide (≤ 38)"] for n in nums
                                                                            if sb.visible_words(spec["slides"][n - 1]) > 38})
    monkeypatch.setattr(sb.clear_copy, "on", lambda slug: False)
    monkeypatch.setattr(sb.step_result, "deepseek_call", lambda *a: None)
    monkeypatch.setattr(sb, "log_row", lambda *a: None)

    def run(*answers):
        asked = []

        def ask(msg):
            asked.append(json.JSONDecoder().raw_decode(re.split(r"Slides to (?:write|fix[^:]*):\n", msg)[1])[0][0])
            return {"2": answers[len(asked) - 1]}, {}
        monkeypatch.setattr(sb, "ask", ask)
        return sb.plan("x"), asked, state["spec"]["slides"][1]
    return run


WHOLE = {"layout": "centered-poster", "block": "para", "picture": {"subject": "a jewellery shop"}, "art": "a jewellery shop"}
TOO_LONG = [{**WHOLE, "copy": ["Gold loan growth could moderate to 25% to 30%, cutting retail credit growth by 2.5 percentage points to 3 percentage points or more."]},
            {"copy": ["Jefferies expects growth to slow as gold prices corrected and the rupee strengthened. Retail credit growth could fall by 2.5 percentage "
                      "points to 3 percentage points or more."]}]


def test_the_last_request_asks_for_a_shorter_dek_too(post):
    code, asked, s = post(*TOO_LONG, {"dek": SHORT, "copy": [ROUND3]})
    assert code == 0 and s["dek"] == SHORT and s["copy"] == [ROUND3] and "reword" not in s
    assert ["dek" in x["keep_verbatim"] for x in asked] == [True, True, False]
    assert [x["remaining_body_words"] for x in asked] == [14, 14, 18]
    assert asked[2]["write_this_line_again"]["dek"]["wrong"] == ["say it in at most 11 words: the body below needs the room"]


def test_the_next_attempt_starts_with_what_the_last_one_showed(post):
    code, asked, s = post(*TOO_LONG, {"copy": [ROUND3]})
    assert code == 3 and s["dek"] == PLAIN and "copy" not in s and "reword" not in s          # nothing half-written is saved
    code, asked, s = post({**WHOLE, "dek": SHORT, "copy": [ROUND3]})
    assert code == 0 and len(asked) == 1 and s["dek"] == SHORT and asked[0]["remaining_body_words"] == 18
