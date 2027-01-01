"""What stopped the four open test posts on 27 December and the live 7:00 post on 28, 29, 31 December and 1 January (E-712 to E-716)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cover_build  # noqa: E402
import editorial  # noqa: E402
import editorial_coordinator as ec  # noqa: E402
import gift_nifty  # noqa: E402
import meaning_words  # noqa: E402
import soft_motion  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def one(claim, dek=("Words.",)):
    return {"options": [{"id": "a", "claim": {"lines": list(claim)}, "dek": {"lines": list(dek)}}]}


def test_ten_years_in_a_row_is_ten_years_running_only_when_the_claim_is_too_long():
    spec = one(["Tata Consultancy", "Services paid", "dividends *10 years*", "in a row"])
    assert cover_build.running(spec) == ["a"]
    assert spec["options"][0]["claim"]["lines"] == ["Tata Consultancy", "Services paid", "dividends *10 years*", "running"]
    assert cover_build.running(one(["Gold fell five days", "in a row"])) == []


def test_the_number_in_an_index_name_is_no_figure():
    same = ["S&P 500 gains 52.66 points from previous close", "The S&P 500 ended at 7,431.10 on 24 December"]
    assert editorial.copy_issues(same) == []
    assert editorial.copy_issues(["The Nifty 500 closed higher again on Monday", "The Nifty 500 had fallen for a week before"]) == []
    assert editorial.copy_issues(["Nifty 500 points higher on a busy Monday", "It gained 500 points by the close on Monday"])      # a move, not a name
    assert editorial.copy_issues(["BSE 500 crore order won by the firm", "The order is worth 500 crore to the firm"])


def test_a_hammock_is_cloth_and_a_wide_ribbon_may_bend_further():
    assert soft_motion.kind("The wide plum hammock swings a few degrees from its two ties and eases back")[0] == "cloth"
    assert max(soft_motion.STEPS["cloth"]) == 8 and list(soft_motion.STEPS["cloth"]) == sorted(soft_motion.STEPS["cloth"])


def test_equities_are_shares():
    fact = "Foreign institutional investors sold Indian equities worth ₹13,805 crore during the week. Bond yields rose."
    assert meaning_words.swapped("Foreign funds sell Indian shares worth ₹13,805 crore", [fact], head=True) == []
    assert meaning_words.swapped("Foreign funds sell Indian shares worth ₹13,805 crore", [fact.replace("equities", "bonds")], head=True)


def test_a_loss_is_a_fall():
    fact = "The rupee closed at 93.46 per dollar, ending 2026 with a loss of about 4%. Oil prices kept surging."
    assert meaning_words.swapped("Rupee loses about 4% in 2026", [fact], head=True) == []


def test_the_plans_cover_line_is_a_pointer():
    assert ec.still_open([{}, {}], ["Edition copy: slide 1: explain the Fed at first use"]) == []
    assert ec.still_open([{}, {}], ["Edition copy: slide 2: explain the Fed at first use"])


def test_the_cover_says_the_us_central_bank_for_the_fed():
    spec = one(["Traders see a hike"], ["You can see what markets", "expect the Fed to do."])
    assert cover_build.fed_named(spec) == ["a"]
    assert spec["options"][0]["dek"]["lines"] == ["You can see what markets", "expect the US central bank to do."]
    assert cover_build.fed_named(one(["US central bank waits"], ["The Fed meets in January."])) == []


def test_a_third_body_without_its_rehook_is_part_of_the_second():
    plan = {"structure": {"REHOOK 1": "r", "BODY 2": {"slides": [4], "insight": "i"}, "BODY 3": {"slides": [5], "insight": "j"}},
            "slides": [{"n": 4, "component": "BODY 2"}, {"n": 5, "component": "BODY 3"}]}
    whole = json.loads(json.dumps(plan))
    whole["structure"]["REHOOK 2"] = "And then?"
    assert ec.two_bodies(plan) and plan["structure"]["BODY 2"] == {"slides": [4, 5], "insight": "i"} and "BODY 3" not in plan["structure"]
    assert [s["component"] for s in plan["slides"]] == ["BODY 2", "BODY 2"]
    assert not ec.two_bodies(whole) and "BODY 3" in whole["structure"]


def test_the_live_post_runs_on_every_switch_the_certified_posts_ran_on():
    """it kept the settings of 24 December while each fix went to the test posts' switches: four of five live plans failed (E-716)"""
    routing = json.loads((ROOT / "studio/model-routing.json").read_text())
    live = routing["controller"]["carry_on"]["premarket"]
    phases = routing["primary"]["economics"]["budget"]["phase_slugs"]
    assert [k for k, v in phases.items() if "evening-2026-12-27-v7" in v and live not in v] == []


def test_the_gift_nifty_line_says_why_it_is_there():
    r = {"value": 25462.0, "previousClose": 25432.0, "pct": "+0.12%"}
    line = gift_nifty.fitting_line(r, [])
    assert line == "An early signal for Indian shares: GIFT Nifty (overnight Nifty futures) was at 25,462.00, +0.12% vs previous close of 25,432.00 for these futures."
    assert gift_nifty.fitting_line(r, ["Gold pays no interest, and it costs money to store it well."]).startswith("GIFT Nifty (overnight")


def test_a_picture_in_a_top_band_is_no_ribbon():
    """E-719: "hanging brass bell, top band" took in every post that showed a ribbon, and the review of a finished post failed on a bell
    nobody had drawn (evening-2026-12-27-v6)"""
    import sameness
    ribbon = "painted woman pulling a giant slit ribbon that fans into five strips"
    assert sameness.anchor("hanging brass bell rung by two hands, top band, slide 5") is None
    assert sameness.anchor("parked airliner at an airport, photo band") is None
    assert sameness.anchor(ribbon) == "streak" and sameness.is_of("speed streaks across the frame", ribbon)


def test_the_cover_cites_the_fact_it_tells(tmp_path, monkeypatch):
    """E-718: the plan's line cited the share price, the cover said "paid dividends 10 years running", which is the post's first fact"""
    import cover_build
    d = tmp_path / "studio/carousels/evening-2099-01-01"
    d.mkdir(parents=True)
    (d / "notes.md").write_text("| F01 | Ten listed players have never skipped a dividend payout in the last 10 years. | savers | S01 | — | OK |\n"
                                "| F02 | TCS shares closed 0.88% lower at ₹2472 per share and have declined 25.5% in one year. | holders | S01 | — | OK |\n")
    monkeypatch.setattr(cover_build, "ROOT", tmp_path)
    monkeypatch.setattr(cover_build, "cite_figures", lambda o, slug: ({}, None))
    s1 = {"title": "Tata Consultancy Services paid dividends 10 years running", "dek": "", "cite": "F02",
          "fact": "F02 | TCS shares closed 0.88% lower at ₹2472 per share and have declined 25.5% in one year."}
    assert cover_build.hold_facts(s1, "evening-2099-01-01-cover") == ["F01"]
    assert s1["cite"] == "F01" and "one year" not in s1["fact"]
    s2 = {"title": "TCS shares closed 0.88% lower after 10 years of dividends", "dek": "", "cite": "F02", "fact": s1["fact"] and "F02 | 0.88%"}
    cover_build.hold_facts(s2, "evening-2099-01-01-cover")
    assert s2["cite"] == "F02" and "0.88%" in s2["fact"]
