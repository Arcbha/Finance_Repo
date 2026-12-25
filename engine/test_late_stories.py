"""E-333 (Account 2, 25 Dec): the fact stage counted the first 8 ranked stories before dropping those published after the post's
cutoff, so post-market 18 Dec read 5 usable stories while 8 in-time ones sat lower on the list"""
import json

import edition_clock
import fact_pack
import reserve_stories


def setup(tmp_path, monkeypatch, cands):
    d = tmp_path / "news/morning/2099-01-05"
    d.mkdir(parents=True)
    (d / "post-candidates.json").write_text(json.dumps({"candidates": cands}))
    for m in (fact_pack, reserve_stories):
        monkeypatch.setattr(m, "ROOT", tmp_path)
    monkeypatch.setattr(edition_clock, "too_new", lambda slug, t: "late" if str(t) > "2099-01-05T19:30" else "")


def test_late_single_stories_are_skipped_before_counting(tmp_path, monkeypatch):
    c = lambda n, t, links=None: {"newest": t, "links": links or [f"u{n}"]}  # noqa: E731
    setup(tmp_path, monkeypatch, [c(1, "2099-01-05T22:00"), c(2, "2099-01-05T16:00"), c(3, "2099-01-06T01:00"),
                                  c(4, "2099-01-05T20:00", ["u4a", "u4b"]), c(5, "2099-01-05T12:00"), c(6, "2099-01-05T13:00")])
    assert fact_pack.candidate_urls("postmarket-2099-01-05-v2", 2) == ["u2", "u4a", "u4b", "u5"]
    assert reserve_stories.clusters("postmarket-2099-01-05-v2") == [["u2"], ["u4a", "u4b"], ["u5"], ["u6"]]
