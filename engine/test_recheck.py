"""The second review sees the changed slides only (engine/recheck.py). The reviewer is a fake that keeps what it was sent."""
import json
from types import SimpleNamespace

import pytest

import cold_read
import post_state
import recheck
import repair_round as rr

SLUG = "premarket-2099-01-05"
SEEN = "A ledger lies open above the words and every line reads in full."          # every full review says it of slide 3
FIRST = {"what": "Capri Global raised money from big investors", "why": "it wanted more funds for its lending", "score": 3,
         "soWhat": "your share of the company is a little smaller now",
         "confusions": [{"slide": 2, "line": "It got smaller.", "why": "what did?"}], "repeats": [],
         "desk": {"verdict": "FIX", "voice": "PASS", "slide3": SEEN, "fixes": [{"slide": 2, "change": "say what got smaller"}],
                  "figures": [{"slide": 2, "figure": "₹10", "fact": "none", "ok": False}, {"slide": 3, "figure": "₹220", "fact": "F05", "ok": True}]},
         "freshness": {"verdict": "PASS", "elements": ["coin stack", "ledger"], "resting_hits": []}, "motion": {"review": "pass: pages turn"}}
GOOD = {**FIRST, "score": 5, "confusions": [], "freshness": {"verdict": "PASS", "elements": ["share register"], "resting_hits": []},
        "desk": {"verdict": "PASS", "voice": "PASS", "slide3": SEEN, "fixes": [], "figures": [{"slide": 2, "figure": "₹3,500 crore", "fact": "F05", "ok": True}]}}


@pytest.fixture
def post(tmp_path, monkeypatch):
    monkeypatch.setenv("REQ", "build-1")
    monkeypatch.setenv("RM_STUDIO_ROLE_SOCKET", "fake")
    for m in (recheck, cold_read, post_state):
        monkeypatch.setattr(m, "ROOT", tmp_path)
    d = tmp_path / "studio/carousels" / SLUG
    (d / "out").mkdir(parents=True)
    for n in range(1, 9):
        (d / f"out/{n:02}.png").write_bytes(b"slide %d" % n)
    slides = [{"type": "cover", "title": "Capri raises money"}] + \
        [{"type": "clip", "block": "para", "heading": f"Heading {n}", "copy": [f"Body {n}"]} for n in range(2, 8)] + [{"type": "end"}]
    (d / "carousel.json").write_text(json.dumps({"slides": slides}))
    seen = SimpleNamespace(d=d, sent=[], answer=GOOD, fresh=[], gates=[])
    import sameness
    import step_result
    import studio_role

    def server(role, brief):
        seen.sent.append(brief)
        return seen.answer if "error" in seen.answer else {"model": "sonnet", "result": json.dumps(seen.answer)}
    monkeypatch.setattr(studio_role, "call_role_server", server)
    monkeypatch.setattr(sameness, "brief", lambda slug: (d / "recent.jpg").write_bytes(b"recent"))
    monkeypatch.setattr(sameness, "ledger", lambda: {"posts": {}})
    monkeypatch.setattr(sameness, "recent", lambda slug, n: [])
    monkeypatch.setattr(sameness, "resting", lambda slug: [])
    monkeypatch.setattr(step_result, "record", lambda *a: None)
    monkeypatch.setattr(cold_read, "LEDGER", tmp_path / "ledger.jsonl")
    monkeypatch.setattr(cold_read, "combined", lambda slug: True)
    monkeypatch.setattr(cold_read, "audit_gate", lambda d: seen.gates)
    monkeypatch.setattr(cold_read, "money_gate", lambda slug: [])
    monkeypatch.setattr(cold_read, "motion_part", lambda slug: None)
    monkeypatch.setattr(cold_read, "desk_pack", lambda slug: (d / "desk-pack.md", (d / "desk-pack.md").write_text("F05 facts"))[0])
    monkeypatch.setattr(cold_read, "save_fresh", lambda slug, fr, reader: (seen.fresh.append(fr), [])[1])
    return seen


def repaired(post, *nums, pictures=(), first=FIRST, **row):
    """the first review, then a round that changed these slides"""
    (post.d / "cold-read.json").write_text(json.dumps({**first, "export": cold_read.export_hash(post.d)}))
    rr.save(post.d, "review", {"status": "done", "retry": True, "seen": rr.exported(post.d), "pictures": list(pictures), **row})
    for n in nums:
        (post.d / f"out/{n:02}.png").write_bytes(b"new slide %d" % n)


def run():
    return cold_read.main(["", "run", SLUG])


