"""Development tokens are kept apart from posts, and a session read twice counts once (engine/dev_usage.py)."""
import pytest

import dev_usage as du


def row(i, n, **kw):
    return {"id": i, "title": i, "usage": {"input_tokens": 1, "output_tokens": 2, "cache_read_tokens": n, "cache_write_tokens": 3, "cost_usd": .5}, **kw}


@pytest.fixture(autouse=True)
def out(tmp_path, monkeypatch):
    monkeypatch.setattr(du, "OUT", tmp_path / "dev-usage.json")


def test_a_session_read_again_replaces_its_older_count():
    du.add([row("a", 100), row("b", 10)], at="2026-12-24T05:00:00+00:00")
    book = du.add([row("a", 300)], at="2026-12-24T09:00:00+00:00")
    assert (book["total"]["sessions"], book["total"]["tokens"], book["total"]["cache_read"]) == (2, 322, 310)
    said = "\n".join(du.report(book))
    assert "| a | 306 | 300 | 4 | 2 | 200 |" in said and "Not measured" in said


def test_a_reading_without_counts_is_refused_not_zero():
    with pytest.raises(ValueError):
        du.add([{"id": "a", "usage": {}}])


def test_the_first_real_reading_adds_up():
    import json
    book = json.loads((du.ROOT / "studio/dev-usage.json").read_text())
    assert book["total"] == du.total(book)
