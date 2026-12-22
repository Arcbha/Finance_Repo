"""The controller's one limited repair round (engine/repair_round.py). No network, no paid call, no browser: the model, the composer and
the renderer are fakes that count."""
import json
from types import SimpleNamespace

import pytest

import paid_calls
import produce
import repair
import repair_round as rr
import slide_build
from test_controller import SLUG, fake, tree

FACT = "F05 | Capri Global Capital raised ₹3,500 crore, allotting shares at ₹220 apiece."
CLEAN = "PASS\ncarousel x\n✓ Slide count · 8\n"


def slide(**kw):
    return {"type": "clip", "layout": "diagonal", "block": "para", "heading": "Capri Global raises ₹3,500 crore",
            "dek": "For Capri shareholders, new shares were sold at ₹220 apiece.", "copy": ["Your slice of the company gets smaller."],
            "cite": "F05", "fact": FACT, "who": "Capri shareholders", "art": "a ledger",
            "lockedCopy": {"heading": "Capri Global raises ₹3,500 crore", "dek": "For Capri shareholders, new shares were sold at ₹220 apiece."},
            **kw}


@pytest.fixture
def post(tmp_path, monkeypatch):
    monkeypatch.setenv("REQ", "build-1")
    monkeypatch.setenv("GITHUB_RUN_ID", "1")
    monkeypatch.setenv("GITHUB_RUN_ATTEMPT", "1")
    d = tmp_path / "studio/carousels" / SLUG
    (d / "out").mkdir(parents=True)
    (d / "out/01.png").write_bytes(b"one")
    spec = {"slides": [{"type": "cover", "title": "Money"}, slide(), slide(layout="split-vertical"), {"type": "end"}]}
    (d / "carousel.json").write_text(json.dumps(spec))
    (d / "facts.json").write_text(json.dumps({"facts": [{"id": "F05", "text": FACT, "status": "OK"}]}))
    seen = SimpleNamespace(d=d, asked=[], composed=[], renders=0, answer={}, audit=CLEAN)
    monkeypatch.setattr(slide_build, "folder", lambda slug: d)
    monkeypatch.setattr(rr, "folder", lambda slug: d)
    monkeypatch.setattr(slide_build, "problems", lambda *a: [])
    import cold_read
    import produce_end
    monkeypatch.setattr(produce_end, "folder", lambda slug: d)
    monkeypatch.setattr(cold_read, "money_gate", lambda slug: [])
    monkeypatch.setattr(rr, "send", lambda m: (seen.asked.append(m), [seen.answer, {"input_tokens": 5, "output_tokens": 5}])[1])
    monkeypatch.setattr(rr, "compose_slides", lambda slug, nums: (seen.composed.append(sorted(nums)), "")[1])
    monkeypatch.setattr(rr, "mechanical", lambda slug: ["slide 2: recomposed"])

    def render(slug):
        seen.renders += 1
        (d / "audit.txt").write_text(seen.audit)
        return produce_end.failing(slug)
    monkeypatch.setattr(rr, "render", render)
    return seen


def fail(post, *rows):
    (post.d / "audit.txt").write_text(f"FAIL — {len(rows)} gate(s)\ncarousel x\n" + "".join(f"✗ {r}\n" for r in rows))


def words(post):
    return json.loads((post.d / "carousel.json").read_text())["slides"]


def read(post, **kw):
    import cold_read
    rec = {"what": "Capri Global raised money from big investors", "why": "it wanted more funds for its lending", "score": 5,
           "soWhat": "your share of the company is a little smaller now", "confusions": [], "repeats": [],
           "desk": {"verdict": "PASS", "voice": "PASS", "fixes": [], "figures": []}, "freshness": {"verdict": "PASS"}, **kw}
    (post.d / "cold-read.json").write_text(json.dumps({**rec, "export": cold_read.export_hash(post.d)}))


# ---- code first

def test_a_missing_rupee_sign_is_fixed_without_a_model(post):
    spec = {"slides": words(post)}
    spec["slides"][1]["copy"] = ["It raised 3,500 crore in one go."]
    (post.d / "carousel.json").write_text(json.dumps(spec))
    fail(post, "Edition copy · slide 2: numbers outside fact ['3,500'] · want figures from the fact")
    got = rr.after_failure(SLUG, "render")
    assert got["retry"] and not post.asked and post.composed == [[2]]
    assert words(post)[1]["copy"] == ["It raised ₹3,500 crore in one go."]


