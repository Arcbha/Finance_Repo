"""The stops of batch 3's first builds (1 January 2027)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def test_the_cover_may_use_a_trade_word_bare_and_the_next_slide_explains_it():
    """E-720: "explain bonds at first use" on the plan's cover line stopped evening-2027-01-01-v5"""
    import edition
    bare = {"heading": "How far did government bond returns rise?"}
    body, told = {"heading": "Bond prices fell in 2026"}, {"heading": "Bond prices fell", "dek": "A bond is a loan to the government."}
    assert [n for n, _ in edition.unexplained([bare, body, {}])] == [2]
    assert edition.unexplained([bare, told, {}]) == []
    assert edition.unexplained([told, body, {}]) == []                                    # the cover told it: nothing more is asked
    assert edition.unexplained([{"heading": "The Fed raises rates"}, {}, {}]) == [(1, "The Fed")]


def test_the_map_names_the_hook_the_cover_prints(tmp_path, monkeypatch):
    """E-720: the second answer wrote the cover's line anew and the map kept the old hook"""
    import preflight
    monkeypatch.setattr(preflight, "ROOT", tmp_path)
    d = tmp_path / "studio/carousels/evening-2099-01-01"
    d.mkdir(parents=True)
    (d / "notes.md").write_text("## Structure\nHOOK: How far did yields rise as RBI tightened?\n")
    spec = {"slides": [{"heading": "Government borrowing got costlier this year"}, {"heading": "Another slide altogether"}]}
    assert preflight.structure_lines("evening-2099-01-01", spec)
    assert "HOOK: Government borrowing got costlier this year" in (d / "notes.md").read_text()


def test_a_cover_dek_keeps_its_news_and_loses_the_textbook_line():
    import cover_build
    spec = {"options": [{"id": "a", "dek": {"lines": ["India cuts import tax on whisky.", "Customs duty is a tax on goods", "brought into a country."]}},
                        {"id": "c", "dek": {"lines": ["Customs duty is a tax on goods."]}}]}
    assert cover_build.undefined(spec) == ["a"]
    assert " ".join(spec["options"][0]["dek"]["lines"]) == "India cuts import tax on whisky."


def test_a_table_one_word_over_says_its_exemptions_shorter():
    """E-721: evening-2027-01-01-v3 stopped at 39 of 38 words"""
    import slide_build
    s = {"type": "clip", "component": "CLOSING", "block": "rows", "heading": "Sebi phases in checks on IPO money",
         "dek": "Watch the start dates to know which rules apply to an offer.", "lockedCopy": {"heading": "x"},
         "rows": [{"name": "Checking how funds are spent", "value": "30 days after publication", "change": "Some exemptions apply"},
                  {"name": "Most SME IPO changes", "value": "90 days after publication"}]}
    over = slide_build.visible_words(s) - slide_build.copy_limit(s)
    assert over == 1 and slide_build.shorter_rows(7, s, lambda: [])
    assert s["rows"][0]["change"] == "With exemptions" and len(s["rows"]) == 2
