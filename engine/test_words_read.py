"""the advisory words-only read before artwork (Archit, 25 Dec 2026): it stays inside its budget and touches no post"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import copy_bench  # noqa: E402
import flash_agent  # noqa: E402

TRIAL = json.loads((Path(__file__).parent / "fixtures/words-read-trial.json").read_text())


def run(monkeypatch, tmp_path, capsys, tokens, answer=lambda: {"content": [{"type": "text", "text": "{}"}]}):
    asked = []

    def relay(slug, usage, task):
        usage.write_text(json.dumps({"requests": 1, "input": 2000, "output": tokens, "cache_read": 0, "cache_write": 0}))
        return task()
    monkeypatch.setattr(copy_bench, "with_relay", relay)
    monkeypatch.setattr(flash_agent, "call", lambda messages, *a, **k: asked.append(messages[0]["content"]) or answer())
    copy_bench.words_read(TRIAL, tmp_path)
    rows = [json.loads(x[6:]) for x in capsys.readouterr().out.splitlines() if x.startswith("WORDS ")]
    return asked, rows


def test_every_story_is_read_from_its_words_alone(monkeypatch, tmp_path, capsys):
    asked, rows = run(monkeypatch, tmp_path, capsys, 1000)
    assert len(asked) == len(rows) == 16 and rows[-1]["total"] < 0.05
    assert "SLIDE 8" in asked[0] and "{slides}" not in asked[0] and "2026-12-21" in asked[0]


def test_it_stops_before_the_budget(monkeypatch, tmp_path, capsys):
    asked, rows = run(monkeypatch, tmp_path, capsys, 40000)
    assert 0 < len(asked) < 16 and rows[-1]["total"] <= 0.05

    def lost():
        raise RuntimeError("no answer")
    asked, rows = run(monkeypatch, tmp_path, capsys, 40000, lost)
    assert rows[-1]["total"] <= 0.05 and all(r["error"] and r["usd"] > 0 for r in rows)          # a failed call counts
