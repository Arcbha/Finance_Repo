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
    seen.nothing_printed = rr.nothing_printed
    monkeypatch.setattr(rr, "nothing_printed", lambda d, was: False)         # this render draws no picture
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


# ---- the cover's words

CLAIM, DEK = ["Capri Global *raises*", "₹3,500 crore"], ["Old owners now hold a smaller part."]


@pytest.fixture
def cover(post, monkeypatch):
    p = post.d.parents[1] / "posters" / f"{SLUG}-cover"
    (p / "concepts").mkdir(parents=True)
    option = {"id": "c", "claim": {"lines": CLAIM, "size": 96}, "dek": {"lines": DEK}, "art": {"prompt": "a ledger"}, "alt": "a ledger"}
    (p / "cover-spec.json").write_text(json.dumps({"options": [{"id": "a"}, option], "chosen": "a"}))
    (p / "concepts/concepts.json").write_text(json.dumps({"concepts": [{"id": "c", "seedreamAsset": "x/option-c.png"}]}))
    (p / "poster.json").write_text(json.dumps({"motion": {"action": "pages turn", "still": "the desk", "review": "pass: pages turn"}}))
    (p / "loop.mp4").write_bytes(b"old loop")
    (post.d / ".cover-pick").write_text("c\n")
    spec = {"slides": words(post)}
    spec["slides"][0] = {"type": "cover", "title": "Capri Global raises ₹3,500 crore", "dek": DEK[0], "fact": FACT, "cite": "F05",
                         "clip": {"src": f"studio/posters/{SLUG}-cover/loop.mp4"}}
    (post.d / "carousel.json").write_text(json.dumps(spec))
    ran = []

    def run_engine(*argv):
        ran.append(argv[:2])
        if argv[1] == "finish":
            got = json.loads((p / "cover-spec.json").read_text())["options"][1]
            cs = json.loads((post.d / "carousel.json").read_text())
            cs["slides"][0].update(title=rr.said(got["claim"]["lines"]), dek=rr.said(got["dek"]["lines"]))
            (post.d / "carousel.json").write_text(json.dumps(cs))
            (p / "poster.json").write_text(json.dumps({"motion": {"action": "another action"}}))
        else:
            (p / "loop.mp4").write_bytes(b"new loop")
        return ""
    monkeypatch.setattr(rr, "run_engine", run_engine)
    monkeypatch.setattr(rr, "clip_is_paid", lambda pdir: True)
    post.p, post.ran, post.option = p, ran, lambda: json.loads((p / "cover-spec.json").read_text())["options"][1]
    return post


def cover_complaint(post, **kw):
    read(post, confusions=[{"slide": 1, "line": "Old owners now hold a smaller part.", "why": "part of what?"}], **kw)


def test_cover_and_slide_words_share_the_one_call(cover):
    read(cover, confusions=[{"slide": 1, "line": "Old owners now hold a smaller part.", "why": "part of what?"},
                            {"slide": 2, "line": "Your slice of the company gets smaller.", "why": "which slice?"}])
    cover.answer = {"1": {"set": {"dek": ["Old owners hold less of it."]}}, "2": {"set": {"copy": ["Each old share is a smaller part now."]}}}
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and len(cover.asked) == 1 and cover.composed == [[2]]
    assert cover.ran == [("cover_build.py", "finish"), ("poster.py", "loop")]
    assert words(cover)[0]["dek"] == "Old owners hold less of it." and words(cover)[1]["copy"] == ["Each old share is a smaller part now."]
    assert cover.option()["claim"]["lines"] == CLAIM and cover.option()["art"] == {"prompt": "a ledger"}
    assert json.loads((cover.p / "poster.json").read_text())["motion"] == {"action": "pages turn", "still": "the desk"}


def test_a_cover_line_the_desk_asked_to_replace_counts_as_replaced(cover):
    # gold loans, 27 December: the desk's own new line was set three times and refused three times as "still has the old words" (E-588)
    read(cover, desk={"verdict": "FIX", "voice": "PASS", "figures": [], "fixes": [{"slide": 1, "change": 'Replace the dek with: "Old owners hold less of it."'}]})
    cover.answer = {"1": {"set": {"dek": ["Old owners hold less of it."]}}}
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and not got["left"] and len(cover.asked) <= 1
    assert words(cover)[0]["dek"] == "Old owners hold less of it."


def test_a_cover_line_nobody_replaced_is_still_open(cover):
    read(cover, desk={"verdict": "FIX", "fixes": [{"slide": 1, "change": "Replace the dek with a plain one."}]})
    cover.answer = {"1": {"set": {"claim": ["Capri *raises*", "₹3,500 crore"]}}}
    got = rr.after_failure(SLUG, "review")
    assert not got["retry"] and "refused" in got["left"][0]["what"]


@pytest.mark.parametrize("patch", [
    {"claim": ["Capri Global *raises*", "₹4,500 crore"]}, {"claim": ["Capri Global *raises*", "new money"]},      # figures stay
    {"dek": ["Old owners of the lender now hold a smaller part."]}, {"dek": ["Old owners of the lender", "now hold less of it."]},   # it must fit
    {"art": {"prompt": "a coin"}}, {"dek": "Old owners hold less."}, {"dek": []}, {}])
def test_a_cover_answer_that_breaks_the_rules_changes_nothing(cover, patch):
    before = {p.name: p.read_bytes() for p in cover.p.iterdir() if p.is_file()}
    cover_complaint(cover)
    cover.answer = {"1": {"set": patch}}
    got = rr.after_failure(SLUG, "review")
    assert not got["retry"] and "refused" in got["left"][0]["what"] and not cover.ran
    assert before == {p.name: p.read_bytes() for p in cover.p.iterdir() if p.is_file()}


def test_a_cover_line_that_cuts_a_company_name_costs_only_itself(cover):
    """rehearsal of midday-2026-12-19-v2 (E-301): the render found "Vedanta" alone, and a new clip and slide 5's words went back with it"""
    cj = cover.d / "carousel.json"
    spec = json.loads(cj.read_text())
    cj.write_text(json.dumps({**spec, "practical": {"companies": ["Capri Global Capital Limited"]}}))
    read(cover, confusions=[{"slide": 1, "line": "Old owners now hold a smaller part.", "why": "part of what?"},
                            {"slide": 2, "line": "Your slice of the company gets smaller.", "why": "which slice?"}])
    cover.answer = {"1": {"set": {"claim": ["Now Capri *raises*", "₹3,500 crore"]}}, "2": {"set": {"copy": ["Each old share is a smaller part now."]}}}
    got = rr.after_failure(SLUG, "review")
    assert "'Capri' alone" in " ".join(f["what"] for f in got["left"]) and cover.option()["claim"]["lines"] == CLAIM
    assert words(cover)[1]["copy"] == ["Each old share is a smaller part now."]


def test_a_new_clip_is_never_bought_for_words(cover, monkeypatch):
    monkeypatch.setattr(rr, "clip_is_paid", lambda pdir: False)
    read(cover, confusions=[{"slide": 1, "line": "Old owners now hold a smaller part.", "why": "part of what?"},
                            {"slide": 2, "line": "Your slice of the company gets smaller.", "why": "which slice?"}])
    cover.answer = {"1": {"set": {"dek": ["Old owners hold less of it."]}}, "2": {"set": {"copy": ["Each old share is a smaller part now."]}}}
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and "new clip" in got["left"][0]["what"] and ("poster.py", "loop") not in cover.ran
    assert cover.option()["dek"]["lines"] == DEK and (cover.p / "loop.mp4").read_bytes() == b"old loop"
    assert words(cover)[0]["dek"] == DEK[0] and words(cover)[1]["copy"] == ["Each old share is a smaller part now."]


def test_a_cover_repair_that_opens_a_gate_goes_back_whole(cover):
    before = {p.name: p.read_bytes() for p in cover.p.iterdir() if p.is_file()}
    cover_complaint(cover)
    cover.answer = {"1": {"set": {"dek": ["Old owners hold less of it."]}}}
    cover.audit = "FAIL — 1 gate(s)\ncarousel x\n✗ Header contrast (pixels) · 1 “x” 2:1 · want 3\n"
    assert not rr.after_failure(SLUG, "review")["retry"]
    assert before == {p.name: p.read_bytes() for p in cover.p.iterdir() if p.is_file()} and words(cover)[0]["dek"] == DEK[0]


def test_a_complaint_about_the_cover_picture_is_no_rewrite(cover):
    read(cover, confusions=[{"slide": 1, "line": "The Rupee Magazine (printed twice, overlapping)", "why": "a glitch"}])
    got = rr.after_failure(SLUG, "review")
    assert not cover.asked and [f["owner"] for f in got["left"]] == ["art or engine"]


def test_before_the_loop_only_the_still_is_set_again(cover):
    spec = {"slides": words(cover)}
    del spec["slides"][0]["clip"]
    (cover.d / "carousel.json").write_text(json.dumps(spec))
    fail(cover, "Cover headline · 10 words · want ≤ 9")
    cover.answer = {"1": {"set": {"claim": ["Capri *raises*", "₹3,500 crore"]}}}
    assert rr.after_failure(SLUG, "render")["retry"] and cover.ran == [("cover_build.py", "finish")]


def test_finished_stages_are_not_run_again_for_the_new_words(cover):
    f = cover.d / ".produce-options.json"
    f.write_text(json.dumps({"status": "done", "inputs": {str(cover.p / "cover-spec.json"): "old"}}))
    cover_complaint(cover)
    cover.answer = {"1": {"set": {"dek": ["Old owners hold less of it."]}}}
    assert rr.after_failure(SLUG, "review")["retry"]
    assert json.loads(f.read_text())["inputs"] == produce.digest([cover.p / "cover-spec.json"])


def test_the_plate_the_clip_was_bought_for_does_not_hold_the_words(tmp_path, monkeypatch):
    """in a real browser: new words on the same picture leave the plate, and so the bought clip, unchanged; a new picture does not"""
    pytest.importorskip("playwright")
    import hashlib

    from PIL import Image

    import cover_build
    import poster
    import seedance
    root = poster.ROOT
    base = root / "out" / f"plate-{tmp_path.name}"
    d = base / "x-cover"
    (d / "assets/seedance").mkdir(parents=True)
    try:
        Image.radial_gradient("L").convert("RGB").resize((1080, 1350)).save(d / "art.png")
        color = {"base": "#FFFFFF", "type": "#101010", "type_soft": "#303030", "plate": "#F0F0F0"}
        option = {"label": {"text": "22 December · Open", "x": 60, "y": 150}, "dek": {"lines": DEK, "x": 60, "y": 900, "plate": "plate"},
                  "claim": {"lines": CLAIM, "x": 60, "y": 222, "w": 900, "size": 96}}
        write = lambda: (d / "poster.html").write_text(cover_build.page(option, color, (d / "art.png").relative_to(root).as_posix(), "x"))
        write()
        motion = {"action": "the pages turn in a slow steady wave", "still": "the desk"}
        monkeypatch.setattr(poster, "load", lambda slug: (d, {"html": "poster.html", "size": [1080, 1350], "motion": motion}))
        import asyncio
        asyncio.run(poster.shoot_plate(d, {"html": "poster.html", "size": [1080, 1350]}, tmp_path / "f.png", tmp_path / "p.png"))
        poster.seedance_plate(tmp_path / "p.png", tmp_path / "s.png")
        clip = d / "assets/seedance/loop.mp4"
        clip.write_bytes(b"clip")
        sha = lambda b: hashlib.sha256(b).hexdigest()
        clip.with_suffix(".seedance.json").write_text(json.dumps({
            "model": seedance.FAST, "sha256": sha(b"clip"), "plate_sha256": sha((tmp_path / "s.png").read_bytes()),
            "prompt_sha256": sha(seedance.video_prompt(motion["action"], motion["still"]).encode())}))
        option["claim"]["lines"], option["dek"]["lines"] = ["Capri *sells*", "₹3,500 crore"], ["Owners hold less."]
        write()
        assert rr.clip_is_paid(d)
        Image.linear_gradient("L").convert("RGB").resize((1080, 1350)).save(d / "art.png")
        assert not rr.clip_is_paid(d)
    finally:
        import shutil
        shutil.rmtree(base, ignore_errors=True)


# ---- one new picture, one new clip

