"""E-446: a replay is compared with the posts of its day. E-447: a thin saved page asks no model."""
import json
import types

import pytest

import fact_pack
import replay_history


def test_later_posts_leave_the_scratch_copy(tmp_path, monkeypatch):
    then = {"palettes": {"old-a": [1]}, "sameness": {"elements": {}, "posts": {"old-a": {}, "old-b": {}}}}
    now = {"palettes": {"old-a": [1], "old-b": [2], "new-c": [3]}, "motifs": [{"slug": "old-a"}, {"slug": "new-c"}],
           "sameness": {"version": 2, "elements": {"E1": {}}, "posts": {"old-a": {}, "old-b": {}, "new-c": {}, "mine": {}}}}
    car = tmp_path / "studio/carousels"
    car.mkdir(parents=True)
    for k, v in now.items():
        (car / f"{k}.json").write_text(json.dumps(v))

    def git(_, ref):
        name = ref.rsplit("/", 1)[1][:-5]
        return types.SimpleNamespace(returncode=0, stdout=json.dumps(then[name]))
    monkeypatch.setattr(replay_history, "git", git)
    assert replay_history.of_its_day({"slug": "mine", "commit": "abc"}, tmp_path) == ["new-c"]
    got = {k: json.loads((car / f"{k}.json").read_text()) for k in now}
    assert list(got["palettes"]) == ["old-a", "old-b"] and got["motifs"] == [{"slug": "old-a"}]
    assert list(got["sameness"]["posts"]) == ["old-a", "old-b", "mine"] and got["sameness"]["elements"] == {"E1": {}}


def test_a_thin_saved_page_asks_nothing(monkeypatch):
    page = "# Index funds suffer worst year in seven\n2026-12-24T13:29:01+05:30\n\nIndex funds are headed for their weakest year in seven."
    monkeypatch.setattr(fact_pack, "source_texts", lambda slug: {"S01": page})
    monkeypatch.setattr(fact_pack, "independent_sources", lambda t: t)
    with pytest.raises(SystemExit, match="10 words of story"):
        fact_pack.draft("evening-2099-01-05", quotes={}, least=1)


def test_a_thin_story_stopped_free_is_no_open_fault():
    row = {"stage": "facts", "cause": "Fact pack drafted 1 rows but only 1 are printed", "outage": False}
    assert replay_history.judge(row, "facts", ["the fetched page gives 27 words of story (fewer than 120): nothing is asked, choose another story"]) == "earlier"
    assert replay_history.judge(row, "facts", ["Fact pack drafted 1 rows but only 1 are printed"]) == "open"


def test_the_lent_cover_plan_never_moves(tmp_path):
    """a newer post in work, edited this morning, is not lent; the finished post's plan is read as it stood (E-461)"""
    import rehearse as rh
    assert replay_history.lend_cover(tmp_path, "midday-2026-12-20-v2") == replay_history.LENT
    lent = tmp_path / f"studio/posters/{replay_history.LENT}-cover/cover-spec.json"
    want = lent.read_text()
    newer = "midday-2099-01-01"
    (tmp_path / f"studio/posters/{newer}-cover").mkdir(parents=True)
    (tmp_path / f"studio/posters/{newer}-cover/cover-spec.json").write_text(json.dumps({"options": []}))
    (tmp_path / f"studio/carousels/{newer}").mkdir(parents=True)
    (tmp_path / f"studio/carousels/{newer}/color.json").write_text("{}")
    seen = []
    old, rh.relabel = rh.relabel, lambda spec, *a: seen.append(spec)
    words, rh.own_words = rh.own_words, lambda *a: None
    try:
        rh.creative_answer(tmp_path, "midday-2026-12-20-v2", borrow=replay_history.LENT)
    finally:
        rh.relabel, rh.own_words = old, words
    assert [o["title"] for o in seen[0]["options"]] == [o["title"] for o in json.loads(want)["options"]] != []
