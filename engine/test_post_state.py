"""What a review settled outlives the build request (engine/post_state.py, plan of 2026-12-24 steps 2 and 3). Nothing paid."""
import json

import pytest

import cold_read
import paid_calls
import post_state
import recheck
import repair_round as rr
from test_recheck import FIRST, GOOD, SLUG, post, run  # noqa: F401 — fixture

BAD = {**GOOD, "desk": {**GOOD["desk"], "verdict": "FIX", "figures": [], "fixes": [{"slide": 2, "change": "say what got smaller"}]}}


@pytest.fixture
def case(post, monkeypatch):
    """a post whose last look was a paid one of this engine; facts F05 under slide 2"""
    monkeypatch.setattr(rr, "ROOT", post.d.parents[2])
    monkeypatch.setattr(rr, "words_owner", lambda d, spec, n: "copy")
    post.facts = {"F05": "one", "F06": "two"}
    monkeypatch.setattr(post_state, "fact_texts", lambda d: dict(post.facts))
    monkeypatch.setattr(post_state, "engine", lambda: "e1")
    spec = json.loads((post.d / "carousel.json").read_text())
    spec["slides"][1]["cite"] = "F05"
    (post.d / "carousel.json").write_text(json.dumps(spec))
    post.full = []

    def full(slug):
        post.full.append(slug)
        data = post.answer
        return 1 if recheck.judge(slug, data, "sonnet", cold_read.save(slug, data, "sonnet")) else 0
    monkeypatch.setattr(cold_read, "run", full)
    post.request = lambda name: monkeypatch.setenv("REQ", name)
    return post


def draw(post, n, what):
    (post.d / f"out/{n:02}.png").write_bytes(what)


def action():
    return post_state.decide(SLUG)["action"]


def test_an_unchanged_post_keeps_its_approval_in_every_later_build(case):
    case.answer = GOOD
    assert run() == 0 and len(case.full) == 1
    for n in range(3):
        case.request(f"later-{n}")
        assert run() == 0
    assert len(case.full) == 1 and not case.sent
    got = post_state.read(case.d / ".post-state.json")
    assert got["counts"] == {"full": 1, "reuse": 3} and [x["action"] for x in got["looks"]] == ["full"]


def test_open_findings_of_an_unchanged_post_stay_open_and_cost_nothing(case):
    case.answer = BAD
    assert run() == 1
    case.request("later")
    assert run() == 1 and len(case.full) == 1 and not case.sent
    assert rr.review_findings(case.d, json.loads((case.d / "carousel.json").read_text()))      # the repair round still has its list


def test_a_request_that_names_the_review_buys_it_again(case, monkeypatch):
    case.answer = GOOD
    run()
    monkeypatch.setenv("RM_PAID_FRESH", "1")
    assert action() == "full"


def test_findings_on_unchanged_slides_are_repaired_before_the_next_look(case):
    case.answer = {**BAD, "desk": {**BAD["desk"], "fixes": [{"slide": 2, "change": "say what"}, {"slide": 5, "change": "say who"}]}}
    run()
    draw(case, 2, b"repaired")
    case.request("later")
    assert action() == "repair" and run() == 1 and len(case.full) == 1 and not case.sent
    found = rr.review_findings(case.d, json.loads((case.d / "carousel.json").read_text()))
    assert [f["slide"] for f in found] == [5]                    # slide 2 waits for the next look, it is not repaired twice
    draw(case, 5, b"repaired too")
    case.answer = GOOD
    assert post_state.decide(SLUG)["changed"] == [2, 5] and run() == 0 and len(case.sent) == 1 and len(case.full) == 1


def test_a_changed_fact_cancels_the_approval_of_the_slides_on_it(case):
    case.answer = GOOD
    run()
    assert not cold_read.problems(case.d)
    case.facts["F06"] = "other"                                   # no slide rests on it
    assert action() == "reuse"
    case.facts["F05"] = "₹4,000 crore, not ₹3,500 crore"
    assert "F05" in cold_read.problems(case.d)[0]
    got = post_state.decide(SLUG)
    assert got["action"] == "changed" and got["changed"] == [2] and not got["pictures"]
    del case.facts["F05"]
    assert action() == "changed"