def picture(post, n=2, **kw):
    spec = {"slides": words(post)}
    spec["slides"][n - 1]["seedreamAssets"] = [f"studio/carousels/{SLUG}/assets/seedream/{SLUG}-s{n}.png"]
    (post.d / "carousel.json").write_text(json.dumps(spec))


@pytest.fixture
def studio(post, monkeypatch):
    post.bought = []

    def art(slug, nums):
        spec = slide_build.load(slug)
        for n in nums:
            post.bought.append((n, spec["slides"][n - 1]["art"]))
            if post.deliver:
                spec["slides"][n - 1]["seedreamAssets"] = [f"studio/carousels/{SLUG}/assets/seedream/{SLUG}-s{n}-new{len(post.bought)}.png"]
        slide_build.save(slug, spec)
    post.deliver = True
    monkeypatch.setattr(slide_build, "art", art)
    return post


RESTING = {"verdict": "FAIL", "elements": ["coin stack"], "resting_hits": [{"slide": 2, "element": "coin stack", "instead": "a share register"}]}


def test_only_the_refused_picture_is_bought_again(studio):
    picture(studio)
    picture(studio, 3)
    read(studio, freshness=RESTING)
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and not studio.asked and studio.composed == [[2]]
    (n, brief), = studio.bought
    assert n == 2 and brief.startswith("A share register. ") and "a ledger" not in brief and "coin stack" not in brief      # E-589
    assert words(studio)[1]["seedreamAssets"][0].endswith("s2-new1.png") and words(studio)[2]["seedreamAssets"][0].endswith("s3.png")
    assert rr.current(studio.d)["stages"]["review"]["pictures"] == [2]


def test_a_picture_is_bought_once_a_slide_and_build_request(studio, monkeypatch):
    picture(studio)
    read(studio, freshness=RESTING)
    rr.after_failure(SLUG, "review")
    state = json.loads((studio.d / ".repair-round.json").read_text())
    state["stages"] = {}
    (studio.d / ".repair-round.json").write_text(json.dumps(state))
    read(studio, freshness=RESTING)
    got = rr.after_failure(SLUG, "review")
    assert not got["retry"] and len(studio.bought) == 1 and "one was made for this build" in got["left"][0]["what"]
    monkeypatch.setenv("REQ", "build-2")
    assert rr.after_failure(SLUG, "review")["retry"] and len(studio.bought) == 2


def test_no_picture_is_bought_while_something_else_stays_open(studio):
    picture(studio)
    read(studio, freshness=RESTING, desk={"verdict": "FIX", "voice": "PASS", "figures": [], "fixes": [{"slide": 9, "change": "wrong story"}]})
    got = rr.after_failure(SLUG, "review")
    assert not got["retry"] and not studio.bought and any("other findings are open" in f["what"] for f in got["left"])


def test_a_picture_that_does_not_come_leaves_the_old_one(studio):
    picture(studio)
    studio.deliver = False
    read(studio, freshness=RESTING)
    before = words(studio)
    got = rr.after_failure(SLUG, "review")
    assert not got["retry"] and "picture kept" in got["left"][0]["what"] and words(studio) == before


@pytest.mark.parametrize("hit", [{"slide": 1, "element": "coin stack"}, {"slide": 2, "element": "headline over a giant numeral"},
                                 {"slide": 3, "element": "coin stack"}])
def test_the_cover_a_layout_and_a_slide_without_its_own_picture_buy_nothing(studio, hit):
    picture(studio)
    read(studio, freshness={**RESTING, "resting_hits": [{**hit, "instead": "x"}]})
    assert not rr.after_failure(SLUG, "review")["retry"] and not studio.bought


def test_a_refused_loop_gets_one_new_take_told_why(cover):
    read(cover, motion={"review": "fail: a torn strip at the left"})
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and not cover.asked and cover.ran == [("poster.py", "loop")]
    assert json.loads((cover.p / "poster.json").read_text())["motion"] == \
        {"action": "pages turn", "still": "the desk", "avoid": "a torn strip at the left", "refusals": ["a torn strip at the left"]}
    state = json.loads((cover.d / ".repair-round.json").read_text())
    (cover.d / ".repair-round.json").write_text(json.dumps({**state, "stages": {}}))
    read(cover, motion={"review": "fail: still torn"})
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and len(cover.ran) == 1                      # the second refusal: a still cover, no third clip (E-202)
    assert "clip" not in json.loads((cover.d / "carousel.json").read_text())["slides"][0]


def test_a_refused_bought_clip_is_cut_again_not_filmed_again(cover):
    (cover.p / "loop.json").write_text(json.dumps({"engine": "seedance", "model": "seedance-1-0", "ok": True, "cuts_left": [1, 3]}))
    read(cover, motion={"review": "fail: see-through fingers"})
    got = rr.after_failure(SLUG, "review")
    m = json.loads((cover.p / "poster.json").read_text())["motion"]
    assert got["retry"] and cover.ran == [("poster.py", "loop")] and m["cut"] == 1
    assert "avoid" not in m and m["action"] == "pages turn"          # the request that was paid for: its receipt answers (E-223)


def test_a_refused_clip_without_another_cut_leaves_the_still(cover):
    (cover.p / "loop.json").write_text(json.dumps({"engine": "seedance", "model": "seedance-1-0", "ok": True, "cuts_left": []}))
    read(cover, motion={"review": "fail: the mitt turns round"})
    assert rr.after_failure(SLUG, "review")["retry"] and not cover.ran
    assert "clip" not in json.loads((cover.d / "carousel.json").read_text())["slides"][0]


def test_a_take_that_fails_its_checks_puts_the_old_clip_back(cover, monkeypatch):
    clip = cover.p / "assets/seedance/loop.mp4"
    clip.parent.mkdir(parents=True)
    clip.write_bytes(b"old take")

    def worse(*argv):
        clip.write_bytes(b"new take")
        return "✗ seamless loop"
    monkeypatch.setattr(rr, "run_engine", worse)
    before = (cover.p / "poster.json").read_text()
    read(cover, motion={"review": "fail: torn"})
    got = rr.after_failure(SLUG, "review")
    assert not got["retry"] and "seamless" in got["left"][0]["what"]
    assert clip.read_bytes() == b"old take" and (cover.p / "poster.json").read_text() == before


def test_new_words_and_a_new_take_are_one_loop(cover, monkeypatch):
    monkeypatch.setattr(rr, "clip_is_paid", lambda pdir: False)
    cover_complaint(cover, motion={"review": "fail: torn"})
    cover.answer = {"1": {"set": {"dek": ["Old owners hold less of it."]}}}
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and cover.ran == [("cover_build.py", "finish"), ("poster.py", "loop")]
    assert json.loads((cover.p / "poster.json").read_text())["motion"]["avoid"] == "torn"


LOOP = {"engine": "seedance", "ok": False, "seam": 4.1, "alive": 0.95, "peak": 0.2, "mean": 0.05, "retrace_ratio": 0.4, "rect_window": 0.5,
        "clip_delta0": 5.0, "loop": "cycle", "type_over_motion": 0.02, "band_slide": {"score": 0.1, "dx": 0, "dy": 0}}


def test_a_take_the_loop_stage_refused_is_replaced(cover):
    cover.d.joinpath("audit.txt").write_text(CLEAN)
    (cover.p / "loop.json").write_text(json.dumps(LOOP))
    got = rr.after_failure(SLUG, "loop")
    assert got["retry"] and cover.ran == [("poster.py", "loop")]
    assert "opening pose" in json.loads((cover.p / "poster.json").read_text())["motion"]["avoid"]


@pytest.mark.parametrize("loop", [None, {**LOOP, "ok": True}, {**LOOP, "model": "seedance-1-0", "cuts_left": []}])
def test_a_provider_error_or_a_clip_with_no_cut_left_buys_no_take(cover, loop):
    cover.d.joinpath("audit.txt").write_text(CLEAN)
    if loop:
        (cover.p / "loop.json").write_text(json.dumps(loop))
    got = rr.after_failure(SLUG, "loop")
    assert not cover.ran and not (got or {}).get("retry")


def test_the_refusal_makes_a_new_request_and_the_old_wording_none():
    import seedance
    old = seedance.video_prompt("pages turn", "the desk")
    assert seedance.video_prompt("pages turn", "the desk", "") == old != seedance.video_prompt("pages turn", "the desk", "a torn strip")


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
        if repairs:
            rr.save(dd, stage, {"status": "done", "left": repairs["left"]})       # as the real one does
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



# ---- test 18 (2026-12-23): the first real round refused good rewrites on four slides

def desk(post, change, slide_no=2):
    read(post, desk={"verdict": "FAIL", "voice": "PASS", "fixes": [{"slide": slide_no, "change": change}], "figures": []})


def tries(post, monkeypatch, *answers):
    left = list(answers)
    monkeypatch.setattr(rr, "send", lambda m: (post.asked.append(m), [left.pop(0), {}])[1])


def test_a_refused_rewrite_gets_one_more_try_told_why(post, monkeypatch):
    desk(post, "Say plainly what a share sale does.")
    bad, good = {"2": {"set": {"copy": ["That is ₹81.25 too low."]}}}, {"2": {"set": {"copy": ["Your slice shrinks when new shares are sold."]}}}
    tries(post, monkeypatch, bad, good)
    r = rr.after_failure(SLUG, "review")
    assert r["retry"] and not r["left"] and len(post.asked) == 2
    assert "81.25" in post.asked[1] and "new figure(s)" in post.asked[1]
    assert words(post)[1]["copy"] == good["2"]["set"]["copy"]


def test_two_refusals_end_it(post, monkeypatch):
    desk(post, "Say plainly what a share sale does.")
    tries(post, monkeypatch, *[{"2": {"set": {"copy": ["Up 99%."]}}}] * 2)
    r = rr.after_failure(SLUG, "review")
    assert not r["retry"] and len(post.asked) == 2 and "repair refused: new figure" in r["left"][0]["what"]
    assert rr.after_failure(SLUG, "review")["asked"] is False and len(post.asked) == 2


def test_only_the_refused_slides_are_asked_again(post, monkeypatch):
    read(post, desk={"verdict": "FAIL", "voice": "PASS", "figures": [], "fixes": [{"slide": n, "change": "Say it plainly."} for n in (2, 3)]})
    ok = {"set": {"copy": ["Your share of the company shrinks."]}}
    tries(post, monkeypatch, {"2": ok}, {"3": ok})
    assert rr.after_failure(SLUG, "review")["retry"]
    assert '"n": 2' not in post.asked[1] and '"n": 3' in post.asked[1]


def two_facts(post):
    (post.d / "facts.json").write_text(json.dumps({"facts": [
        {"id": "F05", "text": FACT, "status": "OK"}, {"id": "F06", "text": "Capri sets a record date of 29 December for it.", "status": "OK"},
        {"id": "F07", "text": "Another lender fell 44%.", "status": "HOLD"}]}))


def test_a_finding_that_names_another_facts_figure_opens_that_fact(post, monkeypatch):
    two_facts(post)
    desk(post, "Add that the record date is 29 December.")
    tries(post, monkeypatch, {"2": {"set": {"copy": ["The record date is 29 December."]}}})
    assert rr.after_failure(SLUG, "review")["retry"] and len(post.asked) == 1
    assert "`F06`" in words(post)[1]["fact"] and words(post)[1]["cite"] == "F05"


@pytest.mark.parametrize("line", ["The record date is 29 December.", "Another lender fell 44%."])
def test_no_other_fact_is_opened_by_itself(post, monkeypatch, line):
    two_facts(post)
    desk(post, "Say it plainly." if "29" in line else "Say another lender fell 44%.")
    tries(post, monkeypatch, *[{"2": {"set": {"copy": [line]}}}] * 2)
    assert not rr.after_failure(SLUG, "review")["retry"] and words(post)[1]["fact"] == FACT


@pytest.mark.parametrize("now,new,ok", [(2, 1, True), (1, 2, False), (2, 0, False)])
def test_a_paragraph_may_lose_a_line_never_gain_one(post, monkeypatch, now, new, ok):
    spec = {"slides": [{"type": "cover", "title": "Money"}, slide(copy=[f"Line {'x' * i} here." for i in range(1, now + 1)]), {"type": "end"}]}
    (post.d / "carousel.json").write_text(json.dumps(spec))
    desk(post, "Say it plainly.")
    tries(post, monkeypatch, *[{"2": {"set": {"copy": ["Your slice gets smaller."] * new}}}] * 2)
    assert rr.after_failure(SLUG, "review")["retry"] is ok


