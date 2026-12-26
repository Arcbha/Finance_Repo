"""a dek a few px too wide is set again by code, and the refused answer it cost is used, not bought again (E-530, midday-2026-12-26-v5)"""
import json

import cover_build as cb
import creative_director as cd
import paid_calls

WIDE = ["Three companies open IPOs on December 28.", "Over half the money goes to current owners."]


def test_the_deks_words_are_kept_when_its_lines_are_broken_again():
    got = cb.broken(WIDE, 3)
    assert len(got) == 3 and " ".join(got) == " ".join(WIDE)


def test_a_wide_dek_is_set_on_one_more_line(monkeypatch):
    spec = {"options": [{"id": "a", "dek": {"lines": WIDE, "x": 60, "y": 644, "w": 966, "size": 44}}]}

    def wraps(s, *_, fit=False):
        o = s["options"][0]["dek"]
        return ["a: dek — 1 line(s) wrap in the browser"] if max(map(len, o["lines"])) > 40 else []
    monkeypatch.setattr(cb, "preflight", wraps)
    assert cb.fit_type(spec, {}, "x", lambda s: []) == []
    assert len(spec["options"][0]["dek"]["lines"]) == 3 and spec["options"][0]["dek"]["size"] == 44


def ledger(tmp_path, monkeypatch, plan_at="2026-12-26T09:00:00+00:00"):
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    monkeypatch.setattr(cd, "ROOT", tmp_path)
    monkeypatch.setattr(cd, "normalize", lambda g: [])
    monkeypatch.setattr(cd.edition_plan, "cover_label", lambda *a: [])
    monkeypatch.setattr(cb, "right_spans", lambda *a: [])
    monkeypatch.delenv("RM_PAID_FRESH", raising=False)
    whole = json.dumps({"color": {"a": 1}, "cover_spec": {"options": [{"id": "a"}, {"id": "c"}]}, "strategy": {}})
    paid_calls.write_json(paid_calls.ledger(d), {
        "plan-1": {"step": "plan", "status": "answered", "at": plan_at, "reply": "{}"},
        "creative-1": {"step": "creative", "provider": "claude-opus", "status": "rejected", "at": "2026-12-26T11:09:00+00:00", "refused_reply": whole},
        "creative-2": {"step": "creative", "provider": "claude-opus", "status": "rejected", "at": "2026-12-26T11:11:00+00:00",
                       "refused_reply": '{"cover_spec": {"options": [{"id": "a", "dek": {"size": 40}}]}}'}})


def test_a_refused_cover_that_passes_today_is_used(tmp_path, monkeypatch):
    ledger(tmp_path, monkeypatch)
    monkeypatch.setattr(cd, "problems", lambda *a: [])
    assert cd.refused_yet_fine("x")[1] == "creative-1"
    monkeypatch.setenv("RM_PAID_FRESH", "1")
    assert cd.refused_yet_fine("x") == (None, None)


def test_a_cover_still_refused_or_of_an_older_plan_is_not(tmp_path, monkeypatch):
    ledger(tmp_path, monkeypatch)
    monkeypatch.setattr(cd, "problems", lambda *a: ["a: wrong"])
    assert cd.refused_yet_fine("x") == (None, None)


def test_a_cover_older_than_its_plan_is_not_used(tmp_path, monkeypatch):
    ledger(tmp_path, monkeypatch, plan_at="2026-12-26T12:00:00+00:00")
    monkeypatch.setattr(cd, "problems", lambda *a: [])
    assert cd.refused_yet_fine("x") == (None, None)
