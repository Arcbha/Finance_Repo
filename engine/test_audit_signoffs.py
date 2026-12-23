"""ChatGPT's audit of the 22 and 23 December posts (2026-12-23), cases R04 and R10-R16: conflicting repairs and sign-offs. Nothing paid."""
import json

import pytest

import carousel
import paid_calls
import repair
import repair_round as rr
import slide_build
from test_repair_round import FACT, SLUG, cover, fail, post, read, words  # noqa: F401 — fixtures

SMALLER = {"2": {"set": {"copy": ["Each old share is a smaller part now."]}}}
READER = [{"slide": 2, "line": "Your slice of the company gets smaller.", "why": "which slice?"}]


def signed_off(post, monkeypatch, verdict="PASS"):
    """a review that passed freshness, and an audit that follows sameness.md"""
    import produce_end
    import sameness
    monkeypatch.setattr(sameness, "LEDGER", post.d.parent / "sameness.json")
    (post.d / "sameness.md").write_text("Elements:\n- a red balloon\n- a tanker at sea\n\nResting hits:\n- none\n\nVerdict: " + verdict + "\n")
    sameness.record(SLUG, "a red balloon; a tanker at sea")
    post.audits = []

    def audit(slug, *extra):
        post.audits.append(extra)
        gone = not (post.d / "sameness.md").exists()
        (post.d / "audit.txt").write_text("FAIL — 1 gate(s)\n◌ Sameness review · no sameness.md\n" if gone else "PASS\n✓ Sameness review\n")
        return int(gone), []
    audit.started = 0
    monkeypatch.setattr(produce_end, "render", audit)
    return lambda: sameness.ledger()["posts"].get(SLUG)


# ---- R04 · the review asks for what our rules forbid

def ask_for(change, **slide):
    s = {"block": "para", "heading": "Capri Global raises ₹3,500 crore", "dek": "For Capri shareholders, new shares were sold at ₹220 apiece.",
         "copy": ["Your slice of the company gets smaller."], "fact": FACT, "cite": "F05", "who": "Capri shareholders", **slide}
    return rr.desk_settled(["desk: " + change], s, [rr.finding("copy", "desk: " + change, 2)], {"F05": {"text": FACT}})[0]


def test_r04_a_figure_no_fact_holds_leaves_the_desks_wording():
    """audit case R04"""
    got = ask_for("Change the headline to 'Capri raises ₹4,800 crore'.")
    assert "Capri raises" not in got and "no fact on this slide has 4800" in got
    assert ask_for("Change the headline to 'Capri raises ₹3,500 crore'.") == "desk: Change the headline to 'Capri raises ₹3,500 crore'."


def test_r04_a_line_too_long_for_the_slide_says_so_before_it_is_paid_for():
    """audit case R04"""
    long = "Capri shareholders' eligibility " + "is fixed on the record date " * 10
    got = ask_for(f"Replace the dek with '{long.strip()}.' It was unclear.")
    assert "this dek makes" in got and "say it shorter" in got
    assert "[" not in ask_for(f"Change the first bullet to '{long.strip()}.'")       # which body line it replaces is the writer's call


def test_r04_the_date_label_is_not_the_writers(cover):
    """audit case R04"""
    spec = json.loads((cover.d / "carousel.json").read_text())
    found = [rr.finding("copy", "desk: Change the label '22 December · Open' to '23 December · Open'", 1)]
    assert "printed by code" in rr.request(spec, {1: found}, {}, rr.cover_of(cover.d, spec))


# ---- R10 · a clip that moves enough but was refused by eye

def test_r10_a_recorded_ghosting_refusal_is_no_pending_review_and_no_reader_finding(post, monkeypatch):
    """audit case R10"""
    import cold_read
    import reader_accept
    seen = "fail: the chips turn semi-transparent and leave ghost patches"
    assert not carousel.end_stage_pending("Cover motion reviewed", seen)
    p = post.d.parents[1] / "posters" / f"{SLUG}-cover"
    p.mkdir(parents=True)
    (p / "poster.json").write_text(json.dumps({"motion": {"review": seen}}))
    monkeypatch.setattr(cold_read, "motion_part", lambda slug: (p, ""))
    assert any("ghost" in str(x) for x in reader_accept.motion_blockers(SLUG))


# ---- R11 · a repair retires the freshness review

def test_r11_words_only_and_no_second_review_gives_the_sign_off_back(post, monkeypatch):
    """audit case R11"""
    row = signed_off(post, monkeypatch)
    read(post, confusions=READER, desk={"verdict": "FIX", "voice": "PASS", "figures": [], "fixes": [{"slide": 4, "change": "a new layout"}]})
    post.answer = SMALLER
    got = rr.after_failure(SLUG, "review")
    assert got["fixed"] and not got["retry"]
    assert (post.d / "sameness.md").exists() and row()["phrases"] == ["a red balloon", "a tanker at sea"] and post.audits == [("--audit",)]


def test_r11_when_a_second_review_follows_it_signs_off_itself(post, monkeypatch):
    """audit case R11"""
    signed_off(post, monkeypatch)
    read(post, confusions=READER)
    post.answer = SMALLER
    assert rr.after_failure(SLUG, "review")["retry"] and not (post.d / "sameness.md").exists() and not post.audits


@pytest.mark.parametrize("verdict", ["FAIL"])
def test_r11_a_refusal_is_never_given_back(post, monkeypatch, verdict):
    """audit case R11"""
    signed_off(post, monkeypatch, verdict)
    rr.retire_review(post.d)
    assert not rr.give_back_review(SLUG, post.d) and not (post.d / "sameness.md").exists()