def test_a_missing_picture_is_not_sent_to_the_copy_call(post):
    read(post, confusions=[{"slide": 2, "line": "Capri Global raises", "why": "Large blank lower half. It looks like a missing image."}])
    r = rr.after_failure(SLUG, "review")
    assert not post.asked and r["left"][0]["owner"] != "copy"


GIFT = "GIFT Nifty (overnight Nifty futures) was at 25,547.00, +0.23% vs previous close of 25,488.00 for these futures."


def test_the_gift_nifty_sentence_is_codes_and_survives_a_new_fact(post, monkeypatch):
    """gift_nifty.apply writes the sentence and everything from `F90` on again before each render"""
    import gift_nifty
    two_facts(post)
    reading = {"value": 25547.0, "previousClose": 25488.0, "pct": "+0.23%", "source": "Groww"}
    monkeypatch.setattr(gift_nifty, "reading", lambda slug: reading)
    spec = json.loads((post.d / "carousel.json").read_text())
    gift_nifty.apply("premarket-2099-01-05", spec["slides"])
    assert spec["slides"][1]["copy"][-1] == gift_nifty.LEAD + GIFT.replace(" for these futures", "")
    (post.d / "carousel.json").write_text(json.dumps(spec))
    desk(post, "Explain GIFT Nifty and add that the record date is 29 December.")
    tries(post, monkeypatch, {"2": {"set": {"copy": ["The record date is 29 December.", "GIFT Nifty stood at 25,547.00."]}}})
    assert rr.after_failure(SLUG, "review")["retry"]
    after = json.loads((post.d / "carousel.json").read_text())["slides"]
    assert after[1]["copy"] == ["The record date is 29 December.", gift_nifty.LEAD + GIFT.replace(" for these futures", "")] and "stays_as_it_is" in post.asked[0]
    gift_nifty.apply("premarket-2099-01-05", after)
    assert "`F06`" in after[1]["fact"] and after[1]["fact"].count("`F90`") == 1


def test_a_refusal_quotes_the_group_the_slide_must_name(post, monkeypatch):
    desk(post, "Change the dek to say when.")
    tries(post, monkeypatch, *[{"2": {"set": {"dek": "New shares were sold at ₹220 apiece."}}}] * 2)
    left = rr.after_failure(SLUG, "review")["left"]
    assert "“Capri shareholders”" in left[0]["what"] and "Capri shareholders”, in these words" in post.asked[1]


def test_the_repair_calls_are_in_the_step_ledger_and_a_replayed_reply_is_not(post, monkeypatch):
    """test 18's card read "deepseek 1 metered, 0 in stage records": the repair call was billed and recorded nowhere"""
    import step_result
    monkeypatch.setattr(step_result, "ledger", lambda slug: post.d / "steps.jsonl")
    desk(post, "Change the dek to say when.")
    left = [{"2": {"set": {"dek": "New shares were sold at ₹220 apiece."}}}] * 2
    monkeypatch.setattr(rr, "send", lambda m: [left.pop(0), {"input_tokens": 700, "output_tokens": 90}])
    spec = json.loads((post.d / "carousel.json").read_text())
    found = {2: [{"what": "Change the dek to say when.", "drop": []}]}
    rr.copy_fixes(post.d, spec, found)
    rows = [json.loads(x) for x in (post.d / "steps.jsonl").read_text().splitlines()]
    assert [r["step"] for r in rows] == ["repair-round", "repair-round-again"] and rows[0]["calls"][0]["tokens"] == 790
    monkeypatch.setattr(rr.paid_calls, "ask", lambda *a: ([{}, {}], "k", True))
    rr.copy_fixes(post.d, spec, found)
    assert len((post.d / "steps.jsonl").read_text().splitlines()) == 2


# ---- a run that dies inside its round (E-145)

class Died(BaseException):
    pass


def test_a_round_that_died_starts_again_from_its_own_files_and_pays_once(post, monkeypatch):
    fail(post)
    read(post, confusions=[{"slide": 2, "line": "Your slice of the company gets smaller.", "why": "which slice?"}])
    before = (post.d / "carousel.json").read_text()
    post.answer = {"2": {"set": {"copy": ["Each old share is a smaller part now."]}}}

    def die(slug):
        (post.d / "out/01.png").write_bytes(b"half drawn")                   # the review's verdict no longer matches the slides
        raise Died
    draw = rr.render
    monkeypatch.setattr(rr, "render", die)
    with pytest.raises(Died):
        rr.after_failure(SLUG, "review")
    assert (post.d / "carousel.json").read_text() != before and len(post.asked) == 1
    assert not rr.resume(post.d)                                            # the same run is still there: nothing moves
    monkeypatch.setattr(rr, "render", draw)
    monkeypatch.setenv("GITHUB_RUN_ID", "2")
    assert rr.resume(post.d) and (post.d / "carousel.json").read_text() == before
    assert rr.waiting(post.d, "review", {"status": "failed", "req": "build-1"})
    assert rr.after_failure(SLUG, "review")["retry"] and len(post.asked) == 1            # the answer it had, no second call
    assert words(post)[1]["copy"] == ["Each old share is a smaller part now."] and not rr.start_dir(post.d).exists()
    assert not rr.after_failure(SLUG, "review")["retry"]                    # still one round a request


def test_a_new_build_request_draws_a_half_repaired_post_again(post, monkeypatch):
    fail(post)
    read(post, confusions=[{"slide": 2, "line": "Your slice of the company gets smaller.", "why": "which slice?"}])
    before = (post.d / "carousel.json").read_text()
    post.answer = {"2": {"set": {"copy": ["Each old share is a smaller part now."]}}}
    monkeypatch.setattr(rr, "render", lambda slug: (_ for _ in ()).throw(Died()))
    with pytest.raises(Died):
        rr.after_failure(SLUG, "review")
    (post.d / ".produce-render.json").write_text('{"status": "done"}')
    monkeypatch.setenv("GITHUB_RUN_ID", "2")
    monkeypatch.setenv("REQ", "build-2")
    assert rr.resume(post.d) and (post.d / "carousel.json").read_text() == before
    assert not (post.d / ".produce-render.json").exists() and not rr.start_dir(post.d).exists()


# ---- run 2 of premarket-2026-12-23: the first review of a live story (E-146)

def test_one_paragraph_answered_as_plain_text_is_taken(post):
    read(post, confusions=[{"slide": 2, "line": "Your slice of the company gets smaller.", "why": "?"}])
    post.answer = {"2": {"set": {"copy": "Each old share is a smaller part now."}}}
    assert rr.after_failure(SLUG, "review")["retry"] and words(post)[1]["copy"] == ["Each old share is a smaller part now."]


def test_the_good_field_of_a_refused_second_answer_is_kept(post):
    read(post, confusions=[{"slide": 2, "line": "Your slice of the company gets smaller.", "why": "?"}])
    post.answer = {"2": {"set": {"copy": ["Each old share is a smaller part now."], "dek": "For Capri shareholders, new shares were sold at ₹999."}}}
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and words(post)[1]["copy"] == ["Each old share is a smaller part now."] and "₹999" not in words(post)[1]["dek"]


def test_a_reader_line_that_stays_does_not_stop_the_second_look(post):
    """Archit's rule lets such a post finish as needs-repair; without the second look the review was for older slides and it could not"""
    read(post, confusions=[{"slide": 2, "line": "Your slice of the company gets smaller.", "why": "?"},
                           {"slide": 3, "line": "Your slice of the company gets smaller.", "why": "?"}])
    post.answer = {"2": {"set": {"copy": ["Each old share is a smaller part now."]}}, "3": {"set": {"copy": ["Shares fell 44%."]}}}
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and [f["slide"] for f in got["left"]] == [3]
    assert rr.blocking([{"what": "reader: “x” — ?"}, {"what": "desk: remove it"}]) == [{"what": "desk: remove it"}]


# ---- a refused loop left open by an earlier request (test 19's second try, 2026-12-23)

def refused_loop(cover, monkeypatch, *more):
    (cover.p / "poster.json").write_text(json.dumps({"motion": {"action": "chips slide", "review": "fail: the chips smear"}}))
    fail(cover, "Cover motion reviewed · fail: the chips smear", *more)
    monkeypatch.setenv("REQ", "build-2")


def test_a_new_request_takes_the_refused_loop_again_instead_of_holding_the_review_forever(cover, monkeypatch):
    refused_loop(cover, monkeypatch)
    assert rr.loop_again(SLUG, cover.d) == "a new take of the refused loop"
    motion = json.loads((cover.p / "poster.json").read_text())["motion"]
    assert motion["avoid"] == "the chips smear" and "review" not in motion and cover.ran == [("poster.py", "loop")] and cover.renders == 1
    assert "review" not in rr.current(cover.d)["stages"]                                    # the review's round is still to come
    refused_loop(cover, monkeypatch)
    assert rr.loop_again(SLUG, cover.d) == "" and len(cover.ran) == 1                      # one take a request


def test_a_take_whose_run_died_before_the_render_is_finished_not_bought_again(cover, monkeypatch):
    refused_loop(cover, monkeypatch)
    monkeypatch.setattr(rr, "render", lambda slug: (_ for _ in ()).throw(Died()))
    with pytest.raises(Died):
        rr.loop_again(SLUG, cover.d)
    prompt = (cover.p / "poster.json").read_text()
    monkeypatch.setattr(rr, "render", lambda slug: [])
    assert rr.loop_again(SLUG, cover.d) and (cover.p / "poster.json").read_text() == prompt     # the same request: its receipt answers


def test_other_open_gates_or_this_requests_own_round_leave_the_loop_alone(cover, monkeypatch):
    refused_loop(cover, monkeypatch, "Hard words · slide 2: allotting")
    assert rr.loop_again(SLUG, cover.d) == ""
    refused_loop(cover, monkeypatch)
    rr.save(cover.d, "review", {"status": "done", "left": []})
    assert rr.loop_again(SLUG, cover.d) == "" and not cover.ran


# ---- run 7 of premarket-2026-12-23: slide 7's rewrite was right and five words too long (E-162)

def test_a_rewrite_that_is_only_too_long_gets_a_third_short_try(post, monkeypatch):
    desk(post, "Say plainly what a share sale does.")
    long = {"2": {"set": {"copy": ["Each old share is a smaller part of the company now " * 6 + "."]}}}
    tries(post, monkeypatch, long, long, {"2": {"set": {"copy": ["Each old share is a smaller part now."]}}})
    import slide_build as sb
    monkeypatch.setattr(rr, "complaints", lambda spec, n, pack: {
        "long": f"{sb.visible_words(x)} words on the slide (≤ 38)" for x in [spec["slides"][n - 1]] if sb.visible_words(x) > 38})
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and len(post.asked) == 3 and '"words_for_may_change"' in post.asked[2]
    assert words(post)[1]["copy"] == ["Each old share is a smaller part now."]


def test_a_rewrite_a_few_words_too_long_is_cut_by_code(post, monkeypatch):
    desk(post, "Say plainly what a share sale does.")
    tries(post, monkeypatch, {"2": {"set": {"copy": ["Each old share is a smaller part of the company now. Holders own less of every later rupee of profit the company makes."]}}})
    import slide_build as sb
    monkeypatch.setattr(rr, "complaints", lambda spec, n, pack: {
        "long": f"{sb.visible_words(x)} words on the slide (≤ 38)" for x in [spec["slides"][n - 1]] if sb.visible_words(x) > 30})
    monkeypatch.setattr(sb, "copy_limit", lambda s: 30)
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and len(post.asked) == 1
    assert words(post)[1]["copy"] == ["Each old share is a smaller part of the company now."]


def test_the_desks_wording_and_the_readers_repeat_are_one_ask(post):
    read(post, repeats=[{"slides": [2, 3], "figure": "₹800", "why": "twice"}],
         desk={"verdict": "FIX", "voice": "PASS", "figures": [], "fixes": [{"slide": 2, "change": "Set the headline to 'Shares sold at ₹800'."}]})
    spec = json.loads((post.d / "carousel.json").read_text())
    found = rr.review_findings(post.d, spec)
    at = [f for f in found if "told twice" in f["what"]]
    assert at and [("say it without 800" in f["what"]) for f in found if f["what"].startswith("desk: Set")] == [at[0]["slide"] == 2]