@pytest.mark.parametrize("text,want", [("raised 3,500 crore", "raised ₹3,500 crore"), ("₹3,500 crore", "₹3,500 crore"),
                                       ("13,500 people", "13,500 people"), ("3,500.5 points", "3,500.5 points"), ("up 3,500%", "up 3,500%")])
def test_only_the_same_figure_gets_the_sign(text, want):
    s = {"fact": FACT, "dek": text}
    rr.with_sign(s)
    assert s["dek"] == want


def test_rupees_written_as_rs_in_the_fact():
    s = {"fact": "a fresh issue of Rs 1,250 crore", "rows": [{"name": "Fresh", "value": "₹1,250 crore"}, {"name": "x", "value": "Rs 1,250 crore"}]}
    rr.with_sign(s)
    assert [r["value"] for r in s["rows"]] == ["Rs 1,250 crore"] * 2


def test_a_number_the_fact_prints_two_ways_is_left_alone():
    s = {"fact": "₹220 a share, 220 investors", "dek": "sold to 220"}
    assert rr.with_sign(s) == [] and s["dek"] == "sold to 220"


# ---- one call, only the slides that failed

def test_one_call_covers_every_failing_slide(post):
    fail(post, "Plain English · slide 2: vague line | slide 3: vague line · want full sentences")
    post.answer = {"2": {"set": {"copy": ["Each old share is a smaller part now."]}}, "3": {"set": {"copy": ["You own a smaller part now."]}}}
    got = rr.after_failure(SLUG, "render")
    assert got["retry"] and len(post.asked) == 1 and post.composed == [[2, 3]]


def test_a_locked_headline_opens_only_when_the_finding_names_it(post):
    post.answer = {"2": {"set": {"heading": "Capri Global sold shares for ₹3,500 crore"}}}
    fail(post, "Plain English · slide 2: vague line · want full sentences")
    got = rr.after_failure(SLUG, "render")
    assert not got["retry"] and "locked" in got["left"][0]["what"] and words(post)[1] == slide()
    (post.d / ".repair-round.json").unlink()
    fail(post, "Say what happened · slide 2: headline does not say it · want headlines state what happened")
    assert rr.after_failure(SLUG, "render")["retry"]
    s = words(post)[1]
    assert s["heading"] == s["lockedCopy"]["heading"] == "Capri Global sold shares for ₹3,500 crore"


@pytest.mark.parametrize("heading", ["Capri Global sold new shares", "Capri Global sold shares for ₹4,500 crore"])
def test_an_open_headline_keeps_its_figure(post, heading):
    fail(post, "Say what happened · slide 2: headline does not say it · want x")
    post.answer = {"2": {"set": {"heading": heading}}}
    assert not rr.after_failure(SLUG, "render")["retry"]
    assert words(post)[1] == slide() and not post.composed


def test_another_slides_headline_finding_opens_nothing_here():
    line = "Headline + dek · slide 2: dek 30 words; slide 3: no heading · want x"
    assert repair.unlocked(slide(), [repair.about(line, 2)]) == {"dek"}
    assert repair.unlocked(slide(), [repair.about(line, 3)]) == {"heading"}


# ---- it is limited

def test_one_model_call_and_one_round_a_stage_per_build_request(post, monkeypatch):
    fail(post, "Plain English · slide 2: vague line · want x")
    post.answer = {"2": {"set": {"copy": ["Each old share is a smaller part now."]}}}
    assert rr.after_failure(SLUG, "render")["retry"]
    fail(post, "Plain English · slide 3: vague line · want x")
    assert not rr.after_failure(SLUG, "render")["retry"]                         # the same stage: its round is over
    read(post, confusions=[{"slide": 3, "line": "Your slice of the company gets smaller.", "why": "which slice?"}])
    got = rr.after_failure(SLUG, "review")                                       # another stage: code only, the call is spent
    assert not got["retry"] and got["left"][0]["owner"] == "copy" and len(post.asked) == 1
    monkeypatch.setenv("REQ", "build-2")
    post.answer = {"3": {"set": {"copy": ["You own a smaller part of the company."]}}}
    assert rr.after_failure(SLUG, "review")["retry"] and len(post.asked) == 2


