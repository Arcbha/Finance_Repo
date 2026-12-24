""""Tomorrow" before a day the market is closed (engine/next_day.py, E-218)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import next_day

HOL = {"2026-12-25"}
END = "Tomorrow brings Indian investors another look at chip stocks, gold and global rates."


@pytest.mark.parametrize("slug, name", [
    ("premarket-2026-12-18-v2", "Monday"), ("premarket-2026-12-17", ""), ("premarket-2026-12-24", "Monday"),      # Friday · Thursday · Christmas Eve
    ("midday-2026-12-19", "Monday"), ("midday-2026-12-20", ""), ("a-post-without-a-date", "")])
def test_the_next_market_day(slug, name):
    assert next_day.name_for(slug, HOL) == name


def test_the_friday_post_says_monday():
    slides = [{"type": "cover", "title": "Tomorrow's open"},
              {"kicker": "Watch", "heading": "What the market watches tomorrow", "bullets": [{"lead": "Open", "text": "Tomorrow's open follows Nasdaq."}]},
              {"type": "end", "dek": END, "cta": END, "lockedCopy": {"dek": END}}]
    done = next_day.apply(slides, "premarket-2026-12-18-v2", HOL)
    assert len(done) == 2 and slides[0]["title"] == "Tomorrow's open"
    assert slides[1]["heading"] == "What the market watches Monday" and slides[1]["bullets"][0]["text"] == "Monday's open follows Nasdaq."
    assert slides[2]["dek"] == slides[2]["cta"] == slides[2]["lockedCopy"]["dek"] == END.replace("Tomorrow", "Monday")
    assert not any(next_day.read(s, "premarket-2026-12-18-v2", HOL) for s in slides[1:])


@pytest.mark.parametrize("fact", ["The GST Council meets on 19 December.", "The council meets on December 19.", "The council meets Saturday.", "It meets tomorrow."])
def test_an_event_on_the_closed_day_keeps_the_word(fact):
    slides = [{}, {"heading": "The council meets tomorrow, a day the market is closed", "fact": fact}]
    assert next_day.apply(slides, "premarket-2026-12-18", HOL) == [] == next_day.read(slides[1], "premarket-2026-12-18", HOL)


def test_a_day_code_cannot_know_goes_back_to_the_writer():
    slides = [{}, {"copy": ["The council decides tomorrow."], "fact": "The council will decide on the tax."}]
    assert next_day.apply(slides, "premarket-2026-12-18", HOL) == []
    assert "Monday" in next_day.read(slides[1], "premarket-2026-12-18", HOL)[0]


def test_the_words_stage_and_every_render_use_it(monkeypatch):
    import slide_build
    monkeypatch.setattr("edition.applies", lambda *a: False)
    spec = {"slides": [{"type": "cover"}, {"type": "end", "cta": END}]}
    slide_build.plain_terms("premarket-2026-12-18-v2", spec, {}, [])
    assert spec["slides"][1]["cta"].startswith("Monday"), json.dumps(spec)


def test_repaired_words_are_set_into_the_picture_again(tmp_path, monkeypatch):
    import subprocess
    from types import SimpleNamespace
    import preflight
    page = tmp_path / "studio/carousels/x/build/slides.html"
    page.parent.mkdir(parents=True)
    ran = []
    monkeypatch.setattr(preflight, "ROOT", tmp_path)
    monkeypatch.setattr(subprocess, "run", lambda cmd, **k: ran.append(cmd[-1]) or SimpleNamespace(returncode=0, stdout="", stderr=""))
    page.write_text("<html>made by hand")
    assert preflight.set_again("x", ["slide 8: a"]) == "" and not ran
    page.write_text('<meta name="composer" content="engine/compose.py">')
    assert preflight.set_again("x", ["slide 8: a", "slide 1: b", "notes.md: c", "slide 2 dek: d", "slide 8: e"]) == "" and ran == ["2,8"]


def test_the_repair_round_names_the_day():
    import repair_round as rr
    spec = {"slug": "premarket-2026-12-18-v2", "slides": [{"type": "cover"}, {"type": "clip"}, {"type": "end", "cta": END}]}
    assert rr.code_fixes(spec, [rr.finding("copy", "reader: tomorrow is a Saturday", 2)]) == {}
    assert 3 in rr.code_fixes(spec, [rr.finding("copy", "reader: tomorrow is a Saturday", 3)]) and spec["slides"][2]["cta"].startswith("Monday")