def test_a_take_too_small_to_see_asks_for_a_bigger_action(cover):
    """test 20: told only "too small", the second kite take came back as small (E-163)"""
    rr.new_take(cover.p, "slide 1: the action was too small to see on a phone")
    m = json.loads((cover.p / "poster.json").read_text())["motion"]
    assert m["action"].startswith("pages turn. ") and rr.WIDER in m["action"] and cover.ran == [("poster.py", "loop")]
    rr.new_take(cover.p, "the action was too small to see on a phone")
    assert json.loads((cover.p / "poster.json").read_text())["motion"]["action"].count(rr.WIDER) == 1



def test_a_take_whose_motion_died_out_asks_for_motion_in_every_frame(cover):
    """test 21, fifth try: light over a wafer moved in 61 % of the frames against 80 % (E-195)"""
    rr.new_take(cover.p, "moves the whole loop · 61% of frames show visible motion · want ≥ 80% — the action dies out or is too small")
    m = json.loads((cover.p / "poster.json").read_text())["motion"]
    assert rr.STEADY in m["action"] and rr.WIDER in m["action"]
    rr.new_take(cover.p, "the action dies out")
    assert json.loads((cover.p / "poster.json").read_text())["motion"]["action"].count(rr.STEADY) == 1

# ---- run 8 of premarket-2026-12-23: one heading without a name took back the repairs of five other slides (E-164)

def test_a_heading_that_lost_its_name_is_refused_before_the_render_and_asked_again(post, monkeypatch):
    desk(post, "Change the headline to say what a share sale does.")
    bad, good = {"2": {"set": {"heading": "Costs can go up for companies"}}}, {"2": {"set": {"heading": "Brent can lift company costs"}}}
    tries(post, monkeypatch, bad, bad, good)
    monkeypatch.setattr(rr, "complaints", lambda *a: {})
    cj = json.loads((post.d / "carousel.json").read_text())
    cj["slides"][1]["heading"] = "Brent lifts company costs"             # no figure to lose: only the name
    (post.d / "carousel.json").write_text(json.dumps(cj))
    read(post, desk={"verdict": "FIX", "voice": "PASS", "figures": [], "fixes": [{"slide": 2, "change": "Change the headline to say what a share sale does."}]})
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and len(post.asked) == 3 and "names nothing a reader can check" in post.asked[1]
    assert words(post)[1]["heading"] == "Brent can lift company costs"


def test_the_two_follow_calls_are_not_a_repeat():
    import cold_read
    rows = [{"slides": [3, 8], "figure": "Follow The Rupee Magazine"}, {"slides": [2, 7], "figure": "Brent above $91"}]
    assert cold_read.told_twice({"repeats": rows}) == rows[1:]


# ---- run 9 of premarket-2026-12-23: the desk's quoted wording printed the figure the reader wanted gone (E-166)

def test_the_desks_quote_loses_the_figure_that_has_to_go():
    said = rr.own_words("Change the headline to 'Brent above $91 puts costs in focus'. Change the second to 'Watch fuel costs at transport "
                        "companies.' It claims oil 'stayed' above $91.", {"91"})
    assert said.startswith("Change the headline to [your own words, without 91]. Change the second to 'Watch fuel costs")


def test_only_the_gift_sentence_of_a_paragraph_goes():
    one = ["Brent rose for the fifth session. GIFT Nifty was at 25,478.00."]
    assert rr.without_gift(one) == ["Brent rose for the fifth session."] and rr.without_gift(["a. b."]) == ["a. b."]


def test_a_refusal_names_every_fault_and_the_ask_names_the_figure(post, monkeypatch):
    spec = json.loads((post.d / "carousel.json").read_text())
    n, s = 2, spec["slides"][1]
    s["heading"] = "Shares sold at ₹800"
    found = [rr.finding("copy", "₹800 is told twice", n, {"800"})]
    assert '"must_not_print"' in rr.request(spec, {n: found}, {})
    monkeypatch.setattr(rr, "complaints", lambda sp, k, pack, seen=[]: {"long": "40 words on the slide (≤ 38)"} if seen or seen.append(1) else {})
    _, why = rr.one_answer(spec, n, found, {"copy": ["New shares make each old one a smaller part."]}, {}, None)
    assert "40 words" in why and "still there: 800" in why


# ---- run 10 of premarket-2026-12-23: slide 7's answers were 39 and 50 words where 38 fit (E-168)

def test_every_field_gets_its_own_number_and_they_fit_together():
    assert rr.word_limits(27, ["heading", "bullets"], "bullets", 3) == {"heading": 8, "bullets": "3 entries, each at most 5 words"}
    assert rr.word_limits(42, ["dek", "copy"], "copy", 1) == {"dek": 20, "copy": 19}
    assert rr.word_limits(30, ["heading"], "copy", 0) == {"heading": 12}


def test_a_dek_refused_for_room_is_tried_again_after_the_body_got_shorter(monkeypatch):
    said = []

    def one(spec, n, found, patch, pack, cover, theirs=False):
        said.append(*patch)
        return ("", "53 words on the slide (≤ 50)") if said == ["copy", "dek"] else (f"{said[-1]} rewritten", "")
    monkeypatch.setattr(rr, "one_answer", one)
    assert rr.by_field({}, 5, [], {"dek": "x", "copy": ["y"]}, {}, "long") == ("copy rewritten; dek rewritten", "", {})
    assert said == ["copy", "dek", "dek"]


def test_the_cover_may_preview_one_body_slide():
    import cold_read
    rows = [{"slides": [1, 4], "figure": "0.38%"}, {"slides": [1, 4, 6], "figure": "0.38%"}, {"slides": [2, 7], "figure": "$91"}]
    assert cold_read.told_twice({"repeats": rows}) == rows[1:]


# ---- run 11 of premarket-2026-12-23: a phrase check after the render took back six accepted slides (E-173)

def test_one_slides_fault_after_the_render_costs_only_that_slide(post, monkeypatch):
    read(post, desk={"verdict": "FIX", "voice": "PASS", "figures": [], "fixes": [{"slide": 2, "change": "Say it plainly."}]},
         confusions=[{"slide": 3, "line": "Your slice of the company gets smaller.", "why": "which slice?"}])
    two, three = words(post)[1]["copy"], ["You own a smaller part now."]
    post.answer = {"2": {"set": {"copy": ["Each old share is a smaller part now."]}}, "3": {"set": {"copy": three}}}

    def render(slug):
        bad = words(post)[1]["copy"] != two
        (post.d / "audit.txt").write_text("FAIL\n✗ Text fits its box · 2 “Each old” · want inside slide 3\n" if bad else "PASS\n")
        return ["✗ Text fits its box"] if bad else []
    monkeypatch.setattr(rr, "render", render)
    got = rr.after_failure(SLUG, "review")
    assert words(post)[1]["copy"] == two and words(post)[2]["copy"] == three
    assert got["fixed"] == ["slide 3: copy rewritten"] and not got["retry"]
    assert "it opened: ✗ Text fits its box" in got["left"][0]["what"] and got["left"][0]["slide"] == 2


def test_a_newspapers_phrase_is_refused_before_the_render(monkeypatch):
    import voice
    monkeypatch.setattr(voice, "corpus", lambda: {"p1": voice.words("Shares listed on the National Stock Exchange fell. Traders brace for rough weather ahead")})
    s = lambda t: {"slides": [{}, {"block": "para", "heading": "Nifty 50 fell", "copy": [t]}, {}]}  # noqa: E731
    assert not [x for x in rr.writing(s("Companies listed on the National Stock Exchange count."), 2) if x.startswith("voice")]
    assert [x for x in rr.writing(s("Now traders brace for rough weather."), 2) if x.startswith("voice")]


# ---- run 12 of premarket-2026-12-23: slide 7 asked for more words than fit, slide 2 a model rewriting around code's sentence (E-179)

OIL = {"type": "clip", "layout": "timeline-rail", "block": "bullets", "heading": "Brent above $91 lifts fuel costs", "who": "Indian retail investors",
       "dek": "For Indian retail investors, rising crude brings company costs into focus.", "cite": "F12",
       "fact": "F12 | Brent crude climbed above $91 a barrel on Tue 22 Dec 2026.",
       "bullets": ["Oil prices stayed above $91 a barrel.", "Watch transport and paint company costs.", "Track the next session for oil moves."],
       "lockedCopy": {"heading": "Brent above $91 lifts fuel costs", "dek": "For Indian retail investors, rising crude brings company costs into focus."}}
WANTED = ('desk: Replace the first bullet with "Brent climbed above $91 a barrel on Tuesday." The pack does not support "stayed above". '
          'Replace the second bullet with "Transport firms burn fuel, and paint makers use oil-based materials."')


def test_the_dek_gives_way_when_the_desks_bullets_do_not_fit_beside_it(monkeypatch):
    monkeypatch.setattr(slide_build, "slide_word_limit", lambda s: 38)
    f = rr.finding("copy", WANTED, 7)
    lines, over = rr.asked_lines(OIL, [f])
    assert over > 0 and rr.opened(OIL, [f]) == {"dek"}
    spec = {"slides": [{}] * 6 + [json.loads(json.dumps(OIL)), {}]}
    row = json.loads(rr.request(spec, {7: [f]}, {}).split("Slides to fix:\n")[1].split("\n\nReturn")[0])[0]
    assert row["may_change"] == ["dek", "bullets"] and row["word_limits"]["dek"] + lines <= row["words_for_may_change"]
    assert rr.opened(OIL, [rr.finding("copy", "desk: Replace the first bullet with 'Oil rose on Tuesday.'", 7)]) == set()


def test_a_finding_on_codes_sentence_is_settled_by_code_or_left(monkeypatch):
    s = {"block": "para", "marketMoves": {"GIFT Nifty": {}}, "copy": ["Brent rose.", GIFT.replace(" for these futures", "")]}
    spec, f = {"slides": [{}, s]}, rr.finding("copy", "reader: “GIFT Nifty (overnight Nifty futures) was at …” — whose close?", 2)
    assert rr.code_fixes(spec, [f]) and s["copy"][1] == GIFT and not rr.still_wrong(spec, 2, f)
    assert not rr.code_fixes(spec, [f])


def test_a_paragraph_past_three_lines_is_refused_before_the_render():
    spec = {"slides": [{}, {"block": "para", "heading": "Nifty 50 fell", "copy": ["Brent rose on Tuesday. " * 9]}, {}]}
    assert "paragraph" in rr.writing(spec, 2)


def test_a_refused_dek_the_desk_asked_for_is_asked_once_more_and_never_called_repaired(post, monkeypatch):
    desk(post, "Replace the dek with 'For Capri shareholders, the shares went at ₹220 apiece on Monday.'")
    half = {"2": {"set": {"dek": "For Capri shareholders, a sale took place.", "copy": ["Each old share is a smaller part now."]}}}
    tries(post, monkeypatch, half, half, half)
    r = rr.after_failure(SLUG, "review")
    assert not r["retry"] and r["left"][0]["slide"] == 2 and len(post.asked) == 3
    assert words(post)[1]["copy"] == ["Each old share is a smaller part now."] and post.composed == [[2]]
    (post.d / ".repair-round.json").unlink()
    good = {"2": {"set": {"dek": "Capri shareholders: The shares went at ₹220 apiece."}}}
    desk(post, "Replace the dek with 'For Capri shareholders, the shares went at ₹220 apiece on Monday.'")
    monkeypatch.setenv("REQ", "build-9")
    more = {"2": {"set": {**half["2"]["set"], "copy": ["Every old share is a smaller part now."]}}}
    tries(post, monkeypatch, more, more, good)
    rr.after_failure(SLUG, "review")
    assert words(post)[1]["dek"] == "For Capri shareholders, the shares went at ₹220 apiece."


# ---- run 13 of premarket-2026-12-23: the second review asked again for what our own rules refuse (E-181)

