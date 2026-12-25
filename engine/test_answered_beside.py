"""E-416: a reader's question answered beside the line it quoted is answered; the words below are the second look of evening-2026-12-19-v2."""
import copy

import pytest

import paid_calls
import recheck

LINE = "What matters to shareholders: Friday, 18 December brought a 0.51% fall from Thursday’s ₹313 close."
OLD = {"confusions": [{"slide": 6, "line": LINE, "why": "not how it relates to the paused buyback"}], "desk": {"verdict": "PASS", "fixes": []}}
NEW = {"confusions": [], "repeats": [], "score": 5,
       "desk": {"figures": [{"slide": 6, "figure": "₹311.40", "fact": "F06", "ok": True}],
                "fixes": [{"slide": 6, "change": "Replace the unclear dek, which still reads exactly as the last review flagged it.",
                           "set": {"dek": "For shareholders, the stock slipped 0.51%."}}], "voice": "PASS", "verdict": "FIX"}}


def test_an_unchanged_line_the_reader_now_follows_is_no_finding():
    new = copy.deepcopy(NEW)
    assert recheck.answered_beside(OLD, new, [6])
    assert new["desk"]["fixes"] == [] and new["desk"]["verdict"] == "PASS" and len(new["desk"]["answered"]) == 1


def change(**kw):
    old, new = copy.deepcopy(OLD), copy.deepcopy(NEW)
    if "says" in kw:
        new["desk"]["fixes"][0]["change"] = kw["says"]
    if "asks" in kw:
        new["confusions"] = [{"slide": 6, "line": LINE, "why": "how does it relate?"}]
    if "wrong" in kw:
        new["desk"]["figures"][0]["ok"] = False
    if "desk" in kw:
        old["desk"]["fixes"] = [{"slide": 6, "change": "say it is Friday's close"}]
    return old, new


@pytest.mark.parametrize("kw", [{"says": "The dek gives the wrong day: Friday was 19 December."}, {"asks": 1}, {"wrong": 1}, {"desk": 1},
                                {"says": "The dek is unchanged since the last review. It also calls a fall a gain."}])
def test_any_other_ground_still_counts(kw):
    old, new = change(**kw)
    was = copy.deepcopy(new)
    assert not recheck.answered_beside(old, new, [6]) and new == was


def test_the_desk_is_told_that_the_line_stands_on_purpose():
    assert "stands on purpose" in recheck.asked_before(OLD, [6], {6: ["Heading", LINE, "Friday’s price was below the ceiling."]})
    assert "stands on purpose" not in recheck.asked_before(OLD, [6], {6: ["Heading", "The stock slipped 0.51%."]})


def test_a_replaced_look_keeps_its_reply(tmp_path):
    for n, text in enumerate(("first", "second")):
        _, key, _ = paid_calls.ask(tmp_path, "recheck", "claude-sonnet", text, lambda t=text: {"result": t}, [])
        paid_calls.settle(tmp_path, [key], True)
    rows = sorted(paid_calls.load(tmp_path).values(), key=lambda r: r["status"])
    assert [(r["status"], r.get("reply"), r.get("earlier_reply")) for r in rows] == [("answered", {"result": "second"}, None), ("superseded", None, {"result": "first"})]
