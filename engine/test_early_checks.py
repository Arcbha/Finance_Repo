"""engine/early_checks.py: the audit's word rules read while the words are written (E-171). Free."""
import json
import re
from pathlib import Path

import pytest

import early_checks as ck
import editorial
import editorial_coordinator as ec

ROOT = Path(__file__).resolve().parents[1]
SLUG = "premarket-2026-12-23"
def slides(end):
    s = [{"heading": "Oil climbs again"}, {"heading": "Brent rises 2% to $91", "dek": "Fuel makers in India pay more."},
         {"heading": "Vedanta sets a ₹400 buyback"}, {"heading": "Tata Steel plans a new plant"}, end, {"heading": "Follow"}]
    return [{"block": "", **x} for x in s]



def test_the_closing_never_prints_an_earlier_slides_figure():
    assert ck.closing(slides({"heading": "What to watch", "dek": "Brent at $91 keeps fuel costs high."}))[0].startswith("$91 is already on slide 2")
    assert ck.words(slides({"heading": "What to watch", "dek": "Brent at $91 keeps fuel costs high."}))[5]
    assert ck.closing(slides({"heading": "What to watch", "dek": "Watch whether Brent keeps climbing."})) == []


def test_only_test_posts_are_on():
    live = json.loads((ROOT / "studio/model-routing.json").read_text())["primary"]["economics"]["budget"]["phase_slugs"][ck.PHASE]
    assert SLUG in live and "premarket-2026-12-30" not in live


def test_a_name_that_opens_the_headline_counts_and_a_nameless_line_still_fails():
    row = lambda h, f: [{"component": "HOOK"}, {"component": "BODY 1", "heading": h, "fact": f}, {"component": "CTA"}]  # noqa: E731
    bad = lambda h, f: [x for x in editorial.writing_issues({"slides": row(h, f)}) if "names nothing" in x]  # noqa: E731
    assert bad("Nasdaq slides as chip worries return", "Investors sold as the Nasdaq Composite declined 1.40%") == []
    assert bad("Rising crude can lift company costs", "Brent rose 2% to $91 a barrel") != []


def test_a_percent_shares_the_verb_of_its_points_and_never_flips():
    down = ec.fact_with_values("The Nasdaq Composite declined 349.60 points, or 1.40%, to 24,667.68")
    assert "−1.40%" in down and "+1.40%" not in down
    assert "−1.40%" not in ec.fact_with_values("The index stood 349.60 points, or 1.40%, from its base")


def test_the_reader_is_told_the_house_design_on_test_posts_only():
    import cold_read
    assert ck.HOUSE in ck.reader(cold_read.BRIEF, SLUG)
    assert ck.reader(cold_read.BRIEF, "premarket-2026-12-30") == cold_read.BRIEF
    assert cold_read.inline_messages.__doc__                    # both briefs go through reader(): the inline one is swapped after it
    text = (ROOT / "engine/cold_read.py").read_text()
    assert len(re.findall(r"early_checks\.reader\(BRIEF, slug\)", text)) == 2


@pytest.mark.parametrize("slug", ["premarket-2026-12-22", "premarket-2026-12-23"])
def test_what_the_audit_reads_in_the_words_is_read_here(slug):
    """a saved post the audit passed: the early check adds only what the paid reader found: the retold figure and the chip line on the oil slide (R01, R02)"""
    f = ROOT / f"engine/fixtures/words-{slug}.json"        # as saved on 2026-12-24: test runs go on rewriting the posts themselves
    sl = json.loads(f.read_text())["slides"]
    more = [x for n, p in ck.words(sl).items() for x in p if "is already on slide" not in x and "Chip shares across Asia" not in x]
    assert more == []


def test_the_dry_run_drops_what_was_bought_and_keeps_only_what_no_picture_changes(tmp_path):
    import dry_run
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    (d / "carousel.json").write_text(json.dumps({"slides": [{"clip": {"src": "loop.mp4"}, "title": "t"}, {"seedreamAssets": ["a.png"], "heading": "h"}]}))
    dry_run.unbought(tmp_path, "x")
    assert json.loads((d / "carousel.json").read_text())["slides"] == [{"title": "t"}, {"heading": "h"}]
    audit = "✓ Words per slide · ok\n✗ Spacing · slide 3: gap 12 px < 16 · want 16\n✗ Header contrast · slide 1: 2.1 · want 3\n"
    assert dry_run.open_lines(audit) == ["Spacing · slide 3: gap 12 px < 16"]


# ---- engine/enrol.py: a new date never falls back to the planner path because nobody added it
def test_a_later_date_takes_every_list_of_the_named_post_and_nothing_else_changes():
    import enrol
    text = (ROOT / "studio/model-routing.json").read_text()
    model = json.loads(text)["controller"]["carry_on"]["premarket"]
    new, like = enrol.enrolled(text, "premarket-2099-01-05")
    assert like == model
    assert new.replace(f'"premarket-2099-01-05", "{model}"', f'"{model}"') == text          # list entries only: no note, no switch
    lists = lambda o: [v for x in (o.values() if isinstance(o, dict) else o) if isinstance(x, (dict, list)) for v in lists(x)] \
        + ([o] if isinstance(o, list) and model in o else [])  # noqa: E731
    assert all("premarket-2099-01-05" in x for x in lists(json.loads(new))) and len(lists(json.loads(new))) >= 8
    assert enrol.enrolled(new, "premarket-2099-01-05") == (new, "")                         # twice is once