def test_another_layout_or_picture_is_judged_for_freshness_too(case):
    case.answer = GOOD
    run()
    spec = json.loads((case.d / "carousel.json").read_text())
    spec["slides"][3]["seedreamAssets"] = ["new.png"]
    (case.d / "carousel.json").write_text(json.dumps(spec))
    draw(case, 4, b"new picture")
    assert post_state.decide(SLUG)["pictures"] == [4]
    (case.d / ".cover-pick").write_text("c")
    draw(case, 1, b"new cover")
    got = post_state.decide(SLUG)                           # a story read and passed: the new cover is judged, the rest stands (E-455)
    assert got["action"] == "changed" and got["changed"] == [1, 4] and got["pictures"] == [1, 4]
    rec = json.loads((case.d / "cold-read.json").read_text())
    (case.d / "cold-read.json").write_text(json.dumps({**rec, "score": 3}))
    assert action() == "full"                               # one the reader could not follow is read whole again


def test_a_slide_back_at_a_refused_version_is_not_looked_at_again(case):
    case.answer = BAD
    run()
    first = (case.d / "out/02.png").read_bytes()
    draw(case, 2, b"second version")
    case.answer = {**BAD, "desk": {**BAD["desk"], "fixes": [{"slide": 2, "change": "the other way round"}]}}
    assert run() == 1 and len(case.sent) == 1
    draw(case, 2, first)
    assert action() == "hold" and run() == 1 and len(case.sent) == 1


def test_three_looks_without_progress_end_it_until_the_engine_changes(case, monkeypatch):
    case.answer = BAD
    run()
    for n in range(2):
        draw(case, 2, b"version %d" % n)
        assert run() == 1
    draw(case, 2, b"one more")
    assert action() == "hold"
    monkeypatch.setattr(post_state, "engine", lambda: "e2")
    assert action() == "changed"


def test_the_reason_is_on_disk_before_the_reviewer_is_asked(case, monkeypatch):
    seen = []
    monkeypatch.setattr(cold_read, "run", lambda slug: seen.append(post_state.read(case.d / ".post-state.json")["decisions"][-1]["why"]) or 3)
    assert run() == 3 and seen == ["first review of this post"]
    assert not post_state.read(case.d / ".post-state.json").get("looks")            # no answer, no look


def test_what_earlier_rounds_fixed_is_told_to_the_next_look(case):
    case.answer = BAD
    run()
    post_state.repaired(case.d, "review", {"fixed": ["slide 2: heading"], "left": [], "asked": True})
    case.request("later")
    post_state.repaired(case.d, "review", {"fixed": ["slide 5: dek"], "left": [], "asked": True})
    assert post_state.fixed_since(case.d) == ["slide 2: heading", "slide 5: dek"]


def test_two_workers_that_ask_at_once_pay_once(tmp_path):
    import threading
    import time
    sent, refused = [], []

    def send():
        sent.append(1)
        time.sleep(0.3)
        return {"ok": 1}

    def worker():
        try:
            paid_calls.ask(tmp_path, "review", "claude", "same words", send)
        except paid_calls.Unresolved:
            refused.append(1)
    crew = [threading.Thread(target=worker) for _ in range(6)]
    [t.start() for t in crew]
    [t.join() for t in crew]
    assert len(sent) == 1 and len(refused) == 5


def test_what_a_round_could_not_finish_on_a_slide_it_changed_stays_open(case):
    """slide 2 got its new words but kept a refused picture: the picture comes before the next look, the words are not written again"""
    case.answer = {**BAD, "desk": {**BAD["desk"], "fixes": [{"slide": 2, "change": "say what got smaller"}, {"slide": 2, "change": "Name the lender in full"}]}}
    run()
    draw(case, 2, b"new words")
    left = [rr.finding("copy", "desk: Name the lender in full [repair refused: too long]", 2)]
    post_state.repaired(case.d, "review", {"fixed": ["slide 2: body"], "left": left, "asked": True})
    case.request("later")
    got = post_state.decide(SLUG)
    assert got["action"] == "repair" and [f["what"] for f in got["open"]] == ["desk: Name the lender in full"]
    draw(case, 2, b"and the lender")
    assert action() == "changed"