def test_a_call_that_dies_is_not_sent_again(post, monkeypatch):
    def boom(_):
        post.asked.append(1)
        raise TimeoutError
    monkeypatch.setattr(rr, "send", boom)
    fail(post, "Plain English · slide 2: vague line · want x")
    assert not rr.after_failure(SLUG, "render")["retry"]
    read(post, confusions=[{"slide": 2, "line": "Your slice of the company gets smaller.", "why": "?"}])
    assert not rr.after_failure(SLUG, "review")["retry"] and len(post.asked) == 1


def test_what_the_round_cannot_fix_starts_no_model(post):
    fail(post, "Cover family · slide 4 differs · want one family", "Colour plan followed · #123456 · want approved")
    got = rr.after_failure(SLUG, "render")
    assert not got["retry"] and not post.asked and not post.renders and len(got["left"]) == 2


def test_a_repair_that_opens_a_gate_is_taken_back(post):
    before = (post.d / "carousel.json").read_text()
    fail(post, "Plain English · slide 2: vague line · want x")
    post.answer = {"2": {"set": {"copy": ["Each old share is a smaller part now."]}}}
    post.audit = "FAIL — 1 gate(s)\ncarousel x\n✗ Text fits its box · slide 2 · want inside\n"
    got = rr.after_failure(SLUG, "render")
    assert not got["retry"] and (post.d / "carousel.json").read_text() == before and "taken back" in got["left"][0]["what"]


def test_a_crashed_render_is_no_defect(post):
    assert rr.after_failure(SLUG, "render") is None and not post.asked


# ---- the review

def test_a_review_that_never_answered_is_not_repaired(post):
    assert rr.after_failure(SLUG, "review") is None
    read(post)
    (post.d / "out/01.png").write_bytes(b"newer slides")
    assert rr.after_failure(SLUG, "review") is None


def test_review_words_are_fixed_and_the_old_verdict_retired(post, monkeypatch):
    import sameness
    ledger = {"posts": {SLUG: {"elements": ["E1"]}}, "elements": {}}
    monkeypatch.setattr(sameness, "ledger", lambda: ledger)
    monkeypatch.setattr(sameness, "save", lambda L: None)
    (post.d / "sameness.md").write_text("Verdict: PASS\n")
    read(post, score=3, confusions=[{"slide": 2, "line": "Your slice of the company gets smaller.", "why": "which slice?"}])
    post.answer = {"2": {"set": {"copy": ["Each old share is a smaller part of Capri Global now."]}}}
    assert rr.after_failure(SLUG, "review")["retry"]
    assert not (post.d / "sameness.md").exists() and (post.d / "sameness.prev.md").exists() and SLUG not in ledger["posts"]


def test_words_are_fixed_but_no_second_review_is_bought_while_a_picture_blocks(post):
    read(post, confusions=[{"slide": 2, "line": "Your slice of the company gets smaller.", "why": "?"}],
         freshness={"verdict": "FAIL", "resting_hits": [{"slide": 3, "element": "coin stack", "instead": "a ledger"}]})
    post.answer = {"2": {"set": {"copy": ["Each old share is a smaller part now."]}}}
    got = rr.after_failure(SLUG, "review")
    assert not got["retry"] and got["fixed"] and [f["owner"] for f in got["left"]] == ["art or engine"]


def test_a_rejected_loop_does_not_undo_the_words(post):
    read(post, confusions=[{"slide": 2, "line": "Your slice of the company gets smaller.", "why": "?"}], motion={"review": "fail: torn strip"})
    post.answer = {"2": {"set": {"copy": ["Each old share is a smaller part now."]}}}
    post.audit = "FAIL — 1 gate(s)\ncarousel x\n✗ Cover motion reviewed · fail: torn strip · want pass\n"
    got = rr.after_failure(SLUG, "review")
    assert not got["retry"] and words(post)[1]["copy"] == ["Each old share is a smaller part now."]
    assert "animation" in [f["owner"] for f in got["left"]]


def test_a_figure_told_twice_may_go_from_the_later_slide(post):
    read(post, repeats=[{"slides": [2, 3], "figure": "₹220", "why": "nothing new"}])
    post.answer = {"3": {"set": {"dek": "For Capri shareholders, the company now has more shares in total."}}}
    assert rr.after_failure(SLUG, "review")["retry"]                              # the locked dek holds the figure, so it opens
    assert "₹220" not in words(post)[2]["dek"] and words(post)[1] == slide()


