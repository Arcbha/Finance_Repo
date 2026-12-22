"""token plan S8: a deep-dive menu from one DeepSeek call — offline (fetch and model call stubbed)"""
import json
import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
import menu_one  # noqa: E402

SLUG = "menu-midday-2026-12-23"
TEXTS = {f"S{i:02d}": {"url": f"https://x.example/{i}", "outlet": "x.example", "headline": f"Story {i}",
                       "text": f"Story {i} rose 12.5% to ₹1,240 crore and 3{i} lakh units."} for i in range(1, 7)}


def cand(lens, n):
    return {"lens": lens, "subject": f"Subject {n}", "title": f"Subject {n} doubles its bet", "why_today": "w", "angle": "a",
            "not_a_repeat": "n", "figures": ["12.5%", "₹1,240 crore"], "source_ids": [f"S{n:02d}"]}


def test_off_by_default_hands_back_to_planner(monkeypatch):
    monkeypatch.setattr(menu_one, "phase_on", lambda slug: False)
    assert menu_one.run(SLUG, gather=False)[0] == 2


def test_bad_slug_not_handled():
    assert menu_one.run("premarket-2026-12-23", gather=False)[0] == 2


def test_printed_needs_every_number():
    assert menu_one.printed("₹1,240 crore after 12.5%", "rose 12.5% to ₹1,240 crore")
    assert not menu_one.printed("₹1,300 crore", "rose 12.5% to ₹1,240 crore")
    assert not menu_one.printed("no number", "anything")


def test_validate_keeps_supported_and_balanced():
    data = {"candidates": [cand("stock", 1), cand("sector", 2), cand("macro", 3), cand("stock", 4),
                           {**cand("macro", 5), "figures": ["₹9,999 crore"]}]}
    keep, problems = menu_one.validate(data, TEXTS)
    assert [c["id"] for c in keep] == ["c1", "c2", "c3", "c4"]
    assert keep[0]["sources"] == [{"outlet": "x.example", "url": "https://x.example/1"}]
    assert any("Subject 5" in p for p in problems)          # a figure no fetched text prints is dropped


def test_validate_rejects_unbalanced_or_short():
    assert menu_one.validate({"candidates": [cand("stock", i) for i in range(1, 6)]}, TEXTS)[0] is None
    assert menu_one.validate({"candidates": [cand("stock", 1), cand("sector", 2), cand("macro", 3)]}, TEXTS)[0] is None
    long = {**cand("macro", 3), "title": "one two three four five six seven eight nine ten"}
    assert menu_one.validate({"candidates": [cand("stock", 1), cand("sector", 2), long, cand("stock", 4)]}, TEXTS)[0] is None


def test_run_writes_the_menu(monkeypatch, tmp_path):
    import morning
    monkeypatch.setattr(menu_one, "ROOT", tmp_path)
    monkeypatch.setattr(menu_one, "phase_on", lambda slug: True)
    monkeypatch.setattr(morning, "OUT", tmp_path / "news/morning")
    day = tmp_path / "news/morning/2026-12-23"
    day.mkdir(parents=True)
    (day / "post-candidates.json").write_text(json.dumps({"candidates": [{"headline": f"h{i}", "links": [f"u{i}"]} for i in range(6)]}))
    monkeypatch.setattr(menu_one, "fetch", lambda cands: TEXTS)
    monkeypatch.setattr(menu_one, "ask", lambda *a: ({"candidates": [cand("stock", 1), cand("sector", 2), cand("macro", 3), cand("stock", 4)],
                                                      "notes": "balanced"}, {"input_tokens": 9000, "output_tokens": 900}))
    monkeypatch.delenv("REQ", raising=False)
    code, line = menu_one.run(SLUG, now=datetime(2026, 12, 23, 11, 31, tzinfo=morning.IST), gather=False)
    assert code == 0 and "4 candidates" in line
    m = json.loads((tmp_path / "news/deepdive/2026-12-23/midday.json").read_text())
    assert m["status"] == "menu" and m["top"] == "c1" and m["decide_by"] == "2026-12-23T12:30:00+05:30"
    assert "one DeepSeek call" in m["notes"]
    assert menu_one.run(SLUG, gather=False)[0] == 0       # never written twice


def test_too_few_texts_hands_back(monkeypatch, tmp_path):
    import morning
    monkeypatch.setattr(menu_one, "ROOT", tmp_path)
    monkeypatch.setattr(menu_one, "phase_on", lambda slug: True)
    monkeypatch.setattr(morning, "OUT", tmp_path / "news/morning")
    day = tmp_path / "news/morning/2026-12-23"
    day.mkdir(parents=True)
    (day / "post-candidates.json").write_text(json.dumps({"candidates": [{"links": ["u"]}] * 6}))
    monkeypatch.setattr(menu_one, "fetch", lambda cands: dict(list(TEXTS.items())[:2]))
    assert menu_one.run(SLUG, gather=False)[0] == 2


@pytest.mark.parametrize("ok", [True, False])
def test_planner_script_skips_planner_only_on_success(ok, tmp_path):
    script = (Path(__file__).with_name("planner_studio_run.sh")).read_text()
    block = script[script.index('if [ "${KIND:-}" = menu ]; then'):script.index("for planner in $order; do")]
    fake = tmp_path / "engine"
    fake.mkdir()
    (fake / "menu_one.py").write_text(f"import sys; print('menu line'); sys.exit({0 if ok else 2})")
    import subprocess
    out = subprocess.check_output(["bash", "-c", f"cd {tmp_path}; tmp={tmp_path}; KIND=menu; SLUG={SLUG}; order='sol claude-sonnet'; rc=1\n"
                                   f"{block}\necho order=[$order] rc=$rc"], text=True)
    assert ("order=[] rc=0" in out) == ok and ("order=[sol claude-sonnet] rc=1" in out) == (not ok)