def test_only_the_changed_slide_travels_and_the_verdict_covers_the_post(post):
    repaired(post, 2)
    assert run() == 0
    brief, = post.sent
    assert "cold-read/02.png" in brief and "cold-read/03.png" not in brief and "recent.jpg" not in brief
    assert "Slide 3: Heading 3" in brief and "Slide 2: Heading 2" not in brief
    assert brief.index("say what got smaller") > brief.index("AFTER that reading")            # the blind reader never sees the complaint
    rec = json.loads((post.d / "cold-read.json").read_text())
    assert rec["export"] == cold_read.export_hash(post.d) and not cold_read.problems(post.d) and rec["recheck"]["slides"] == [2]
    assert [f["figure"] for f in rec["desk"]["figures"]] == ["₹220", "₹3,500 crore"] and post.fresh == [FIRST["freshness"]]
    assert "Verdict: PASS" in (post.d / "desk.md").read_text()


def test_what_was_open_on_an_unchanged_slide_stays_open(post):
    repaired(post, 2, first={**FIRST, "confusions": [{"slide": 5, "line": "Body 5", "why": "unclear"}]})
    assert run() == 1


def test_a_new_picture_is_looked_at_beside_the_recent_posts(post):
    first = {**GOOD, "freshness": {"verdict": "FAIL", "elements": ["coin stack", "ledger"],
                                    "resting_hits": [{"slide": 4, "element": "coin stack", "instead": "a register"}]}}
    repaired(post, 4, pictures=[4], first=first)
    assert run() == 0
    assert "recent.jpg" in post.sent[0] and post.fresh[0]["elements"] == ["ledger", "share register"] and not post.fresh[0]["resting_hits"]


def test_a_failed_second_look_is_a_failure(post):
    repaired(post, 2)
    post.answer = {**GOOD, "confusions": [{"slide": 2, "line": "x", "why": "still unclear"}]}
    assert run() == 1
    assert recheck.due(SLUG) is None and run() == 1 and len(post.sent) == 1       # and there is no third one


def test_the_full_review_runs_when_most_slides_changed(post):
    repaired(post, 1, 2, 3, 4, 5)
    assert recheck.due(SLUG) is None and post_state.decide(SLUG)["action"] == "full"


def test_the_changed_slides_are_enough_in_the_next_build_too(post, monkeypatch):
    repaired(post, 2, retry=False)
    monkeypatch.setenv("REQ", "build-2")
    assert recheck.due(SLUG)["changed"] == [2]
    (post.d / "cold-read.json").write_text(json.dumps({**FIRST, "export": "other"}))
    assert post_state.decide(SLUG)["action"] == "full"           # nobody can say what that review saw


def test_held_or_out_of_reach_leaves_the_first_review_in_place(post):
    repaired(post, 2)
    post.gates.append("audit.txt is not PASS")
    assert run() == 4 and not post.sent
    post.gates.clear()
    post.answer = {"error": "Both Claude accounts are unavailable for sonnet."}
    assert run() == 3 and recheck.due(SLUG)["changed"] == [2]
    post.answer = GOOD
    assert run() == 0


def test_with_the_pictures_in_the_message_the_reading_comes_first_and_stays(post, monkeypatch):
    monkeypatch.setattr(cold_read, "inline", lambda slug: True, raising=False)
    monkeypatch.setattr(cold_read, "merge", lambda results: {**json.loads(results[0]), "desk": json.loads(results[1])["desk"]}, raising=False)
    sent = []
    import studio_role
    monkeypatch.setattr(studio_role, "call_role_server", lambda role, brief: (sent.append(json.loads(brief)), {
        "model": "sonnet", "results": [json.dumps({k: GOOD[k] for k in ("what", "why", "soWhat", "score")}), json.dumps({"desk": GOOD["desk"]})]})[1])
    repaired(post, 2)
    monkeypatch.setattr(cold_read, "save_defects", lambda *a: None, raising=False)
    cold = cold_read.main(["", "run", SLUG])
    one, two = sent[0]["messages"]
    assert cold == 0 and [x["label"] for x in one["images"]] == ["Slide 2"] and "F05 facts" in two["text"] and "F05 facts" not in one["text"]
    assert "Read" not in two["text"].replace("Reader", "")


def test_a_passed_second_review_is_not_followed_by_a_third_when_its_run_died(post):
    """its record had replaced the first review's, so the next run saw no second review due and paid for a whole new one (E-145)"""
    repaired(post, 2)
    assert run() == 0 and run() == 0 and len(post.sent) == 1
    (post.d / "out/04.png").write_bytes(b"drawn again")
    run()
    assert len(post.sent) == 2


def test_a_look_that_says_nothing_of_slide_three_keeps_the_first_looks_sentence():
    """test 31 of midday-2026-12-21-v2 passed the review at score 5 and stopped at the end on "describe slide3Visual" (E-211)"""
    old = {"export": "a", "desk": {"rule": "R", "slide3": "The boat waits behind the gate.", "figures": []}}
    new = {"score": 5, "desk": {"slide3": "", "rule": "", "verdict": "PASS", "figures": []}}
    out = recheck.merged(old, new, {"changed": [5], "pictures": []})
    assert out["desk"]["slide3"] == "The boat waits behind the gate." and out["desk"]["rule"] == "R" and out["desk"]["verdict"] == "PASS"