def test_a_full_name_the_desk_gives_goes_on_every_slide_that_shortens_it(post):
    spec = {"slides": [{"type": "cover"}, slide(heading="Capri Global raises ₹3,500 crore", who="Capri Global shareholders", dek="Capri Global shareholders own a smaller part.",
                                                lockedCopy={"heading": "Capri Global raises ₹3,500 crore"}),
                       slide(heading="Capri Global Capital sold shares", dek="x", copy=["y"]), {"type": "end"}]}
    f = rr.finding("copy", 'desk: Use the full name "Capri Global Capital" in the headline here, and on slide 2.', 3)
    assert rr.code_fixes(spec, [f]) == {2: "the full name Capri Global Capital"}
    s = spec["slides"][1]
    assert s["heading"] == s["lockedCopy"]["heading"] == "Capri Global Capital raises ₹3,500 crore" and s["who"] == "Capri Global Capital shareholders"
    assert not rr.still_wrong(spec, 3, f)


def test_both_reviews_know_the_rules_their_wording_meets():
    import cold_read
    import recheck
    for text in (cold_read.DESK, recheck.DESK):
        flat = " ".join(text.split())
        assert all(x in flat for x in ("a headline holds a name or a figure", "do not ask to reword or delete it", "check its figures", "word limit"))


# ---- run 14 of premarket-2026-12-23: the body the desk asked to replace was skipped (E-183)

BODY_ASK = "Replace the body, which repeats the dek, with: 'Each old share is a smaller part now.'"


def test_the_first_answers_other_fields_come_with_the_second(post, monkeypatch):
    desk(post, BODY_ASK + " Say the dek more plainly.")
    first = {"2": {"set": {"dek": "New shares went at ₹220 apiece, and ₹99 more.", "copy": ["Each old share is a smaller part now."]}}}
    tries(post, monkeypatch, first, {"2": {"set": {"dek": "For Capri shareholders, new shares went at ₹220 apiece."}}})
    r = rr.after_failure(SLUG, "review")
    s = words(post)[1]
    assert r["retry"] and s["copy"] == ["Each old share is a smaller part now."] and s["dek"].endswith("went at ₹220 apiece.")


def test_a_body_the_desk_asked_to_replace_and_nobody_did_is_not_repaired(post, monkeypatch):
    desk(post, BODY_ASK + " Say the dek more plainly.")
    only = {"2": {"set": {"dek": "For Capri shareholders, new shares went at ₹220 apiece."}}}
    tries(post, monkeypatch, only, only, only)
    r = rr.after_failure(SLUG, "review")
    assert not r["retry"] and "the body still has the old words" in r["left"][0]["what"]
    assert words(post)[1]["dek"] == only["2"]["set"]["dek"]


# ---- the review's own finished words, printed by code (E-195)

@pytest.fixture
def own(monkeypatch):
    import reviewer_words
    monkeypatch.setattr(reviewer_words, "on", lambda slug: True)


def finished(post, kind="fixes", score=3, **words_):
    entry = {"slide": 2, "change": "say it in these words", "set": words_}
    d = {"verdict": "FIX" if kind == "fixes" else "PASS", "voice": "PASS", "fixes": [], "figures": [], kind: [entry]}
    read(post, score=score, confusions=[{"slide": 2, "line": "Your slice", "why": "what slice?"}], desk=d)


@pytest.mark.parametrize("kind", ["fixes", "clearer"])
def test_the_reviews_finished_words_are_printed_without_a_model(post, own, kind):
    finished(post, kind, body=["Each old share is a smaller part of the company now."])
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and not got["left"] and not post.asked and post.composed == [[2]]
    assert words(post)[1]["copy"] == ["Each old share is a smaller part of the company now."]


def test_finished_words_may_use_another_confirmed_fact(post, own):
    """midday-2026-12-19-v2, test 52 (E-305): "It closed at ₹349.80 on 18 December" on a slide that cites the 52-week low"""
    facts = json.loads((post.d / "facts.json").read_text())["facts"]
    more = {"id": "F06", "text": "Capri Global shares closed at ₹349.80 on 18 December 2026.", "status": "OK"}
    line = "Each old share is a smaller part of the company, and it closed at ₹349.80."
    (post.d / "facts.json").write_text(json.dumps({"facts": [*facts, {**more, "status": "HOLD"}]}))
    finished(post, body=[line])
    rr.after_failure(SLUG, "review")
    assert words(post)[1]["copy"] != [line] and post.asked            # an unconfirmed fact stays off the slide


def test_finished_words_put_that_fact_on_the_slides_record(post, own):
    facts = json.loads((post.d / "facts.json").read_text())["facts"]
    more = {"id": "F06", "text": "Capri Global shares closed at ₹349.80 on 18 December 2026.", "status": "OK"}
    line = "Each old share is a smaller part of the company, and it closed at ₹349.80."
    (post.d / "facts.json").write_text(json.dumps({"facts": [*facts, more]}))
    finished(post, body=[line])
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and not post.asked and words(post)[1]["copy"] == [line] and "`F06`" in words(post)[1]["fact"]


def test_finished_words_that_break_a_rule_go_to_the_writer(post, own):
    finished(post, body=["Each old share is now worth ₹999."])
    post.answer = {"2": {"set": {"copy": ["Each old share is a smaller part now."]}}}
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and len(post.asked) == 1 and words(post)[1]["copy"] == ["Each old share is a smaller part now."]


def test_a_second_review_with_finished_words_gets_one_more_round_by_code(post, own):
    finished(post, body=["Each old share is a smaller part of the company now."])
    assert rr.after_failure(SLUG, "review")["retry"]
    finished(post, body=["Each old share is a smaller part of the firm now."], score=4)
    assert rr.second_due(post.d)
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and not post.asked and words(post)[1]["copy"] == ["Each old share is a smaller part of the firm now."]
    finished(post, body=["Every old share is a smaller part of the firm now."])      # as many findings as before: no progress, no third
    assert not rr.second_due(post.d) and not rr.after_failure(SLUG, "review")["retry"]


def one_repeat(post, **kw):
    """the look after it: only a repeated point is open, and its new sentence is written"""
    finished(post, "clearer", body=["Every old share is a smaller part of the firm now."])
    rec = json.loads((post.d / "cold-read.json").read_text())
    rec.update(confusions=[], score=5, repeats=[{"slides": [2, 3], "figure": "Shares get smaller", "why": "said again"}], **kw)
    rec["desk"]["clearer"][0]["slide"] = 3
    (post.d / "cold-read.json").write_text(json.dumps(rec))


def two_rounds(post):
    finished(post, body=["Each old share is a smaller part of the company now."])
    rr.after_failure(SLUG, "review")
    finished(post, body=["Each old share is a smaller part of the firm now."], score=4)
    rr.after_failure(SLUG, "review")


def test_a_look_with_fewer_findings_gets_its_words_printed_too(post, own):
    two_rounds(post)
    one_repeat(post)
    assert rr.second_due(post.d) and rr.after_failure(SLUG, "review")["retry"] and not post.asked
    assert words(post)[2]["copy"] == ["Every old share is a smaller part of the firm now."]


def test_a_slide_two_looks_have_blocked_gets_a_third_only_for_one_point_at_a_passing_score(post, own):
    """the rupee story paid for four looks at slide 7 in one build, each with a new question (E-591)"""
    lines = [["Each old share is a smaller part of the company now."], ["Each old share is a smaller part of the firm now."], ["Every old share is a smaller part of the firm now."]]
    finished(post, body=lines[0])
    assert rr.after_failure(SLUG, "review")["retry"]
    finished(post, body=lines[1])                                       # score 3 again, on the same slide
    assert not rr.second_due(post.d)
    got = rr.after_failure(SLUG, "review")
    assert not got["retry"] and not post.asked and words(post)[1]["copy"] == lines[0]


def test_a_fourth_look_at_one_slide_is_never_bought(post, own):
    two_rounds(post)
    one_repeat(post)                                                    # another slide than the one blocked twice: it goes ahead
    assert rr.second_due(post.d)
    rec = json.loads((post.d / "cold-read.json").read_text())
    rec["repeats"][0]["slides"], rec["desk"]["clearer"][0]["slide"] = [2, 2], 2
    (post.d / "cold-read.json").write_text(json.dumps(rec))
    assert not rr.second_due(post.d)


def test_a_new_request_gives_the_blocked_slide_its_own_first_go(post, own, monkeypatch):
    finished(post, body=["Each old share is a smaller part of the company now."])
    rr.after_failure(SLUG, "review")
    finished(post, body=["Each old share is a smaller part of the firm now."])
    assert not rr.after_failure(SLUG, "review")["retry"]
    monkeypatch.setenv("REQ", "build-2")
    rec = json.loads((post.d / "cold-read.json").read_text())
    (post.d / "cold-read.json").write_text(json.dumps({**rec, "recheck": {"slides": [2]}}))
    assert rr.take_up(post.d) and rr.after_failure(SLUG, "review")["retry"] and not post.asked
    assert words(post)[1]["copy"] == ["Each old share is a smaller part of the firm now."]


def test_a_new_request_takes_up_the_saved_look_instead_of_buying_a_review(post, own, monkeypatch):
    two_rounds(post)
    one_repeat(post, recheck={"slides": [2]})
    monkeypatch.setenv("REQ", "build-2")
    assert rr.take_up(post.d) and rr.after_failure(SLUG, "review")["retry"] and not post.asked
    monkeypatch.setenv("REQ", "build-3")
    (post.d / "out/01.png").write_bytes(b"other slides")
    assert rr.take_up(post.d) == []


def test_no_second_round_without_finished_words_or_with_another_owner(post, own):
    finished(post, body=["Each old share is a smaller part of the company now."])
    rr.after_failure(SLUG, "review")
    desk(post, "say what got smaller")
    assert not rr.second_due(post.d)
    finished(post, body=["Each old share is a smaller part of the firm now."])
    rec = json.loads((post.d / "cold-read.json").read_text())
    rec["motion"] = {"review": "fail: the page tears"}
    (post.d / "cold-read.json").write_text(json.dumps(rec))
    assert not rr.second_due(post.d)


def test_with_the_switch_off_nothing_of_the_review_changes(post, monkeypatch):
    import cold_read
    import recheck
    import reviewer_words
    for text in (cold_read.DESK, recheck.DESK):
        assert reviewer_words.desk(text, SLUG) == text
        monkeypatch.setattr(reviewer_words, "on", lambda slug: True)
        new = reviewer_words.desk(text, SLUG)
        assert '"set"' in new and '"clearer"' in new and "edition day" in new
        monkeypatch.undo()
    assert not reviewer_words.on("premarket-2026-12-23") and reviewer_words.on("midday-2026-12-21-v2")
    assert reviewer_words.pack_head(SLUG) == [] == reviewer_words.pack_words(slide(), SLUG)


def test_with_the_switch_off_finished_words_go_to_the_writer_and_no_second_round_follows(post):
    finished(post, body=["Each old share is a smaller part of the company now."])
    post.answer = {"2": {"set": {"copy": ["Each old share is a smaller part now."]}}}
    assert rr.after_failure(SLUG, "review")["retry"] and len(post.asked) == 1
    finished(post, body=["Each old share is a smaller part of the firm now."])
    assert not rr.second_due(post.d) and not rr.after_failure(SLUG, "review")["retry"]


def test_the_follow_lines_are_no_repeat_in_the_list_of_findings(post, own, monkeypatch, capsys):
    import cold_read
    monkeypatch.setattr(cold_read, "folder", lambda slug: post.d)
    assert not cold_read.save_defects(SLUG, {"repeats": [{"slides": [3, 8], "figure": "Follow The Rupee Magazine for unlock dates", "why": "twice"}]})


def test_the_follow_slides_line_is_changed_where_it_is_printed(post, own):
    s = {"type": "end", "heading": "Follow The Rupee Magazine for deals", "dek": "We track deals.", "cta": "We track deals.", "cite": "F05", "fact": FACT}
    spec = {"slides": [{}, slide(), s]}
    note, why = rr.one_answer(spec, 3, [rr.finding("copy", "desk: replace the dek", 3)], {"dek": "We track who sells new shares, and at what price."}, {}, None)
    assert not why and s["cta"] == s["dek"] == "We track who sells new shares, and at what price."


def test_a_kept_cover_call_counts_as_the_poster_artists_stage(tmp_path, monkeypatch):
    import studio_models
    monkeypatch.setattr(studio_models, "ROOT", tmp_path)
    d = tmp_path / "studio/carousels/p"
    d.mkdir(parents=True)
    assert not studio_models.kept_creative("p")
    (d / ".produce-creative.json").write_text('{"status": "done"}')
    (d / "steps.jsonl").write_text('{"step": "creative", "status": "done", "calls": [{"model": "claude-opus"}]}\n{"step": "render", "status": "done"}\n')
    assert studio_models.kept_creative("p")
    (d / ".produce-creative.json").write_text('{"status": "failed"}')
    assert not studio_models.kept_creative("p")


