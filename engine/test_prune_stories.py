"""E-422: different stories of one day (-v2, -v3) keep their own RM Inbox card."""
import previews


def test_other_story_of_the_day_stays():
    idx = {"carousels": [{"slug": "midday-2099-01-05-v3", "rendered": "2"}, {"slug": "midday-2099-01-05-v2", "rendered": "1"}]}
    out, dropped = previews.prune_index(idx)
    assert [e["slug"] for e in out["carousels"]] == ["midday-2099-01-05-v3", "midday-2099-01-05-v2"] and not dropped


def test_same_slug_rerender_keeps_newest():
    idx = {"carousels": [{"slug": "midday-2099-01-05-v2", "rendered": "2"}, {"slug": "midday-2099-01-05-v2", "rendered": "1"}]}
    out, dropped = previews.prune_index(idx)
    assert [e["rendered"] for e in out["carousels"]] == ["2"] and len(dropped) == 1


def test_cover_poster_goes_when_carousel_shows():
    idx = {"carousels": [{"slug": "midday-2099-01-05-v2-cover", "rendered": "2"}, {"slug": "midday-2099-01-05-v2", "rendered": "1"}]}
    out, _ = previews.prune_index(idx)
    assert [e["slug"] for e in out["carousels"]] == ["midday-2099-01-05-v2"]
