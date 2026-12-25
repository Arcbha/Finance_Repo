"""What a brand-new post lacks when only the controller builds it, and what an older plan leaves behind (rehearsal of 2026-12-23,
E-125; the whole chain is engine/rehearse.py)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import carousel
import cover_build
import preflight
import slide_fields

SLUG = "premarket-2099-01-02"


def slides():
    body = [{"type": "clip", "heading": f"Story {n}", "dek": "Investors saw a change.", "copy": ["It matters to savers here."],
             "art": "A photograph of a port"} for n in range(2, 8)]
    return [{"type": "cover", "title": "Chip selloff"}, *body, {"type": "end", "line": "Follow The Rupee Magazine", "dek": "Your next cue."}]


def test_poster_record_is_made_and_an_old_one_kept(tmp_path):
    d = tmp_path / f"{SLUG}-cover"
    assert cover_build.ensure_poster(SLUG, d)
    p = json.loads((d / "poster.json").read_text())
    assert (p["for"], p["carousel"], p["created"]) == ("carousel-cover", SLUG, "2099-01-02")
    (d / "poster.json").write_text(json.dumps({**p, "created": "2098-01-01", "facts": [{"text": "1%"}]}))
    assert not cover_build.ensure_poster(SLUG, d)
    assert json.loads((d / "poster.json").read_text())["facts"] == [{"text": "1%"}]


def test_slide_three_passes_its_gate_and_an_old_echo_goes(monkeypatch):
    monkeypatch.setattr(carousel, "follow_novelty", lambda *a, **k: [])
    spec = {"slides": slides(), "plannedBy": "editorial-coordinator"}
    s3 = spec["slides"][2]
    s3.update(follow="Follow The Rupee Magazine for port news", coverEcho={"element": "the gold bar"}, followStyle="tally")
    slide_fields.fill_follow3(spec["slides"])
    option = {"title": "Chai chip", "alt": "a microchip plunging into a glass of tea", "echo": {"element": "the microchip", "s3": "drying flat on a folded cloth"}}
    assert slide_fields.cover_echo(spec, option, "studio/posters/x/a.png")
    assert carousel.follow3_problems(SLUG, spec["slides"]) == []
    assert s3["coverEcho"]["element"] == "the microchip" and "followStyle" not in s3
    first = s3["art"]
    slide_fields.cover_echo(spec, {**option, "echo": {"element": "the kettle", "s3": "steaming on a ledge"}})
    assert "microchip" not in s3["art"] and s3["art"].count("A photograph of a port") == 1 and first != s3["art"]
    slide_fields.cover_echo(spec, {"title": "Chai chip", "alt": option["alt"]})          # an answer without `echo` still passes
    assert carousel.follow3_problems(SLUG, spec["slides"]) == []


def test_end_slide_takes_the_plans_second_line():
    spec = {"slides": slides(), "plannedBy": "editorial-coordinator"}
    spec["slides"][-1]["cta"] = "Gold moves in dollars"
    slide_fields.fill_end(spec)
    assert spec["slides"][-1]["cta"] == "Your next cue."


def test_colours_of_an_earlier_palette_go():
    s = [{"palette": {"ground": "#BFEAE6"}, "chromeColors": {"wm": "#24122E"}, "chromeBy": "engine-ground"}, {"palette": {"ground": "#C9C0F7"}}]
    slide_fields.drop_old_colours({"base": "#C9C0F7", "type": "#1B1730"}, s)
    assert s == [{}, {"palette": {"ground": "#C9C0F7"}}]


def test_a_percentage_is_not_cited_to_a_count(tmp_path, monkeypatch):
    monkeypatch.setattr(cover_build, "ROOT", tmp_path)
    d = tmp_path / "studio/carousels" / SLUG
    d.mkdir(parents=True)
    (d / "notes.md").write_text("| F02 | A buyback of up to 8 crore shares. | x | S1 | — | OK |\n| F06 | AMD shares plunged 8% on Tuesday. | x | S2 | — | OK |\n")
    assert cover_build.cite_figures({"dek": {"lines": ["AMD sank 8%."]}}, SLUG)[0] == {"8%": "F06"}


def test_three_short_dek_sentences_become_two():
    spec = {"options": [{"id": "a", "claim": {"lines": ["Chip selloff"]}, "dek": {"lines": ["AMD sank 8%. South Korea's", "Kospi fell 2.2%. India opens next."]}}]}
    assert cover_build.cover_words(spec["options"][0])
    assert cover_build.short_dek(spec) == ["a"]
    assert spec["options"][0]["dek"]["lines"] == ["AMD sank 8%. South Korea's", "Kospi fell 2.2%; India opens next."]
    assert cover_build.cover_words(spec["options"][0]) == []
    assert cover_build.short_dek(spec) == []


def test_a_facts_acronym_keeps_its_capitals_and_the_rehook_follows_the_slides(tmp_path, monkeypatch):
    monkeypatch.setattr(preflight, "ROOT", tmp_path)
    d = tmp_path / "studio/carousels" / SLUG
    d.mkdir(parents=True)
    s = slides()
    s[1]["heading"] = "Abf shares SINK"
    (d / "carousel.json").write_text(json.dumps({"slides": s, "plannedBy": "editorial-coordinator", "structure": {"BODY 1": [3], "BODY 2": [4]}}))
    (d / "notes.md").write_text("| F01 | Aluminium Bars and Foils (ABF) shares fell. | x | S1 | — | OK |\n\n## Structure\n\nHOOK: Chip selloff\nREHOOK 1: Something nobody printed.\n")
    preflight.fix(SLUG)
    assert json.loads((d / "carousel.json").read_text())["slides"][1]["heading"] == "ABF shares sink"
    assert "REHOOK 1: It matters to savers here." in (d / "notes.md").read_text()
    # the repair rewrote the rehook line: the map names a sentence a slide prints, never a headline joined to the paragraph under it (E-193)
    spec = json.loads((d / "carousel.json").read_text())
    spec["slides"][2].update(heading="Kalyan Jewellers unlock covers 2 crore shares", copy=["It listed recently, and this first unlock is small, under 1% of equity."])
    (d / "carousel.json").write_text(json.dumps(spec))
    (d / "notes.md").write_text("HOOK: Chip selloff\nREHOOK 1: Kalyan Jewellers's first unlock is small, under 1% of equity.\n")
    preflight.fix(SLUG)
    assert "REHOOK 1: It listed recently, and this first unlock is small, under 1% of equity." in (d / "notes.md").read_text()


def test_repaired_words_are_set_on_the_slides_again(tmp_path, monkeypatch):
    """a redo from the render alone: the run start read GIFT Nifty again, the slide picture still held the last reading"""
    import gift_nifty
    import produce_end
    d = tmp_path / "studio/carousels" / SLUG
    (d / "build").mkdir(parents=True)
    (d / "build/slides.html").write_text("<html>")
    import compose
    (d / compose.STAMP).write_text(compose.builder())                       # set by today's page builder
    for m in (gift_nifty, preflight, produce_end, cover_build):
        monkeypatch.setattr(m, "ROOT", tmp_path)
    old, new = ({"value": v, "previousClose": "25488.00", "pct": p, "at": "23-Dec-2026 01:23", "source": "Groww"}
                for v, p in (("25560.00", "+0.28%"), ("25571.00", "+0.33%")))
    spec = {"plannedBy": "editorial-coordinator", "slides": slides()}
    (d / "gift-nifty.json").write_text(json.dumps(old))
    gift_nifty.apply(SLUG, spec["slides"])
    (d / "carousel.json").write_text(json.dumps(spec))
    ran = []
    monkeypatch.setattr(produce_end.subprocess, "run", lambda a, **k: ran.append(a) or type("R", (), {"returncode": 0, "stdout": "", "stderr": ""}))
    assert produce_end.words_on_slides(SLUG) == [] and not ran          # nothing new: the pictures stay as they are
    (d / "gift-nifty.json").write_text(json.dumps(new))
    assert produce_end.words_on_slides(SLUG) == [] and "compose.py" in ran[0][1]
    s2 = json.loads((d / "carousel.json").read_text())["slides"][1]
    assert "+0.33%" in s2["fact"] and "+0.28%" not in s2["fact"] and "+0.33%" in s2["copy"][-1]


def test_a_house_acronym_goes_back_to_capitals_on_the_slide(tmp_path, monkeypatch):
    """AMD joined the house list, and the repair then skipped it: the slide still printed "Amd shares sink 8%" """
    for m in (preflight, cover_build):
        monkeypatch.setattr(m, "ROOT", tmp_path)
    d = tmp_path / "studio/carousels" / SLUG
    d.mkdir(parents=True)
    (d / "notes.md").write_text("| F06 | Advanced Micro Devices (AMD) shares fell 8%. | x | S1 | — | OK |\n")
    (d / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover"}, {"type": "clip", "heading": "Amd shares sink 8%"}]}))
    preflight.fix(SLUG)
    spec = json.loads((d / "carousel.json").read_text())
    assert spec["slides"][1]["heading"] == "AMD shares sink 8%" and "acronyms" not in spec


def test_two_posts_never_describe_the_follow_carrier_alike(tmp_path, monkeypatch):
    """rehearsal of premarket-2026-12-23-v9: the code's one fixed sentence echoed the post before it"""
    monkeypatch.setattr(carousel, "POINTERS", tmp_path / "pointers.json")
    for slug, title, s3 in (("premarket-2099-01-01", "the shopkeeper", "he braces both hands against a stack of chips"),
                            (SLUG, "the chai glass", "it tilts and pours a thin stream into a saucer")):
        spec = {"slides": slides()}
        slide_fields.cover_echo(spec, {"title": title, "echo": {"element": title, "s3": s3}})
        assert not [p for p in carousel.follow_novelty(slug, spec["slides"][2]) if "echoes" in p]