def test_the_follow_slides_heading_is_changed_where_it_is_printed(post, own):
    s = {"type": "end", "heading": "Follow The Rupee Magazine for deals", "line": "Follow The Rupee Magazine for deals", "dek": "We track deals.",
         "cta": "We track deals.", "cite": "F05", "fact": FACT}
    spec = {"slides": [{}, slide(), s]}
    note, why = rr.one_answer(spec, 3, [rr.finding("copy", "desk: replace the headline", 3)], {"heading": "Follow The Rupee Magazine for share sales"}, {}, None)
    assert not why and s["line"] == s["heading"] == "Follow The Rupee Magazine for share sales"


def test_words_that_never_reach_the_picture_buy_no_second_look(post, own, monkeypatch):
    finished(post, body=["Each old share is a smaller part of the company now."])
    before = (post.d / "carousel.json").read_text()
    monkeypatch.setattr(rr, "nothing_printed", post.nothing_printed)
    got = rr.after_failure(SLUG, "review")
    assert not got["retry"] and not got["fixed"] and "did not reach" in got["left"][0]["what"]
    assert (post.d / "carousel.json").read_text() == before


def test_a_clip_that_passed_is_not_failed_while_it_is_the_same_clip(tmp_path, monkeypatch):
    import cold_read
    (tmp_path / "loop-strip.jpg").write_bytes(b"one")
    (tmp_path / "poster.json").write_text('{"motion": {"action": "water runs"}}')
    monkeypatch.setattr(cold_read, "motion_part", lambda slug: (tmp_path, ""))
    cold_read.save_motion(SLUG, {"review": "pass: water runs"})
    data = {"motion": {"review": "fail: too thin"}}
    cold_read.standing_motion(SLUG, data)
    assert data["motion"]["review"] == "pass: water runs"
    (tmp_path / "loop-strip.jpg").write_bytes(b"two")
    data = {"motion": {"review": "fail: too thin"}}
    cold_read.standing_motion(SLUG, data)
    assert data["motion"]["review"] == "fail: too thin"


def test_the_short_look_records_its_tokens(monkeypatch):
    import recheck
    import step_result
    rows = []
    monkeypatch.setattr(step_result, "record", lambda slug, r: rows.append(r))
    recheck.note(SLUG, "done", {"model": "sonnet", "usage": [{"attempts": [{"tokens": {"total": 9000, "output": 700}, "requests": 2}]}]}, False)
    recheck.note(SLUG, "failed", {}, False, error="no answer")
    assert rows[0].calls[0]["tokens"] == 9000 and rows[0].calls[0]["requests"] == 2 and rows[1].calls[0]["rc"] == 1


# ---- E-201 (premarket-2026-12-24, 7:00 post): one desk fix with two orders in it, and a request that goes on from what is left

def bought(post, *nums):
    spec = json.loads((post.d / "carousel.json").read_text())
    for n in nums:
        spec["slides"][n - 1]["seedreamAssets"] = [f"studio/carousels/{post.d.name}/assets/seedream/s{n}.png"]
    (post.d / "carousel.json").write_text(json.dumps(spec))
    return spec


def test_a_picture_order_and_a_words_order_in_one_fix_are_two(post):
    spec = bought(post, 2, 3)
    assert rr.desk_orders(post.d, spec, 2, "Regenerate the picture with no lettering on the building, removing 'FEDERAL BANAL BANK'. "
                          "Replace the body with: 'Markets put 85% odds on a hike.'") == [
        ("picture", "Regenerate the picture with no lettering on the building, removing 'FEDERAL BANAL BANK'."),
        ("copy", "Replace the body with: 'Markets put 85% odds on a hike.'")]
    assert rr.desk_orders(post.d, spec, 3, "Recompose the picture so the whole mitt shows, inside the picture band. Keep the follow footer.") == [
        ("picture", "Recompose the picture so the whole mitt shows, inside the picture band. Keep the follow footer.")]
    assert rr.desk_orders(post.d, spec, 2, "Change the dek to match the picture.") == [("copy", "Change the dek to match the picture.")]


def stopped(post, monkeypatch, **row):
    """a post whose last request repaired slide 2 and left slide 3's picture, its review bound to the exports from before"""
    import cold_read
    import recheck
    (post.d / "out/02.png").write_bytes(b"old two")
    bought(post, 3)
    monkeypatch.setattr(cold_read, "exports", lambda d: sorted((d / "out").glob("*.png")))
    seen = rr.exported(post.d)
    order = "Regenerate the picture with no lettering on the building."
    (post.d / "cold-read.json").write_text(json.dumps({"export": recheck.combined_hash(seen), "confusions": [], "repeats": [], "desk": {
        "verdict": "FIX", "voice": "PASS", "fixes": [{"slide": 2, "change": "Replace the dek with 'A'."}, {"slide": 3, "change": order}]}}))
    (post.d / "out/02.png").write_bytes(b"new two")
    (post.d / "audit.txt").write_text(CLEAN)
    rr.paid_calls.write_json(rr.state_file(post.d), {"req": "build-0", "asked": True, "bought": [], "stages": {"review": {
        "status": "done", "retry": False, "fixed": ["slide 2: dek rewritten"], "seen": seen, "pictures": [],
        "left": [{"owner": "art or engine", "slide": 3, "what": f"desk: {order}", "drop": []}], **row}}})
    return seen


def test_a_new_request_repairs_what_the_last_round_left(post, monkeypatch):
    seen = stopped(post, monkeypatch)
    drawn = []
    monkeypatch.setattr(rr, "new_picture", lambda slug, n, why: (drawn.append(n), "")[1])
    monkeypatch.setattr(rr, "retire_review", lambda d: False)
    assert rr.carry_on(SLUG, post.d) == ["picture: slide 3: desk: Regenerate the picture with no lettering on the building."]
    got = rr.after_failure(SLUG, "review", post.d)
    assert drawn == [3] and not post.asked and got["retry"] and got["fixed"] == ["slide 3: a new picture"]
    row = rr.current(post.d)["stages"]["review"]
    assert row["seen"] == seen and row["carried"]                   # the second look compares with what the first review saw


@pytest.mark.parametrize("row", [{"carried": True}, {"retry": True}, {"fixed": []},
                                 {"left": [{"owner": "plan", "slide": 2, "what": "desk: another story here", "drop": []}]}])
def test_leftovers_nobody_can_repair_get_the_whole_review(post, monkeypatch, row):
    stopped(post, monkeypatch, **row)
    assert rr.carry_on(SLUG, post.d) == []


def test_slide_3s_brief_leads_with_the_covers_object():
    import slide_fields
    echo = {"element": "the mitt", "s3": "closed on a table"}
    once = slide_fields.echo_art("Tall view of a bank. The picture's main subject is the old thing. No text, no letters, no logos.", echo)
    assert once.startswith("Close view of the mitt: closed on a table.") and "Tall view of a bank." in once and "old thing" not in once
    assert slide_fields.echo_art(once, echo) == once


def test_a_cover_dek_with_room_on_its_other_line_is_laid_out_again_by_code():
    old = ["That was July to September.", "India opens today with the news in hand."]      # premarket-2026-12-24, refused twice, 2 requests
    o = {"claim": {"lines": ["The US economy grew"]}, "dek": {"lines": old}}
    new, why = rr.cover_patch({"fact": ""}, o, {"dek": ["That was July to September.", "India starts trading knowing the US figure."]}, [])
    assert not why and " ".join(new["dek"]) == "That was July to September. India starts trading knowing the US figure."
    assert len(new["dek"]) == 2 and rr.line_max(new["dek"]) <= rr.line_max(old)
    new, why = rr.cover_patch({"fact": ""}, o, {"dek": ["That was July to September.", "India starts trading already knowing the US figure for " + "growth " * 5]}, [])
    assert new is None and "2 line(s) of 40 characters" in why



def test_a_cover_dek_refused_for_a_long_sentence_is_told_its_length_and_gets_the_short_try():
    # gold loans, 27 December: both answers were refused for one long sentence, told as "# words (≤ #)", and the post ended there (E-587)
    long = "RBI is weighing relief for lenders and borrowers because the fall in gold prices hurts what the pledge covers"
    o = {"claim": {"lines": ["Gold loan growth falls"]}, "dek": {"lines": ["RBI is weighing relief for the lenders. Cheaper gold can cover", "less of what the borrowers of gold loan lenders owe."]}}
    new, why = rr.cover_patch({"fact": ""}, o, {"dek": [long[:56].rsplit(" ", 1)[0], long[len(long[:56].rsplit(" ", 1)[0]) + 1:]]}, [])
    assert new is None and "a dek sentence of 19 words (≤ 16" in why
    assert rr.TOO_LONG.search(why)

def test_a_figure_never_ends_a_line_of_the_cover_dek():
    assert rr.refit(["Oil costs ₹5 lakh crore a year"], 2, 20) == ["Oil costs ₹5 lakh", "crore a year"]
    assert rr.refit(["It costs India ₹5 lakh"], 2, 18) == ["It costs", "India ₹5 lakh"]


def test_a_blank_page_is_not_drawn_again(studio):
    """test 37, slide 7: "a printed target sheet, only blank ruled lines" was refused as empty and bought a second time (E-233)"""
    s = {"heading": "Belrise sets an aerospace sales target", "picture": {"kind": "document"}, "art": "A printed target sheet on a desk"}
    got = rr.other_subject(s, "The picture is effectively empty")
    assert "Belrise sets an aerospace sales target" in got and "target sheet" not in got
    assert not rr.other_subject(s, "do not show a pen")
    assert not rr.other_subject({**s, "picture": {"kind": "place"}, "art": "A factory floor"}, "the frame looks empty")


def test_a_repeated_idea_belongs_to_the_slide_whose_new_words_drop_it():
    """test 38: "holding company of AE Group" on slides 2 and 3 was slide 3's to fix, while the review had written slide 2 without it (E-235)"""
    s = {"block": "rows", "heading": "Cash behind the move", "dek": "This cash buys the holding company that sits above AE Group.", "rows": []}
    told = "holding company of AE Group"
    assert rr.leaves_out(s, {"dek": "This cash would buy into AE Group, a Spanish parts maker."}, told)
    assert not rr.leaves_out(s, {"heading": "New"}, told) and not rr.leaves_out(s, None, told)


def test_a_follow_line_nobody_follows_becomes_the_plain_one():
    s = {"follow": "Follow The Rupee Magazine for how aircraft orders become sales."}
    f = rr.finding("copy", "reader: “Follow The Rupee Magazine for how aircraft orders become sales.” — a jump", 3)
    assert not rr.plain_follow(s, [rr.finding("copy", "reader: “Belrise signs” — who?", 3)], "evening-2026-12-21-v3")
    assert rr.plain_follow(s, [f], "evening-2026-12-21-v3") and s["follow"] == "Follow The Rupee Magazine"
    assert not rr.plain_follow(s, [f], "evening-2026-12-21-v3")


def test_a_cover_line_may_use_the_width_its_block_has():
    """test 51's review (E-303): the clear line was one character over the old one's and refused; the block had room for it"""
    o = {"claim": {"lines": ["Manappuram", "Finance lends", "against a *moving*", "gold price"], "w": 960, "size": 96}}
    new = {"claim": ["Manappuram", "Finance lends", "against *gold*", "whose price moves"]}
    assert rr.cover_patch({"fact": ""}, o, new, [])[0] == new
    assert "17 characters" in rr.cover_patch({"fact": ""}, o, {"claim": ["Manappuram", "Finance lends", "against *gold*", "whose price keeps moving"]}, [])[1]
    o["claim"].pop("w")
    assert "16 characters" in rr.cover_patch({"fact": ""}, o, new, [])[1]


@pytest.mark.parametrize("line,fact,stays", [
    ("Capri Global sold the shares at ₹220 each.", "F05", True),              # the desk's own line keeps a confirmed figure
    ("Capri Global sold the shares to big funds.", "F05", False),             # its line drops the figure: it still has to go
    ("Capri Global sold the shares at ₹220 each.", "none", False)])           # no fact holds it: its line cannot save it
