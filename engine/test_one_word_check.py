"""One word check (copy_contract.slide_lines) for drafts, repairs and saved posts: what a repair or the audit refuses, the draft is refused for."""
import copy
import json

import carousel_replay
import copy_contract
import pytest
import slide_build

CASES = {c["id"]: c for c in json.loads((carousel_replay.SAVED / "faults.json").read_text())}


@pytest.fixture
def drafts(monkeypatch):
    """the replay's fault runner, reading the draft check in place of the saved-post check"""
    def read(spec, nums, pack=None, advice=False):
        bad = slide_build.check_all(spec, nums, pack or {}, slide_build.layouts())
        return [copy_contract.finding(n, spec["slides"][n - 1], x) for n, lines in bad.items() for x in lines]
    monkeypatch.setattr(copy_contract, "read", read)
    return carousel_replay.fault


FOLLOW = {i for i, c in CASES.items() if c["rule"] in ("follow-field", "next-market-day")}      # the last slide: code writes it, no words call does


@pytest.mark.parametrize("case", [i for i in CASES if i not in FOLLOW])
def test_a_draft_is_refused_for_every_replay_fault(case, drafts):
    assert drafts(CASES[case]) == ""


def slide(**new):
    return {"type": "clip", "layout": "stack-bottom", "block": "para", "cite": "F01", "who": "shareholders", "heading": "Micron shares fall 12% on Thursday",
            "dek": "Shareholders saw the memory chip maker lose value.", "copy": ["The drop came after its results."], "art": "a memory chip on a desk",
            "picture": {"subject": "memory chip", "kind": "product", "why": "its product"}, "fact": "Micron fell 12% on Thursday after its results.", **new}


def lines(s):
    spec = {"slug": "premarket-2026-12-24", "slides": [{"type": "cover"}, s, {"type": "end"}]}
    pack = {"F01": {"id": "F01", "text": "Micron fell 12% on Thursday after its results.", "status": "OK"}}
    return slide_build.check_all(spec, [2], pack, slide_build.layouts()).get(2, []), copy_contract.slide_lines(spec, 2, pack)


def rules(s, say):
    return [copy_contract.finding(2, s, x)["rule"] for x in say]


def test_a_sentence_that_points_at_the_page_is_refused_in_the_draft():
    s = slide(copy=["The drop came after its results. Details follow below."])
    draft, saved = lines(s)
    assert "points-at-the-page" in rules(s, draft) and "points-at-the-page" in rules(s, saved)


def test_a_line_the_plan_locked_is_left_to_the_plan_and_still_refused_when_saved():
    dek = "For shareholders, the memory chip maker lost value."
    s = slide(dek=dek, lockedCopy={"dek": dek})
    draft, saved = lines(s)
    assert "who" not in rules(s, draft) and "who" in rules(s, saved)
    s = slide(dek=dek)
    assert "who" in rules(s, lines(s)[0])


def test_one_fault_is_told_once():
    s = slide(heading="Micron")
    draft, _ = lines(s)
    seen = [(f["rule"], f["field"]) for f in (copy_contract.finding(2, s, x) for x in draft) if f["rule"] != "other"]
    assert len(seen) == len(set(seen))


def test_reading_changes_nothing():
    s = slide()
    was = copy.deepcopy(s)
    assert lines(s)[0] == [] and s == was
