"""Test 14 (2026-12-22): a fact that says a price "dropped 3.9%" stays citable, and a source link is never a fact."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import editorial_coordinator as e

NOTES = """## Facts
| key | fact (as it goes on screen) | who | source 1 | source 2 | status |
|---|---|---|---|---|---|
| F07 | Nasdaq 100 futures fell 1%, while a chip-stock fund dropped 3.9% overnight. | traders | S12 | — | OK |
| F08 | Honasa rose 3%. | investors | S13 | — | dropped |

- F09 Nifty 50 dropped 1.2% on Monday
- F10 Sensex rose 0.4%. Honasa (F10) DROPPED
- S12 — https://www.livemint.com/market/x.html
"""


def test_market_drop_is_not_a_drop_mark():
    keys = e.keys_of(NOTES)
    assert "F07" in keys and "F09" in keys


def test_status_drop_still_removes():
    keys = e.keys_of(NOTES)
    assert "F08" not in keys and "F10" not in keys


def test_source_link_is_not_a_fact():
    assert "S12" not in e.keys_of(NOTES)


def test_a_post_market_fact_with_a_date_and_no_figure_counts():
    """postmarket-2026-12-21-v2, 2026-12-24 (E-262): Patanjali's board date was held as "no checkable figure" """
    import inspect
    import fact_pack
    text = "# Patanjali Foods shares jump\n2026-12-21\n\nThe board of Patanjali Foods will meet on January 4 to consider a buyback."
    fact = {"text": "Patanjali Foods' board will meet on January 4 to consider a buyback.", "sources": ["S01"]}
    assert fact_pack.check([fact], {"S01": text}, True, dates=True)[0]["status"] == "OK"
    assert 'slug.startswith("postmarket-")' in inspect.getsource(fact_pack.draft)


def test_facts_without_ids_are_numbered():
    """test 47 (E-266): DeepSeek left "id" out of all eight facts and the stage crashed on KeyError"""
    import fact_pack
    ids = lambda *rows: [r["id"] for r in fact_pack.numbered(list(rows))]  # noqa: E731
    assert ids({"text": "a"}, {"text": "b"}) == ["F01", "F02"]
    assert ids({"id": "F01", "text": "a"}, {"text": "b"}, {"id": "F01", "text": "c"}, {"id": "F02", "text": "d"}) == ["F01", "F03", "F04", "F02"]
    assert ids({"id": "F01", "text": ""}, "junk", {"id": 3, "text": "b"}) == ["F01"]
    assert fact_pack.numbered(None) == []
