"""A new story of the same day never takes a finished carousel out of RM Inbox; a rebuild still replaces its draft."""
import json

import previews


def setup(tmp_path, monkeypatch, urls):
    monkeypatch.setattr(previews, "ROOT", tmp_path)
    for slug, url in urls.items():
        d = tmp_path / "studio/carousels" / slug
        d.mkdir(parents=True)
        (d / "subject.json").write_text(json.dumps({"urls": [url] if url else []}))


def kept(*slugs):
    """newest first"""
    rows = [{"slug": s, "rendered": f"2026-12-26T{20 - i:02d}:00:00Z", "slides": []} for i, s in enumerate(slugs)]
    return [e["slug"] for e in previews.prune_index({"carousels": rows})[0]["carousels"]]


def test_another_story_of_the_day_stays(tmp_path, monkeypatch):
    setup(tmp_path, monkeypatch, {"midday-2026-12-24-v3": "https://x/scripbox", "midday-2026-12-24-v2": "https://x/bosch"})
    assert kept("midday-2026-12-24-v2", "midday-2026-12-24-v3") == ["midday-2026-12-24-v2", "midday-2026-12-24-v3"]


def test_a_rebuild_replaces_its_draft(tmp_path, monkeypatch):
    setup(tmp_path, monkeypatch, {"midday-2026-12-24-v3": "https://x/a?from=mdr", "midday-2026-12-24": "https://x/a"})
    assert kept("midday-2026-12-24-v3", "midday-2026-12-24") == ["midday-2026-12-24-v3"]


def test_posts_without_an_article_keep_the_old_rule(tmp_path, monkeypatch):
    setup(tmp_path, monkeypatch, {})
    assert kept("premarket-2026-12-24-v2", "premarket-2026-12-24") == ["premarket-2026-12-24-v2"]


def test_a_cover_still_goes_with_its_carousel(tmp_path, monkeypatch):
    setup(tmp_path, monkeypatch, {"midday-2026-12-24-v2": "https://x/bosch"})
    assert kept("midday-2026-12-24-v2-cover", "midday-2026-12-24-v2") == ["midday-2026-12-24-v2"]
