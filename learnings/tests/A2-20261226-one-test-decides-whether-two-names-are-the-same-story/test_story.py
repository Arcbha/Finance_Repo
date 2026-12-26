"""one test for "the same story" (26 December): -v2, -v3 of a day are different stories or a rebuild, and every place asks engine/story.py"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motif  # noqa: E402
import post_cost  # noqa: E402
import story  # noqa: E402

ET, MINT = "https://economictimes.indiatimes.com/x/articleshow/{}.cms", "https://www.livemint.com/market/{}.html"


@pytest.fixture
def post(tmp_path, monkeypatch):
    monkeypatch.setattr(story, "_REPLACED", {})

    def make(slug, link="", companies=(), **spec):
        d = tmp_path / "studio/carousels" / slug
        d.mkdir(parents=True)
        (d / "carousel.json").write_text(json.dumps({**spec, "practical": {"companies": list(companies)}}))
        if link:
            (d / "subject.json").write_text(json.dumps({"urls": [link]}))
        return slug
    make.root = tmp_path
    return make


def test_two_links_are_two_stories_and_one_link_is_a_rebuild(post):
    a, b = post("midday-2026-12-20-v2", MINT.format("lupin-11797745950491")), post("midday-2026-12-20-v3", ET.format(136872411))
    c = post("midday-2026-12-20-v5", ET.format(136872411) + "?from=mdr")
    assert not story.same(a, b, post.root) and story.same(b, c, post.root)
    assert story.story(c, post.root) == b                                   # the first name it was built under


def test_the_same_company_under_another_link_is_still_a_rebuild(post):
    a = post("evening-2026-12-21", MINT.format("a-11797843991032"), ["Belrise Industries Limited"])
    b = post("evening-2026-12-21-v3", ET.format(136911982), ["Belrise Industries"])
    assert story.same(a, b, post.root)


def test_no_evidence_and_the_market_posts_stay_one_post(post):
    assert story.same(post("evening-2026-12-19"), post("evening-2026-12-19-v2", ET.format(136870916)), post.root)
    assert story.same(post("postmarket-2026-12-16", ET.format(11111111)), post("postmarket-2026-12-16-v2", ET.format(22222222)), post.root)
    assert not story.same("midday-2026-12-19", "midday-2026-12-20", post.root)


def test_a_bare_site_is_no_story_link():
    assert story._link("https://www.bseindia.com") == "" and story._link("https://m.site.in/a/b-12345678.html?x=1") == "site.in/12345678"


def test_a_renamed_redo_is_its_old_post_and_only_that_story(post):
    post("midday-2026-11-30", ET.format(10000001)), post("midday-2026-11-30-v2", ET.format(10000002))
    new = post("tariff-25-or-17", replaces="midday-2026-11-30")
    assert story.same(new, "midday-2026-11-30", post.root) and not story.same(new, "midday-2026-11-30-v2", post.root)


def test_another_story_of_the_day_is_compared(post, monkeypatch):
    a, b = post("midday-2026-12-20-v2", ET.format(10000001)), post("midday-2026-12-20-v3", ET.format(10000002))
    monkeypatch.setattr(motif, "ROOT", post.root)
    monkeypatch.setattr(motif, "ledger", lambda: {"posts": [{"slug": a}, {"slug": b}]})
    assert [p["slug"] for p in motif.previous(b)] == [a]


def test_each_story_has_its_own_cost(post, monkeypatch):
    a, b = post("midday-2026-12-20-v2", ET.format(10000001)), post("midday-2026-12-20-v3", ET.format(10000002))
    q = post.root / "studio/schedule/build"
    q.mkdir(parents=True)
    for run, slug in (("r1", a), ("r2", b), ("r3", b)):
        (q / f"{run}.json").write_text(json.dumps({"slug": slug, "status": "done", "started": "2026-12-26T01:00:00+05:30"}))
    use = [{"model": "deepseek", "tokens": 100, "spend": 0.1}]
    monkeypatch.setattr(post_cost, "ROOT", post.root)
    monkeypatch.setattr(post_cost, "receipts", lambda: {f"{r}:1": {"slug": "midday-2026-12-20", "measurements": use} for r in ("r1", "r2", "r3")})
    assert (len(post_cost.cost(a)["runs"]), len(post_cost.cost(b)["runs"])) == (1, 2)      # the receipt names the day, its request the story
    assert {r["slug"]: r["runs"] for r in post_cost.per_finished()["posts"]} == {a: 1, b: 2}