def test_a_figure_the_desk_keeps_in_its_own_line_is_not_ordered_out(post, line, fact, stays):
    read(post, desk={"verdict": "FIX", "voice": "PASS", "fixes": [{"slide": 2, "change": "Say what ₹220 is.", "set": {"dek": line}}],
                     "figures": [{"slide": 2, "figure": "₹220", "fact": fact, "ok": False}]})
    spec = json.loads((post.d / "carousel.json").read_text())
    got = [f for f in rr.review_findings(post.d, spec) if f["slide"] == 2]
    assert any("Say what" in f["what"] for f in got)                          # the slide keeps a finding either way
    assert any("no confirmed fact" in f["what"] for f in got) is not stays


def dancer():
    return {"claim": {"lines": ["Nifty slips,", "Belrise *jumps*", "by 15.6%."], "x": 60, "y": 222, "w": 800, "size": 96},
            "dek": {"lines": ["Nifty lost 0.65% from open to close.", "Belrise had its best day since listing."], "x": 60, "y": 1130, "w": 900, "size": 44}}


ORDER = "desk: In the cover headline and note, name the company in full: Belrise Industries, replacing the short Belrise."


def test_code_writes_the_full_name_on_the_cover_and_measures_the_line():
    """test 56, slide 1 of postmarket-2026-12-21-v2: the model's line was refused for 50 characters where the frame has room (E-309)"""
    o, pack = dancer(), {"F03": {"text": "Belrise Industries closed up 15.6%."}}
    got = rr.cover_full_name(o, [rr.finding("copy", ORDER, 1)], pack)
    assert got["claim"] == ["Nifty slips,", "Belrise Industries", "*jumps* by 15.6%."]
    assert got["dek"] == ["Nifty lost 0.65% from open to close.", "Belrise Industries had its best day since listing."]
    block = rr.seat(o["dek"], "dek", got["dek"])
    assert block["w"] <= 960 and 40 <= block["size"] < 44


@pytest.mark.parametrize("order,fact", [
    (ORDER, "Belrise closed up 15.6%."),                                                      # no fact holds the full name
    (ORDER, "Belrise Industries closed up 15.6%, Belrise Holdings owns 60%."),                # two companies start with this word
    ("desk: Say what Belrise Industries did.", "Belrise Industries closed up 15.6%.")])        # nobody asked for the full name
def test_code_leaves_a_name_it_cannot_be_sure_of(order, fact):
    assert rr.cover_full_name(dancer(), [rr.finding("copy", order, 1)], {"F03": {"text": fact}}) == {}


def test_a_cover_line_too_wide_for_the_frame_is_still_refused():
    assert rr.seat(dancer()["claim"], "claim", ["Nifty slips while Belrise Industries climbs", "by", "15.6% on the day it bought a Spanish company"]) is None


def test_a_period_in_plain_months_is_no_lost_figure():
    """test 54, slide 7 of midday-2026-12-17-v2: the reader asked what Q3 FY27 is, and its plain words were refused (E-309)"""
    import repair
    old = "In Q3 FY27, lenders may grow 3% more slowly."
    assert repair.lost_figures(old, "Lenders may grow 3% more slowly in October to December.") == set()
    assert repair.lost_figures(old, "Lenders may grow 3% more slowly in July to September.") == {"27"}     # another quarter
    assert repair.lost_figures(old, "Lenders may grow more slowly in October to December.") == {"3"}
    assert repair.lost_figures("H2 FY27 costs are 27% higher", "Costs are higher in October to March") == {"27"}


def test_a_post_with_one_round_behind_it_is_taken_up_too_and_the_rest_gets_one_words_call(post, own, monkeypatch):
    """gold loans: the last line was written, refused by a rule fixed since, and no later request printed it (E-340)"""
    finished(post, body=["Each old share is a smaller part of the company now."])
    rr.after_failure(SLUG, "review")
    finished(post, body=["Each old share is a smaller part of the firm now."])
    rec = json.loads((post.d / "cold-read.json").read_text())
    rec["confusions"] = [*(rec.get("confusions") or []), {"slide": 3, "line": words(post)[2]["dek"], "why": "the term is not explained"}]
    (post.d / "cold-read.json").write_text(json.dumps({**rec, "recheck": {"slides": [2]}}))
    monkeypatch.setenv("REQ", "build-2")
    before = len(post.asked)
    post.answer = {"3": {"set": {"dek": "For Capri shareholders, the price of each new share was ₹220."}}}
    assert rr.take_up(post.d)
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and words(post)[1]["copy"] == ["Each old share is a smaller part of the firm now."]
    assert len(post.asked) == before + 1


def test_the_follow_slide_takes_whole_sentences_that_fit():
    """25 words on a slide of 24 took the round's other repairs back too (midday-2026-12-20-v2, E-341)"""
    end = {"type": "end", "line": "Follow The Rupee Magazine as we track drugmakers' deals."}
    said = "Indian pharma investors can watch for clearance from Brazil's antitrust body. Lupin Ltd awaits that approval."
    assert rr.on_follow_slide(end, said) == "Indian pharma investors can watch for clearance from Brazil's antitrust body."
    assert rr.on_follow_slide(end, "Bond buyers can watch the next auction. It is near.") == "Bond buyers can watch the next auction. It is near."
    long = "One sentence that is far too long for the slide stays as it is because cutting it in the middle would print half a thought to readers."
    assert rr.on_follow_slide(end, long) == long


@pytest.mark.parametrize("headline, lines", [
    ("Lupin Ltd agrees $40 million Brazil unit sale", ["Lupin Ltd agrees", "$40 million", "Brazil unit *sale*"]),
    ("Lupin Ltd agrees to leave Brazil", None),                                       # the accent word is gone: the words call decides
    ("Lupin Ltd agrees a sale of its whole Brazilian medicines manufacturing and distribution subsidiary there", None),       # no room
])
def test_the_reviews_own_headline_is_set_in_the_covers_seat(tmp_path, headline, lines):
    (tmp_path / "cold-read.json").write_text(json.dumps({"desk": {"clearer": [{"slide": 1, "set": {"headline": headline}}]}}))
    o = {"claim": {"lines": ["Lupin Ltd agrees", "$40 million", "Brazil *sale*"], "x": 60, "y": 222, "w": 960, "size": 96},
         "dek": {"lines": ["Part is paid upfront."], "x": 60, "y": 546, "w": 960, "size": 44}}
    got = rr.cover_own_words(tmp_path, o)
    assert (" ".join(got["claim"]) == " ".join(lines)) if lines else got == {}


def test_a_finished_post_asks_for_its_open_lines_once_and_again_only_after_a_change(post, own, monkeypatch):
    """gold loans ended with one unclear cover line the review wrote no words for; no later request asked anybody (E-344)"""
    import recheck
    finished(post, body=["Each old share is a smaller part of the company now."])
    rr.after_failure(SLUG, "review")
    now = lambda: recheck.combined_hash(rr.exported(post.d))  # noqa: E731
    rec = json.loads((post.d / "cold-read.json").read_text())
    rec["desk"].update(clearer=[], fixes=[])
    rec["confusions"] = [{"slide": 3, "line": words(post)[2]["dek"], "why": "the term is not explained"}]
    (post.d / "cold-read.json").write_text(json.dumps({**rec, "repeats": [], "export": now()}))
    monkeypatch.setenv("REQ", "build-2")
    before = len(post.asked)
    post.answer = {"3": {"set": {"dek": "For Capri shareholders, the price of each new share was ₹220."}}}
    saved = rr.state_file(post.d).read_text()
    assert rr.take_up(post.d)
    got = rr.after_failure(SLUG, "review")
    assert got["retry"] and len(post.asked) == before + 1, got
    rr.state_file(post.d).write_text(saved)                         # it changed nothing: the same lines are open for the next request
    (post.d / "cold-read.json").write_text(json.dumps({**rec, "repeats": [], "export": now()}))
    monkeypatch.setenv("REQ", "build-3")
    assert rr.take_up(post.d) == [] and len(post.asked) == before + 1
    monkeypatch.setattr(rr, "REWRITES", rr.REWRITES[:1])            # the engine that writes them is another one now
    assert rr.take_up(post.d)


def test_a_dek_is_never_set_off_the_type_ladder():
    """41 px printed well and "Type ladder" took the whole repair back (midday-2026-12-17-v2, E-343)"""
    import cover_quality
    dek = {"x": 60, "y": 613, "w": 960, "size": 44, "lines": ["JPMorgan lowered Manappuram Finance's", "rating, a downgrade from Overweight."]}
    assert rr.seat(dek, "dek", ["JPMorgan lowered its view of Manappuram Finance, no longer expecting it to beat its peers."]) is None
    for said in ("JPMorgan no longer expects Manappuram Finance to beat its peers.", "Capri Global sold its new shares at ₹220 apiece to a few big investors."):
        got = rr.seat(dek, "dek", [said])
        assert got and " ".join(got["lines"]) == said and not cover_quality.ladder("c", {"dek": {**dek, **got}})
        assert rr.seat({**dek, **got}, "dek", [said])["size"] >= 42


def test_new_cover_words_get_the_first_cut_of_the_clip_again(tmp_path, monkeypatch):
    """the second cut was chosen for the old words; over the new ones it let the earring cover a word the first cut clears (E-345)"""
    (tmp_path / "poster.json").write_text(json.dumps({"motion": {"action": "the cushion swells", "cut": 1, "review": "pass", "refusals": ["over the dek"]}}))
    ran = []
    monkeypatch.setattr(rr, "run_engine", lambda *a: ran.append(a) or "")
    monkeypatch.setattr(rr, "clip_is_paid", lambda p: True)
    assert rr.rebuild_cover("x", tmp_path, "c", True) == "" and ran[-1][:2] == ("poster.py", "loop")
    assert json.loads((tmp_path / "poster.json").read_text())["motion"] == {"action": "the cushion swells", "refusals": ["over the dek"]}


def test_words_cut_back_to_the_old_ones_are_no_repair(post, own):
    """the review's explanation was cut off again to fit, reported as rewritten, and two looks were paid on the same slide (E-346)"""
    old = words(post)[1]["copy"]
    finished(post, body=[old[0] + " " + " ".join(["It is explained here", *["in very many more words"] * 9, "than the slide holds."])])
    got = rr.after_failure(SLUG, "review")
    assert words(post)[1]["copy"] == old and not any(x.startswith("slide 2: copy rewritten in the review") for x in got["fixed"])
    assert post.asked                                               # the writer is asked for words that fit instead


def test_a_table_entry_in_words_can_be_said_more_clearly_and_a_figure_stays_the_facts():
    """"Shares in index" stood through six looks: the clearer entry was dropped without a word (midday-2026-12-19-v2, E-346)"""
    s = {"block": "rows", "rows": [{"name": "Trigger", "value": "Shares in index", "tone": "flat"}, {"name": "Gold", "value": "₹1,26,494"}]}
    new = [{"name": "Trigger", "value": "Stock joining FTSE indices"}, {"name": "Gold price", "value": "higher"}]
    clean, why = repair.check_patch(s, {"rows": new}, [])
    assert not why and clean["rows"] == [{"name": "Trigger", "value": "Stock joining FTSE indices", "tone": "flat"}, {"name": "Gold price", "value": "₹1,26,494"}]
    assert repair.check_patch(s, {"rows": [{"name": "Trigger", "value": "up 40% soon"}, new[1]]}, [])[0]["rows"][0]["value"] == "Shares in index"


def test_a_line_that_failed_three_times_is_replaced_and_not_explained_again(post, own):
    """seven definitions of "small investor", eleven looks (midday-2026-12-19-v2, E-347)"""
    line = words(post)[1]["copy"][0]                                # "Your slice of the company gets smaller."
    log = lambda *said: (post.d / "steps.jsonl").write_text("".join(json.dumps(  # noqa: E731
        {"step": "review", "problems": [f"slide 2: ‘{x}’ — what does it mean?"]}, ensure_ascii=False) + "\n" for x in said))
    asked = lambda: next(f for f in rr.review_findings(post.d, json.loads((post.d / "carousel.json").read_text())) if f["slide"] == 2)  # noqa: E731
    rec = lambda: read(post, score=3, confusions=[{"slide": 2, "line": line, "why": "what slice?"}],  # noqa: E731
                       desk={"verdict": "PASS", "fixes": [], "figures": [], "clearer": [{"slide": 2, "set": {"body": ["Your slice is your share of the company."]}}]})
    rec()
    log(line, "Trading opened on Monday.", "The board met in the city.", line)       # other lines of the slide, and the same look twice
    assert not asked().get("worn")
    log("Your slice is a part of the company.", "Each slice of the company shrinks.", line)
    assert asked()["worn"] and "leave out its term" in asked()["what"]
    post.answer = {"2": {"set": {"copy": ["The money goes to the company."]}}}
    rr.after_failure(SLUG, "review")
    assert post.asked and words(post)[1]["copy"] != ["Your slice is your share of the company."]       # not the next explanation


