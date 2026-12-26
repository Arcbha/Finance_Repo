"""The review at reading size (switch 21_small_review): the same questions for about half the tokens, the facts still after the blind reading."""
import json
import stat

import pytest
from PIL import Image

import claude_stream
import cold_read
import sameness
import small_review as sr

BIG = (1080, 1350)


@pytest.fixture
def post(tmp_path, monkeypatch):
    d = tmp_path / "studio/carousels/p"
    (d / "out").mkdir(parents=True)
    for i in range(1, 9):
        Image.new("RGB", BIG, (i * 20, 0, 0)).save(d / f"out/{i:02d}.png")
    Image.new("RGB", (2400, 2120)).save(d / "recent.jpg")
    (d / "carousel.json").write_text(json.dumps({"slides": [{"heading": f"Heading {i}"} for i in range(1, 9)]}))
    (d / "notes.md").write_text("| F01 | SECRETFACT 25,728.55 | x | S01 | S02 | OK |\n")
    monkeypatch.setattr(cold_read, "ROOT", tmp_path)
    monkeypatch.setattr(sameness, "brief", lambda slug: None)
    monkeypatch.setattr(sameness, "resting", lambda slug: {})
    monkeypatch.setattr(sameness, "recent", lambda slug, n: [])
    monkeypatch.setenv("RM_SMALL_REVIEW", "1")
    return tmp_path


def test_a_full_review_is_under_the_target_and_half_of_what_it_was(post, monkeypatch):
    small = sr.estimate(cold_read.inline_messages("p", True), post)
    monkeypatch.setenv("RM_SMALL_REVIEW", "0")
    big = sr.estimate(cold_read.inline_messages("p", True), post)
    assert small <= 27_000 and small < .6 * big and 40_000 < big < 52_000       # the receipts' reviews were 47,000 to 51,000


def test_the_reading_stays_blind_and_the_type_readable(post):
    first, second = cold_read.inline_messages("p", True)
    assert [i["label"] for i in first["images"]] == [f"Slide {n}" for n in range(1, 9)] and "fresh" not in first
    assert "SECRETFACT" not in first["text"] and "SECRETFACT" in second["text"]
    assert all(Image.open(post / i["path"]).size == (768, 960) for i in first["images"])        # 28 px type is 20 px here
    assert second["fresh"] and second["reading"]


def test_the_second_question_gets_every_slide_once_on_a_sheet(post):
    second = cold_read.inline_messages("p", True)[1]
    assert [i["label"] for i in second["images"]] == ["Slides", "Slide 3", "Recent posts"]
    assert Image.open(post / second["images"][0]["path"]).width <= 1568                          # wider is cut by the model anyway
    assert "slide(s) 1, 2, 3, 4, 5, 6, 7, 8" in second["text"] and '"freshness", "desk"' in second["text"]
    assert second["text"].index("Be brief") < second["text"].index("=== DESK PACK")


def test_the_measured_pairs_come_small(post, monkeypatch):
    pairs = post / "studio/carousels/p/cold-read/measured-pairs.jpg"

    def measured(*a):
        pairs.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (990, 1920)).save(pairs)
        return 'The sheet "Measured pairs" above shows each pair.', pairs
    monkeypatch.setattr(cold_read, "echo_part", measured)
    second = cold_read.inline_messages("p", True)[1]
    assert Image.open(post / {i["label"]: i for i in second["images"]}["Measured pairs"]["path"]).size == (660, 1280)


def test_a_recheck_of_two_slides_is_under_its_target(post):
    folder = post / "studio/carousels/p/cold-read"
    cold_read.frames(folder.parent)
    look = [{"text": "x" * 2800, "images": [{"label": f"Slide {n}", "path": f"studio/carousels/p/cold-read/0{n}.png"} for n in (2, 5)]},
            {"text": "The DESK FINAL" + "x" * 5000 + "\n\n=== DESK PACK ===\n" + "f" * 4500, "images": []}]
    got = sr.shrink(look, folder)
    assert [i["label"] for i in got[1]["images"]] == ["Slides"] and got[1]["text"].startswith("You read slide(s) 2, 5")
    assert sr.estimate(got, post, (900, 1_300)) <= 10_000


def test_off_nothing_changes(post, monkeypatch):
    monkeypatch.setenv("RM_SMALL_REVIEW", "0")
    assert cold_read.inline_messages("p", True) == cold_read.whole_messages("p", True)


FAKE = """#!/usr/bin/env python3
import json, os, sys
open(os.environ["LOG"], "a").write("start\\n")
n = 0
for line in sys.stdin:
    n += 1
    text = json.loads(line)["message"]["content"][-1]["text"]
    open(os.environ["LOG"], "a").write(json.dumps(text) + "\\n")
    print(json.dumps({"type": "assistant", "message": {"id": f"m{os.getpid()}-{n}"}}), flush=True)
    print(json.dumps({"type": "result", "result": "READING" if "blind" in text else "DESK", "num_turns": 1, "is_error": "FAIL" in text,
        "total_cost_usd": .01, "usage": {"input_tokens": 3, "cache_creation_input_tokens": 9000, "output_tokens": 500, "service_tier": "standard"},
        "modelUsage": {"claude-sonnet-5-6": {"inputTokens": 3, "outputTokens": 500, "cacheReadInputTokens": 0,
                       "cacheCreationInputTokens": 9000, "contextWindow": 200000}}}), flush=True)
"""


@pytest.fixture
def fake(tmp_path, monkeypatch):
    exe = tmp_path / "claude"
    exe.write_text(FAKE)
    exe.chmod(exe.stat().st_mode | stat.S_IXUSR)
    monkeypatch.setenv("LOG", str(tmp_path / "log"))
    return str(exe), tmp_path / "log"


def test_two_conversations_are_one_reply_with_every_token_once(fake):
    exe, log = fake
    reply, rc = claude_stream.converse([{"text": "blind"}, {"text": "facts", "fresh": True, "reading": True}], [], exe)
    said = log.read_text().splitlines()
    assert rc == 0 and said.count("start") == 2 and json.loads(said[3]) == "facts\n\n=== YOUR BLIND READING ===\nREADING"
    assert reply["results"] == ["READING", "DESK"] and (reply["requests"], reply["num_turns"], reply["is_error"]) == (2, 2, False)
    m = reply["modelUsage"]["claude-sonnet-5-6"]
    assert (m["cacheCreationInputTokens"], m["outputTokens"], m["contextWindow"]) == (18000, 1000, 200000)
    assert reply["usage"]["cache_creation_input_tokens"] == 18000 and reply["total_cost_usd"] == .02


def test_a_failed_reading_never_sends_the_facts(fake):
    exe, log = fake
    reply, rc = claude_stream.converse([{"text": "blind FAIL"}, {"text": "facts", "fresh": True, "reading": True}], [], exe)
    assert reply["is_error"] and rc and "facts" not in log.read_text()