@pytest.mark.parametrize("slug", ["premarket-2026-12-01", "premarket-2099-01-05-v2", "midday-2099-01-05", "none", "menu-midday-2099-01-05"])
def test_earlier_dates_copies_and_other_editions_are_left_alone(slug):
    import enrol
    text = (ROOT / "studio/model-routing.json").read_text()
    assert enrol.enrolled(text, slug) == (text, "")


# ---- engine/rehearse_suite.py: many cases, one report
def test_a_failing_case_never_stops_the_next_and_one_cause_is_named_once(tmp_path, monkeypatch, capsys):
    import sys

    import rehearse_suite as rs
    stop = "print('✗ render · 20 s'); print('    ✗ Spacing · slide 3 of premarket-2026-12-%s: gap 12 px'); raise SystemExit(1)"
    monkeypatch.setattr(rs, "cases", lambda suite: [("a", [sys.executable, "-W", "ignore", "-c", stop % 22]), ("b", [sys.executable, "-W", "ignore", "-c", stop % 23]),
                                                    ("c", [sys.executable, "-W", "ignore", "-c", "print('ok')"])])
    assert rs.run("premarket", save=tmp_path / "r.json") == 1
    got = json.loads((tmp_path / "r.json").read_text())
    assert [c["ok"] for c in got["cases"]] == [False, False, True]
    assert len(got["causes"]) == 1 and got["causes"][0]["cases"] == ["a", "b"]
    assert "1 of 3 cases passed" in capsys.readouterr().out


def test_the_suite_uses_every_story_that_still_holds_its_answers():
    import rehearse_suite as rs
    have = rs.stories()
    names = [n for n, _ in rs.cases("premarket")]
    assert len(names) == 3 * len(have) and all(any(s + ":" in n for n in names) for s in have)


# ---- the dry stage: before the first purchase, on named posts only, and never the reason bought work is made again
def test_the_dry_stage_sits_before_the_first_purchase_on_named_posts_only():
    import produce
    names = [s.name for s in produce.stages_for(SLUG)]
    paid = next(i for i, s in enumerate(produce.stages_for(SLUG)) if s.paid)
    assert names.index("layout") + 1 == names.index("dry") == paid - 1
    assert "dry" not in [s.name for s in produce.stages_for("premarket-2099-01-05")]


def test_a_dry_run_that_breaks_lets_the_post_go_on(tmp_path, monkeypatch):
    import dry_run
    (tmp_path / "studio/carousels" / SLUG).mkdir(parents=True)
    monkeypatch.setattr(dry_run, "ROOT", tmp_path)
    monkeypatch.setenv("REQ", "test")
    monkeypatch.setattr(dry_run.sys, "argv", ["dry_run.py", SLUG, "--gate"])

    def broken(*_):
        raise RuntimeError("no worktree")
    monkeypatch.setattr(dry_run, "run", broken)
    monkeypatch.setattr(dry_run, "STOPS", [])
    assert dry_run.main() == 0
    monkeypatch.setattr(dry_run, "run", lambda *_: (1, ["Two real sources · F90"], 60))
    assert dry_run.main() == 0                                    # words and layout: the repair round after the render owns them
    monkeypatch.setattr(dry_run, "STOPS", ["Two real sources · F90"])
    assert dry_run.main() == 1
    assert json.loads((tmp_path / "studio/carousels" / SLUG / ".dry-run.json").read_text())["stops"] == ["Two real sources · F90"]


def test_a_deep_dive_has_no_strangers(monkeypatch):
    """one story on every slide: only a roundup asks whose story a line is (E-220)"""
    import allocation
    monkeypatch.setattr(allocation, "strangers", lambda slides: {3: ["belongs to another slide's story"]})
    monkeypatch.setattr(allocation, "text", lambda notes: " STORIES")
    monkeypatch.setattr(ck, "on", lambda slug: True)
    slides = [{"heading": f"Slide {n}", "copy": []} for n in range(1, 4)]
    assert 3 in ck.words(slides, "postmarket-2026-12-21-v2") and 3 not in ck.words(slides, "midday-2026-12-17-v2")
    assert ck.plan_text("", "premarket-2026-12-17").endswith("STORIES") and "STORIES" not in ck.plan_text("", "evening-2026-12-21")


def test_a_figure_in_the_closing_headline_goes_back_to_the_earlier_body():
    """test 33 (premarket-2026-12-17-v2, E-219): the plan's closing headline prints ₹400; slide 4 had it only in a body line, which
    the words call writes, so slide 4 is asked to drop it, not the closing slide (its headline is the plan's)"""
    s = slides({"heading": "Vedanta sets ₹400 buyback ceiling", "dek": "That is above Wednesday's close."})
    s[2] = {"block": "para", "heading": "Vedanta approves a buyback", "copy": ["It offers up to ₹400 per share."]}
    got = ck.words(s)
    assert any("closing slide's headline" in x for x in got[3]) and not any("₹400" in x for x in got.get(5, []))
    s[2]["heading"] = "Vedanta sets a ₹400 buyback"                 # both headlines: only the plan can change one
    assert any("₹400 is already on slide 3" in x for x in ck.words(s)[5])


def test_the_close_slides_sentence_may_tell_one_of_its_rows():
    """edition_plan.CLOSE_RULES asks for it; the words stage refused it (E-220)"""
    row = "Bank Nifty 62,923.50 -1.37% vs open"
    assert editorial.copy_issues(["Bank Nifty lost 1.37% from its open today.", row]) == []
    assert editorial.copy_issues(["Bank Nifty lost 1.37% from its open today.", "Banks were down 1.37% by the close of trade."])
