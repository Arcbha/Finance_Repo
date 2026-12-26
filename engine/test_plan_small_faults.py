"""E-464: small wording faults that stopped two plans after two calls each. E-465: a busy git is asked again"""
import types

import pytest

import editorial_coordinator as ec
import follow
import rehearse

NSE = "NSE shares hit a record high of ₹2,749 on 18 December 2026, extending a winning streak to nine sessions and gains of over 18% during the period."


def approx(text, fact=NSE):
    return [p for p in ec.figure_problems(3, {"dek": text}, fact, "F01") if "approximation" in p]


def test_the_day_of_a_date_needs_no_about():
    assert approx("On 18 December, the reported peak at NSE put its shareholders at a new high.") == []


def test_a_figure_still_keeps_its_about():
    assert approx("The shares gained 18% in nine sessions.")
    assert not approx("The shares gained over 18% in nine sessions.")


@pytest.mark.parametrize("a,b,alike", [
    ("Siemens Limited readers can see what the next results change.", "Readers tracking the listing can see what the offer raises.", False),
    ("Follow The Rupee Magazine to see which lenders cut rates.", "Follow The Rupee Magazine to learn which lenders cut rates.", True)])
def test_a_shared_phrase_has_words_of_its_own(a, b, alike):
    assert bool(follow.similar(a, b)) is alike


def settled(monkeypatch, last, others=()):
    plan = {"follow": {"slide3": "Follow The Rupee Magazine for Siemens Limited order updates", "last": last}, "slides": [{"n": 1}, {"n": 8, "heading": last}]}

    def validate(p, *_):
        f = p["follow"]
        return [*others, *(["slide 8 and follow.last: slide 3's follow line repeats the last slide's head — two different calls"] if follow.similar(f["slide3"], f["last"]) else [])]
    monkeypatch.setattr(ec, "validate", validate)
    return ec.local_repairs(plan, validate(plan), 8, "", "midday-2026-12-17-v3", None)


def test_two_follow_lines_alike_are_told_apart_by_code(monkeypatch):
    plan, left = settled(monkeypatch, "Follow The Rupee Magazine for Siemens Limited earnings updates.")
    assert left == [] and plan["follow"]["last"] == plan["slides"][-1]["heading"] == "Follow The Rupee Magazine for Siemens Limited earnings."


def test_the_same_line_twice_stays_refused(monkeypatch):
    plan, left = settled(monkeypatch, "Follow The Rupee Magazine for Siemens Limited order updates")
    assert left and plan["follow"]["last"].endswith("order updates")


def test_a_busy_git_is_asked_again(monkeypatch, tmp_path):
    tries = []

    def git(*a, **k):
        if a[:2] == ("worktree", "add"):
            tries.append(a)
            return types.SimpleNamespace(returncode=128, stderr="fatal: could not lock config file", stdout="")
        return types.SimpleNamespace(returncode=0, stderr="", stdout="")
    monkeypatch.setattr(rehearse, "git", git)
    monkeypatch.setattr(rehearse.time, "sleep", lambda s: None)
    with pytest.raises(SystemExit, match="could not lock"):
        rehearse.scratch("midday-2026-12-20-v2", tmp_path / "copy")
    assert len(tries) == 4