def test_cover_text_ends_inside_the_profile_grid():
    import poster
    spec = {"options": [{"id": "c", "claim": {"lines": ["US chips fell"], "x": 40, "w": 1000}, "dek": {"lines": ["It fell."], "x": 60, "w": 470}}]}
    assert cover_build.in_grid(spec) == ["c"] and cover_build.SIDE >= poster.GRID_EDGE
    claim = spec["options"][0]["claim"]
    assert claim["x"] >= poster.GRID_EDGE and claim["x"] + claim["w"] <= 1080 - poster.GRID_EDGE
    assert spec["options"][0]["dek"]["w"] == 470


def test_the_renders_copy_gates_are_read_when_the_words_are_written():
    import slide_build
    s = {"type": "clip", "component": "BODY 1", "layout": "a", "block": "para", "heading": "Exporters face a duty", "dek": "It may cost them.",
         "art": "a port", "copy": ["A US proposal could add 17% duty on goods.", "No bill yet, so nothing changes today."]}
    bad = " ".join(slide_build.problems(3, s, None, None, {}, ["a"]))
    assert "says what did not happen" in bad and "% of what" in bad
    s["copy"] = ["A US proposal could add a duty of 17% on goods.", "Lawmakers have yet to write the bill."]
    good = " ".join(slide_build.problems(3, s, None, None, {}, ["a"]))
    assert "did not happen" not in good and "% of what" not in good
    # a move says what moved (test 21, sixth try, E-196): the desk's own sentence was refused
    for line in ("Consulting revenue rose 5% in the quarter ended 30 November.", "Spot gold climbed 1.3% from Wednesday's close."):
        assert "% of what" not in " ".join(slide_build.problems(3, dict(s, copy=[line]), None, None, {}, ["a"]))
    assert "% of what" in " ".join(slide_build.problems(3, dict(s, copy=["Revenue was 5% in the quarter."]), None, None, {}, ["a"]))


