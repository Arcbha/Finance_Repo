"""The cover's idea is judged before a picture is bought (switches 39 and 40, both off, E-666). Offline: every purchase here is a stand-in that counts."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "engine"), str(ROOT / "studio/benchmarks/creative-trial")]
import art_direction  # noqa: E402
import cover_assess as A  # noqa: E402
import cover_build  # noqa: E402

PACK = {"F01": {"id": "F01", "status": "OK", "text": "Acme Bank's board approved a proposal for Zen Group to raise its stake to 62%, which will need approvals."},
        "F02": {"id": "F02", "status": "OK", "text": "The transaction will require regulatory and shareholder approvals.", "needs": "The transaction will require approvals."},
        "F03": {"id": "F03", "status": "OK", "text": "Of 97 airports built under the scheme, 18 have no scheduled flights."}}


def option(**k):
    return {"id": "a", "claim": {"lines": ["18 of 97 airports", "have *no* flights"]}, "dek": {"lines": ["Built under one scheme."]},
            "art": {"order": {"shows": "An empty airport runway with a marshaller signalling to nobody, no scheduled aircraft", "relations": ["one marshaller on a runway as wide as the frame"],
                              "visible": ["empty runway"], "never": [{"implies": "a crash", "so": "clean tarmac"}]}}, **k}


def said(now=9, was=None, **k):
    was = now if was is None else was
    return {"fact": "F03", "unsettled": False, "says": "18 of 97 airports have no scheduled flights", "adds": "a worker keeps doing the job for a plane that never comes",
            "alone": "an airport with no flights", "only_here": ["an empty airport runway"], "also_fits": [], "changed": "the runway fills the frame",
            "axes": {x: [was, now, "the marshaller signals on an empty runway"] for x in A.WEIGHTS}, **k}


@pytest.mark.parametrize("axes,total,want", [({"angle": 7, "relevance": 7}, 85, "eligible"), ({"angle": 9, "relevance": 9}, 84.9, "revise"), ({"angle": 9, "relevance": 9}, 75, "revise"),
                                             ({"angle": 9, "relevance": 9}, 74.9, "rethink"), ({"angle": 6.9, "relevance": 10}, 99, "reject"), ({"angle": 10, "relevance": 6.9}, 99, "reject"), ({}, 99, "reject")])
def test_the_limits(axes, total, want):
    assert A.decide(axes, total) == want


def test_the_weights_are_a_hundred_and_a_strong_idea_passes():
    assert sum(A.WEIGHTS.values()) == 100
    row = A.judge(option(), said(), PACK, {"F03"})
    assert (row["decision"], row["totals"]["used"]) == ("eligible", 90)
    assert not [v for v in row["axes"].values() if "lowered" in v]


@pytest.mark.parametrize("bad", [None, "9", True, 11, -1, float("nan")])
def test_a_missing_or_impossible_score_is_never_eligible(bad):
    a = said()
    a["axes"]["link"] = [9, bad, "the marshaller signals on an empty runway"]
    assert A.judge(option(), a, PACK)["decision"] == "unscored"
    assert A.judge(option(), None, PACK)["decision"] == "unscored"
    a["axes"].pop("link")
    assert "link" in A.judge(option(), a, PACK)["notes"][0]


def test_an_inflated_total_is_not_used():
    row = A.judge(option(), said(7, total=97), PACK, {"F03"})
    assert row["totals"]["used"] == 70 and row["decision"] == "rethink" and "not used" in row["notes"][0]


def test_a_score_needs_evidence_and_a_change():
    a = said(9, 5, changed="")
    assert A.judge(option(), a, PACK)["totals"]["used"] == 50                       # raised with nothing changed
    assert A.judge(option(), said(10, 5), PACK)["totals"]["used"] == 70             # one revision raises a score by 2
    a = said(10)
    a["axes"] = {k: [10, 10, "excellent and very strong work"] for k in A.WEIGHTS}
    assert A.judge(option(), a, PACK)["totals"]["used"] == 60


def test_a_picture_that_fits_another_story_is_rejected_whatever_it_says():
    row = A.judge(option(), said(10, also_fits=["any abandoned railway station"]), PACK)
    assert row["decision"] == "reject" and row["axes"]["relevance"]["used"] == 6


def test_repeating_the_headline_adds_no_meaning_and_a_picture_alone_must_lead_to_the_story():
    row = A.judge(option(), said(10, adds="18 of 97 airports have no flights", alone="somebody dancing"), PACK)
    assert row["axes"]["metaphor"]["used"] == row["axes"]["link"]["used"] == 6


def test_a_plain_photograph_and_an_own_idea_lose_nothing():
    a = said()
    a["axes"]["metaphor"], a["axes"]["reference"] = ["n/a", "n/a", "documentary"], ["n/a", "n/a", "own idea"]
    row = A.judge(option(), a, PACK)
    assert row["totals"]["used"] == 90 and row["decision"] == "eligible"
    a["axes"]["angle"] = ["n/a", "n/a", "documentary"]                              # only those two may be left out
    assert A.judge(option(), a, PACK)["decision"] == "unscored"


def test_an_unsettled_fact_stays_unsettled_and_the_fact_is_the_one_that_leads():
    o = option(claim={"lines": ["Zen could own 62% of Acme Bank"]})
    a = said(9, fact="F01", unsettled=False)
    assert A.caps(o, a, PACK)["angle"].startswith("the fact is not settled")
    assert "angle" not in A.caps(o, {**a, "unsettled": True}, PACK)
    assert "leads with" in A.caps(option(), said(), PACK, {"F01"})["angle"]
    assert A.caps(option(), said(fact="F99"), PACK)["angle"] == "names no confirmed fact"


@pytest.fixture
def post(tmp_path, monkeypatch):
    d = tmp_path / "studio/posters/p-cover"
    (d / "concepts").mkdir(parents=True)
    (tmp_path / "studio/carousels/p").mkdir(parents=True)
    (tmp_path / "studio/carousels/p/facts.json").write_text(json.dumps({"facts": list(PACK.values())}))
    (tmp_path / "studio/carousels/p/carousel.json").write_text(json.dumps({"slides": [{"cite": "F03"}]}))
    bought, switches = [], {A.OBSERVE: True, A.ENFORCE: True}
    spec = {"chosen": "a", "options": [option(kind="same-art"), option(id="c", kind="wild")]}
    for m in (A, cover_build):
        monkeypatch.setattr(m, "ROOT", tmp_path)
    monkeypatch.setattr(art_direction, "on", lambda name, slug: switches.get(name, name == art_direction.APPROACHES))
    monkeypatch.setattr(cover_build, "load", lambda slug: (d, json.loads(json.dumps(spec)), {"ground": "#ffffff"}))
    for name in ("problems", "fit_and_check", "before_purchase", "shelve"):
        monkeypatch.setattr(cover_build, name, lambda *a, **k: [])
    for name in ("ensure_poster", "link_cover"):
        monkeypatch.setattr(cover_build, name, lambda *a: None)
    monkeypatch.setattr(cover_build, "kind_of", lambda s: "")
    monkeypatch.setattr(cover_build, "calm_places", lambda s: False)
    monkeypatch.setattr(cover_build, "set_down", lambda *a: [])
    monkeypatch.setattr(cover_build, "show", lambda s: lambda *a: "<html></html>")
    monkeypatch.setattr(cover_build, "picture", lambda slug, o: bought.append(o["id"]) or "x.png")
    monkeypatch.setattr(cover_build.subprocess, "run", lambda *a, **k: type("R", (), {"returncode": 0})())
    return spec, bought, switches


def test_both_ideas_failing_buy_nothing(post):
    spec, bought, _ = post
    rec = A.keep("p", {"cover_spec": spec, "assessed": {"a": said(6), "c": said(10, also_fits=["any closed shop"])}})
    assert [r["decision"] for r in rec["options"]] == ["reject", "reject"] and rec["would_buy"] == []
    assert cover_build.options("p") == 3 and bought == []


def test_no_record_and_missing_scores_buy_nothing(post):
    spec, bought, _ = post
    assert cover_build.options("p") == 3 and bought == []
    A.keep("p", {"cover_spec": spec, "assessed": {}})
    assert cover_build.options("p") == 3 and bought == []


def test_only_the_eligible_idea_is_bought_and_it_is_the_chosen_one(post):
    spec, bought, _ = post
    A.keep("p", {"cover_spec": spec, "assessed": {"a": said(8), "c": said(9)}})
    assert cover_build.options("p") == 0 and bought == ["c"]
    kept = json.loads((cover_build.ROOT / "studio/posters/p-cover/concepts/concepts.json").read_text())
    assert kept["chosen"] == "c"


def test_observing_records_and_stops_nothing(post):
    spec, bought, switches = post
    switches[A.ENFORCE] = False
    A.keep("p", {"cover_spec": spec, "assessed": {"a": said(3), "c": said(3)}})
    assert cover_build.options("p") == 0 and bought == ["a", "c"]
    assert "no finished still" in A.clip_refused("p", "nothing")                      # safety is not a score: it holds while the scores only observe (E-670)


def test_a_direct_purchase_is_refused_too(post, monkeypatch):
    import importlib.util
    spec, _, _ = post
    fresh = importlib.util.spec_from_file_location("cb2", ROOT / "engine/cover_build.py")
    cb = importlib.util.module_from_spec(fresh)
    fresh.loader.exec_module(cb)
    monkeypatch.setattr(cb, "ROOT", cover_build.ROOT)
    monkeypatch.setattr(cb.subprocess, "run", lambda *a, **k: pytest.fail("bought"))
    o = option()
    o["art"]["prompt"] = "x"
    with pytest.raises(SystemExit, match="not assessed"):
        cb.picture("p", o)


def test_a_clip_needs_the_finished_still_to_pass_and_a_reason_to_move(post, tmp_path):
    still = tmp_path / "poster.png"
    still.write_bytes(b"one")
    assert "not been reviewed" in A.clip_refused("p", still)
    A.review_still("p", still, "pass", "the signal arm keeps waving to nobody", True)
    assert A.clip_refused("p", still) == ""
    for verdict, adds, safe in (("fail", "the arm keeps waving to nobody", True), ("pass", "nice", True), ("pass", "the arm keeps waving to nobody", False), ("pass", "the arm keeps waving to nobody", "yes")):
        A.review_still("p", still, verdict, adds, safe)
        assert A.clip_refused("p", still)
    A.review_still("p", still, "pass", "the signal arm keeps waving to nobody", True)
    still.write_bytes(b"two")                                                      # another still is another review
    assert A.clip_refused("p", still)


def test_off_the_brief_and_the_answer_are_todays(monkeypatch):
    assert A.ask("any-post") == "" and not A.on("any-post") and A.refused("any-post", "a") == "" and A.keep("any-post", {}) is None
    phases = json.loads((ROOT / "studio/model-routing.json").read_text())["primary"]["economics"]["budget"]["phases"]
    assert phases[A.OBSERVE].startswith("off") and phases[A.ENFORCE].startswith("off")


def test_the_assessment_leaves_the_covers_own_file():
    reply = {"cover_spec": {"options": [{**option(), "assessment": said()}]}}
    A.take(reply)
    assert "assessment" not in reply["cover_spec"]["options"][0] and reply["assessed"]["a"]["fact"] == "F03"


def test_past_stories_show_the_limits_are_not_ready():
    import cover_scores
    R = list(cover_scores.rows())
    assert len({r["story"] for r in R}) >= 25
    got = cover_scores.tally(R, 7, A.BUY)
    assert got["good bought"] < got["good"] / 2, "the limits now keep the loved covers: calibrate again before switch 40 is considered"