def test_a_cover_clip_given_up_for_a_still_is_one_changed_slide(case):
    """premarket-2026-12-24, fifth run: 01.mp4 became 01.png and the whole post was read again"""
    clip, still = case.d / "out/01.mp4", case.d / "out/01.png"
    still.unlink(missing_ok=True)
    clip.write_bytes(b"clip")
    case.answer = GOOD
    run()
    case.request("later")
    clip.unlink()
    draw(case, 1, b"still")
    got = post_state.decide(SLUG)
    assert (got["action"], got["changed"]) == ("changed", [1])
    draw(case, 9, b"one more slide")
    assert action() == "full"


def test_slides_in_the_reviews_own_words_are_read_as_words(case):
    """midday-2026-12-19-v2, test 52 (E-305): one wrong slide, five more changed to the reviewer's own lines, a second full review"""
    case.answer = BAD
    run()
    for n in range(2, 8):
        draw(case, n, b"repaired %d" % n)
    own = [f"slide {n}: dek, copy rewritten in the review's own words" for n in (2, 4, 5, 7)]
    post_state.repaired(case.d, "review", {"fixed": [*own, "slide 3: dek rewritten", "slide 6: copy rewritten"], "left": [], "asked": True})
    got = post_state.decide(SLUG)
    assert (got["action"], got["changed"], got["own"]) == ("changed", [3, 6], [2, 4, 5, 7])
    case.answer = GOOD
    assert run() == 0 and len(case.full) == 1
    brief, = case.sent
    assert "cold-read/03.png" in brief and "cold-read/04.png" not in brief and "slide(s) 2, 4, 5, 7 print the finished words" in brief
    assert json.loads((case.d / "cold-read.json").read_text())["desk"]["fixes"] == []           # settled in its own words


def test_own_words_alone_still_get_one_look_at_what_was_wrong(case):
    case.answer = BAD
    run()
    for n in (2, 4):
        draw(case, n, b"repaired %d" % n)
    fixed = [f"slide {n}: dek rewritten in the review's own words" for n in (2, 4)]
    post_state.repaired(case.d, "review", {"fixed": fixed, "left": [], "asked": False})
    got = post_state.decide(SLUG)
    assert (got["changed"], got["own"]) == ([2], [4])
    draw(case, 4, b"drawn again by something else")
    assert 4 in post_state.decide(SLUG)["changed"]


def test_a_slide_the_writer_also_touched_is_looked_at(case):
    case.answer = BAD
    run()
    for n in (2, 4):
        draw(case, n, b"repaired %d" % n)
    fixed = ["slide 2: dek rewritten in the review's own words", "slide 4: dek rewritten in the review's own words", "slide 4: copy rewritten"]
    post_state.repaired(case.d, "review", {"fixed": fixed, "left": [], "asked": True})
    assert 4 in post_state.decide(SLUG)["changed"]


def test_the_sentence_on_slide_3_survives_its_own_words(case):
    """test 57 (midday-2026-12-17-v2): slide 3 printed the review's words, the short look dropped the sentence on its picture and the post
    the desk had passed stopped as failed (E-309)"""
    old = {"desk": {"slide3": "A gold tray sits above the words.", "rule": "r"}}
    new = {"desk": {"verdict": "PASS", "slide3": ""}}
    job = {"changed": [1], "own": [3], "pictures": []}
    assert recheck.merged(old, new, job)["desk"]["slide3"] == "A gold tray sits above the words."
    assert not recheck.merged(old, new, {**job, "changed": [3], "own": []})["desk"].get("slide3")        # looked at again: its own answer


def test_a_lost_sentence_on_slide_3_is_asked_for_in_the_next_look(case):
    case.answer = {**GOOD, "desk": {**GOOD["desk"], "slide3": ""}}
    run()
    draw(case, 2, b"new words")
    assert post_state.decide(SLUG)["changed"] == [2, 3]