def test_the_date_label_is_read_above_a_huge_headline(tmp_path, monkeypatch):
    """the wide bands misread a small label over a huge headline; narrow strips read it, and a wrong date still fails (E-134)"""
    pytesseract = pytest.importorskip("pytesseract")
    from PIL import Image
    im = Image.new("L", (1080, 1350), 240)
    im.paste(0, (0, 130, 1080, 190))                       # stands for the label: only a strip that starts near it reads it
    im.save(tmp_path / "cover.png")
    monkeypatch.setattr(carousel, "_ocr_png", lambda d, i: tmp_path / "cover.png")
    monkeypatch.setattr(pytesseract, "get_tesseract_version", lambda: "stand-in")
    monkeypatch.setattr(pytesseract, "image_to_string", lambda b, config="": "23 December - Open" if config and b.getextrema()[0] == 0 else "23 December - hat")
    assert carousel.date_label_problems(tmp_path, "premarket-2026-12-23", [{}]) == []
    assert carousel.date_label_problems(tmp_path, "premarket-2026-12-24", [{}])
    assert carousel.date_label_problems(tmp_path, "postmarket-2026-12-23", [{}])


def test_a_redo_rewrites_only_the_slide_whose_words_fail(monkeypatch):
    """v9's slide 3 had a heading, so a redo of the slides stage skipped it and the copy stage refused it for ever (E-135)"""
    import slide_build
    slides = [{"type": "cover"}] + [{"type": "statement", "heading": f"Slide {n}", "builtBy": "slide_build", "copy": ["fine"]} for n in (2, 3, 4)]
    slides[2].update(copy=["old"], lockedCopy={"heading": "Slide 3"})             # as the planner leaves it
    slides[3].update(copy=["old"], builtBy="editor")
    spec, asked = {"slides": slides}, []
    monkeypatch.setattr(slide_build, "load", lambda slug: spec)
    monkeypatch.setattr(slide_build, "prepared", lambda s: False)
    monkeypatch.setattr(slide_build, "facts", lambda slug: {})
    monkeypatch.setattr(slide_build, "briefs", lambda slug: "")
    monkeypatch.setattr(slide_build, "with_gift", lambda slug, s: None)
    monkeypatch.setattr(slide_build, "save", lambda slug, s: None)
    monkeypatch.setattr(slide_build, "log_row", lambda *a: None)
    monkeypatch.setattr(slide_build.paid_calls, "settle", lambda *a: None)
    monkeypatch.setattr(slide_build, "open_slides", lambda s, nums=None, overwrite=False: [2, 3, 4] if overwrite else [])
    monkeypatch.setattr(slide_build, "problems", lambda n, s, *a: ["old words"] if s.get("copy") == ["old"] else [])
    monkeypatch.setattr(slide_build, "request", lambda s, nums, pack, allowed, brief, fails, slug: asked.append((nums, fails)) or "ask")
    answer = lambda msg: ({"3": {"copy": ["new"], "heading": "Another"}}, {})                          # noqa: E731
    assert slide_build.plan("x", ask_fn=answer) == 0
    assert asked == [([3], {3: ["old words"]})] and slides[2]["copy"] == ["new"] and slides[2]["heading"] == "Slide 3" and slides[3]["copy"] == ["old"]
    assert slide_build.plan("x", ask_fn=answer) == 0 and len(asked) == 1          # all pass: nothing is asked
    # one call is made anyway, so a line only the reader check stumbles on goes with it; alone it costs no call (E-317)
    monkeypatch.setattr(slide_build.clear_copy, "on", lambda slug: True)
    monkeypatch.setattr(slide_build.clear_copy, "told_once", lambda s, pack: pack)
    monkeypatch.setattr(slide_build.clear_copy, "read", lambda s, pack, nums, slug="": {2: ["unclear"]} if 2 in nums and slides[1]["copy"] == ["fine"] else {})
    assert slide_build.plan("x", ask_fn=answer) == 0 and len(asked) == 1
    slides[2]["copy"] = ["old"]
    answer = lambda msg: ({"2": {"copy": ["clear"]}, "3": {"copy": ["new"]}}, {})                      # noqa: E731
    assert slide_build.plan("x", ask_fn=answer) == 0
    assert asked[1:] == [([2, 3], {2: ["unclear"], 3: ["old words"]})] and slides[1]["copy"] == ["clear"]