def test_a_repeated_figure_that_stays_is_no_repair(post):
    read(post, repeats=[{"slides": [2, 3], "figure": "₹220", "why": "nothing new"}])
    post.answer = {"3": {"set": {"copy": ["You own a smaller part of the company."]}}}
    got = rr.after_failure(SLUG, "review")
    assert not got["retry"] and "still there" in got["left"][0]["what"] and words(post)[2] == slide(layout="split-vertical")


def test_a_repeated_idea_is_a_rewrite_and_its_dates_stay(post):
    read(post, repeats=[{"slides": [2, 3], "figure": "the 21 December share sale and what it does to owners", "why": "nothing new"}])
    spec = {"slides": words(post)}
    f = rr.review_findings(post.d, spec)[0]
    assert (f["owner"], f["slide"], f["drop"]) == ("copy", 3, [])


def test_the_readers_quote_opens_the_locked_line_it_quotes():
    line = "reader: “Capri Global raises ₹3,500 crore / A line of the table” — which table?"
    assert repair.unlocked(slide(), [line]) == {"heading"}


def test_a_missing_source_is_not_sent_to_the_copy_call(post):
    fail(post, "Edition copy · slide 2: cite must match a source reference in notes.md · want x")
    got = rr.after_failure(SLUG, "render")
    assert not post.asked and [f["owner"] for f in got["left"]] == ["facts"]


def test_a_weak_story_is_nobodys_line_to_rewrite(post):
    read(post, score=2)
    got = rr.after_failure(SLUG, "review")
    assert got["left"][0]["owner"] == "plan" and not post.asked


# ---- inside the controller

def controller(tmp_path, monkeypatch, repairs, fail_at, times=1):
    monkeypatch.setenv("REQ", "build-1")
    d, log = tree(tmp_path), []
    good, state = fake(d, log=log), {"n": 0}

    def runner(argv):
        name = next(st.name for st in produce.STAGES if [produce.fill(x, SLUG) for x in st.cmd] == argv)
        if name == fail_at and state["n"] < times:
            state["n"] += 1
            log.append(name)
            return SimpleNamespace(returncode=1, stdout="", stderr="broke")
        return good(argv)
    calls = []

    def after(slug, stage, dd):
        calls.append(stage)
        return repairs
    monkeypatch.setattr(rr, "after_failure", after)
    return d, log, runner, calls


@pytest.mark.parametrize("stage", ["render", "loop", "review"])
def test_a_repaired_stage_runs_once_more_and_the_post_goes_on(tmp_path, monkeypatch, stage):
    d, log, runner, calls = controller(tmp_path, monkeypatch, {"retry": True, "fixed": ["x"], "left": []}, stage)
    rows = produce.run(SLUG, runner, d, repair=produce.repair_round)
    assert rows[-1].step == "done" and rows[-1].status == "done" and log.count(stage) == 2 and calls == [stage]


def test_a_second_failure_ends_the_run(tmp_path, monkeypatch):
    d, log, runner, calls = controller(tmp_path, monkeypatch, {"retry": True, "fixed": ["x"], "left": []}, "review", times=9)
    rows = produce.run(SLUG, runner, d, repair=produce.repair_round)
    assert rows[-1].step == "review" and rows[-1].status == "failed" and log.count("review") == 2 and calls == ["review"]


def test_what_is_left_is_saved_and_the_review_is_not_bought_again(tmp_path, monkeypatch):
    left = [rr.finding("animation", "cover loop: fail: torn strip", 1)]
    d, log, runner, _ = controller(tmp_path, monkeypatch, {"retry": False, "fixed": [], "left": left}, "review", times=9)
    rows = produce.run(SLUG, runner, d, repair=produce.repair_round)
    assert rows[-1].step == "repair" and "torn strip" in rows[-1].problems[0]
    rows = produce.run(SLUG, runner, d, repair=produce.repair_round)              # the same request's automatic retry
    assert rows[-1].status == "blocked" and "torn strip" in rows[-1].problems[0] and log.count("review") == 1
    monkeypatch.setenv("REQ", "build-2")
    produce.run(SLUG, runner, d, repair=produce.repair_round)
    assert log.count("review") == 2


def test_a_broken_repair_round_never_hides_the_failure(tmp_path, monkeypatch):
    d, _, runner, _ = controller(tmp_path, monkeypatch, None, "render")
    monkeypatch.setattr(rr, "after_failure", lambda *a: 1 / 0)
    rows = produce.run(SLUG, runner, d, repair=produce.repair_round)
    assert [r.status for r in rows[-2:]] == ["failed", "failed"] and "ZeroDivisionError" in rows[-1].problems[0]