def test_r11_a_new_picture_layout_or_colour_needs_a_new_look():
    """audit case R11"""
    a = {"slides": [{"heading": "x", "layout": "diagonal", "seedreamAssets": ["1.png"], "copy": ["a"]}]}
    for k, v, same in (("copy", ["b"], True), ("heading", "y", True), ("layout", "full", False), ("seedreamAssets", ["2.png"], False),
                       ("palette", {"ground": "#fff"}, False)):
        assert rr.looks_the_same(a, {"slides": [{**a["slides"][0], k: v}]}) is same


# ---- R12 · no freshness sign-off

def test_r12_a_missing_sign_off_blocks_the_last_stage_and_reads_as_pending(post, monkeypatch):
    """audit case R12"""
    import jobs
    import produce
    import produce_end
    signed_off(post, monkeypatch)
    rr.retire_review(post.d)
    assert produce_end.certify(SLUG) == 1
    shown = {}
    monkeypatch.setattr(jobs, "publish_state", lambda slug, state, issues=(): shown.update(state=state, issues=list(issues)))
    produce.show_stopped(SLUG, post.d, produce.StepResult("certify", "failed", ["desk: slide 7: too long"]))
    assert shown == {"state": "needs-repair", "issues": ["Pending review: visual freshness", "desk: slide 7: too long"]}


def test_r12_the_audits_first_line_tells_refused_from_pending(post, monkeypatch):
    """audit case R12"""
    (post.d / "audit.txt").write_text("FAIL — 2 gate(s) · 1 refused, 1 pending review\n✗ Hard words · x\n◌ Sameness review · no sameness.md\n")
    monkeypatch.setattr(repair, "ROOT", post.d.parents[2])
    monkeypatch.setattr(repair, "audit", lambda slug: None)
    monkeypatch.setattr(repair.subprocess, "run", lambda *a, **k: type("R", (), {"returncode": 0})())
    repair.compose_and_check(SLUG, [2], post.d, None)                   # reads as a whole audit, as before
    import produce_end
    assert produce_end.failing(SLUG) == ["✗ Hard words"]


# ---- R13 · the same repair again

def test_r13_a_refused_answer_is_not_bought_again_for_the_same_slides(post, monkeypatch):
    """audit case R13"""
    read(post, confusions=READER)
    post.answer = {"2": {"set": {"copy": ["Capri raised ₹9,999 crore."]}}}
    assert not rr.after_failure(SLUG, "review")["retry"]
    paid = len(post.asked)
    monkeypatch.setenv("REQ", "build-2")
    assert not rr.after_failure(SLUG, "review")["retry"] and len(post.asked) == paid
    assert {r["status"] for r in paid_calls.load(post.d).values()} == {"answered"}


# ---- R14 · slides complete, desk said no

def test_r14_a_needs_repair_post_is_not_a_finished_post(tmp_path, monkeypatch):
    """audit case R14"""
    import post_cost
    monkeypatch.setattr(post_cost, "ROOT", tmp_path)
    (tmp_path / "studio/jobs").mkdir(parents=True)
    (tmp_path / "studio/carousels/p").mkdir(parents=True)
    (tmp_path / "studio/carousels/p/audit.txt").write_text("PASS\n")
    job = tmp_path / "studio/jobs/p.json"
    for publish, ok in (("ready", True), ("needs-repair", False)):
        job.write_text(json.dumps({"status": "done", "publish": publish}))
        assert post_cost.finished("p") is ok


# ---- R15 / R16 · a repair that breaks something else, or an approved figure

def test_r15_a_repair_that_opens_another_gate_is_rolled_back(post):
    """audit case R15"""
    read(post, confusions=READER)
    post.answer, post.audit = SMALLER, "FAIL — 1 gate(s)\n✗ Spacing · slide 2\n"
    before = words(post)
    got = rr.after_failure(SLUG, "review")
    assert words(post) == before and not got["fixed"] and "taken back" in got["left"][0]["what"]


@pytest.mark.parametrize("line", ["Capri sold new shares at ₹230 apiece.", "Capri raised ₹3,600 crore by selling new shares."])
def test_r16_a_repair_never_changes_an_approved_figure(post, line):
    """audit case R16"""
    before = words(post)
    read(post, confusions=[{"slide": 2, "line": before[1]["dek"], "why": "who sold?"}])
    post.answer = {"2": {"set": {"dek": line}}}
    assert not rr.after_failure(SLUG, "review")["retry"] and words(post) == before


# ---- the cover video is the same file when nothing it is made of changed

def test_an_unchanged_cover_video_is_not_encoded_again(tmp_path, monkeypatch):
    monkeypatch.setattr(carousel, "clip_source", lambda src: tmp_path / src)
    out = tmp_path / "out"
    out.mkdir()
    (tmp_path / "loop.mp4").write_bytes(b"loop")
    (tmp_path / "o.png").write_bytes(b"words")
    f, s = out / "01.mp4", {"src": "loop.mp4", "from": 0, "to": 5}
    f.write_bytes(b"encoded")
    key = carousel.clip_inputs(s, tmp_path / "o.png", 0, None)
    carousel.note_clips(tmp_path, out, {"01.mp4": key})
    f.unlink()
    assert carousel.keep_clip(tmp_path, f, key, b"encoded") and f.read_bytes() == b"encoded"
    (tmp_path / "o.png").write_bytes(b"new words")
    assert not carousel.keep_clip(tmp_path, f, carousel.clip_inputs(s, tmp_path / "o.png", 0, None), b"encoded")
    assert not carousel.keep_clip(tmp_path, f, key, b"another file")
