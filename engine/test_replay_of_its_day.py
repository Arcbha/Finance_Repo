"""E-446: a replay is compared with the posts of its day. E-447: a thin saved page asks no model."""
import json
import shutil
import subprocess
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

    def git(cmd, ref, *_):
        if cmd == "ls-tree":
            return types.SimpleNamespace(returncode=0, stdout="")
        name = ref.rsplit("/", 1)[1][:-5]
        return types.SimpleNamespace(returncode=0, stdout=json.dumps(then[name]))
    monkeypatch.setattr(replay_history, "git", git)
    assert replay_history.of_its_day({"slug": "mine", "commit": "abc"}, tmp_path) == ["new-c"]
    got = {k: json.loads((car / f"{k}.json").read_text()) for k in now}
    assert list(got["palettes"]) == ["old-a", "old-b"] and got["motifs"] == [{"slug": "old-a"}]
    assert list(got["sameness"]["posts"]) == ["old-a", "old-b", "mine"] and got["sameness"]["elements"] == {"E1": {}}


def test_a_neighbour_redrawn_since_is_put_back_as_it_was(tmp_path, monkeypatch):
    """evening-2026-12-26-v2 was being redrawn when a card was made, and four finished builds were called worse (E-594)"""
    repo, sb = tmp_path / "repo", tmp_path / "sb"

    def git(*a, text=True):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t", *a], cwd=repo, capture_output=True, text=text)

    def lay(top, pictures, words, elements):
        shutil.rmtree(top / "studio", ignore_errors=True)
        car = top / "studio/carousels"
        (car / "near/out").mkdir(parents=True)
        for k, v in pictures.items():
            (car / "near/out" / k).write_text(v)
        (car / "near/carousel.json").write_text(words)
        (car / "palettes.json").write_text(json.dumps({"near": [words]}))
        (car / "sameness.json").write_text(json.dumps({"elements": {"E1": {}, "E2": {}}, "posts": {"near": {"elements": elements}}}))
    repo.mkdir()
    git("init", "-q")
    lay(repo, {"01.png": "coin", "02.png": "ring"}, "old words", ["E1"])
    git("add", ".")
    git("commit", "-qm", "then")
    monkeypatch.setattr(replay_history, "git", git)
    lay(sb, {"01.png": "bangle", "03.png": "later"}, "new words", ["E2"])
    replay_history.of_its_day({"slug": "mine", "commit": "HEAD"}, sb)
    near = sb / "studio/carousels/near"
    assert {f.name: f.read_text() for f in (near / "out").iterdir()} == {"01.png": "coin", "02.png": "ring"}
    assert (near / "carousel.json").read_text() == "old words"
    assert json.loads((sb / "studio/carousels/sameness.json").read_text())["posts"]["near"]["elements"] == ["E1"]
    assert json.loads((sb / "studio/carousels/palettes.json").read_text()) == {"near": ["old words"]}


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


def test_the_lent_pictures_never_change_with_the_posts_on_main(tmp_path, monkeypatch):
    """two cards an hour and five posts apart, on one engine, disagreed on six builds (E-722)"""
    import rehearse as rh

    def a_post(top, slug, *names):
        for n in names:
            f = top / "studio" / n.format(slug)
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(b"x")
    cover, slide = "posters/{}-cover/assets/seedream/option-a.png", "carousels/{}/assets/seedream/s2.png"
    sb, lent = tmp_path / "sb", tmp_path / "lent"
    a_post(sb, "premarket-2026-12-30", cover, slide)
    a_post(lent, "midday-2026-12-26-v7", cover, slide)
    monkeypatch.setattr(rh, "git", lambda *a, **k: types.SimpleNamespace(stdout="\n".join(str(f.relative_to(sb)) for f in sorted(sb.rglob("*.png")))))
    import seedance
    import seedream
    monkeypatch.setattr(seedream, "request_image", None)
    monkeypatch.setattr(seedance, "generate", None)

    def pool():
        st = rh.Studio(sb, "x", {}, ([], ""))
        st.close()
        return [*st.covers, *st.slides]
    monkeypatch.delenv("RM_LENT_PICTURES", raising=False)
    first = pool()
    a_post(sb, "premarket-2026-12-31", cover, slide)
    assert len(pool()) == 4 and len(first) == 2                # a rehearsal still takes the newest posts' pictures
    monkeypatch.setenv("RM_LENT_PICTURES", str(lent))
    then = pool()
    a_post(sb, "premarket-2027-01-01", cover, slide)
    assert pool() == then == [lent / "studio" / x.format("midday-2026-12-26-v7") for x in (cover, slide)]

    import edition_case
    (sb / "engine").mkdir()
    (sb / "engine/leaders.py").write_text("def record(slug, fetch=lambda *a: None):\n    pass\n\n\nif __name__ == \"__main__\":\n    pass\n")
    monkeypatch.setattr(edition_case, "ROOT", sb)
    edition_case.own_faces(sb)
    told = (sb / "engine/leaders.py").read_text()
    assert (lent / "studio" / slide.format("midday-2026-12-26-v7")).as_uri() in told and "premarket-20" not in told
