"""plans sent back to Sol for a right figure, a cover line the cover call rewrites, or a closing line that echoed a post of last month"""
import json
import os

import pytest

import edition
import editorial_coordinator as ec
import follow

IPO = ("IPO fundraising in India has reached ₹1.93 lakh crore this calendar year, nearly 10% higher than the previous record of ₹1.76 lakh crore in 2025, "
       "marking a third consecutive record year after ₹1.6 lakh crore in 2024.")
PAY = ("A 10% increase in the wage and pension bill could mean a gross fiscal cost of around 0.5% of GDP over FY2028-29, including arrears "
       "(compare: about 0.2% of GDP annualised plus 0.3% from arrears).")


def owner(heading, fact):
    return [p for p in ec.figure_problems(2, {"heading": heading}, fact, "F05") if "keeps its owner" in p]


def test_a_new_record_is_not_the_previous_one():
    assert not owner("India’s IPOs raise a record ₹1.93 lakh crore", IPO)


def test_what_comes_on_top_belongs_to_what_follows():
    assert not owner("Back pay could cost 0.3% of GDP", PAY)


def test_a_moved_figure_is_still_caught():
    assert owner("Profit fell 33%", "Revenue fell 33% while profit rose 10%.")
    assert owner("A record ₹300", "The stock hit a record ₹400 after volume of ₹300 crore.")


def test_a_rate_is_the_same_with_and_without_its_sign():
    f = lambda x: ec.nums(edition.in_rupees(x))  # noqa: E731
    assert f("The rupee closes at ₹92.93 per dollar") <= f("The rupee closed at 92.93 per dollar on Thursday")
    assert not f("₹94.93 per dollar") <= f("The rupee closed at 92.93 per dollar")
    assert edition.in_rupees("$2.50 per dollar of sales, 40 per dollar") == "$2.50 per dollar of sales, 40 per dollar"


def test_the_covers_plan_line_is_a_note_and_a_wrong_figure_is_not(monkeypatch):
    import codex_lean
    import post_budget
    monkeypatch.setattr(codex_lean, "on", lambda s: True)
    monkeypatch.setattr(post_budget, "phase_on", lambda *a, **k: True)
    plan = {"slides": [{"n": k, "cite": "F01"} for k in range(1, 9)]}
    vague = "slide 1: the headline names nothing a reader can check — say who did what, with the name or the number (‘Why did it fall?’)"
    assert ec.left_to_words(plan, [vague], "midday-2026-12-26", 8) == {}
    assert ec.still_open(plan["slides"], ["Writing: " + vague]) == []
    assert ec.left_to_words(plan, [vague, "slide 1: numbers not in any picked fact: ['7%']"], "midday-2026-12-26", 8) is None


@pytest.fixture
def posts(monkeypatch, tmp_path):
    def add(slug, line, status="done", **spec):
        d = tmp_path / "studio/carousels" / slug
        d.mkdir(parents=True)
        (d / "carousel.json").write_text(json.dumps({**spec, "slides": [{"type": "cover"}, {}, {}, {"type": "end", "line": line, "cta": "x"}]}))
        os.utime(d / "carousel.json", (2e9, 2e9))               # a fresh checkout: every file is as new as the clone
        (tmp_path / f"studio/jobs/{slug}.json").write_text(json.dumps({"status": status, "started": "2026-11-26T15:25:29Z"}))
    (tmp_path / "studio/jobs").mkdir(parents=True)
    monkeypatch.setattr(follow, "ROOT", tmp_path)
    monkeypatch.setattr(follow, "CAROUSELS", tmp_path / "studio/carousels")
    monkeypatch.setattr(follow, "used", lambda: {"trump-tariff": {"at": "2026-11-26T21:14:05+00:00", "head": "Old line"}})
    return add


def test_the_last_posts_are_the_newest_by_their_own_day(posts):
    posts("trump-tariff", "Old line")
    posts("news-tariff", "No day in its name")
    posts("premarket-2026-12-02", "December line")
    posts("midday-2026-12-25-v4", "Yesterday's line", postDate="2026-12-25")
    seen = [k for k, _, _ in follow.history("midday-2026-12-26-v5")]
    assert seen[:2] == ["midday-2026-12-25-v4", "premarket-2026-12-02"] and set(seen[2:]) == {"trump-tariff", "news-tariff"}


def test_a_post_that_died_takes_no_line(posts):
    posts("premarket-2026-12-22", "Never seen", status="dead")
    posts("midday-2026-12-24", "Seen")
    assert [k for k, _, _ in follow.history("midday-2026-12-26")][:1] == ["midday-2026-12-24"] and len(follow.history("midday-2026-12-26")) == 2


def test_the_later_writer_yields_and_the_first_keeps_its_line(posts, tmp_path):
    """evening-2026-12-24-v2 passed its review and was stopped at its tenth build: midday-2026-12-26-v5, planned nine hours later, had
    written the same last line (E-554)"""
    first, later = "Follow The Rupee Magazine to see where IPO money goes.", "Follow The Rupee Magazine for where IPO money goes."
    for slug, line, at in (("evening-2026-12-24-v2", first, "2026-12-25T23:43:40Z"), ("midday-2026-12-26-v5", later, "2026-12-26T08:46:23Z")):
        posts(slug, line)
        (tmp_path / "studio/carousels" / slug / "steps.jsonl").write_text(json.dumps({"at": at, "step": "controller:plan", "status": "done"}) + "\n")

    def echoed(slug, spec=None):
        return [p for p in follow.novelty(slug, spec) if p.startswith("head") and "echoes" in p]
    assert not echoed("evening-2026-12-24-v2") and echoed("midday-2026-12-26-v5")
    new = follow.spec_of("evening-2026-12-24-v2")
    new["slides"][-1]["line"] = "Follow The Rupee Magazine and see where IPO money goes next."
    assert echoed("evening-2026-12-24-v2", new)                   # a line written now is held against everybody
    (tmp_path / "studio/carousels/evening-2026-12-24-v2/steps.jsonl").unlink()
    assert echoed("evening-2026-12-24-v2")                        # nothing says who was first: as strict as before