def test_a_sentence_with_a_hole_where_its_figure_was_is_refused():
    """"Nearly small investors together held of Vedanta Aluminium Metal." reached a paid look (midday-2026-12-19-v2, E-349)"""
    fact = ["Nearly 20 lakh small retail shareholders collectively held 11.3% of Vedanta Aluminium Metal, up to ₹2 lakh in value.",
            "The shares rose 4.2% to ₹120.5 on Friday, and Acme raised ₹500 crore from 12 funds."]
    for bad in ("Nearly small investors together held of Vedanta Aluminium Metal.", "The shares rose to on Friday.", "Small investors hold shares up to in value.",
                "Acme raised from funds, and small holders held of Vedanta."):
        assert repair.figure_cut_out(bad, fact), bad
    for good in ("Small shareholders together held a part of Vedanta Aluminium Metal.", "The shares rose on Friday.", "Acme raised money from several funds.",
                 "Nearly 20 lakh small shareholders held 11.3% of it.", "Every small holder owns a slice of the company."):
        assert not repair.figure_cut_out(good, fact), good


def test_the_eighth_definition_proposed_by_the_review_is_not_asked_for_either(post, own):
    """the reader failed a broken line, and the review proposed another explanation of the term three others had failed on (E-349)"""
    old = ["Your slice is a part of the company.", "Each slice of the company shrinks.", "A slice means a part of the company."]
    (post.d / "steps.jsonl").write_text("".join(json.dumps({"step": "review", "problems": [f"slide 2: ‘{x}’ — what?"]}, ensure_ascii=False) + "\n" for x in old))
    spec = json.loads((post.d / "carousel.json").read_text())
    spec["slides"][1]["copy"] = ["Money moves quickly these days."]
    (post.d / "carousel.json").write_text(json.dumps(spec, ensure_ascii=False))
    look = lambda body: read(post, score=3, confusions=[{"slide": 2, "line": "Money moves quickly these days.", "why": "what money?"}],  # noqa: E731
                             desk={"verdict": "FIX", "figures": [], "clearer": [], "fixes": [{"slide": 2, "change": "Explain it.", "set": {"body": [body]}}]})
    asked = lambda: [f for f in rr.review_findings(post.d, spec) if f["slide"] == 2]  # noqa: E731
    look("The money goes to the seller.")
    assert not any(f.get("worn") for f in asked())
    look("Your slice is your part of the company.")
    assert any(f.get("worn") for f in asked()) and not any(f["what"].startswith("desk: ") for f in asked())


def test_a_figure_only_the_headline_prints_stays_there(post, own):
    """the body told the headline again without its 11.3%; asked to "remove 11.3%", the writer took it off the headline (E-375)"""
    spec = json.loads((post.d / "carousel.json").read_text())
    spec["slides"][1].update(heading="Small holders own 11.3% of Acme Steel", dek="They held it at the end of September.", copy=["Small holders own part of Acme Steel."])
    (post.d / "carousel.json").write_text(json.dumps(spec, ensure_ascii=False))
    look = lambda: read(post, score=3, confusions=[], repeats=[{"slides": [2, 2], "figure": "11.3%", "why": "again"}],  # noqa: E731
                        desk={"verdict": "FIX", "figures": [], "clearer": [], "fixes": []})
    look()
    f = [x for x in rr.review_findings(post.d, spec) if x["slide"] == 2]
    assert f and not any(x["drop"] for x in f) and "keep the headline" in f[0]["what"]
    spec["slides"][1]["copy"] = ["Their 11.3% is a small part."]                 # printed twice: one goes
    (post.d / "carousel.json").write_text(json.dumps(spec, ensure_ascii=False))
    look()
    assert any(x.get("once") == ["11.3"] and not x["drop"] for x in rr.review_findings(post.d, spec) if x["slide"] == 2)


def test_a_worn_sentence_goes_when_the_rest_still_stands():
    """code takes it out, no model writes a fourth wording (postmarket-2026-12-16-v2, E-385)"""
    line = "Oil prices and US yields made bonds less attractive."
    s = {"copy": ["On 16 December, India's bond yield rose about 0.02 points to 7.2115%. " + line]}
    worn = [{"what": f"reader: “{line}” — which way? [3 versions of this line failed.]", "worn": True}]
    assert rr.without_worn(s, worn) == ["On 16 December, India's bond yield rose about 0.02 points to 7.2115%."]
    assert not rr.without_worn(s, [{"what": worn[0]["what"]}])                                  # its first or second failure: explained
    assert not rr.without_worn({"copy": [line]}, worn) and not rr.without_worn({"copy": ["Bonds fell that day. " + line]}, worn)
    assert not rr.without_worn({"block": "rows", "rows": [{"name": "a"}]}, worn)


def test_the_reviews_two_sentences_are_one_paragraph():
    """refused for their count, the review's finished words were dropped (midday-2026-12-19-v2, slide 5, E-393)"""
    s = {"type": "clip", "heading": "Small shareholders held 21.9%", "dek": "They are the owners index funds do not count.", "block": "para",
         "copy": ["Face value is each share's fixed base amount."], "fact": "Small shareholders held 21.9% in September.", "who": "shareholders"}
    two = {"copy": ["Small here means a small holding.", "Face value is a fixed amount per share."]}
    spec = lambda: {"slug": "x", "slides": [{"type": "cover"}, json.loads(json.dumps(s)), {"type": "end"}]}  # noqa: E731
    mine, writer = spec(), spec()
    note, why = rr.one_answer(mine, 2, [rr.finding("copy", "desk: replace the body", 2)], two, {}, None, theirs=True)
    assert not why and mine["slides"][1]["copy"] == ["Small here means a small holding. Face value is a fixed amount per share."]
    assert rr.one_answer(writer, 2, [rr.finding("copy", "desk: replace the body", 2)], two, {}, None)[1]        # the writer keeps the strict count


def test_the_desks_own_telling_of_the_move_is_no_next_definition(post, own):
    """three failed lines on bonds, and the desk refused the slide until its cause stood there: its finished body was thrown away and the
    post could never pass (postmarket-2026-12-16-v2, E-394)"""
    old = ["Your slice is a part of the company.", "Each slice of the company shrinks.", "A slice means a part of the company."]
    (post.d / "steps.jsonl").write_text("".join(json.dumps({"step": "review", "problems": [f"slide 2: ‘{x}’ — what?"]}, ensure_ascii=False) + "\n" for x in old))
    spec = json.loads((post.d / "carousel.json").read_text())
    s = spec["slides"][1]
    s["copy"], s["fact"] = ["Your slice of the company shrinks by 4.2%."], "Each holder's slice of the company shrinks by 4.2%."
    look = lambda verdict, body: read(post, score=4, confusions=[{"slide": 2, "line": s["copy"][0], "why": "what?"}],  # noqa: E731
                                      desk={"verdict": verdict, "figures": [], "clearer": [], "fixes": [{"slide": 2, "change": "Say why.", "set": {"body": [body]}}]})
    worn = lambda: any(f.get("worn") for f in rr.review_findings(post.d, spec) if f["slide"] == 2)  # noqa: E731
    look("FIX", "New shares cut each slice of the company by 4.2%.")
    assert not worn()
    look("FIX", "A slice is your part of the company.")                      # a definition again, without the slide's figure
    assert worn()


def test_the_reviews_will_becomes_the_articles_plans_to():
    """"says it will prioritise these" was refused where the source says "plans to", and three paid answers after it were two words too long
    (evening-2026-12-21-v5, slide 7). A promise no word of the source replaces stays refused"""
    fact = "The RBI plans to prioritise VRRs of varying maturities over other tools to manage upcoming CD redemptions, a person familiar with the central bank's thinking said."
    s = {"type": "clip", "heading": "RBI to favour repo loans of different durations", "dek": "Bank funding teams have certificates of deposit coming due.", "block": "para",
         "copy": ["The RBI plans to favour these loans over its other cash tools."], "fact": fact, "who": "bank funding teams"}
    said = {"copy": ["A person familiar with RBI thinking says it will prioritise these over other cash tools."]}
    spec = {"slug": "x", "slides": [{"type": "cover"}, s, {"type": "end"}]}
    note, why = rr.one_answer(spec, 2, [rr.finding("copy", "desk: replace the body", 2)], said, {}, None, theirs=True)
    assert not why and spec["slides"][1]["copy"] == ["A person familiar with RBI thinking says it plans to prioritise these over other cash tools."]


def phonepe():
    o = {"claim": {"lines": ["PhonePe *swings*", "to a ₹201 crore", "net profit"], "x": 60, "w": 800, "size": 96},
         "dek": {"lines": ["It lost ₹1,684 crore a year earlier.", "An IPO could follow in early 2027."], "x": 60, "w": 800, "size": 44}}
    fact = "F01 | PhonePe reported a ₹201 crore net profit in H1FY27 (compare: A loss of ₹1,684 crore a year earlier). | S01 · values 27 ₹1,684 ₹201 · F07 | PhonePe's IPO is likely in early 2027. · values 2027"
    slides = [{"type": "cover", "fact": fact, "cite": "F01"},
              {"type": "clip", "cite": "F01", "block": "rows", "heading": "PhonePe reverses its loss", "rows": [{"name": "Period covered", "value": "April–September 2026"}, {"name": "Loss", "value": "₹1,684 crore"}]},
              {"type": "clip", "cite": "F07", "block": "para", "heading": "PhonePe could list in early 2027", "copy": ["It may list by February 2027."]}, {"type": "end"}]
    return o, {"slug": "x", "slides": slides}


def test_a_cover_takes_the_months_the_review_asks_for():
    """the review asked which months the profit covers. No answer could pass: a new figure was refused in a cover dek, and both answers kept
    the old loss and the old IPO date beside the months, too long for their seat (evening-2026-12-24-v2 ended needs-repair)"""
    o, spec = phonepe()
    answer = {"dek": ["The ₹201 crore profit covers April–September 2026.", "It lost ₹1,684 crore a year earlier, and an IPO could follow in early 2027."]}
    note, why = rr.one_answer(spec, 1, [rr.finding("copy", "desk: say the profit covers April–September 2026", 1)], answer, {}, {"option": o})
    assert not why and rr.said(o["dek"]["lines"]) == "The profit covers April–September 2026. It lost ₹1,684 crore a year earlier."
    assert spec["slides"][0]["fact"].endswith(" 2026")                                         # the render reads the figures there


@pytest.mark.parametrize("dek", [["The profit covers April–September 2025.", "It lost ₹1,684 crore a year earlier."],            # months no slide prints
                                 ["The profit covers April–September 2026.", "It lost ₹1,900 crore a year earlier."],            # a figure no fact has
                                 ["It lost money a year earlier.", "An IPO could follow in early 2027."]])                       # a figure gone, nothing dated
def test_a_covers_other_figures_stay_locked(dek):
    o, spec = phonepe()
    before = json.dumps(o)
    assert rr.one_answer(spec, 1, [rr.finding("copy", "desk: say which months", 1)], {"dek": dek}, {}, {"option": o})[1] and json.dumps(o) == before


def test_a_figure_only_the_cover_tells_is_not_cut_to_make_room():
    o, spec = phonepe()
    spec["slides"][2] = {"type": "clip", "cite": "F07", "block": "para", "heading": "PhonePe could list soon", "copy": ["It may list."]}        # 2027 stands nowhere else
    answer = {"dek": ["The ₹201 crore profit covers April–September 2026.", "It lost ₹1,684 crore a year earlier, and an IPO could follow in early 2027."]}
    assert not rr.one_answer(spec, 1, [rr.finding("copy", "desk: say which months", 1)], answer, {}, {"option": o})[1]
    assert rr.said(o["dek"]["lines"]) == "The profit covers April–September 2026. An IPO could follow in early 2027."            # slide 2 has the loss
