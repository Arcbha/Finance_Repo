"""Too few different stories: the next ranked articles in one extra call, then a shorter pre-market post; post-market never shrinks."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import article  # noqa: E402
import editorial_coordinator as ec  # noqa: E402
import fact_pack  # noqa: E402
import flash_agent  # noqa: E402
import post_budget  # noqa: E402
import reserve_stories as rs  # noqa: E402
import trial_facts  # noqa: E402

SLUG = "premarket-2099-01-04"


def ok(fid, *src):
    return {"id": fid, "text": f"{fid} rose 12.5%", "status": "OK", "verified_in": list(src)}


def answer(*facts):
    return {"content": [{"type": "text", "text": json.dumps({"facts": [{"id": f"F{i}", "text": t, "who": "x", "sources": [s]}
                                                                       for i, (t, s) in enumerate(facts, 1)]})}], "usage": {}}


@pytest.fixture
def post(tmp_path, monkeypatch):
    for m in (fact_pack, rs, trial_facts, ec):
        monkeypatch.setattr(m, "ROOT", tmp_path)
    d = tmp_path / "studio/carousels" / SLUG
    d.mkdir(parents=True)
    news = tmp_path / "news/morning/2099-01-04"
    news.mkdir(parents=True)
    (news / "candidates.json").write_text(json.dumps({"candidates": [{"links": [f"u{i}"]} for i in range(1, 13)]}))
    monkeypatch.setattr(article, "read", lambda u: ({"headline": f"Company {u}", "published": "", "domain": "x", "paragraphs": [
        f"Company {u} said on 4 January that its sales rose {u[1:]}1.5% in December."]}, "html"))
    monkeypatch.setattr(post_budget, "phase_on", lambda name, slug=None: name in ("3_fact_pack", "article_figures", "12_reserve_stories"))
    import second_source
    monkeypatch.setattr(second_source, "saved_quotes", lambda slug: [])
    monkeypatch.delenv("RM_PAID_FRESH", raising=False)
    return d


def replies(monkeypatch, *answers):
    asked = []

    def call(messages, *a, **k):
        asked.append(messages[0]["content"])
        return answers[len(asked) - 1]
    monkeypatch.setattr(flash_agent, "call", call)
    return asked


def fact(n):
    return (f"Company u{n} said its sales rose {n}1.5% in December.", f"S{n:02d}")


def test_two_facts_from_one_article_or_cluster_are_one_story():
    reg = [{"id": "S01", "url": "a"}, {"id": "S02", "url": "b"}, {"id": "S03", "url": "c"}]
    rows = [ok("F1", "S01"), ok("F2", "S01"), ok("F3", "S02"), ok("F4", "S03"), {"id": "F5", "status": "DROPPED"}]
    assert len(rs.stories(rows, reg, [])) == 3
    assert len(rs.stories(rows, reg, [["b", "c"]])) == 2
    assert len(rs.stories([ok("F1", "S01"), ok("F2", "S02"), ok("F3", "S01", "S02")], reg, [])) == 1       # joined late


def test_reserves_fill_the_gap_in_one_extra_call(post, monkeypatch):
    asked = replies(monkeypatch, answer(fact(1), fact(2)), answer(*[(f"Company u{n} said its sales rose {n}1.5% in December.", f"S{n:02d}") for n in (9, 10, 11, 12)]))
    note = trial_facts.run(SLUG, fresh=True)
    assert note.startswith("FACTS DONE") and len(asked) == 2
    assert "Company u9" in asked[1] and "=== S01 ===" not in asked[1] and "already covered" in asked[1]
    rows = json.loads((post / "facts.json").read_text())["facts"]
    assert [r["id"] for r in rows] == ["F1", "F2", "F03", "F04", "F05", "F06"]
    assert rs.slides_of(SLUG) == 8 and "F06" in (post / "notes.md").read_text()


def test_enough_stories_make_no_extra_call(post, monkeypatch):
    asked = replies(monkeypatch, answer(*[fact(n) for n in range(1, 6)]))
    assert trial_facts.run(SLUG, fresh=True).startswith("FACTS DONE") and len(asked) == 1


def test_still_short_means_a_shorter_premarket_post(post, monkeypatch):
    replies(monkeypatch, answer(fact(1), fact(2)), answer(fact(9)))
    assert trial_facts.run(SLUG, fresh=True).startswith("FACTS DONE")
    assert rs.slides_of(SLUG) == 7 and ec.slide_count(SLUG, {"slides": [{}] * 8}) == 7


def test_too_little_stops_before_any_other_call(post, monkeypatch):
    asked = replies(monkeypatch, answer(fact(1)), answer())
    assert "only 1 different stories" in trial_facts.run(SLUG, fresh=True) and len(asked) == 2
    assert not (post / "notes.md").exists()


def test_postmarket_keeps_eight_slides(post):
    assert rs.size("postmarket-2099-01-04", 4) == 0 and rs.size("postmarket-2099-01-04", 5) == 8
    d = post.parent / "postmarket-2099-01-04"
    d.mkdir()
    (d / "edition-size.json").write_text('{"slides": 6, "by": "engine/reserve_stories.py"}')
    assert rs.slides_of("postmarket-2099-01-04") is None
    (post / "edition-size.json").write_text('{"slides": 7, "by": "someone else"}')                          # only the engine's count
    assert rs.slides_of(SLUG) is None


@pytest.mark.parametrize("old,new", [(8, 7), (7, 8), (8, 8)])
def test_merge_resizes_and_keeps_the_follow_slide_last(post, monkeypatch, old, new):
    (post / "notes.md").write_text("| F01 | x rose 5% | who | S01 | — | OK |\n")
    slides = [{"type": "cover"}] + [{"type": "statement", "heading": f"h{i}"} for i in range(2, old)] + [{"type": "end", "mark": 1}]
    (post / "carousel.json").write_text(json.dumps({"slides": slides}))
    plan = {"slides": [{"n": i, "heading": f"h{i}"} for i in range(1, new + 1)], "structure": {}, "follow": {"slide3": "a", "last": "b"}}
    monkeypatch.setattr(ec, "structure_md", lambda s: "")
    ec.merge(SLUG, plan, post)
    got = json.loads((post / "carousel.json").read_text())["slides"]
    assert len(got) == new and got[-1].get("mark") == 1 and [s["type"] for s in got].count("end") == 1


def test_switch_is_on_for_the_test_post_only():
    assert post_budget.phase_on("12_reserve_stories", "premarket-2026-12-22")
    assert not post_budget.phase_on("12_reserve_stories", "premarket-2026-12-23")
