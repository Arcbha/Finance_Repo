"""A cover headline one word too long is said shorter by code, and the message says how long it is (E-453)."""
import copy

import edition
import editorial_coordinator as ec

LONG = "Why did the rupee close 0.1% below its previous close?"


def repaired(monkeypatch, heading, hook, refused=()):
    def validate(plan, *_):
        s = plan["slides"][0]
        out = [e for e in edition.copy_errors(1, {"title": s["heading"], "dek": "Oil got cheaper, yet firms needed dollars.", "fact": "The rupee fell 0.1% to 92."}) if "headline" in e]
        return out + (["slide 1: the headline names nothing"] if s["heading"] in refused else [])
    monkeypatch.setattr(ec, "validate", validate)
    plan = {"slides": [{"n": 1, "heading": heading}, {"n": 2}], "structure": {"HOOK": hook}}
    got, problems = ec.local_repairs(copy.deepcopy(plan), validate(plan), 2, "", "evening-2026-12-24", None)
    return got["slides"][0]["heading"], problems


def test_the_message_says_the_length():
    e, = edition.copy_errors(1, {"title": LONG, "dek": "Oil got cheaper, yet firms needed dollars.", "fact": "0.1%"})
    assert "10 words (≤ 9)" in e
    assert not edition.copy_errors(1, {"title": "Why did the rupee close 0.1% lower?", "dek": "Oil got cheaper, yet firms needed dollars.", "fact": "0.1%"})


def test_said_shorter(monkeypatch):
    assert repaired(monkeypatch, LONG, "Rupee slips") == ("Why did the rupee close 0.1% lower?", [])


def test_or_the_plans_hook(monkeypatch):
    long = "Why did the rupee still slip when crude oil got so much cheaper?"
    assert repaired(monkeypatch, long, "Rupee slips 0.1% as oil eases") == ("Rupee slips 0.1% as oil eases", [])
    assert repaired(monkeypatch, long, "Rupee slips", refused=["Rupee slips"])[0] == long