def test_a_bullets_first_word_is_no_name_for_the_headline():
    """premarket-2026-12-23: "Oil" opened a bullet, the plan took it for a name, and the render refused the headline (E-137)"""
    import editorial_coordinator as ec
    slides = [{"n": 1, "heading": "Nifty falls 0.4%"},
              {"n": 2, "heading": "Oil bills may climb for fuel users", "dek": "Costs may follow.", "block": "bullets",
               "items": ["Brent above $91", "Oil import costs", "Airline fuel bills"]},
              {"n": 3, "heading": "Brent above $91 may lift fuel bills"}, {"n": 4, "heading": "See you tomorrow"}]
    named = [x for x in ec.validate({"slides": slides}, 4, "") if "names nothing a reader can check" in x]
    assert len(named) == 1 and named[0].startswith("slide 2:")


def test_the_cover_step_records_a_model_the_final_check_accepts(tmp_path, monkeypatch):
    """premarket-2026-12-23: both covers were in RM Inbox and the build still ended "failed", because the cover step was recorded as
    "opus (creative-director)" (E-138)"""
    import creative_director
    import studio_models
    import studio_role
    server = object.__new__(studio_role.RoleServer)
    server.slug, server.env, server.models = SLUG, {}, {}
    monkeypatch.setattr(creative_director, "direct", lambda slug, **k: ({"ok": 1}, [], 1, []))
    assert server.run_creative_director()["model"] == "opus"
    route = studio_models.role_matrix(studio_models.role_definitions())["poster-artist"]
    assert server.models["poster-artist"] in studio_models.allowed_models(route)


def test_pages_set_by_an_older_page_builder_are_set_again(tmp_path, monkeypatch):
    """test 20 resumed from render: the pages from before E-154 still printed "None" (E-160)"""
    import compose
    import produce_end
    d = tmp_path / "studio/carousels" / SLUG
    (d / "build").mkdir(parents=True)
    (d / "build/slides.html").write_text("<html>")
    (d / "carousel.json").write_text(json.dumps({"plannedBy": "editorial-coordinator", "slides": slides()}))
    for m in (preflight, produce_end, cover_build):
        monkeypatch.setattr(m, "ROOT", tmp_path)
    ran = []
    monkeypatch.setattr(produce_end.subprocess, "run", lambda a, **k: ran.append(a) or type("R", (), {"returncode": 0, "stdout": "", "stderr": ""}))
    assert compose.stale(d) and produce_end.words_on_slides(SLUG) == [] and "compose.py" in ran[0][1]
    (d / compose.STAMP).write_text(compose.builder())
    ran.clear()
    assert not compose.stale(d) and produce_end.words_on_slides(SLUG) == [] and not ran
