"""source_notes.py (E-641): one measure of rupees, and the source's dated limits as facts"""
import json

import pytest

import art_direction as D
import source_notes as N

NOTE = "Note: The government based the figures on ITRs filed up to November 30, 2026, for assessment years 2021-22 to 2026-27, and up to May 31, 2021, for earlier assessment years."


@pytest.mark.parametrize("was,now", [("reached ₹1.81 trillion in FY26", "reached ₹1.81 lakh crore in FY26"), ("₹516 billion", "₹51,600 crore"), ("Rs 2.5 billion", "₹250 crore"),
                                     ("₹12,345.67 billion", "₹12,34,567 crore"), ("₹1.2-1.4 trillion", "₹1.2-1.4 lakh crore"), ("₹20 to ₹30 billion", "₹2,000 to ₹3,000 crore"),
                                     ("$1.81 trillion", "$1.81 trillion"), ("₹18,561 crore", "₹18,561 crore"), ("6.5 billion people", "6.5 billion people")])
def test_the_same_rupees_in_one_measure(was, now):
    assert N.crore(was) == now


def test_only_a_pack_that_mixes_them_is_touched():
    row = lambda i, t: {"id": i, "text": t, "status": "OK", "figures": []}  # noqa: E731
    alone = [row("F01", "It reached ₹1.81 trillion.")]
    assert N.one_measure(alone) == [] and "trillion" in alone[0]["text"]
    both = [*alone, row("F02", "It was ₹18,561 crore."), {**row("F03", "₹2 trillion"), "status": "HOLD"}]
    assert len(N.one_measure(both)) == 1 and both[0]["text"] == "It reached ₹1.81 lakh crore." and both[0]["as_written"].endswith("trillion.") and "trillion" in both[2]["text"]


def test_a_dated_limit_is_a_fact_and_the_plan_may_print_its_date(monkeypatch, tmp_path):
    d = tmp_path / "studio/carousels/x"
    (d / "sources").mkdir(parents=True)
    (d / "sources/S01.md").write_text(f"Collections rose. {NOTE} The data does not include other assets.")
    (d / "sources.json").write_text(json.dumps([{"id": "S01", "url": "https://a.example"}]))
    rows = [{"id": "F07", "text": "Collections rose to ₹5 crore.", "status": "OK", "figures": ["5cr"], "sources": ["S01"], "verified_in": ["S01"], "cited": ["S01"]}]
    (d / "facts.json").write_text(json.dumps({"slug": "x", "facts": rows}))
    monkeypatch.setattr(N, "ROOT", tmp_path)
    monkeypatch.setattr(D, "ROOT", tmp_path)
    monkeypatch.setattr(D, "on", lambda *a: True)
    assert "without the limit's own dates" in D.ask_angle("x")
    got = N.settle("x", rows)
    assert [r["id"] for r in got] == ["F07", "F08"] and got[1]["text"].startswith("The government based") and got[1]["limits"] and "F08" in (d / "facts.md").read_text()
    assert "with the date that F08 gives" in D.ask_angle("x") and len(N.dated_limits("x", got)) == 0


def test_a_holding_period_names_the_assets_it_covers():
    import attribution
    said = lambda x: [w for _, w, _ in attribution.unlimited([{"heading": x, "cite": "F01"}], {"F01": {"text": "Short-term gains tax fell to ₹23,541 crore."}})]  # noqa: E731
    wrong = "Short-term gains tax is charged on sales held one year or less."
    assert said(wrong) == [wrong]
    for right in ("For listed shares, long-term means held longer than a year.", "Short-term gains tax fell to ₹23,541 crore in a year.", "The company held its price for one year."):
        assert said(right) == []


def test_a_cover_whose_ground_is_its_picture_is_not_refused_for_its_ink():
    import cover_quality
    o = {"id": "c", "claim": {"text": "A", "lines": ["Big words"], "size": 150, "x": 60, "y": 200, "w": 900, "ink": "type"}, "dek": {"lines": ["small"], "size": 40, "x": 60, "y": 600, "w": 900, "ink": "type"}}
    color = {"ground": "#FFFFFF", "tokens": {"type": "#F4F4F4"}, "type": "#F4F4F4"}
    said = lambda x: [p for p in cover_quality.problems({"options": [x]}, color) if "Contrast" in p]  # noqa: E731
    assert said(o) and not said({**o, "inkOn": "picture"})
